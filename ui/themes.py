"""Application colour themes.

Each value in THEMES is a complete Qt stylesheet string.
Import THEMES to pick one by name, or DEFAULT_THEME for the startup default.
"""

# ── Dark (Catppuccin Mocha) ────────────────────────────────────────────────

DARK = """
QWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
    font-family: "Segoe UI", sans-serif;
    font-size: 10pt;
}

QMainWindow::separator { width: 2px; background: #313244; }

QTabWidget::pane { border: 1px solid #313244; }
QTabBar::tab {
    background: #181825;
    color: #a6adc8;
    padding: 6px 16px;
    border: 1px solid #313244;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    min-width: 80px;
}
QTabBar::tab:selected { background: #1e1e2e; color: #cba6f7; border-bottom-color: #1e1e2e; }
QTabBar::tab:hover:!selected { background: #313244; }

QPushButton {
    background: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 4px 12px;
}
QPushButton:hover { background: #45475a; }
QPushButton:pressed { background: #585b70; }
QPushButton:disabled { color: #585b70; }

QLineEdit {
    background: #181825;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 2px 6px;
    color: #cdd6f4;
}
QLineEdit:focus { border-color: #cba6f7; }

QTreeWidget {
    background: #181825;
    alternate-background-color: #1e1e2e;
    border: 1px solid #313244;
    border-radius: 4px;
    outline: none;
}
QTreeWidget::item { padding: 2px 0; }
QTreeWidget::item:selected { background: #313244; color: #cba6f7; }
QTreeWidget::item:hover { background: #2a2a3d; }
QTreeWidget::branch:has-children:closed { image: none; }
QHeaderView::section {
    background: #313244;
    color: #a6adc8;
    border: none;
    border-right: 1px solid #1e1e2e;
    padding: 4px 6px;
    font-weight: bold;
}

QTableWidget {
    background: #181825;
    alternate-background-color: #1e1e2e;
    border: 1px solid #313244;
    border-radius: 4px;
    gridline-color: #313244;
    outline: none;
}
QTableWidget::item:selected { background: #313244; color: #cba6f7; }
QTableWidget::item:hover { background: #2a2a3d; }

QScrollBar:vertical {
    background: #181825; width: 10px; border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #45475a; border-radius: 5px; min-height: 20px;
}
QScrollBar::handle:vertical:hover { background: #585b70; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal {
    background: #181825; height: 10px; border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background: #45475a; border-radius: 5px; min-width: 20px;
}
QScrollBar::handle:horizontal:hover { background: #585b70; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

QPlainTextEdit {
    background: #181825;
    border: 1px solid #313244;
    border-radius: 4px;
    color: #cdd6f4;
    selection-background-color: #45475a;
}

QComboBox {
    background: #313244;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 2px 8px;
    color: #cdd6f4;
}
QComboBox::drop-down { border: none; }
QComboBox QAbstractItemView {
    background: #313244;
    selection-background-color: #45475a;
    color: #cdd6f4;
    border: 1px solid #45475a;
}

QMenu {
    background: #313244;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 4px;
}
QMenu::item { padding: 5px 20px; border-radius: 3px; color: #cdd6f4; }
QMenu::item:selected { background: #45475a; }
QMenu::separator { height: 1px; background: #45475a; margin: 4px 8px; }

QGroupBox {
    border: 1px solid #45475a;
    border-radius: 6px;
    margin-top: 14px;
    padding-top: 10px;
    color: #a6adc8;
    font-weight: bold;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}
QRadioButton { color: #cdd6f4; spacing: 8px; }
QRadioButton::indicator { width: 14px; height: 14px; border-radius: 7px; }
QRadioButton::indicator:unchecked { background: #313244; border: 2px solid #585b70; }
QRadioButton::indicator:checked { background: #cba6f7; border: 3px solid #1e1e2e; outline: 2px solid #cba6f7; }

QSplitter::handle { background: #313244; }
QSplitter::handle:horizontal { width: 2px; }
QSplitter::handle:vertical { height: 2px; }

QStatusBar { background: #181825; color: #585b70; font-size: 9pt; }
QStatusBar::item { border: none; }

QToolTip {
    background: #313244;
    color: #cdd6f4;
    border: 1px solid #cba6f7;
    padding: 4px 8px;
    border-radius: 4px;
}
"""


# ── Light (Classic) ────────────────────────────────────────────────────────

LIGHT = """
QWidget {
    background-color: #f5f5f5;
    color: #333333;
    font-family: "Segoe UI", sans-serif;
    font-size: 10pt;
}

QMainWindow::separator { width: 2px; background: #cccccc; }

QTabWidget::pane { border: 1px solid #cccccc; }
QTabBar::tab {
    background: #e8e8e8;
    color: #555555;
    padding: 6px 16px;
    border: 1px solid #cccccc;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    min-width: 80px;
}
QTabBar::tab:selected { background: #ffffff; color: #0078d4; border-bottom-color: #ffffff; }
QTabBar::tab:hover:!selected { background: #d4d4d4; }

QPushButton {
    background: #e0e0e0;
    color: #333333;
    border: 1px solid #aaaaaa;
    border-radius: 4px;
    padding: 4px 12px;
}
QPushButton:hover { background: #d0d0d0; }
QPushButton:pressed { background: #c0c0c0; }
QPushButton:disabled { color: #aaaaaa; }

QLineEdit {
    background: #ffffff;
    border: 1px solid #aaaaaa;
    border-radius: 4px;
    padding: 2px 6px;
    color: #333333;
}
QLineEdit:focus { border-color: #0078d4; }

QTreeWidget {
    background: #ffffff;
    alternate-background-color: #f9f9f9;
    border: 1px solid #cccccc;
    border-radius: 4px;
    outline: none;
}
QTreeWidget::item { padding: 2px 0; }
QTreeWidget::item:selected { background: #cce4f7; color: #0050a0; }
QTreeWidget::item:hover { background: #e8f4fd; }
QHeaderView::section {
    background: #e0e0e0;
    color: #555555;
    border: none;
    border-right: 1px solid #cccccc;
    padding: 4px 6px;
    font-weight: bold;
}

QTableWidget {
    background: #ffffff;
    alternate-background-color: #f9f9f9;
    border: 1px solid #cccccc;
    border-radius: 4px;
    gridline-color: #e0e0e0;
    outline: none;
}
QTableWidget::item:selected { background: #cce4f7; color: #0050a0; }
QTableWidget::item:hover { background: #e8f4fd; }

QScrollBar:vertical {
    background: #f0f0f0; width: 10px; border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #bbbbbb; border-radius: 5px; min-height: 20px;
}
QScrollBar::handle:vertical:hover { background: #999999; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal {
    background: #f0f0f0; height: 10px; border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background: #bbbbbb; border-radius: 5px; min-width: 20px;
}
QScrollBar::handle:horizontal:hover { background: #999999; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

QPlainTextEdit {
    background: #ffffff;
    border: 1px solid #cccccc;
    border-radius: 4px;
    color: #333333;
    selection-background-color: #cce4f7;
}

QComboBox {
    background: #e0e0e0;
    border: 1px solid #aaaaaa;
    border-radius: 4px;
    padding: 2px 8px;
    color: #333333;
}
QComboBox::drop-down { border: none; }
QComboBox QAbstractItemView {
    background: #ffffff;
    selection-background-color: #cce4f7;
    color: #333333;
    border: 1px solid #cccccc;
}

QMenu {
    background: #ffffff;
    border: 1px solid #cccccc;
    border-radius: 4px;
    padding: 4px;
}
QMenu::item { padding: 5px 20px; border-radius: 3px; color: #333333; }
QMenu::item:selected { background: #cce4f7; }
QMenu::separator { height: 1px; background: #e0e0e0; margin: 4px 8px; }

QGroupBox {
    border: 1px solid #cccccc;
    border-radius: 6px;
    margin-top: 14px;
    padding-top: 10px;
    color: #666666;
    font-weight: bold;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}
QRadioButton { color: #333333; spacing: 8px; }
QRadioButton::indicator { width: 14px; height: 14px; border-radius: 7px; }
QRadioButton::indicator:unchecked { background: #ffffff; border: 2px solid #aaaaaa; }
QRadioButton::indicator:checked { background: #0078d4; border: 3px solid #ffffff; outline: 2px solid #0078d4; }

QSplitter::handle { background: #dddddd; }
QSplitter::handle:horizontal { width: 2px; }
QSplitter::handle:vertical { height: 2px; }

QStatusBar { background: #e8e8e8; color: #888888; font-size: 9pt; }
QStatusBar::item { border: none; }

QToolTip {
    background: #ffffff;
    color: #333333;
    border: 1px solid #0078d4;
    padding: 4px 8px;
    border-radius: 4px;
}
"""


# ── SAP Blue (Fiori-inspired) ──────────────────────────────────────────────

SAP_BLUE = """
QWidget {
    background-color: #f7f7f7;
    color: #32363a;
    font-family: "72", "72full", "Segoe UI", Arial, sans-serif;
    font-size: 10pt;
}

QMainWindow::separator { width: 2px; background: #d9d9d9; }

QTabWidget::pane { border: 1px solid #d9d9d9; }
QTabBar::tab {
    background: #f0f0f0;
    color: #6a6d70;
    padding: 6px 16px;
    border: 1px solid #d9d9d9;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    min-width: 80px;
}
QTabBar::tab:selected {
    background: #ffffff;
    color: #0064d9;
    border-bottom-color: #ffffff;
    border-top: 2px solid #0064d9;
}
QTabBar::tab:hover:!selected { background: #e5e5e5; }

QPushButton {
    background: #0064d9;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 4px 12px;
}
QPushButton:hover { background: #0070f2; }
QPushButton:pressed { background: #0050b3; }
QPushButton:disabled { background: #d9d9d9; color: #9e9e9e; }

QLineEdit {
    background: #ffffff;
    border: 1px solid #bfbfbf;
    border-radius: 4px;
    padding: 2px 6px;
    color: #32363a;
}
QLineEdit:focus { border: 2px solid #0064d9; }

QTreeWidget {
    background: #ffffff;
    alternate-background-color: #f7f7f7;
    border: 1px solid #d9d9d9;
    border-radius: 4px;
    outline: none;
}
QTreeWidget::item { padding: 2px 0; }
QTreeWidget::item:selected { background: #e0eef9; color: #0064d9; }
QTreeWidget::item:hover { background: #f0f7fe; }
QHeaderView::section {
    background: #354a5e;
    color: #ffffff;
    border: none;
    border-right: 1px solid #4a6178;
    padding: 4px 6px;
    font-weight: bold;
}

QTableWidget {
    background: #ffffff;
    alternate-background-color: #f7f7f7;
    border: 1px solid #d9d9d9;
    border-radius: 4px;
    gridline-color: #ebebeb;
    outline: none;
}
QTableWidget::item:selected { background: #e0eef9; color: #0064d9; }
QTableWidget::item:hover { background: #f0f7fe; }

QScrollBar:vertical {
    background: #f0f0f0; width: 8px; border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #bfbfbf; border-radius: 4px; min-height: 20px;
}
QScrollBar::handle:vertical:hover { background: #0064d9; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal {
    background: #f0f0f0; height: 8px; border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background: #bfbfbf; border-radius: 4px; min-width: 20px;
}
QScrollBar::handle:horizontal:hover { background: #0064d9; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

QPlainTextEdit {
    background: #ffffff;
    border: 1px solid #d9d9d9;
    border-radius: 4px;
    color: #32363a;
    selection-background-color: #e0eef9;
}

QComboBox {
    background: #0064d9;
    border: none;
    border-radius: 4px;
    padding: 2px 8px;
    color: #ffffff;
}
QComboBox::drop-down { border: none; }
QComboBox QAbstractItemView {
    background: #ffffff;
    selection-background-color: #e0eef9;
    color: #32363a;
    border: 1px solid #d9d9d9;
}

QMenu {
    background: #ffffff;
    border: 1px solid #d9d9d9;
    border-radius: 4px;
    padding: 4px;
}
QMenu::item { padding: 5px 20px; border-radius: 3px; color: #32363a; }
QMenu::item:selected { background: #e0eef9; }
QMenu::separator { height: 1px; background: #d9d9d9; margin: 4px 8px; }

QGroupBox {
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    margin-top: 14px;
    padding-top: 10px;
    color: #6a6d70;
    font-weight: bold;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}
QRadioButton { color: #32363a; spacing: 8px; }
QRadioButton::indicator { width: 14px; height: 14px; border-radius: 7px; }
QRadioButton::indicator:unchecked { background: #ffffff; border: 2px solid #bfbfbf; }
QRadioButton::indicator:checked { background: #0064d9; border: 3px solid #ffffff; outline: 2px solid #0064d9; }

QSplitter::handle { background: #d9d9d9; }
QSplitter::handle:horizontal { width: 2px; }
QSplitter::handle:vertical { height: 2px; }

QStatusBar { background: #354a5e; color: #e5e5e5; font-size: 9pt; }
QStatusBar::item { border: none; }

QLabel#status_bar_label { color: #e5e5e5; }

QToolTip {
    background: #ffffff;
    color: #32363a;
    border: 1px solid #0064d9;
    padding: 4px 8px;
    border-radius: 4px;
}
"""


# ── Registry ───────────────────────────────────────────────────────────────

THEMES: dict[str, str] = {
    "Dark (Catppuccin)": DARK,
    "Light": LIGHT,
    "SAP Blue": SAP_BLUE,
}

DEFAULT_THEME = "Dark (Catppuccin)"
