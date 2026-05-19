# main.py
# ─────────────────────────────────────────────────────────────────────────────
#  NeoLab — Scientific Computing Environment
#
#  HOW TO RUN:
#      python main.py
#
#  This is the ONLY file you need to execute.
#  It starts the PyQt6 application and opens the main window.
# ─────────────────────────────────────────────────────────────────────────────

import sys

# ── PyQt6 application ─────────────────────────────────────────────────────────
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui     import QFont

# ── NeoLab imports ────────────────────────────────────────────────────────────
from ui.theme import STYLESHEET
from ui.app   import MainWindow


def main():
    # Create the Qt application object — MUST be done before any QWidget
    app = QApplication(sys.argv)

    # Use the Fusion style as the base (cross-platform, clean)
    app.setStyle("Fusion")

    # Apply our custom dark stylesheet (defined in ui/theme.py)
    app.setStyleSheet(STYLESHEET)

    # Set a default application font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Create and show the main window
    window = MainWindow()
    window.show()

    # Start the event loop — the app runs until the window is closed
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
