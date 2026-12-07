"""Element Library tab — save, organise, and generate code for SAP GUI elements."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime

from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QDialog, QDialogButtonBox, QFileDialog,
    QFormLayout, QGroupBox, QHBoxLayout, QInputDialog, QLabel, QLineEdit,
    QMenu, QMessageBox, QPushButton, QSplitter, QTextEdit,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from core.sap_com import SapElement, relative_id

_DATA_DIR  = os.path.join(os.path.expanduser("~"), ".sap_gui_analyser")
_DATA_FILE = os.path.join(_DATA_DIR, "elements.json")
_MONO = QFont("Consolas", 9)


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class SavedElement:
    name:      str
    elem_id:   str
    elem_type: str
    text:      str
    tooltip:   str
    group:     str
    saved_at:  str
    notes:     str = ""


# ---------------------------------------------------------------------------
# Save dialog
# ---------------------------------------------------------------------------

class _SaveDialog(QDialog):
    def __init__(self, default_name: str, groups: list[str], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Save Element to Library")
        self.setMinimumWidth(360)
        self.setModal(True)

        form = QFormLayout(self)
        form.setSpacing(10)
        form.setContentsMargins(16, 16, 16, 16)

        self._name_edit = QLineEdit(default_name)
        form.addRow("Name:", self._name_edit)

        self._group_combo = QComboBox()
        self._group_combo.setEditable(True)
        self._group_combo.addItems(groups or ["Default"])
        form.addRow("Group:", self._group_combo)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        form.addRow(btns)

    @property
    def elem_name(self) -> str:
        return self._name_edit.text().strip() or "Element"

    @property
    def group(self) -> str:
        return self._group_combo.currentText().strip() or "Default"


# ---------------------------------------------------------------------------
# Code generation
# ---------------------------------------------------------------------------

def _generate_code(se: SavedElement) -> str:
    t = se.elem_type
    id_ = relative_id(se.elem_id)   # session.findById expects "wnd[0]/..."
    header = [f"# {se.name}  ({se.elem_type})", f'elem = session.findById("{id_}")']

    if "GuiTextField" in t or "GuiOkCodeField" in t or "GuiCTextField" in t:
        body = [
            "value = elem.Text         # read current value",
            "elem.Text = 'new_value'   # write new value",
            "elem.setFocus()",
        ]
    elif "GuiPasswordField" in t:
        body = [
            "# elem.Text always returns '' — write-only",
            "elem.Text = 'secret'",
            "elem.setFocus()",
        ]
    elif "GuiLabel" in t:
        body = ["value = elem.Text  # read-only label"]
    elif "GuiButton" in t:
        body = ["elem.press()  # click the button"]
    elif "GuiCheckBox" in t:
        body = [
            "state = elem.Selected    # True / False",
            "elem.Selected = True    # check",
            "elem.Selected = False   # uncheck",
        ]
    elif "GuiRadioButton" in t:
        body = ["elem.Selected = True  # select this radio button"]
    elif "GuiComboBox" in t:
        body = [
            "key = elem.Key             # current selection key",
            "elem.Key = 'YOUR_KEY'     # select by key",
        ]
    elif "GuiGridView" in t:
        body = [
            "row_count = elem.RowCount",
            "value = elem.getCellValue(0, 'COLUMN_NAME')",
            "elem.modifyCell(0, 'COLUMN_NAME', 'new_value')",
            "elem.setCurrentCell(0, 'COLUMN_NAME')",
            "elem.clickCurrentCell()",
        ]
    elif "GuiTable" in t:
        body = [
            "row_count = elem.RowCount",
            "cell_text = elem.getCell(0, 0).Text",
            "elem.setCurrentCell(0, 0)",
        ]
    elif "GuiTree" in t:
        body = [
            "elem.expandNode('NODE_KEY')",
            "elem.selectNode('NODE_KEY')",
            "text = elem.getNodeTextByKey('NODE_KEY')",
        ]
    elif "GuiTab" in t:
        body = ["elem.select()  # activate this tab"]
    elif "GuiMenuItem" in t:
        body = ["elem.select()  # click menu item"]
    elif any(x in t for x in ("GuiFrameWindow", "GuiMainWindow", "GuiModalWindow")):
        body = [
            "elem.maximize()",
            "elem.sendVKey(0)    # Enter",
            "elem.sendVKey(12)   # F12 / Cancel",
        ]
    elif "GuiStatusBar" in t:
        body = [
            "msg_type = elem.MessageType  # S W E A I",
            "msg_text = elem.Text",
        ]
    else:
        body = ["# See API Viewer tab for available properties and methods"]

    return "\n".join(header + body)


# ---------------------------------------------------------------------------
# Main widget
# ---------------------------------------------------------------------------

class ElementsWidget(QWidget):
    """Saved element library — catalogue SAP GUI elements like UiPath."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._data: dict[str, list[SavedElement]] = {}
        self._current_se: SavedElement | None = None
        self._load_data()
        self._setup_ui()
        self._refresh_tree()

    # ── persistence ──────────────────────────────────────────────────────

    def _load_data(self):
        if not os.path.exists(_DATA_FILE):
            return
        try:
            raw = json.loads(open(_DATA_FILE, encoding="utf-8").read())
            for group, items in raw.get("groups", {}).items():
                self._data[group] = [SavedElement(**d) for d in items]
        except Exception:
            pass

    def _save_data(self):
        os.makedirs(_DATA_DIR, exist_ok=True)
        payload = {
            "groups": {
                g: [asdict(e) for e in elems]
                for g, elems in self._data.items()
            }
        }
        open(_DATA_FILE, "w", encoding="utf-8").write(
            json.dumps(payload, indent=2, ensure_ascii=False)
        )

    # ── UI ───────────────────────────────────────────────────────────────

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(4, 4, 4, 4)
        root.setSpacing(4)

        # toolbar
        bar = QHBoxLayout()
        bar.setSpacing(6)

        for label, slot in (
            ("+ New Group", self._new_group),
            ("Delete",      self._delete_selected),
            ("Rename",      self._rename_selected),
        ):
            btn = QPushButton(label)
            btn.setFixedHeight(28)
            btn.clicked.connect(slot)
            bar.addWidget(btn)

        bar.addStretch()

        for label, slot in (
            ("Export JSON…", self._export),
            ("Import JSON…", self._import),
        ):
            btn = QPushButton(label)
            btn.setFixedHeight(28)
            btn.clicked.connect(slot)
            bar.addWidget(btn)

        root.addLayout(bar)

        # splitter: tree | detail
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # ── left: element tree
        self._tree = QTreeWidget()
        self._tree.setHeaderLabels(["Name", "Type", "ID"])
        self._tree.header().setStretchLastSection(True)
        self._tree.setAlternatingRowColors(True)
        self._tree.setAnimated(True)
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._tree_context_menu)
        self._tree.currentItemChanged.connect(self._on_selection)
        self._tree.itemDoubleClicked.connect(self._on_double_click)
        splitter.addWidget(self._tree)

        # ── right: detail panel
        detail_w = QWidget()
        dl = QVBoxLayout(detail_w)
        dl.setContentsMargins(8, 4, 4, 4)
        dl.setSpacing(8)

        self._detail_label = QLabel("Select an element")
        self._detail_label.setStyleSheet(
            "color: #cba6f7; font-weight: bold; font-size: 10pt;"
        )
        dl.addWidget(self._detail_label)

        info_grp = QGroupBox("Element info")
        info_form = QFormLayout(info_grp)
        info_form.setSpacing(4)

        self._d_id    = QLineEdit(); self._d_id.setReadOnly(True)
        self._d_type  = QLineEdit(); self._d_type.setReadOnly(True)
        self._d_group = QLineEdit(); self._d_group.setReadOnly(True)
        self._d_saved = QLineEdit(); self._d_saved.setReadOnly(True)
        self._d_text  = QLineEdit(); self._d_text.setReadOnly(True)

        for field, lbl in (
            (self._d_id,    "Element ID:"),
            (self._d_type,  "Type:"),
            (self._d_group, "Group:"),
            (self._d_saved, "Saved:"),
            (self._d_text,  "Text (at capture):"),
        ):
            field.setFont(_MONO)
            info_form.addRow(lbl, field)

        dl.addWidget(info_grp)

        notes_grp = QGroupBox("Notes")
        nl = QVBoxLayout(notes_grp)
        self._notes = QTextEdit()
        self._notes.setPlaceholderText("Optional notes…")
        self._notes.setFixedHeight(70)
        self._notes.textChanged.connect(self._on_notes_changed)
        nl.addWidget(self._notes)
        dl.addWidget(notes_grp)

        code_grp = QGroupBox("Generated code")
        cl = QVBoxLayout(code_grp)
        self._code_view = QTextEdit()
        self._code_view.setReadOnly(True)
        self._code_view.setFont(_MONO)
        self._code_view.setFixedHeight(150)
        cl.addWidget(self._code_view)

        btn_row = QHBoxLayout()
        for label, slot in (
            ("Copy ID",   self._copy_id),
            ("Copy Code", self._copy_code),
        ):
            b = QPushButton(label)
            b.setFixedHeight(26)
            b.clicked.connect(slot)
            btn_row.addWidget(b)
        btn_row.addStretch()
        cl.addLayout(btn_row)
        dl.addWidget(code_grp)
        dl.addStretch()

        splitter.addWidget(detail_w)
        splitter.setSizes([420, 360])
        root.addWidget(splitter, 1)

    # ── tree ─────────────────────────────────────────────────────────────

    def _refresh_tree(self):
        prev_key = self._selected_key()
        self._tree.blockSignals(True)
        self._tree.clear()

        for group in sorted(self._data.keys()):
            elems = self._data[group]
            grp_item = QTreeWidgetItem([group, "", ""])
            grp_item.setForeground(0, QColor("#89b4fa"))
            grp_item.setFont(0, QFont("Segoe UI", 9, QFont.Weight.Bold))
            grp_item.setData(0, Qt.ItemDataRole.UserRole, ("group", group))
            self._tree.addTopLevelItem(grp_item)

            for se in elems:
                child = QTreeWidgetItem([se.name, se.elem_type, se.elem_id])
                child.setForeground(1, QColor("#fab387"))
                child.setFont(2, _MONO)
                child.setData(0, Qt.ItemDataRole.UserRole, ("elem", se))
                grp_item.addChild(child)

            grp_item.setExpanded(True)

        # Fit Name and Type to their content so they aren't cut off
        self._tree.resizeColumnToContents(0)
        self._tree.resizeColumnToContents(1)
        self._tree.blockSignals(False)
        self._restore_selection(prev_key)

    def _selected_key(self) -> str | None:
        item = self._tree.currentItem()
        if not item:
            return None
        d = item.data(0, Qt.ItemDataRole.UserRole)
        return d[1].elem_id if d and d[0] == "elem" else None

    def _restore_selection(self, key: str | None):
        if not key:
            return

        def search(parent):
            for i in range(parent.childCount()):
                c = parent.child(i)
                d = c.data(0, Qt.ItemDataRole.UserRole)
                if d and d[0] == "elem" and d[1].elem_id == key:
                    self._tree.setCurrentItem(c)
                    return True
                if search(c):
                    return True
            return False

        search(self._tree.invisibleRootItem())

    # ── detail panel ─────────────────────────────────────────────────────

    def _on_selection(self, current: QTreeWidgetItem, _prev):
        self._current_se = None
        if current is None:
            return
        d = current.data(0, Qt.ItemDataRole.UserRole)
        if not d or d[0] != "elem":
            return
        se: SavedElement = d[1]
        self._current_se = se
        self._detail_label.setText(se.name)
        self._d_id.setText(se.elem_id)
        self._d_type.setText(se.elem_type)
        self._d_group.setText(se.group)
        self._d_saved.setText(se.saved_at)
        self._d_text.setText(se.text)
        self._notes.blockSignals(True)
        self._notes.setPlainText(se.notes)
        self._notes.blockSignals(False)
        self._code_view.setPlainText(_generate_code(se))

    def _on_double_click(self, item: QTreeWidgetItem, _col: int):
        d = item.data(0, Qt.ItemDataRole.UserRole)
        if d and d[0] == "elem":
            se: SavedElement = d[1]
            QApplication.clipboard().setText(se.elem_id)
            self._detail_label.setText(f"Copied: {se.elem_id}")

    def _on_notes_changed(self):
        if self._current_se is None:
            return
        self._current_se.notes = self._notes.toPlainText()
        self._save_data()

    # ── toolbar actions ──────────────────────────────────────────────────

    def _copy_id(self):
        if self._current_se:
            QApplication.clipboard().setText(self._current_se.elem_id)

    def _copy_code(self):
        QApplication.clipboard().setText(self._code_view.toPlainText())

    def _new_group(self):
        name, ok = QInputDialog.getText(self, "New Group", "Group name:")
        if ok and name.strip():
            g = name.strip()
            if g not in self._data:
                self._data[g] = []
                self._save_data()
                self._refresh_tree()

    def _delete_selected(self):
        item = self._tree.currentItem()
        if not item:
            return
        d = item.data(0, Qt.ItemDataRole.UserRole)
        if d[0] == "group":
            group = d[1]
            if QMessageBox.question(
                self, "Delete Group",
                f"Delete group '{group}' and all its elements?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            ) == QMessageBox.StandardButton.Yes:
                self._data.pop(group, None)
                self._save_data()
                self._refresh_tree()
        elif d[0] == "elem":
            se: SavedElement = d[1]
            if QMessageBox.question(
                self, "Delete Element",
                f"Delete '{se.name}'?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            ) == QMessageBox.StandardButton.Yes:
                self._data[se.group] = [
                    e for e in self._data[se.group] if e is not se
                ]
                self._save_data()
                self._refresh_tree()

    def _rename_selected(self):
        item = self._tree.currentItem()
        if not item:
            return
        d = item.data(0, Qt.ItemDataRole.UserRole)
        if d[0] == "group":
            old = d[1]
            new, ok = QInputDialog.getText(self, "Rename Group", "New name:", text=old)
            if ok and new.strip() and new.strip() != old:
                nn = new.strip()
                if nn in self._data:
                    QMessageBox.warning(self, "Rename", f"Group '{nn}' already exists.")
                    return
                elems = self._data.pop(old)
                for e in elems:
                    e.group = nn
                self._data[nn] = elems
                self._save_data()
                self._refresh_tree()
        elif d[0] == "elem":
            se: SavedElement = d[1]
            new, ok = QInputDialog.getText(
                self, "Rename Element", "New name:", text=se.name
            )
            if ok and new.strip():
                se.name = new.strip()
                self._save_data()
                self._refresh_tree()

    def _export(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Elements", "", "JSON (*.json)"
        )
        if path:
            payload = {
                "groups": {
                    g: [asdict(e) for e in elems]
                    for g, elems in self._data.items()
                }
            }
            open(path, "w", encoding="utf-8").write(
                json.dumps(payload, indent=2, ensure_ascii=False)
            )

    def _import(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Import Elements", "", "JSON (*.json)"
        )
        if not path:
            return
        try:
            raw = json.loads(open(path, encoding="utf-8").read())
            for group, items in raw.get("groups", {}).items():
                if group not in self._data:
                    self._data[group] = []
                existing = {e.elem_id for e in self._data[group]}
                for item_dict in items:
                    se = SavedElement(**item_dict)
                    if se.elem_id not in existing:
                        self._data[group].append(se)
            self._save_data()
            self._refresh_tree()
        except Exception as exc:
            QMessageBox.critical(self, "Import Error", str(exc))

    def _tree_context_menu(self, pos):
        item = self._tree.itemAt(pos)
        if not item:
            return
        d = item.data(0, Qt.ItemDataRole.UserRole)
        menu = QMenu(self)

        if d[0] == "elem":
            se: SavedElement = d[1]
            act_copy_id   = menu.addAction("Copy ID")
            act_copy_code = menu.addAction("Copy Code")
            menu.addSeparator()
            move_menu = menu.addMenu("Move to Group")
            move_acts = {}
            for g in sorted(self._data.keys()):
                if g != se.group:
                    move_acts[move_menu.addAction(g)] = g
            menu.addSeparator()
            act_rename = menu.addAction("Rename")
            act_delete = menu.addAction("Delete")

            chosen = menu.exec(self._tree.viewport().mapToGlobal(pos))
            if chosen == act_copy_id:
                QApplication.clipboard().setText(se.elem_id)
            elif chosen == act_copy_code:
                QApplication.clipboard().setText(_generate_code(se))
            elif chosen == act_rename:
                self._rename_selected()
            elif chosen == act_delete:
                self._delete_selected()
            elif chosen in move_acts:
                new_group = move_acts[chosen]
                self._data[se.group] = [
                    e for e in self._data[se.group] if e is not se
                ]
                se.group = new_group
                if new_group not in self._data:
                    self._data[new_group] = []
                self._data[new_group].append(se)
                self._save_data()
                self._refresh_tree()

        elif d[0] == "group":
            act_rename = menu.addAction("Rename Group")
            act_delete = menu.addAction("Delete Group")
            chosen = menu.exec(self._tree.viewport().mapToGlobal(pos))
            if chosen == act_rename:
                self._rename_selected()
            elif chosen == act_delete:
                self._delete_selected()

    # ── public API ────────────────────────────────────────────────────────

    @pyqtSlot(object)
    def receive_element(self, elem: SapElement):
        """Show the save-to-library dialog and persist the element."""
        groups = sorted(self._data.keys()) or ["Default"]
        dlg = _SaveDialog(
            default_name=elem.label or elem.type,
            groups=groups,
            parent=self,
        )
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        group = dlg.group
        if group not in self._data:
            self._data[group] = []

        se = SavedElement(
            name=dlg.elem_name,
            elem_id=elem.id,
            elem_type=elem.type,
            text=elem.text,
            tooltip=elem.tooltip,
            group=group,
            saved_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
        )
        self._data[group].append(se)
        self._save_data()
        self._refresh_tree()
