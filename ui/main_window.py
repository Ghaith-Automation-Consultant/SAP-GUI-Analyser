"""Main application window."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QLabel, QMainWindow, QStatusBar, QTabWidget, QVBoxLayout, QWidget,
)

from ui.analyzer_widget import AnalyzerWidget
from ui.api_viewer_widget import ApiViewerWidget
from ui.comparator_widget import ComparatorWidget
from ui.elements_widget import ElementsWidget
from ui.recorder_widget import RecorderWidget
from ui.settings_widget import SettingsWidget, saved_theme
from ui.themes import DEFAULT_THEME, THEMES


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("SAP-GUI-Analyser")
        self.setMinimumSize(1100, 720)
        self.resize(1280, 800)
        self.setStyleSheet(THEMES[DEFAULT_THEME])
        self._setup_ui()

    def _setup_ui(self):
        container = QWidget()
        self.setCentralWidget(container)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(6, 6, 6, 0)
        layout.setSpacing(0)

        self._tabs = QTabWidget()
        self._tabs.setTabPosition(QTabWidget.TabPosition.North)
        layout.addWidget(self._tabs)

        # — Analyzer
        self._analyzer = AnalyzerWidget()
        self._tabs.addTab(self._analyzer, "Analyzer")

        # — Element Library
        self._elements = ElementsWidget()
        self._tabs.addTab(self._elements, "Element Library")

        # Cross-tab wiring: Analyzer "Save to Library" → ElementsWidget
        self._analyzer.save_element.connect(self._elements.receive_element)

        # — Recorder
        self._recorder = RecorderWidget()
        self._tabs.addTab(self._recorder, "Recorder")

        # Analyzer double-click → paste element ID into Recorder
        self._analyzer.id_selected.connect(self._recorder.paste_id)
        self._analyzer.id_selected.connect(self._on_id_selected)

        # — API Viewer
        self._api_viewer = ApiViewerWidget()
        self._tabs.addTab(self._api_viewer, "API Viewer")

        # — Comparator
        self._comparator = ComparatorWidget()
        self._tabs.addTab(self._comparator, "Comparator")

        # — Settings
        self._settings = SettingsWidget()
        self._settings.theme_changed.connect(self._apply_theme)
        self._tabs.addTab(self._settings, "Settings")

        # Status bar
        sb = QStatusBar()
        self.setStatusBar(sb)
        self._status_label = QLabel("Ready")
        sb.addWidget(self._status_label)

        # Restore the theme chosen in a previous run
        self._settings.set_theme(saved_theme())

    # ------------------------------------------------------------------

    def _on_id_selected(self, element_id: str):
        self._status_label.setText(f"Copied: {element_id}")

    def _apply_theme(self, stylesheet: str):
        self.setStyleSheet(stylesheet)
