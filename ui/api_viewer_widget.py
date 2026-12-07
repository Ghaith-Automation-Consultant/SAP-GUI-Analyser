"""API Viewer tab — browse the SAP GUI Scripting API reference."""

from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer, pyqtSlot
from PyQt6.QtGui import QColor, QFont, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QAbstractItemView, QApplication, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMenu, QScrollArea, QSizePolicy,
    QSplitter, QTableWidget, QTableWidgetItem, QTreeWidget,
    QTreeWidgetItem, QVBoxLayout, QWidget,
)

from core.sap_api_data import CATEGORIES, SAP_TYPES


# ---------------------------------------------------------------------------
# Fonts / constants
# ---------------------------------------------------------------------------

_MONO = QFont("Consolas", 9)

_ACCESS_COLORS = {
    "rw": "#a6e3a1",   # green  – read/write
    "r":  "#89b4fa",   # blue   – read-only
}

_CAT_ICON = "▸ "

# ---------------------------------------------------------------------------
# Helpers shared by both property and method tables
# ---------------------------------------------------------------------------


def _make_table(column_headers: list[str]) -> QTableWidget:
    t = QTableWidget()
    t.setColumnCount(len(column_headers))
    t.setHorizontalHeaderLabels(column_headers)
    t.horizontalHeader().setStretchLastSection(True)
    t.verticalHeader().setVisible(False)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.setAlternatingRowColors(True)
    t.setFont(_MONO)
    t.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
    return t


def _cell(text: str, color: str | None = None, bold: bool = False) -> QTableWidgetItem:
    item = QTableWidgetItem(text)
    if color:
        item.setForeground(QColor(color))
    if bold:
        font = QFont(_MONO)
        font.setBold(True)
        item.setFont(font)
    return item


def _show_table_context_menu(table: QTableWidget, pos):
    row = table.rowAt(pos.y())
    if row < 0:
        return
    items = [table.item(row, c) for c in range(table.columnCount())]
    row_text = "  |  ".join(i.text() for i in items if i)

    menu = QMenu(table)
    act_row  = menu.addAction("Copy row")
    act_cell = menu.addAction("Copy cell value")

    chosen = menu.exec(table.viewport().mapToGlobal(pos))
    if chosen == act_row:
        QApplication.clipboard().setText(row_text)
    elif chosen == act_cell:
        item = table.currentItem()
        if item:
            QApplication.clipboard().setText(item.text())


def _copy_current_cell(table: QTableWidget):
    item = table.currentItem()
    if item:
        QApplication.clipboard().setText(item.text())


# ---------------------------------------------------------------------------
# Detail panel (right side)
# ---------------------------------------------------------------------------

class _DetailPanel(QScrollArea):
    """Scrollable right panel showing type info, properties, and methods."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QScrollArea.Shape.NoFrame)

        body = QWidget()
        self._layout = QVBoxLayout(body)
        self._layout.setContentsMargins(10, 10, 10, 10)
        self._layout.setSpacing(10)
        self.setWidget(body)

        # — Type name header -------------------------------------------
        self._name_label = QLabel()
        self._name_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self._name_label.setStyleSheet("color: #cba6f7;")
        self._name_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self._layout.addWidget(self._name_label)

        # — Meta (base type, type number) ------------------------------
        self._meta_label = QLabel()
        self._meta_label.setStyleSheet("color: #a6adc8; font-size: 9pt;")
        self._meta_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self._layout.addWidget(self._meta_label)

        # — Description ------------------------------------------------
        self._desc_label = QLabel()
        self._desc_label.setWordWrap(True)
        self._desc_label.setStyleSheet("color: #cdd6f4; padding-bottom: 4px;")
        self._desc_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self._layout.addWidget(self._desc_label)

        # — Properties -------------------------------------------------
        self._prop_header = self._section_label("Properties")
        self._layout.addWidget(self._prop_header)

        self._prop_table = _make_table(["Name", "Type", "R/W", "Description"])
        self._prop_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        self._prop_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        self._prop_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self._prop_table.horizontalHeader().resizeSection(0, 160)
        self._prop_table.horizontalHeader().resizeSection(1, 130)
        self._prop_table.horizontalHeader().resizeSection(2, 46)
        self._prop_table.customContextMenuRequested.connect(
            lambda pos: _show_table_context_menu(self._prop_table, pos)
        )
        self._layout.addWidget(self._prop_table)

        QShortcut(QKeySequence("Ctrl+C"), self._prop_table,
                  lambda: _copy_current_cell(self._prop_table))

        # — Methods ----------------------------------------------------
        self._meth_header = self._section_label("Methods")
        self._layout.addWidget(self._meth_header)

        self._meth_table = _make_table(["Name", "Parameters", "Returns", "Description"])
        self._meth_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        self._meth_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        self._meth_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
        self._meth_table.horizontalHeader().resizeSection(0, 160)
        self._meth_table.horizontalHeader().resizeSection(1, 260)
        self._meth_table.horizontalHeader().resizeSection(2, 100)
        self._meth_table.customContextMenuRequested.connect(
            lambda pos: _show_table_context_menu(self._meth_table, pos)
        )
        self._layout.addWidget(self._meth_table)

        QShortcut(QKeySequence("Ctrl+C"), self._meth_table,
                  lambda: _copy_current_cell(self._meth_table))

        self._layout.addStretch()

        # Empty state
        self._show_empty()

    @staticmethod
    def _section_label(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        lbl.setStyleSheet(
            "color: #89b4fa;"
            "border-bottom: 1px solid #45475a;"
            "padding-bottom: 2px;"
            "margin-top: 6px;"
        )
        return lbl

    # ------------------------------------------------------------------

    def _show_empty(self):
        self._name_label.setText("Select a type")
        self._meta_label.clear()
        self._desc_label.setText("Choose a type from the tree on the left.")
        self._prop_table.setRowCount(0)
        self._meth_table.setRowCount(0)
        self._prop_header.hide()
        self._meth_header.hide()
        self._prop_table.hide()
        self._meth_table.hide()

    def show_type(self, type_name: str, highlight: str = ""):
        """Populate the panel with data for the given type name."""
        info = SAP_TYPES.get(type_name)
        if not info:
            self._show_empty()
            return

        self._name_label.setText(type_name)

        meta_parts = []
        if info.get("base"):
            meta_parts.append(f"Extends  {info['base']}")
        tn = info.get("type_number", -1)
        if tn >= 0:
            meta_parts.append(f"typeAsNumber = {tn}")
        self._meta_label.setText("   ·   ".join(meta_parts) if meta_parts else "")

        self._desc_label.setText(info.get("desc", ""))

        hl = highlight.lower()

        # Properties
        props = info.get("properties", [])
        self._prop_table.setRowCount(len(props))
        for r, p in enumerate(props):
            match = hl and (
                hl in p["name"].lower() or hl in p.get("desc", "").lower()
            )
            bg = QColor("#2a2a1a") if match else None

            name_item = _cell(p["name"], bold=True)
            type_item = _cell(p["type"], "#fab387")
            acc_item  = _cell(p["access"], _ACCESS_COLORS.get(p["access"], "#cdd6f4"))
            acc_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            desc_item = _cell(p.get("desc", ""))

            for col, item in enumerate((name_item, type_item, acc_item, desc_item)):
                if bg:
                    item.setBackground(bg)
                self._prop_table.setItem(r, col, item)

        visible_props = bool(props)
        self._prop_header.setVisible(visible_props)
        self._prop_table.setVisible(visible_props)
        if visible_props:
            self._prop_table.resizeRowsToContents()

        # Methods
        meths = info.get("methods", [])
        self._meth_table.setRowCount(len(meths))
        for r, m in enumerate(meths):
            match = hl and (
                hl in m["name"].lower() or hl in m.get("params", "").lower()
                or hl in m.get("desc", "").lower()
            )
            bg = QColor("#2a2a1a") if match else None

            name_item = _cell(m["name"], bold=True)
            par_item  = _cell(m.get("params", ""))
            ret_item  = _cell(m.get("returns", ""), "#fab387")
            desc_item = _cell(m.get("desc", ""))

            for col, item in enumerate((name_item, par_item, ret_item, desc_item)):
                if bg:
                    item.setBackground(bg)
                self._meth_table.setItem(r, col, item)

        visible_meths = bool(meths)
        self._meth_header.setVisible(visible_meths)
        self._meth_table.setVisible(visible_meths)
        if visible_meths:
            self._meth_table.resizeRowsToContents()


# ---------------------------------------------------------------------------
# Main widget
# ---------------------------------------------------------------------------

class ApiViewerWidget(QWidget):
    """SAP GUI Scripting API reference browser."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._filter_text = ""
        self._setup_ui()
        self._build_tree("")

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(4, 4, 4, 4)
        root.setSpacing(4)

        # ---- Search bar ----------------------------------------------
        bar = QHBoxLayout()
        bar.setSpacing(6)

        lbl = QLabel("Search:")
        lbl.setFixedWidth(48)
        bar.addWidget(lbl)

        self._search = QLineEdit()
        self._search.setPlaceholderText(
            "Filter by type, property, or method name…"
        )
        self._search.setFixedHeight(28)
        self._search.setClearButtonEnabled(True)
        self._search.textChanged.connect(self._on_search_changed)
        bar.addWidget(self._search)

        self._count_label = QLabel("")
        self._count_label.setStyleSheet("color: #585b70; font-size: 9pt;")
        bar.addWidget(self._count_label)

        root.addLayout(bar)

        # ---- Splitter -----------------------------------------------
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left: type tree
        self._tree = QTreeWidget()
        self._tree.setHeaderHidden(True)
        self._tree.setAnimated(True)
        self._tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._tree.itemSelectionChanged.connect(self._on_selection)
        splitter.addWidget(self._tree)

        # Right: detail panel
        self._detail = _DetailPanel()
        splitter.addWidget(self._detail)
        splitter.setSizes([240, 860])

        root.addWidget(splitter, 1)

    # ------------------------------------------------------------------
    # Tree population
    # ------------------------------------------------------------------

    def _type_matches(self, type_name: str, term: str) -> bool:
        """True if the type, any of its properties, or any of its methods match term."""
        if not term:
            return True
        info = SAP_TYPES.get(type_name, {})
        if term in type_name.lower():
            return True
        for p in info.get("properties", []):
            if term in p["name"].lower() or term in p.get("desc", "").lower():
                return True
        for m in info.get("methods", []):
            if (term in m["name"].lower()
                    or term in m.get("params", "").lower()
                    or term in m.get("desc", "").lower()):
                return True
        return False

    def _build_tree(self, term: str):
        self._tree.blockSignals(True)
        self._tree.clear()
        total = visible = 0

        for cat_name, type_names in CATEGORIES:
            matching = [t for t in type_names if t in SAP_TYPES and self._type_matches(t, term)]
            total += len(type_names)
            visible += len(matching)
            if not matching:
                continue

            cat_item = QTreeWidgetItem([_CAT_ICON + cat_name])
            cat_item.setForeground(0, QColor("#89b4fa"))
            cat_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            cat_item.setFont(0, QFont("Segoe UI", 9, QFont.Weight.Bold))
            self._tree.addTopLevelItem(cat_item)

            for t in matching:
                info = SAP_TYPES[t]
                child = QTreeWidgetItem([t])
                # Dim abstract base types
                if info.get("type_number", -1) < 0:
                    child.setForeground(0, QColor("#6c7086"))
                else:
                    child.setForeground(0, QColor("#cdd6f4"))
                child.setData(0, Qt.ItemDataRole.UserRole, t)
                cat_item.addChild(child)

            cat_item.setExpanded(True)

        self._tree.blockSignals(False)

        if term:
            self._count_label.setText(f"{visible} of {total} types")
        else:
            self._count_label.setText(f"{total} types")

    # ------------------------------------------------------------------
    # Interaction
    # ------------------------------------------------------------------

    def _on_search_changed(self, text: str):
        self._filter_text = text.strip().lower()
        # Debounce slightly so fast typing doesn't churn
        QTimer.singleShot(120, self._rebuild)

    def _rebuild(self):
        self._build_tree(self._filter_text)

    def _on_selection(self):
        items = self._tree.selectedItems()
        if not items:
            return
        type_name = items[0].data(0, Qt.ItemDataRole.UserRole)
        if type_name:
            self._detail.show_type(type_name, self._filter_text)
