"""Comparator tab — code diff and SAP screen element tree diff."""

from __future__ import annotations

import difflib

import pythoncom

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (
    QAbstractItemView, QFileDialog, QComboBox,
    QHBoxLayout, QHeaderView, QLabel, QPlainTextEdit,
    QPushButton, QSplitter, QStackedWidget, QTextEdit,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from core.sap_com import SapElement, get_sap_tree
from ui.syntax import PythonHighlighter


_MONO = QFont("Consolas", 10)

_COL_ADD    = QColor("#a6e3a1")   # green
_COL_DEL    = QColor("#f38ba8")   # red
_COL_CHG    = QColor("#f9e2af")   # amber
_COL_DIM    = QColor("#6c7086")   # grey


# ---------------------------------------------------------------------------
# Background thread — same pattern as _SapWalker
# ---------------------------------------------------------------------------

class _SnapThread(QThread):
    done = pyqtSignal(bool, str, list)   # ok, message, List[SapElement]

    def run(self):
        pythoncom.CoInitialize()
        try:
            ok, msg, sessions = get_sap_tree()
            self.done.emit(ok, msg, sessions)
        finally:
            pythoncom.CoUninitialize()


# ---------------------------------------------------------------------------
# Pure helpers (no Qt)
# ---------------------------------------------------------------------------

def _flatten(elements: list[SapElement]) -> dict[str, SapElement]:
    """Recursively flatten a SapElement forest into {id: element}."""
    out: dict[str, SapElement] = {}
    for e in elements:
        out[e.id] = e
        out.update(_flatten(e.children))
    return out


def _compare_snaps(
    snap_a: dict[str, SapElement],
    snap_b: dict[str, SapElement],
) -> tuple[list[str], list[str], list[tuple[str, list[tuple[str, str, str]]]]]:
    """
    Compare two flattened element snapshots.

    Returns
    -------
    added   – IDs present in B only
    removed – IDs present in A only
    changed – list of (id, [(property_label, val_a, val_b), ...])
    """
    ids_a, ids_b = set(snap_a), set(snap_b)
    added   = sorted(ids_b - ids_a)
    removed = sorted(ids_a - ids_b)

    _PROPS = [
        ("text",        "Text"),
        ("changeable",  "Changeable"),
        ("tooltip",     "Tooltip"),
        ("left",        "Left"),
        ("top",         "Top"),
        ("width",       "Width"),
        ("height",      "Height"),
    ]

    changed: list[tuple[str, list[tuple[str, str, str]]]] = []
    for eid in sorted(ids_a & ids_b):
        a, b = snap_a[eid], snap_b[eid]
        diffs: list[tuple[str, str, str]] = []
        for attr, label in _PROPS:
            va = str(getattr(a, attr, ""))
            vb = str(getattr(b, attr, ""))
            if va != vb:
                diffs.append((label, va, vb))
        if diffs:
            changed.append((eid, diffs))

    return added, removed, changed


def _render_diff(text_a: str, text_b: str,
                 label_a: str, label_b: str) -> tuple[str, int, int]:
    """
    Produce an HTML unified diff.

    Returns (html_string, lines_added, lines_removed).
    """
    lines_a = text_a.splitlines(keepends=True)
    lines_b = text_b.splitlines(keepends=True)
    diff = list(difflib.unified_diff(
        lines_a, lines_b, fromfile=label_a, tofile=label_b, lineterm=""
    ))

    added = removed = 0
    parts = [
        "<pre style='font-family:Consolas,monospace;font-size:9pt;"
        "margin:0;padding:4px;white-space:pre-wrap;'>"
    ]

    def _esc(s: str) -> str:
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    for line in diff:
        e = _esc(line)
        if line.startswith("+++") or line.startswith("---"):
            parts.append(f"<span style='color:#89b4fa;font-weight:bold;'>{e}</span>\n")
        elif line.startswith("@@"):
            parts.append(f"<span style='color:#94e2d5;'>{e}</span>\n")
        elif line.startswith("+"):
            added += 1
            parts.append(
                f"<span style='background-color:#1a3a1a;color:#a6e3a1;'>{e}</span>\n"
            )
        elif line.startswith("-"):
            removed += 1
            parts.append(
                f"<span style='background-color:#3a1a1a;color:#f38ba8;'>{e}</span>\n"
            )
        else:
            parts.append(f"<span style='color:#6c7086;'>{e}</span>\n")

    if not diff:
        parts.append(
            "<span style='color:#a6e3a1;'>✓  No differences — the two texts are identical.</span>"
        )

    parts.append("</pre>")
    return "".join(parts), added, removed


# ---------------------------------------------------------------------------
# Reusable editor pane
# ---------------------------------------------------------------------------

class _EditorPane(QWidget):
    def __init__(self, title: str, placeholder: str, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        hdr = QHBoxLayout()
        self._title_lbl = QLabel(title)
        self._title_lbl.setStyleSheet("color:#89b4fa;font-weight:bold;padding:2px 0;")
        hdr.addWidget(self._title_lbl)
        hdr.addStretch()

        self._load_btn = QPushButton("Load…")
        self._load_btn.setFixedHeight(24)
        hdr.addWidget(self._load_btn)
        layout.addLayout(hdr)

        self._editor = QPlainTextEdit()
        self._editor.setFont(_MONO)
        self._editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self._editor.setPlaceholderText(placeholder)
        PythonHighlighter(self._editor.document())
        layout.addWidget(self._editor)

        self._load_btn.clicked.connect(self._load)

    def text(self) -> str:
        return self._editor.toPlainText()

    def set_text(self, t: str):
        self._editor.setPlainText(t)

    def clear(self):
        self._editor.setPlainText("")

    def set_title(self, t: str):
        self._title_lbl.setText(t)

    def _load(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open script", "",
            "Python (*.py);;VBScript (*.vbs);;All files (*.*)"
        )
        if path:
            with open(path, encoding="utf-8", errors="replace") as f:
                self._editor.setPlainText(f.read())
            self._title_lbl.setText(
                "▌ " + path.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
            )


# ---------------------------------------------------------------------------
# Code-diff mode widget
# ---------------------------------------------------------------------------

class _CodeDiffPane(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(4)

        # Action bar
        bar = QHBoxLayout()
        bar.setSpacing(6)

        self._compare_btn = QPushButton("Compare  ⟶")
        self._compare_btn.setFixedHeight(28)
        self._compare_btn.clicked.connect(self._compare)
        bar.addWidget(self._compare_btn)

        self._swap_btn = QPushButton("Swap A ↔ B")
        self._swap_btn.setFixedHeight(28)
        self._swap_btn.clicked.connect(self._swap)
        bar.addWidget(self._swap_btn)

        bar.addStretch()

        self._stats_lbl = QLabel("")
        self._stats_lbl.setStyleSheet("font-size:9pt;")
        bar.addWidget(self._stats_lbl)

        self._clear_btn = QPushButton("Clear")
        self._clear_btn.setFixedHeight(28)
        self._clear_btn.clicked.connect(self._clear)
        bar.addWidget(self._clear_btn)

        root.addLayout(bar)

        # Vertical splitter: editors top, diff output bottom
        vsplit = QSplitter(Qt.Orientation.Vertical)

        # Side-by-side editors
        hsplit = QSplitter(Qt.Orientation.Horizontal)
        self._pane_a = _EditorPane("▌ Script A", "Paste script A here…")
        self._pane_b = _EditorPane("▌ Script B", "Paste script B here…")
        hsplit.addWidget(self._pane_a)
        hsplit.addWidget(self._pane_b)
        vsplit.addWidget(hsplit)

        # Diff output
        diff_w = QWidget()
        diff_layout = QVBoxLayout(diff_w)
        diff_layout.setContentsMargins(0, 4, 0, 0)
        diff_layout.setSpacing(2)

        hdr2 = QLabel("▌ Unified diff")
        hdr2.setStyleSheet("color:#89b4fa;font-weight:bold;")
        diff_layout.addWidget(hdr2)

        self._diff_out = QTextEdit()
        self._diff_out.setReadOnly(True)
        self._diff_out.setFont(_MONO)
        self._diff_out.setPlaceholderText("Click  Compare  to see the diff here.")
        diff_layout.addWidget(self._diff_out)
        vsplit.addWidget(diff_w)

        vsplit.setSizes([340, 200])
        root.addWidget(vsplit)

    def _compare(self):
        ta, tb = self._pane_a.text(), self._pane_b.text()
        html, added, removed = _render_diff(ta, tb, "Script A", "Script B")
        self._diff_out.setHtml(html)

        parts: list[str] = []
        if added:
            parts.append(f"<span style='color:#a6e3a1;'>+{added} added</span>")
        if removed:
            parts.append(f"<span style='color:#f38ba8;'>–{removed} removed</span>")
        self._stats_lbl.setText(
            "&nbsp;&nbsp;".join(parts) if parts else
            "<span style='color:#a6e3a1;'>identical</span>"
        )

    def _swap(self):
        ta, tb = self._pane_a.text(), self._pane_b.text()
        self._pane_a.set_text(tb)
        self._pane_b.set_text(ta)

    def _clear(self):
        self._pane_a.clear()
        self._pane_b.clear()
        self._diff_out.setPlainText("")
        self._stats_lbl.setText("")


# ---------------------------------------------------------------------------
# Screen-diff mode widget
# ---------------------------------------------------------------------------

class _ScreenDiffPane(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._snap_a: dict[str, SapElement] | None = None
        self._snap_b: dict[str, SapElement] | None = None
        self._target = "a"
        self._thread: _SnapThread | None = None
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(4)

        # Capture bar
        bar = QHBoxLayout()
        bar.setSpacing(8)

        self._btn_a = QPushButton("⊙  Capture A")
        self._btn_a.setFixedHeight(28)
        self._btn_a.clicked.connect(lambda: self._capture("a"))
        bar.addWidget(self._btn_a)

        self._info_a = QLabel("No snapshot")
        self._info_a.setStyleSheet("color:#585b70;font-size:9pt;")
        bar.addWidget(self._info_a)

        bar.addSpacing(20)

        self._btn_b = QPushButton("⊙  Capture B")
        self._btn_b.setFixedHeight(28)
        self._btn_b.clicked.connect(lambda: self._capture("b"))
        bar.addWidget(self._btn_b)

        self._info_b = QLabel("No snapshot")
        self._info_b.setStyleSheet("color:#585b70;font-size:9pt;")
        bar.addWidget(self._info_b)

        bar.addStretch()

        self._compare_btn = QPushButton("Compare  ⟶")
        self._compare_btn.setFixedHeight(28)
        self._compare_btn.setEnabled(False)
        self._compare_btn.clicked.connect(self._compare)
        bar.addWidget(self._compare_btn)

        self._clear_btn = QPushButton("Clear")
        self._clear_btn.setFixedHeight(28)
        self._clear_btn.clicked.connect(self._clear)
        bar.addWidget(self._clear_btn)

        root.addLayout(bar)

        # Results header
        res_hdr = QHBoxLayout()
        res_lbl = QLabel("▌ Changes")
        res_lbl.setStyleSheet("color:#89b4fa;font-weight:bold;")
        res_hdr.addWidget(res_lbl)
        res_hdr.addStretch()
        self._stats_lbl = QLabel("")
        self._stats_lbl.setStyleSheet("color:#a6adc8;font-size:9pt;")
        res_hdr.addWidget(self._stats_lbl)
        root.addLayout(res_hdr)

        # Results tree
        self._tree = QTreeWidget()
        self._tree.setHeaderLabels(["Element ID / Property", "Value in A", "Value in B"])
        h = self._tree.header()
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        h.resizeSection(0, 400)
        h.resizeSection(1, 180)
        self._tree.setAlternatingRowColors(True)
        self._tree.setFont(_MONO)
        self._tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        root.addWidget(self._tree, 1)

    # ------------------------------------------------------------------

    def _capture(self, side: str):
        if self._thread and self._thread.isRunning():
            return
        self._target = side
        btn = self._btn_a if side == "a" else self._btn_b
        btn.setEnabled(False)
        btn.setText("Capturing…")

        self._thread = _SnapThread()
        self._thread.done.connect(self._on_done)
        self._thread.start()

    def _on_done(self, ok: bool, msg: str, sessions: list):
        side = self._target
        btn  = self._btn_a if side == "a" else self._btn_b
        info = self._info_a if side == "a" else self._info_b
        btn.setEnabled(True)
        btn.setText(f"⊙  Capture {side.upper()}")

        if not ok:
            info.setText(f"Error: {msg}")
            info.setStyleSheet("color:#f38ba8;font-size:9pt;")
            return

        flat = _flatten(sessions)
        summary = sessions[0].text if sessions else "unknown"
        info.setText(f"✓  {summary}  ·  {len(flat)} elements")
        info.setStyleSheet("color:#a6e3a1;font-size:9pt;")

        if side == "a":
            self._snap_a = flat
        else:
            self._snap_b = flat

        self._compare_btn.setEnabled(
            self._snap_a is not None and self._snap_b is not None
        )

    def _compare(self):
        if not self._snap_a or not self._snap_b:
            return

        added, removed, changed = _compare_snaps(self._snap_a, self._snap_b)
        self._tree.clear()

        def _cat(label: str, color: QColor) -> QTreeWidgetItem:
            item = QTreeWidgetItem(self._tree, [label, "", ""])
            for c in range(3):
                item.setForeground(c, color)
            item.setFont(0, QFont("Segoe UI", 9, QFont.Weight.Bold))
            item.setExpanded(True)
            return item

        def _leaf(parent: QTreeWidgetItem,
                  col0: str, col1: str, col2: str,
                  color: QColor) -> QTreeWidgetItem:
            item = QTreeWidgetItem(parent, [col0, col1, col2])
            for c in range(3):
                item.setForeground(c, color)
            return item

        if added:
            cat = _cat(f"Added  ({len(added)})", _COL_ADD)
            for eid in added:
                e = self._snap_b[eid]
                _leaf(cat, eid, "—", e.text or e.type, _COL_ADD)

        if removed:
            cat = _cat(f"Removed  ({len(removed)})", _COL_DEL)
            for eid in removed:
                e = self._snap_a[eid]
                _leaf(cat, eid, e.text or e.type, "—", _COL_DEL)

        if changed:
            cat = _cat(f"Changed  ({len(changed)})", _COL_CHG)
            for eid, diffs in changed:
                elem_item = QTreeWidgetItem(cat, [eid, "", ""])
                elem_item.setForeground(0, _COL_CHG)
                elem_item.setExpanded(True)
                for prop, va, vb in diffs:
                    _leaf(elem_item, f"  {prop}", va, vb, _COL_CHG)

        total = len(added) + len(removed) + len(changed)
        if total == 0:
            top = QTreeWidgetItem(self._tree, ["✓  Snapshots are identical", "", ""])
            top.setForeground(0, _COL_ADD)
            self._stats_lbl.setText("identical")
        else:
            parts: list[str] = []
            if added:   parts.append(f"+{len(added)} added")
            if removed: parts.append(f"–{len(removed)} removed")
            if changed: parts.append(f"~{len(changed)} changed")
            self._stats_lbl.setText("  ·  ".join(parts))

    def _clear(self):
        self._snap_a = self._snap_b = None
        self._info_a.setText("No snapshot")
        self._info_b.setText("No snapshot")
        self._info_a.setStyleSheet("color:#585b70;font-size:9pt;")
        self._info_b.setStyleSheet("color:#585b70;font-size:9pt;")
        self._tree.clear()
        self._stats_lbl.setText("")
        self._compare_btn.setEnabled(False)


# ---------------------------------------------------------------------------
# Top-level tab widget
# ---------------------------------------------------------------------------

class ComparatorWidget(QWidget):
    """Comparator tab: code diff or SAP screen element tree diff."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(4, 4, 4, 4)
        root.setSpacing(4)

        # Mode bar
        mode_bar = QHBoxLayout()
        mode_bar.setSpacing(8)
        mode_bar.addWidget(QLabel("Mode:"))

        self._mode = QComboBox()
        self._mode.addItems(["Code Diff", "Screen Diff"])
        self._mode.setFixedHeight(28)
        self._mode.currentIndexChanged.connect(
            lambda i: self._stack.setCurrentIndex(i)
        )
        mode_bar.addWidget(self._mode)
        mode_bar.addStretch()

        root.addLayout(mode_bar)

        # Stacked content
        self._stack = QStackedWidget()
        self._stack.addWidget(_CodeDiffPane())
        self._stack.addWidget(_ScreenDiffPane())
        root.addWidget(self._stack, 1)
