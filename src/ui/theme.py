"""Light theme inspiré du screenshot SuperWhisper."""

# Palette
COL_BG_APP = "#F5F6F8"          # fond global / content area
COL_BG_SIDEBAR = "#EDEEF1"      # sidebar
COL_BG_CARD = "#FFFFFF"         # cards
COL_BG_SUBTLE = "#FAFAFC"       # zones très claires
COL_BG_INPUT = "#FFFFFF"
COL_BG_INPUT_HOVER = "#F8F9FB"
COL_BG_BUTTON = "#FFFFFF"
COL_BG_BUTTON_HOVER = "#F0F2F5"
COL_BG_BUTTON_PRESSED = "#E5E8ED"
COL_BG_PRIMARY = "#3478F6"      # bleu accent (boutons primaires)
COL_BG_PRIMARY_HOVER = "#2C6AE0"

COL_BORDER = "#E0E2E7"
COL_BORDER_STRONG = "#CED1D7"
COL_BORDER_FOCUS = "#3478F6"
COL_DIVIDER = "#EBECEF"

COL_TEXT = "#15171C"
COL_TEXT_SECONDARY = "#6B7080"
COL_TEXT_MUTED = "#9097A3"
COL_TEXT_PRIMARY_INV = "#FFFFFF"

# Accents par section (type SuperWhisper)
COL_ACCENT_HOME = "#FF8A3D"
COL_ACCENT_MODES = "#3478F6"
COL_ACCENT_VOCAB = "#7B61FF"
COL_ACCENT_CONFIG = "#5C6470"
COL_ACCENT_SOUND = "#22C55E"
COL_ACCENT_HISTORY = "#A855F7"


QSS = f"""
QWidget {{
    background-color: {COL_BG_APP};
    color: {COL_TEXT};
    font-family: "Segoe UI", "Inter", -apple-system, sans-serif;
    font-size: 13px;
}}

/* ---------- Sidebar ---------- */
QFrame#Sidebar {{
    background-color: {COL_BG_SIDEBAR};
    border: none;
    border-right: 1px solid {COL_BORDER};
}}

QPushButton#SidebarItem {{
    background-color: transparent;
    color: {COL_TEXT_SECONDARY};
    border: none;
    border-radius: 8px;
    padding: 8px 12px;
    text-align: left;
    font-weight: 500;
    font-size: 13px;
}}

QPushButton#SidebarItem:hover {{
    background-color: rgba(0, 0, 0, 12);
    color: {COL_TEXT};
}}

QPushButton#SidebarItem:checked {{
    background-color: {COL_BG_CARD};
    color: {COL_TEXT};
    font-weight: 600;
}}

QLabel#SidebarFooter {{
    color: {COL_TEXT_MUTED};
    font-size: 11px;
    padding: 8px 4px;
}}

QPushButton#SidebarBrand {{
    background-color: {COL_BG_CARD};
    color: {COL_TEXT_SECONDARY};
    border: 1px solid {COL_BORDER};
    border-radius: 8px;
    padding: 8px 14px;
    font-weight: 600;
}}

/* ---------- Header ---------- */
QFrame#PageHeader {{
    background-color: {COL_BG_APP};
    border: none;
    border-bottom: 1px solid {COL_DIVIDER};
}}

QLabel#PageTitle {{
    color: {COL_TEXT};
    font-size: 14px;
    font-weight: 600;
}}

QLabel#PageSubtitle {{
    color: {COL_TEXT_SECONDARY};
    font-size: 12px;
}}

QPushButton#HeaderIconButton {{
    background-color: transparent;
    border: none;
    border-radius: 6px;
    padding: 4px;
    color: {COL_TEXT_SECONDARY};
}}
QPushButton#HeaderIconButton:hover {{
    background-color: rgba(0, 0, 0, 14);
}}

/* ---------- Cards ---------- */
QFrame#Card {{
    background-color: {COL_BG_CARD};
    border: 1px solid {COL_BORDER};
    border-radius: 12px;
}}

QLabel#CardTitle {{
    color: {COL_TEXT};
    font-size: 14px;
    font-weight: 600;
    background: transparent;
}}

QLabel#CardSubtitle {{
    color: {COL_TEXT_SECONDARY};
    font-size: 12px;
    background: transparent;
}}

QFrame#RowDivider {{
    background-color: {COL_DIVIDER};
    max-height: 1px;
    min-height: 1px;
    border: none;
}}

QLabel#RowLabel {{
    color: {COL_TEXT};
    font-weight: 600;
    font-size: 13px;
    background: transparent;
}}

QLabel#RowHelp {{
    color: {COL_TEXT_SECONDARY};
    font-size: 12px;
    background: transparent;
}}

QLabel#SectionTitle {{
    color: {COL_TEXT_MUTED};
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1px;
    background: transparent;
}}

/* ---------- Buttons ---------- */
QPushButton {{
    background-color: {COL_BG_BUTTON};
    color: {COL_TEXT};
    border: 1px solid {COL_BORDER_STRONG};
    border-radius: 8px;
    padding: 8px 14px;
    font-weight: 500;
}}

QPushButton:hover {{
    background-color: {COL_BG_BUTTON_HOVER};
    border-color: {COL_BORDER_STRONG};
}}

QPushButton:pressed {{
    background-color: {COL_BG_BUTTON_PRESSED};
}}

QPushButton:disabled {{
    background-color: {COL_BG_SUBTLE};
    color: {COL_TEXT_MUTED};
    border-color: {COL_BORDER};
}}

QPushButton#PrimaryButton {{
    background-color: {COL_BG_PRIMARY};
    color: #FFFFFF;
    border: 1px solid {COL_BG_PRIMARY};
    padding: 8px 16px;
    font-weight: 600;
}}
QPushButton#PrimaryButton:hover {{
    background-color: {COL_BG_PRIMARY_HOVER};
    border-color: {COL_BG_PRIMARY_HOVER};
    color: #FFFFFF;
}}
QPushButton#PrimaryButton:pressed {{
    background-color: #2557B5;
    border-color: #2557B5;
    color: #FFFFFF;
}}
QPushButton#PrimaryButton:disabled {{
    background-color: #B7C8E5;
    border-color: #B7C8E5;
    color: #FFFFFF;
}}

QPushButton#GhostButton {{
    background-color: transparent;
    border: 1px solid transparent;
    color: {COL_TEXT_SECONDARY};
    padding: 6px 10px;
}}
QPushButton#GhostButton:hover {{
    background-color: rgba(0, 0, 0, 10);
    color: {COL_TEXT};
}}

/* ---------- Inputs ---------- */
QComboBox, QLineEdit {{
    background-color: {COL_BG_INPUT};
    color: {COL_TEXT};
    border: 1px solid {COL_BORDER_STRONG};
    border-radius: 8px;
    padding: 6px 12px;
    min-height: 22px;
    selection-background-color: {COL_BG_PRIMARY};
    selection-color: white;
}}

QComboBox:hover, QLineEdit:hover {{
    background-color: {COL_BG_INPUT_HOVER};
}}

QComboBox:focus, QLineEdit:focus, QPlainTextEdit:focus {{
    border-color: {COL_BORDER_FOCUS};
}}

QComboBox::drop-down {{
    border: none;
    width: 22px;
}}

QComboBox QAbstractItemView {{
    background-color: {COL_BG_CARD};
    color: {COL_TEXT};
    border: 1px solid {COL_BORDER};
    border-radius: 6px;
    selection-background-color: {COL_BG_PRIMARY};
    selection-color: white;
    padding: 4px;
    outline: 0;
}}

QPlainTextEdit {{
    background-color: {COL_BG_INPUT};
    color: {COL_TEXT};
    border: 1px solid {COL_BORDER_STRONG};
    border-radius: 8px;
    padding: 8px 10px;
    selection-background-color: {COL_BG_PRIMARY};
    selection-color: white;
}}

/* ---------- Checkboxes ---------- */
QCheckBox {{
    spacing: 8px;
    background: transparent;
    color: {COL_TEXT};
}}

QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border: 1px solid {COL_BORDER_STRONG};
    border-radius: 4px;
    background: {COL_BG_INPUT};
}}
QCheckBox::indicator:hover {{
    border-color: {COL_BORDER_FOCUS};
}}
QCheckBox::indicator:checked {{
    background: {COL_BG_PRIMARY};
    border-color: {COL_BG_PRIMARY};
    image: none;
}}

/* ---------- Lists ---------- */
QListWidget {{
    background-color: {COL_BG_CARD};
    border: 1px solid {COL_BORDER};
    border-radius: 8px;
    padding: 4px;
    outline: 0;
}}

QListWidget::item {{
    padding: 8px 10px;
    border-radius: 6px;
    color: {COL_TEXT};
}}

QListWidget::item:selected {{
    background-color: {COL_BG_PRIMARY};
    color: white;
}}

QListWidget::item:hover:!selected {{
    background-color: {COL_BG_BUTTON_HOVER};
}}

/* ---------- Progress ---------- */
QProgressBar {{
    background-color: {COL_BG_SUBTLE};
    border: 1px solid {COL_BORDER};
    border-radius: 6px;
    height: 6px;
    text-align: center;
    color: {COL_TEXT_SECONDARY};
}}
QProgressBar::chunk {{
    background-color: {COL_BG_PRIMARY};
    border-radius: 5px;
}}

/* ---------- Scrollbars ---------- */
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 4px 2px;
}}
QScrollBar::handle:vertical {{
    background: {COL_BORDER_STRONG};
    border-radius: 4px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background: {COL_TEXT_MUTED};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar:horizontal {{
    background: transparent;
    height: 10px;
    margin: 2px 4px;
}}
QScrollBar::handle:horizontal {{
    background: {COL_BORDER_STRONG};
    border-radius: 4px;
    min-width: 30px;
}}

/* ---------- Tooltips ---------- */
QToolTip {{
    background-color: {COL_TEXT};
    color: white;
    border: none;
    border-radius: 6px;
    padding: 6px 10px;
}}
"""


def apply(widget):
    widget.setStyleSheet(QSS)
