"""Settings tab – application preferences."""

from __future__ import annotations

from PyQt6.QtCore import QSettings, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QGroupBox, QHBoxLayout, QLabel, QRadioButton,
    QSizePolicy, QVBoxLayout, QWidget,
)

from ui.themes import DEFAULT_THEME, THEMES

# By default stored in the registry under
# HKCU\Software\SAP-GUI-Analyser\SAP-GUI-Analyser
_ORG = _APP = "SAP-GUI-Analyser"
_THEME_KEY = "appearance/theme"


def app_settings() -> QSettings:
    """The app's settings store.

    Uses QSettings.defaultFormat() (the registry unless changed), so tests
    can redirect it to an INI file with setDefaultFormat/setPath.
    """
    return QSettings(QSettings.defaultFormat(), QSettings.Scope.UserScope, _ORG, _APP)


def saved_theme() -> str:
    """Return the theme chosen in a previous run, or the default."""
    name = app_settings().value(_THEME_KEY, DEFAULT_THEME, type=str)
    return name if name in THEMES else DEFAULT_THEME


class SettingsWidget(QWidget):
    """Preferences panel.  Emits theme_changed(stylesheet) when the user
    picks a different colour scheme."""

    theme_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(20)
        root.setAlignment(Qt.AlignmentFlag.AlignTop)

        # ---- Theme group --------------------------------------------------
        theme_group = QGroupBox("Appearance")
        theme_layout = QVBoxLayout(theme_group)
        theme_layout.setSpacing(10)

        desc = QLabel("Choose a colour theme.  The change applies immediately.")
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size: 9pt;")
        theme_layout.addWidget(desc)

        self._theme_buttons: dict[str, QRadioButton] = {}
        for name in THEMES:
            rb = QRadioButton(name)
            rb.setChecked(name == DEFAULT_THEME)
            rb.toggled.connect(lambda checked, n=name: self._on_theme_toggled(checked, n))
            theme_layout.addWidget(rb)
            self._theme_buttons[name] = rb

        root.addWidget(theme_group)

        # ---- About --------------------------------------------------------
        about_group = QGroupBox("About")
        about_layout = QVBoxLayout(about_group)
        about_layout.setSpacing(6)

        for line in (
            "SAP-GUI-Analyser — open-source Python + PyQt6 IDE for SAP GUI Scripting",
            "Author: Ghaith ABDESSALEM",
            "Version 0.2.0",
        ):
            lbl = QLabel(line)
            lbl.setStyleSheet("font-size: 9pt;")
            about_layout.addWidget(lbl)

        root.addWidget(about_group)
        root.addStretch()

    # ------------------------------------------------------------------

    def _on_theme_toggled(self, checked: bool, name: str):
        if checked:
            app_settings().setValue(_THEME_KEY, name)
            self.theme_changed.emit(THEMES[name])

    def set_theme(self, name: str):
        """Programmatically select a theme button (e.g. on startup restore)."""
        btn = self._theme_buttons.get(name)
        if btn and not btn.isChecked():
            btn.setChecked(True)
