# ui/theme.py
# ─────────────────────────────────────────────────────────────
# All colours and widget styles are defined here.
# Import STYLESHEET into any QApplication to apply them all.
# ─────────────────────────────────────────────────────────────

# Colour tokens
C_BG        = "#0d1117"   # main background (near-black)
C_PANEL     = "#161b22"   # panels / sidebars
C_BORDER    = "#30363d"   # borders and dividers
C_HOVER     = "#21262d"   # hover state for items
C_TEXT      = "#e6edf3"   # primary text
C_MUTED     = "#8b949e"   # secondary / placeholder text
C_BLUE      = "#58a6ff"   # accent blue  (plots, headings)
C_GREEN     = "#3fb950"   # success / output
C_ORANGE    = "#d29922"   # warning / highlights
C_RED       = "#f85149"   # errors
C_PURPLE    = "#8957e5"   # toolbox accent
C_BTN_GREEN = "#238636"   # default button fill
C_BTN_BLUE  = "#1f6feb"   # secondary button
C_BTN_RED   = "#da3633"   # danger button

STYLESHEET = f"""
/* ── Base ─────────────────────────────────────────── */
QMainWindow, QDialog {{
    background-color: {C_BG};
}}
QWidget {{
    background-color: {C_BG};
    color: {C_TEXT};
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 10pt;
}}

/* ── Splitters ────────────────────────────────────── */
QSplitter::handle {{
    background-color: {C_BORDER};
}}

/* ── Tabs ─────────────────────────────────────────── */
QTabWidget::pane {{
    border: 1px solid {C_BORDER};
    background-color: {C_BG};
}}
QTabBar::tab {{
    background-color: {C_PANEL};
    color: {C_MUTED};
    padding: 7px 18px;
    border: 1px solid {C_BORDER};
    border-bottom: none;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
    margin-right: 2px;
    font-weight: bold;
}}
QTabBar::tab:selected {{
    background-color: {C_BTN_BLUE};
    color: #ffffff;
}}
QTabBar::tab:hover:!selected {{
    background-color: {C_HOVER};
    color: {C_TEXT};
}}

/* ── Tables ───────────────────────────────────────── */
QTableWidget {{
    background-color: {C_PANEL};
    color: {C_TEXT};
    gridline-color: {C_HOVER};
    border: 1px solid {C_BORDER};
    border-radius: 4px;
    alternate-background-color: #1c2128;
}}
QTableWidget::item:selected {{
    background-color: {C_BTN_BLUE};
    color: #ffffff;
}}
QHeaderView::section {{
    background-color: {C_HOVER};
    color: {C_MUTED};
    border: 1px solid {C_BORDER};
    padding: 5px;
    font-weight: bold;
    font-size: 9pt;
}}

/* ── Lists ────────────────────────────────────────── */
QListWidget {{
    background-color: {C_PANEL};
    color: {C_TEXT};
    border: 1px solid {C_BORDER};
    border-radius: 4px;
}}
QListWidget::item:selected {{
    background-color: {C_BTN_BLUE};
}}
QListWidget::item:hover {{
    background-color: {C_HOVER};
}}

/* ── Buttons ──────────────────────────────────────── */
QPushButton {{
    background-color: {C_BTN_GREEN};
    color: #ffffff;
    border: none;
    padding: 6px 16px;
    border-radius: 6px;
    font-weight: bold;
    min-height: 28px;
}}
QPushButton:hover  {{ background-color: #2ea043; }}
QPushButton:pressed {{ background-color: #1a7f37; }}
QPushButton[class="blue"] {{
    background-color: {C_BTN_BLUE};
}}
QPushButton[class="blue"]:hover {{ background-color: #388bfd; }}
QPushButton[class="red"] {{
    background-color: {C_BTN_RED};
}}
QPushButton[class="red"]:hover {{ background-color: {C_RED}; }}
QPushButton[class="purple"] {{
    background-color: #6e40c9;
}}
QPushButton[class="purple"]:hover {{ background-color: {C_PURPLE}; }}
QPushButton[class="orange"] {{
    background-color: #9e6a03;
}}
QPushButton[class="orange"]:hover {{ background-color: {C_ORANGE}; }}

/* ── GroupBox ─────────────────────────────────────── */
QGroupBox {{
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 8px;
    font-weight: bold;
    color: {C_MUTED};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
    color: {C_BLUE};
    font-size: 9pt;
}}

/* ── Inputs ───────────────────────────────────────── */
QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: {C_PANEL};
    color: {C_TEXT};
    border: 1px solid {C_BORDER};
    border-radius: 4px;
    padding: 4px 8px;
    selection-background-color: {C_BTN_BLUE};
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    border: 1px solid {C_BTN_BLUE};
}}
QSpinBox, QDoubleSpinBox {{
    background-color: {C_PANEL};
    color: {C_TEXT};
    border: 1px solid {C_BORDER};
    border-radius: 4px;
    padding: 4px 8px;
}}
QComboBox {{
    background-color: {C_PANEL};
    color: {C_TEXT};
    border: 1px solid {C_BORDER};
    border-radius: 4px;
    padding: 4px 8px;
    min-height: 24px;
}}
QComboBox::drop-down {{ border: none; width: 20px; }}
QComboBox QAbstractItemView {{
    background-color: {C_PANEL};
    color: {C_TEXT};
    border: 1px solid {C_BORDER};
    selection-background-color: {C_BTN_BLUE};
}}

/* ── Scrollbars ───────────────────────────────────── */
QScrollBar:vertical {{
    background: {C_PANEL};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {C_BORDER};
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{ background: {C_MUTED}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{
    background: {C_PANEL};
    height: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:horizontal {{
    background: {C_BORDER};
    border-radius: 4px;
    min-width: 20px;
}}
QScrollBar::handle:horizontal:hover {{ background: {C_MUTED}; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

/* ── Menu bar ─────────────────────────────────────── */
QMenuBar {{
    background-color: {C_PANEL};
    color: {C_TEXT};
    border-bottom: 1px solid {C_BORDER};
    padding: 2px;
}}
QMenuBar::item:selected {{ background-color: {C_HOVER}; border-radius: 4px; }}
QMenu {{
    background-color: {C_PANEL};
    color: {C_TEXT};
    border: 1px solid {C_BORDER};
    border-radius: 4px;
    padding: 4px;
}}
QMenu::item:selected {{ background-color: {C_BTN_BLUE}; border-radius: 3px; }}
QMenu::separator {{
    height: 1px;
    background: {C_BORDER};
    margin: 4px 8px;
}}

/* ── Toolbar ──────────────────────────────────────── */
QToolBar {{
    background-color: {C_PANEL};
    border-bottom: 1px solid {C_BORDER};
    spacing: 4px;
    padding: 3px 6px;
}}
QToolButton {{
    background-color: transparent;
    color: {C_TEXT};
    border: none;
    border-radius: 4px;
    padding: 4px 10px;
    font-weight: bold;
}}
QToolButton:hover {{ background-color: {C_HOVER}; }}
QToolButton:pressed {{ background-color: {C_BTN_BLUE}; }}

/* ── Status bar ───────────────────────────────────── */
QStatusBar {{
    background-color: {C_PANEL};
    color: {C_MUTED};
    border-top: 1px solid {C_BORDER};
    font-size: 9pt;
}}

/* ── Labels ───────────────────────────────────────── */
QLabel {{ background-color: transparent; }}

/* ── Checkboxes ───────────────────────────────────── */
QCheckBox::indicator {{
    width: 16px; height: 16px;
    border: 1px solid {C_BORDER};
    border-radius: 3px;
    background-color: {C_PANEL};
}}
QCheckBox::indicator:checked {{
    background-color: {C_BTN_BLUE};
    border-color: {C_BTN_BLUE};
}}

/* ── Sliders ──────────────────────────────────────── */
QSlider::groove:horizontal {{
    height: 4px;
    background: {C_BORDER};
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: {C_BTN_BLUE};
    width: 14px; height: 14px;
    border-radius: 7px;
    margin: -5px 0;
}}
QSlider::sub-page:horizontal {{ background: {C_BTN_BLUE}; border-radius: 2px; }}

/* ── Dialogs ──────────────────────────────────────── */
QDialog {{
    background-color: {C_BG};
}}
"""

# Matplotlib global style  (import this dict and do rcParams.update)
MPL_STYLE = {
    "figure.facecolor":  C_BG,
    "axes.facecolor":    C_PANEL,
    "axes.edgecolor":    C_BORDER,
    "axes.labelcolor":   C_MUTED,
    "axes.titlecolor":   C_TEXT,
    "axes.titlesize":    11,
    "axes.labelsize":    9,
    "xtick.color":       C_MUTED,
    "ytick.color":       C_MUTED,
    "xtick.labelsize":   8,
    "ytick.labelsize":   8,
    "grid.color":        C_HOVER,
    "grid.linestyle":    "--",
    "grid.linewidth":    0.6,
    "text.color":        C_TEXT,
    "legend.facecolor":  C_PANEL,
    "legend.edgecolor":  C_BORDER,
    "legend.labelcolor": C_TEXT,
    "legend.fontsize":   9,
    "lines.linewidth":   1.8,
    "savefig.facecolor": C_BG,
}

# Accent colours for plots (cycle through these)
PLOT_COLORS = [
    "#58a6ff",   # blue
    "#3fb950",   # green
    "#f78166",   # salmon
    "#d29922",   # gold
    "#8957e5",   # purple
    "#39d353",   # teal
    "#e06c75",   # rose
    "#56b6c2",   # cyan
]
