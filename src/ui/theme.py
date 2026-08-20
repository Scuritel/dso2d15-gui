"""Modern High-End Dark Oscilloscope Workstation Theme (QSS)."""

MODERN_DARK_QSS = """
QMainWindow {
    background-color: #0f1013;
}

QWidget {
    background-color: #0f1013;
    color: #e2e4e9;
    font-family: "Segoe UI", "Ubuntu", "Inter", -apple-system, sans-serif;
    font-size: 13px;
}

/* Header & Banner */
QFrame#bannerFrame {
    background-color: #16181d;
    border-bottom: 1px solid #232630;
    padding: 6px 14px;
}

QToolBar {
    background-color: #16181d;
    border-bottom: 1px solid #232630;
    padding: 6px 10px;
    spacing: 6px;
}

/* Cards & Panels */
QFrame#cardFrame {
    background-color: #16181d;
    border: 1px solid #232630;
    border-radius: 8px;
    padding: 8px 12px;
}

QGroupBox {
    background-color: #16181d;
    border: 1px solid #282c37;
    border-radius: 8px;
    margin-top: 14px;
    padding-top: 14px;
    font-weight: bold;
    font-size: 12px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 2px 8px;
    background-color: #16181d;
    border-radius: 4px;
}

/* Badges */
QLabel#badgeLabel {
    background-color: #1e2129;
    border: 1px solid #2f3442;
    border-radius: 6px;
    padding: 5px 10px;
    font-weight: 600;
    font-size: 12px;
}

QLabel#fpsBadge {
    background-color: #0a2414;
    border: 1px solid #14592b;
    color: #00e676;
    border-radius: 6px;
    padding: 5px 12px;
    font-weight: bold;
    font-size: 13px;
}

QLabel#statusTrigTD {
    background-color: #0a2414;
    border: 1px solid #14592b;
    color: #00e676;
    border-radius: 6px;
    padding: 5px 10px;
    font-weight: bold;
}

QLabel#statusTrigReady {
    background-color: #2b2405;
    border: 1px solid #5e4f0a;
    color: #ffd600;
    border-radius: 6px;
    padding: 5px 10px;
    font-weight: bold;
}

QLabel#statusTrigStop {
    background-color: #2b0b0b;
    border: 1px solid #631919;
    color: #ff5252;
    border-radius: 6px;
    padding: 5px 10px;
    font-weight: bold;
}

/* Metric Display Cards */
QLabel#metricTitle {
    color: #8b92a5;
    font-size: 11px;
    font-weight: 500;
}

QLabel#metricValue {
    color: #ffffff;
    font-size: 13px;
    font-weight: bold;
}

/* Buttons */
QPushButton {
    background-color: #20242e;
    color: #f0f2f5;
    border: 1px solid #33394a;
    border-radius: 6px;
    padding: 6px 14px;
    font-weight: 600;
    font-size: 12px;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #2b303d;
    border-color: #485066;
}

QPushButton:pressed {
    background-color: #171a21;
}

QPushButton:disabled {
    background-color: #14161b;
    color: #4a4e5c;
    border-color: #1e2129;
}

/* Highlighted Action Buttons */
QPushButton#btnRun {
    background-color: #1b5e20;
    border-color: #2e7d32;
    color: #ffffff;
}
QPushButton#btnRun:hover {
    background-color: #2e7d32;
    border-color: #388e3c;
}

QPushButton#btnStop {
    background-color: #b71c1c;
    border-color: #c62828;
    color: #ffffff;
}
QPushButton#btnStop:hover {
    background-color: #c62828;
    border-color: #d32f2f;
}

QPushButton#btnSingle {
    background-color: #e65100;
    border-color: #ef6c00;
    color: #ffffff;
}
QPushButton#btnSingle:hover {
    background-color: #ef6c00;
    border-color: #f57c00;
}

QPushButton#btnAuto {
    background-color: #004d40;
    border-color: #00695c;
    color: #ffffff;
}
QPushButton#btnAuto:hover {
    background-color: #00695c;
    border-color: #00796b;
}

QPushButton#btnCapture {
    background-color: #01579b;
    border-color: #0277bd;
    color: #ffffff;
}
QPushButton#btnCapture:hover {
    background-color: #0277bd;
    border-color: #0288d1;
}

QPushButton#btnMath {
    background-color: #4a148c;
    border-color: #6a1b9a;
    color: #ffffff;
}
QPushButton#btnMath:hover {
    background-color: #6a1b9a;
    border-color: #8e24aa;
}

/* Checkboxes */
QCheckBox {
    spacing: 8px;
    color: #e1e3e6;
    font-weight: 500;
}
QCheckBox::indicator {
    width: 17px;
    height: 17px;
    border-radius: 4px;
    border: 1px solid #4a5060;
    background-color: #16181d;
}
QCheckBox::indicator:checked {
    background-color: #0288d1;
    border-color: #03a9f4;
}

/* Tab Widget & Sidebar */
QTabWidget::pane {
    border: 1px solid #232630;
    background-color: #14161b;
    border-radius: 8px;
    padding: 6px;
}

QTabBar::tab {
    background-color: #1a1c22;
    color: #9499a8;
    border: 1px solid #232630;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 8px 12px;
    margin-right: 2px;
    font-weight: 600;
    font-size: 11px;
}

QTabBar::tab:selected {
    background-color: #14161b;
    color: #ffffff;
    border-color: #3b3e48;
}

QTabBar::tab:hover:!selected {
    background-color: #242730;
    color: #e1e3e6;
}

/* Combo Boxes & Spin Boxes */
QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #1c1f26;
    border: 1px solid #333847;
    border-radius: 6px;
    padding: 5px 10px;
    color: #ffffff;
    min-height: 22px;
}
QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover {
    border-color: #4e556b;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
}
QComboBox QAbstractItemView {
    background-color: #1c1f26;
    border: 1px solid #333847;
    selection-background-color: #0288d1;
    selection-color: #ffffff;
    color: #ffffff;
}

/* Sliders */
QSlider::groove:horizontal {
    height: 6px;
    background: #232630;
    border-radius: 3px;
}
QSlider::sub-page:horizontal {
    background: #0288d1;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #ffffff;
    border: 1px solid #0288d1;
    width: 16px;
    margin-top: -5px;
    margin-bottom: -5px;
    border-radius: 8px;
}

/* Status Bar */
QStatusBar {
    background-color: #0b0c0f;
    color: #8b92a5;
    border-top: 1px solid #1c1e26;
    padding: 4px 10px;
    font-size: 12px;
}
"""
