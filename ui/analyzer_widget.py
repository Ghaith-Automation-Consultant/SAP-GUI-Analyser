"""Analyzer tab — live SAP GUI element tree, properties, and action testing."""

from __future__ import annotations

import pythoncom
from typing import Optional

from PyQt6.QtCore import Qt, QEvent, QRect, QThread, QTimer, pyqtSignal, pyqtSlot
from PyQt6.QtGui import (
    QColor, QCursor, QFont, QGuiApplication, QKeySequence, QPainter, QPen,
    QShortcut,
)
from PyQt6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QFormLayout, QHBoxLayout,
    QHeaderView, QLabel, QLineEdit, QMenu, QMessageBox, QPushButton,
    QSizePolicy, QSplitter, QTableWidget, QTableWidgetItem, QToolTip,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from core.sap_com import (
    SapElement, find_element, get_element_properties, get_sap_tree,
    get_scripting_engine, window_id_for,
)


# ---------------------------------------------------------------------------
# Background workers
# ---------------------------------------------------------------------------

class _SapWalker(QThread):
    done = pyqtSignal(bool, str, list)

    def run(self):
        pythoncom.CoInitialize()
        try:
            ok, msg, sessions = get_sap_tree()
            self.done.emit(ok, msg, sessions)
        finally:
            pythoncom.CoUninitialize()


class _ActionThread(QThread):
    """Execute a single scripting action on a live SAP element."""

    done = pyqtSignal(bool, str)   # (ok, result_text)

    def __init__(self, elem_id: str, action_key: str, params: dict[str, str]):
        super().__init__()
        self._id     = elem_id
        self._key    = action_key
        self._params = params

    def run(self):
        pythoncom.CoInitialize()
        try:
            from core.actions import execute_action
            app = get_scripting_engine()
            result = execute_action(app, self._id, self._key, self._params)
            self.done.emit(True, result)
        except Exception as exc:
            self.done.emit(False, str(exc))
        finally:
            pythoncom.CoUninitialize()


class _ActivateThread(QThread):
    """Resolve a SAP window's HWND via COM so we can bring it to front."""

    got_hwnd = pyqtSignal(int)   # HWND as int
    failed   = pyqtSignal(str)

    def __init__(self, wnd_id: str):
        super().__init__()
        self._wnd_id = wnd_id   # e.g. "/app/con[0]/ses[1]/wnd[0]"

    def run(self):
        pythoncom.CoInitialize()
        try:
            wnd = find_element(get_scripting_engine(), self._wnd_id)
            self.got_hwnd.emit(int(wnd.Handle))
        except Exception as exc:
            self.failed.emit(str(exc))
        finally:
            pythoncom.CoUninitialize()


# ---------------------------------------------------------------------------
# Element type → colour
# ---------------------------------------------------------------------------

_TYPE_COLORS: dict[str, str] = {
    "GuiSession":         "#4fc3f7",
    "GuiMainWindow":      "#81c784",
    "GuiFrameWindow":     "#81c784",
    "GuiModalWindow":     "#ffb74d",
    "GuiTextField":       "#ffffff",
    "GuiPasswordField":   "#ef9a9a",
    "GuiLabel":           "#b0bec5",
    "GuiButton":          "#ce93d8",
    "GuiCheckBox":        "#80cbc4",
    "GuiRadioButton":     "#80cbc4",
    "GuiComboBox":        "#fff176",
    "GuiTable":           "#f48fb1",
    "GuiContainerShell":  "#90caf9",
    "GuiStatusBar":       "#a5d6a7",
    "GuiTabStrip":        "#ffe0b2",
    "GuiTab":             "#ffcc80",
    "GuiScrollContainer": "#b0bec5",
    "GuiSimpleContainer": "#b0bec5",
    "GuiToolbar":         "#c8e6c9",
    "GuiMenubar":         "#c8e6c9",
    "GuiMenu":            "#c8e6c9",
    "GuiMenuItem":        "#dcedc8",
    "GuiTree":            "#f48fb1",
    "GuiGridView":        "#f48fb1",
    "GuiSplitterShell":   "#b0bec5",
}
_DEFAULT_COLOR = "#e0e0e0"


def _color_for(type_str: str) -> QColor:
    return QColor(_TYPE_COLORS.get(type_str, _DEFAULT_COLOR))


# ---------------------------------------------------------------------------
# On-screen highlight overlay
# ---------------------------------------------------------------------------

def _native_to_logical(x: int, y: int, w: int, h: int) -> QRect:
    """
    Convert a rectangle in physical pixels (what SAP's ScreenLeft/ScreenTop/
    Width/Height report) to Qt's device-independent coordinates.

    With Windows display scaling above 100 % the two differ.  Qt keeps each
    screen's top-left at its native position and scales distances from it by
    that screen's devicePixelRatio, so the conversion is done per monitor.
    """
    for screen in QGuiApplication.screens():
        g = screen.geometry()
        r = screen.devicePixelRatio() or 1.0
        if (g.x() <= x < g.x() + g.width() * r
                and g.y() <= y < g.y() + g.height() * r):
            return QRect(
                g.x() + round((x - g.x()) / r),
                g.y() + round((y - g.y()) / r),
                round(w / r),
                round(h / r),
            )
    primary = QGuiApplication.primaryScreen()
    r = (primary.devicePixelRatio() if primary else 1.0) or 1.0
    return QRect(round(x / r), round(y / r), round(w / r), round(h / r))


class _HighlightOverlay(QWidget):
    """Frameless, click-through, always-on-top border drawn over the selected
    SAP element using its absolute screen coordinates.

    Auto-hides after 3 s and dismisses immediately on any click inside the app.
    """

    _TIMEOUT_MS = 3000

    def __init__(self):
        super().__init__(
            None,
            Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self._color = QColor("#ff3333")
        self._bw = 3

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide_overlay)

        # Dismiss when user clicks anywhere inside the Qt app
        QApplication.instance().installEventFilter(self)

    # ── event filter ─────────────────────────────────────────────────────

    def eventFilter(self, obj, event):
        if self.isVisible() and event.type() == QEvent.Type.MouseButtonPress:
            self.hide_overlay()
        return False   # never consume the event

    # ── painting ──────────────────────────────────────────────────────────

    def paintEvent(self, _event):
        p = QPainter(self)
        pen = QPen(self._color, self._bw)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        hw = self._bw // 2
        p.drawRect(hw, hw, self.width() - self._bw, self.height() - self._bw)

    # ── public API ────────────────────────────────────────────────────────

    def show_at(self, x: int, y: int, w: int, h: int):
        """Show the border at a rectangle given in physical screen pixels."""
        if w <= 4 or h <= 4:
            return
        self.setGeometry(_native_to_logical(x, y, w, h))
        self.show()
        self.raise_()
        self._timer.start(self._TIMEOUT_MS)   # (re)start 3-second countdown

    def hide_overlay(self):
        self._timer.stop()
        self.hide()


# ---------------------------------------------------------------------------
# Tree helpers
# ---------------------------------------------------------------------------

_MONO = QFont("Consolas", 9)


def _build_tree_item(elem: SapElement, parent=None) -> QTreeWidgetItem:
    item = QTreeWidgetItem(parent) if parent else QTreeWidgetItem()
    item.setText(0, elem.label)
    item.setText(1, elem.type)
    item.setText(2, elem.id)
    item.setData(0, Qt.ItemDataRole.UserRole, elem)
    item.setForeground(1, _color_for(elem.type))
    item.setFont(2, _MONO)
    for child in elem.children:
        _build_tree_item(child, item)
    return item


# ---------------------------------------------------------------------------
# Main widget
# ---------------------------------------------------------------------------

class AnalyzerWidget(QWidget):

    id_selected  = pyqtSignal(str)    # double-clicked ID (→ Recorder paste_id)
    save_element = pyqtSignal(object) # SapElement to save in Element Library

    def __init__(self, parent=None):
        super().__init__(parent)
        self._worker: Optional[_SapWalker] = None
        self._action_thread: Optional[_ActionThread] = None
        self._activate_thread: Optional[_ActivateThread] = None
        self._overlay     = _HighlightOverlay()
        self._current_elem: Optional[SapElement] = None
        self._param_widgets: list[tuple[str, QLineEdit]] = []
        self._setup_ui()
        self._setup_shortcuts()

    # ── UI construction ───────────────────────────────────────────────────

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(4, 4, 4, 4)
        root.setSpacing(4)

        # ---- Toolbar
        bar = QHBoxLayout()
        bar.setSpacing(6)

        self._refresh_btn = QPushButton("⟳  Refresh  (F5)")
        self._refresh_btn.setFixedHeight(28)
        self._refresh_btn.clicked.connect(self.refresh)
        bar.addWidget(self._refresh_btn)

        self._filter = QLineEdit()
        self._filter.setPlaceholderText("Filter by ID or text…")
        self._filter.setFixedHeight(28)
        self._filter.textChanged.connect(self._apply_filter)
        bar.addWidget(self._filter)

        self._copy_id_btn = QPushButton("Copy ID")
        self._copy_id_btn.setFixedHeight(28)
        self._copy_id_btn.setEnabled(False)
        self._copy_id_btn.clicked.connect(self._copy_id)
        bar.addWidget(self._copy_id_btn)

        self._save_lib_btn = QPushButton("☆  Save to Library")
        self._save_lib_btn.setFixedHeight(28)
        self._save_lib_btn.setEnabled(False)
        self._save_lib_btn.clicked.connect(self._save_selected_element)
        bar.addWidget(self._save_lib_btn)

        self._show_btn = QPushButton("⊙  Show")
        self._show_btn.setFixedHeight(28)
        self._show_btn.setEnabled(False)
        self._show_btn.setToolTip(
            "Highlight element on screen and bring SAP window to front"
        )
        self._show_btn.clicked.connect(self._show_in_sap)
        bar.addWidget(self._show_btn)

        self._status = QLabel("No data  –  press Refresh or F5")
        self._status.setStyleSheet("color: #78909c;")
        bar.addWidget(self._status)
        bar.addStretch()

        root.addLayout(bar)

        # ---- Main horizontal splitter: tree | right panel
        h_split = QSplitter(Qt.Orientation.Horizontal)

        # Tree
        self._tree = QTreeWidget()
        self._tree.setHeaderLabels(["Element", "Type", "ID"])
        self._tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        self._tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        self._tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self._tree.header().setDefaultSectionSize(160)
        self._tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._tree.setAlternatingRowColors(True)
        self._tree.setAnimated(True)
        self._tree.currentItemChanged.connect(self._on_selection)
        self._tree.itemDoubleClicked.connect(self._on_double_click)
        h_split.addWidget(self._tree)

        # Right: vertical splitter (Properties | Actions)
        v_split = QSplitter(Qt.Orientation.Vertical)

        # Properties area
        props_w = QWidget()
        props_layout = QVBoxLayout(props_w)
        props_layout.setContentsMargins(0, 0, 0, 0)
        props_layout.setSpacing(2)

        self._detail_label = QLabel("Select an element to see its properties")
        self._detail_label.setStyleSheet("color: #78909c; padding: 4px;")
        props_layout.addWidget(self._detail_label)

        self._detail = QTableWidget()
        self._detail.setColumnCount(2)
        self._detail.setHorizontalHeaderLabels(["Property", "Value"])
        self._detail.horizontalHeader().setStretchLastSection(True)
        self._detail.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Fixed
        )
        self._detail.horizontalHeader().resizeSection(0, 120)
        self._detail.verticalHeader().setVisible(False)
        self._detail.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._detail.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self._detail.setAlternatingRowColors(True)
        self._detail.setFont(_MONO)
        self._detail.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._detail.customContextMenuRequested.connect(self._detail_context_menu)
        props_layout.addWidget(self._detail)

        v_split.addWidget(props_w)
        v_split.addWidget(self._build_actions_panel())
        v_split.setSizes([230, 170])

        h_split.addWidget(v_split)
        h_split.setSizes([480, 380])
        root.addWidget(h_split, 1)

    def _build_actions_panel(self) -> QWidget:
        panel = QWidget()
        pl = QVBoxLayout(panel)
        pl.setContentsMargins(4, 4, 4, 4)
        pl.setSpacing(6)

        hdr = QLabel("Actions")
        hdr.setStyleSheet(
            "color: #89b4fa; font-weight: bold; font-size: 9pt;"
            "border-bottom: 1px solid #45475a; padding-bottom: 3px;"
        )
        pl.addWidget(hdr)

        sel_row = QHBoxLayout()
        sel_row.addWidget(QLabel("Action:"))
        self._action_combo = QComboBox()
        self._action_combo.setEnabled(False)
        self._action_combo.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self._action_combo.currentIndexChanged.connect(self._on_action_changed)
        sel_row.addWidget(self._action_combo)
        pl.addLayout(sel_row)

        # Dynamic parameter form
        self._params_area = QWidget()
        self._params_layout = QFormLayout(self._params_area)
        self._params_layout.setContentsMargins(0, 0, 0, 0)
        self._params_layout.setSpacing(4)
        pl.addWidget(self._params_area)

        # Execute row
        exec_row = QHBoxLayout()
        self._execute_btn = QPushButton("▶  Execute")
        self._execute_btn.setFixedHeight(28)
        self._execute_btn.setEnabled(False)
        self._execute_btn.clicked.connect(self._run_action)
        exec_row.addWidget(self._execute_btn)

        self._action_result = QLabel("")
        self._action_result.setWordWrap(True)
        self._action_result.setStyleSheet("font-size: 9pt;")
        exec_row.addWidget(self._action_result, 1)
        pl.addLayout(exec_row)
        pl.addStretch()

        return panel

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("F5"), self, self.refresh)
        QShortcut(QKeySequence("Ctrl+C"), self._tree, self._copy_id)
        QShortcut(QKeySequence("Ctrl+C"), self._detail, self._copy_detail_value)

    # ── Data loading ──────────────────────────────────────────────────────

    def refresh(self):
        if self._worker and self._worker.isRunning():
            return
        self._refresh_btn.setEnabled(False)
        self._status.setText("Connecting to SAP GUI…")
        self._status.setStyleSheet("color: #78909c;")
        self._tree.clear()
        self._detail.setRowCount(0)
        self._copy_id_btn.setEnabled(False)
        self._save_lib_btn.setEnabled(False)
        self._show_btn.setEnabled(False)
        self._overlay.hide_overlay()

        self._worker = _SapWalker()
        self._worker.done.connect(self._on_data)
        self._worker.start()

    def _on_data(self, ok: bool, msg: str, sessions: list):
        self._refresh_btn.setEnabled(True)
        self._status.setText(msg)
        if not ok:
            self._status.setStyleSheet("color: #ef9a9a;")
            return
        self._status.setStyleSheet("color: #a5d6a7;")
        for sess in sessions:
            self._tree.addTopLevelItem(_build_tree_item(sess))
        self._tree.expandToDepth(1)
        self._tree.resizeColumnToContents(0)
        self._tree.resizeColumnToContents(1)

    # ── Selection ─────────────────────────────────────────────────────────

    def _on_selection(self, current: QTreeWidgetItem, _previous):
        if current is None:
            self._current_elem = None
            self._copy_id_btn.setEnabled(False)
            self._save_lib_btn.setEnabled(False)
            self._show_btn.setEnabled(False)
            self._detail_label.setText("Select an element to see its properties")
            self._detail.setRowCount(0)
            self._overlay.hide_overlay()
            self._populate_actions(None)
            return

        elem: SapElement = current.data(0, Qt.ItemDataRole.UserRole)
        self._current_elem = elem

        has_id     = bool(elem and elem.id)
        has_coords = bool(elem and elem.width > 4 and elem.height > 4)
        self._copy_id_btn.setEnabled(has_id)
        self._save_lib_btn.setEnabled(has_id)
        self._show_btn.setEnabled(has_coords)
        self._detail_label.setText(f"  {elem.type}  –  {elem.id}")

        props = get_element_properties(elem)
        self._detail.setRowCount(len(props))
        for row, (key, val) in enumerate(props):
            k_item = QTableWidgetItem(key)
            k_item.setForeground(QColor("#78909c"))
            self._detail.setItem(row, 0, k_item)
            self._detail.setItem(row, 1, QTableWidgetItem(val))
        self._detail.resizeRowsToContents()

        # Temporary highlight — auto-hides after 3 s or on next app click
        if has_coords:
            self._overlay.show_at(
                elem.screen_left, elem.screen_top, elem.width, elem.height
            )

        self._populate_actions(elem)

    def _on_double_click(self, item: QTreeWidgetItem, _col: int):
        elem: SapElement = item.data(0, Qt.ItemDataRole.UserRole)
        if elem and elem.id:
            QApplication.clipboard().setText(elem.id)
            QToolTip.showText(
                QCursor.pos(), f"Copied: {elem.id}", self, msecShowTime=2000
            )
            self.id_selected.emit(elem.id)

    def _copy_id(self):
        item = self._tree.currentItem()
        if item:
            self._on_double_click(item, 0)

    # ── Property table copy ───────────────────────────────────────────────

    def _copy_detail_value(self):
        row = self._detail.currentRow()
        if row >= 0:
            item = self._detail.item(row, 1)
            if item:
                QApplication.clipboard().setText(item.text())

    def _detail_context_menu(self, pos):
        row = self._detail.rowAt(pos.y())
        if row < 0:
            return
        k_item = self._detail.item(row, 0)
        v_item = self._detail.item(row, 1)
        if not k_item or not v_item:
            return
        menu = QMenu(self)
        act_val  = menu.addAction("Copy value")
        act_name = menu.addAction("Copy property name")
        menu.addSeparator()
        act_both = menu.addAction(f"Copy  {k_item.text()} = {v_item.text()}")
        chosen = menu.exec(self._detail.viewport().mapToGlobal(pos))
        if chosen == act_val:
            QApplication.clipboard().setText(v_item.text())
        elif chosen == act_name:
            QApplication.clipboard().setText(k_item.text())
        elif chosen == act_both:
            QApplication.clipboard().setText(
                f"{k_item.text()} = {v_item.text()}"
            )

    # ── Save to Library ───────────────────────────────────────────────────

    def _save_selected_element(self):
        if self._current_elem:
            self.save_element.emit(self._current_elem)

    def _show_in_sap(self):
        elem = self._current_elem
        if not elem or elem.width <= 4 or elem.height <= 4:
            return
        self._overlay.show_at(elem.screen_left, elem.screen_top, elem.width, elem.height)

        # A previous lookup is still running: let it finish rather than
        # dropping the last reference to a live QThread (which aborts Qt).
        if self._activate_thread and self._activate_thread.isRunning():
            return

        self._activate_thread = _ActivateThread(window_id_for(elem.id))
        self._activate_thread.got_hwnd.connect(self._activate_hwnd)
        self._activate_thread.failed.connect(
            lambda msg: self._status.setText(f"Could not find SAP window: {msg}")
        )
        self._activate_thread.start()

    @pyqtSlot(int)
    def _activate_hwnd(self, hwnd: int):
        """Bring a SAP window to the foreground using AttachThreadInput bypass."""
        try:
            import win32gui
            import win32con
            import win32process
            import win32api

            fg_hwnd    = win32gui.GetForegroundWindow()
            fg_tid     = win32process.GetWindowThreadProcessId(fg_hwnd)[0]
            my_tid     = win32api.GetCurrentThreadId()
            target_tid = win32process.GetWindowThreadProcessId(hwnd)[0]

            win32process.AttachThreadInput(fg_tid, my_tid, True)
            win32process.AttachThreadInput(my_tid, target_tid, True)
            try:
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(hwnd)
            finally:
                win32process.AttachThreadInput(fg_tid, my_tid, False)
                win32process.AttachThreadInput(my_tid, target_tid, False)
        except Exception as exc:
            self._status.setText(f"Could not activate SAP window: {exc}")

    # ── Actions panel ─────────────────────────────────────────────────────

    def _populate_actions(self, elem: Optional[SapElement]):
        """Populate the action combo and clear the result for *elem*."""
        from core.actions import get_actions_for_type

        self._action_combo.blockSignals(True)
        self._action_combo.clear()
        self._action_result.clear()
        while self._params_layout.rowCount():
            self._params_layout.removeRow(0)
        self._param_widgets.clear()

        if elem is None:
            self._action_combo.setEnabled(False)
            self._execute_btn.setEnabled(False)
            self._action_combo.blockSignals(False)
            return

        actions = get_actions_for_type(elem.type)
        for action in actions:
            self._action_combo.addItem(action.label, action)

        has = bool(actions)
        self._action_combo.setEnabled(has)
        self._execute_btn.setEnabled(has)
        self._action_combo.blockSignals(False)

        if has:
            self._build_param_form(actions[0])

    def _on_action_changed(self, _index: int):
        action = self._action_combo.currentData()
        while self._params_layout.rowCount():
            self._params_layout.removeRow(0)
        self._param_widgets.clear()
        self._action_result.clear()
        if action:
            self._build_param_form(action)

    def _build_param_form(self, action):
        for param in action.params:
            edit = QLineEdit(param.default)
            edit.setPlaceholderText(param.hint)
            edit.setFixedHeight(26)
            self._params_layout.addRow(param.label + ":", edit)
            self._param_widgets.append((param.name, edit))

    def _run_action(self):
        elem   = self._current_elem
        action = self._action_combo.currentData()
        if not elem or not action:
            return

        params = {name: widget.text() for name, widget in self._param_widgets}

        self._execute_btn.setEnabled(False)
        self._action_result.setText("Running…")
        self._action_result.setStyleSheet("color: #a6adc8; font-size: 9pt;")

        self._action_thread = _ActionThread(elem.id, action.key, params)
        self._action_thread.done.connect(self._on_action_result)
        self._action_thread.start()

    def _on_action_result(self, ok: bool, result: str):
        self._execute_btn.setEnabled(True)
        if ok:
            self._action_result.setText(f"✓  {result}")
            self._action_result.setStyleSheet("color: #a6e3a1; font-size: 9pt;")
        else:
            self._action_result.setText(f"✗  {result}")
            self._action_result.setStyleSheet("color: #f38ba8; font-size: 9pt;")

    # ── Filter ────────────────────────────────────────────────────────────

    def _apply_filter(self, text: str):
        text = text.lower()

        def _match(item: QTreeWidgetItem) -> bool:
            elem: SapElement = item.data(0, Qt.ItemDataRole.UserRole)
            if elem and (
                text in elem.id.lower()
                or text in elem.text.lower()
                or text in elem.name.lower()
                or text in elem.type.lower()
            ):
                return True
            return any(
                _match(item.child(i)) for i in range(item.childCount())
            )

        def _apply(item: QTreeWidgetItem):
            matches = not text or _match(item)
            item.setHidden(not matches)
            if matches:
                item.setExpanded(bool(text))
            for i in range(item.childCount()):
                _apply(item.child(i))

        for i in range(self._tree.topLevelItemCount()):
            _apply(self._tree.topLevelItem(i))
