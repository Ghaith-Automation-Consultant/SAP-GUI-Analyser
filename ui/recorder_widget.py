"""Recorder tab – capture SAP GUI actions and convert to Python or VBScript."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import threading
import time

import pythoncom

from PyQt6.QtCore import Qt, QThread, QTimer, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QFont, QTextCursor
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QHBoxLayout, QLabel,
    QMessageBox, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget,
)

from core.recorder import (
    default_temp_file, start_recording, stop_recording, vbs_to_python,
)
from core.sap_com import get_scripting_engine, relative_id, session_for_id
from ui.syntax import PythonHighlighter, VBScriptHighlighter


# ---------------------------------------------------------------------------
# Recording thread
# ---------------------------------------------------------------------------

class _RecordingThread(QThread):
    """
    Starts the SAP built-in recorder in a COM STA thread, waits for a stop
    signal, then reads back the produced VBS file.

    Signals
    -------
    rec_started(ok, message)  – fired after session.Record = True
    rec_finished(vbs_code)    – fired after session.Record = False + file read
    """
    rec_started  = pyqtSignal(bool, str)
    rec_finished = pyqtSignal(str)

    def __init__(self, tmp_file: str, parent=None):
        super().__init__(parent)
        self._tmp = tmp_file
        self._stop_evt = threading.Event()

    def request_stop(self):
        self._stop_evt.set()

    def run(self):
        pythoncom.CoInitialize()
        try:
            app = get_scripting_engine()
            sess = session_for_id(app)   # the active session
            start_recording(sess, self._tmp)
            self.rec_started.emit(True, "Recording…")
            self._stop_evt.wait()
            try:
                stop_recording(sess)
            except Exception:
                pass
            time.sleep(0.7)  # let SAP flush the file
            if os.path.exists(self._tmp):
                with open(self._tmp, encoding="latin-1") as f:
                    vbs = f.read()
            else:
                vbs = ""
            self.rec_finished.emit(vbs)
        except Exception as exc:
            self.rec_started.emit(False, str(exc))
            self.rec_finished.emit("")
        finally:
            pythoncom.CoUninitialize()


# ---------------------------------------------------------------------------
# Session-info thread
# ---------------------------------------------------------------------------

class _InfoThread(QThread):
    """Query session.Info and emit a comment block to insert into the editor."""
    got_info = pyqtSignal(str)

    def run(self):
        pythoncom.CoInitialize()
        try:
            sess = session_for_id(get_scripting_engine())   # active session
            info = sess.Info
            parts = []
            for attr, label in [
                ("SystemName",    "System"),
                ("Client",        "Client"),
                ("User",          "User"),
                ("Transaction",   "Transaction"),
                ("Program",       "Program"),
                ("ScreenNumber",  "Screen"),
            ]:
                try:
                    val = getattr(info, attr)
                    if val:
                        parts.append(f"{label}: {val}")
                except Exception:
                    pass
            comment = "# " + "  |  ".join(parts) if parts else "# (session info unavailable)"
            self.got_info.emit(comment)
        except Exception as exc:
            self.got_info.emit(f"# Error reading session info: {exc}")
        finally:
            pythoncom.CoUninitialize()


# ---------------------------------------------------------------------------
# Recorder widget
# ---------------------------------------------------------------------------

_MONO = QFont("Consolas", 10)

_LANG_PYTHON = "Python"
_LANG_VBS    = "VBScript (raw)"


class RecorderWidget(QWidget):
    """Full recording tab: Start/Stop, language switch, code editor."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._recording_thread: _RecordingThread | None = None
        self._raw_vbs: str = ""
        self._generated: str = ""   # text last written from the recording
        self._lang: str = _LANG_PYTHON
        self._blink_state: bool = True
        self._blink_timer = QTimer(self)
        self._blink_timer.timeout.connect(self._blink_rec)
        self._setup_ui()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(4, 4, 4, 4)
        root.setSpacing(4)

        # ---- Row 1: record controls ---------------------------------
        row1 = QHBoxLayout()
        row1.setSpacing(6)

        self._start_btn = QPushButton("▶  Start Recording")
        self._start_btn.setFixedHeight(28)
        self._start_btn.clicked.connect(self._start_recording)
        row1.addWidget(self._start_btn)

        self._stop_btn = QPushButton("■  Stop")
        self._stop_btn.setFixedHeight(28)
        self._stop_btn.setEnabled(False)
        self._stop_btn.clicked.connect(self._stop_recording)
        row1.addWidget(self._stop_btn)

        self._rec_indicator = QLabel("●")
        self._rec_indicator.setFixedWidth(20)
        self._rec_indicator.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._rec_indicator.setStyleSheet("color: #313244; font-size: 16pt;")
        row1.addWidget(self._rec_indicator)

        self._status_label = QLabel("Ready")
        self._status_label.setStyleSheet("color: #585b70;")
        row1.addWidget(self._status_label)

        row1.addStretch()

        self._lang_combo = QComboBox()
        self._lang_combo.addItems([_LANG_PYTHON, _LANG_VBS])
        self._lang_combo.setFixedHeight(28)
        self._lang_combo.setMinimumWidth(150)
        self._lang_combo.currentTextChanged.connect(self._on_lang_change)
        row1.addWidget(QLabel("Language:"))
        row1.addWidget(self._lang_combo)

        root.addLayout(row1)

        # ---- Row 2: editor controls ---------------------------------
        row2 = QHBoxLayout()
        row2.setSpacing(6)

        self._info_btn = QPushButton("+ Session Info")
        self._info_btn.setFixedHeight(28)
        self._info_btn.setToolTip("Insert current SAP session details as a comment")
        self._info_btn.clicked.connect(self._insert_session_info)
        row2.addWidget(self._info_btn)

        self._run_btn = QPushButton("▶  Run")
        self._run_btn.setFixedHeight(28)
        self._run_btn.setToolTip("Execute current code in a new Python process")
        self._run_btn.clicked.connect(self._run_code)
        row2.addWidget(self._run_btn)

        self._save_btn = QPushButton("Save…")
        self._save_btn.setFixedHeight(28)
        self._save_btn.clicked.connect(self._save_code)
        row2.addWidget(self._save_btn)

        self._clear_btn = QPushButton("Clear")
        self._clear_btn.setFixedHeight(28)
        self._clear_btn.clicked.connect(self._clear_code)
        row2.addWidget(self._clear_btn)

        row2.addStretch()
        root.addLayout(row2)

        # ---- Code editor --------------------------------------------
        self._editor = QPlainTextEdit()
        self._editor.setFont(_MONO)
        self._editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self._editor.setPlaceholderText(
            "Click  ▶ Start Recording  to capture SAP GUI actions.\n"
            "Recorded code will appear here after you click  ■ Stop."
        )
        root.addWidget(self._editor, 1)

        self._highlighter = None
        self._set_highlighter(self._lang)

    # ------------------------------------------------------------------
    # Recording control
    # ------------------------------------------------------------------

    def _start_recording(self):
        tmp = default_temp_file()
        # Remove stale file so we don't accidentally read old content
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass

        self._start_btn.setEnabled(False)
        self._stop_btn.setEnabled(True)
        self._status_label.setText("Connecting to SAP GUI…")
        self._status_label.setStyleSheet("color: #fab387;")

        self._recording_thread = _RecordingThread(tmp)
        self._recording_thread.rec_started.connect(self._on_rec_started)
        self._recording_thread.rec_finished.connect(self._on_rec_finished)
        self._recording_thread.start()

    def _on_rec_started(self, ok: bool, msg: str):
        if ok:
            self._status_label.setText("● Recording")
            self._status_label.setStyleSheet("color: #f38ba8;")
            self._blink_timer.start(600)
        else:
            self._status_label.setText(f"Error: {msg}")
            self._status_label.setStyleSheet("color: #ef9a9a;")
            self._start_btn.setEnabled(True)
            self._stop_btn.setEnabled(False)

    def _stop_recording(self):
        self._stop_btn.setEnabled(False)
        if self._recording_thread:
            self._recording_thread.request_stop()

    def _on_rec_finished(self, vbs: str):
        self._blink_timer.stop()
        self._rec_indicator.setStyleSheet("color: #313244; font-size: 16pt;")
        self._start_btn.setEnabled(True)
        self._status_label.setText("Done")
        self._status_label.setStyleSheet("color: #a6e3a1;")

        self._raw_vbs = vbs
        self._refresh_editor()

    def _blink_rec(self):
        self._blink_state = not self._blink_state
        color = "#f38ba8" if self._blink_state else "#313244"
        self._rec_indicator.setStyleSheet(f"color: {color}; font-size: 16pt;")

    # ------------------------------------------------------------------
    # Language switching
    # ------------------------------------------------------------------

    def _on_lang_change(self, lang: str):
        current = self._editor.toPlainText()
        edited = bool(current.strip()) and current != self._generated
        if self._raw_vbs and edited:
            answer = QMessageBox.question(
                self, "Replace edited code?",
                f"The editor has changes that are not in the recording.\n"
                f"Switching to {lang} regenerates the code from the recording "
                f"and discards them.\n\nSwitch anyway?",
            )
            if answer != QMessageBox.StandardButton.Yes:
                self._lang_combo.blockSignals(True)
                self._lang_combo.setCurrentText(self._lang)
                self._lang_combo.blockSignals(False)
                return
        self._lang = lang
        self._set_highlighter(lang)
        self._refresh_editor()

    def _set_highlighter(self, lang: str):
        """Attach exactly one highlighter (for *lang*) to the editor."""
        if self._highlighter is not None:
            self._highlighter.setDocument(None)
        cls = PythonHighlighter if lang == _LANG_PYTHON else VBScriptHighlighter
        self._highlighter = cls(self._editor.document())

    def _refresh_editor(self):
        """Regenerate the editor text from the last recording, if any."""
        if not self._raw_vbs:
            return
        if self._lang == _LANG_PYTHON:
            code = vbs_to_python(self._raw_vbs)
        else:
            code = self._raw_vbs
        self._editor.setPlainText(code)
        self._generated = self._editor.toPlainText()

    # ------------------------------------------------------------------
    # Editor actions
    # ------------------------------------------------------------------

    def _insert_session_info(self):
        t = _InfoThread(self)
        t.got_info.connect(self._paste_comment)
        t.start()

    def _paste_comment(self, comment: str):
        cursor = self._editor.textCursor()
        cursor.insertText(comment + "\n")
        self._editor.setTextCursor(cursor)

    def _run_code(self):
        code = self._editor.toPlainText().strip()
        if not code:
            QMessageBox.information(self, "Nothing to run", "The editor is empty.")
            return
        lang = self._lang_combo.currentText()
        if lang == _LANG_VBS:
            QMessageBox.information(
                self, "VBScript",
                "Switch to Python mode to run code from here.\n"
                "VBScript files can be executed directly by Windows Script Host."
            )
            return
        tmp = os.path.join(tempfile.gettempdir(), "sap_st_run.py")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(code)
        subprocess.Popen([sys.executable, tmp])

    def _save_code(self):
        lang = self._lang_combo.currentText()
        if lang == _LANG_PYTHON:
            filt = "Python (*.py)"
            ext  = ".py"
        else:
            filt = "VBScript (*.vbs)"
            ext  = ".vbs"

        path, _ = QFileDialog.getSaveFileName(self, "Save recording", "", filt)
        if not path:
            return
        if not path.lower().endswith(ext):
            path += ext
        with open(path, "w", encoding="utf-8") as f:
            f.write(self._editor.toPlainText())

    def _clear_code(self):
        self._editor.setPlainText("")
        self._raw_vbs = ""
        self._generated = ""

    # ------------------------------------------------------------------
    # Cross-tab slot
    # ------------------------------------------------------------------

    @pyqtSlot(str)
    def paste_id(self, id_str: str):
        """Insert a findById stub at the current cursor position."""
        snippet = f'session.findById("{relative_id(id_str)}")'
        cursor = self._editor.textCursor()
        # If the cursor is at a non-empty line, insert on a new line
        cursor.movePosition(QTextCursor.MoveOperation.EndOfLine)
        at_eol = cursor.atBlockEnd()
        if not at_eol or self._editor.toPlainText().strip():
            cursor.insertText("\n")
        cursor.insertText(snippet)
        self._editor.setTextCursor(cursor)
        self._editor.setFocus()
