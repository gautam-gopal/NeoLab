# ui/widgets/workspace.py
# ─────────────────────────────────────────────────────────────────────────────
# Workspace Browser
#
# Shows every variable the user has created in a table:
#   Name  |  Type  |  Size  |  Value (preview)
#
# Refreshes automatically after every command via the signal from ConsoleWidget.
# Right-click on a variable to delete it.
# Double-click to see the full value in a popup.
# ─────────────────────────────────────────────────────────────────────────────

import numpy as np
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QLabel, QPushButton, QMenu, QDialog, QTextEdit,
    QDialogButtonBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui  import QColor, QFont


def _describe(val) -> tuple[str, str, str]:
    """
    Given a Python value, return (type_str, size_str, preview_str).
    Used to fill the table columns.
    """
    t = type(val).__name__

    if isinstance(val, np.ndarray):
        size = "×".join(str(s) for s in val.shape) if val.ndim > 0 else "scalar"
        # Show a short preview
        if val.size <= 6:
            preview = str(val)
        else:
            flat = val.flatten()
            preview = f"[{flat[0]:.4g}  {flat[1]:.4g}  ...  {flat[-1]:.4g}]"
        return ("ndarray", size, preview)

    elif isinstance(val, (int, float, complex)):
        return (t, "1×1", str(val))

    elif isinstance(val, (list, tuple)):
        return (t, f"1×{len(val)}", str(val)[:60] + ("..." if len(str(val)) > 60 else ""))

    elif isinstance(val, str):
        return ("str", f"1×{len(val)}", f'"{val[:50]}"')

    elif isinstance(val, dict):
        return ("dict", f"{len(val)} keys", str(list(val.keys()))[:60])

    else:
        return (t, "—", str(val)[:60])


class WorkspaceBrowser(QWidget):
    """
    A table that mirrors the interpreter's user-created variables.
    Call  refresh(interpreter)  after each command to update it.
    """

    def __init__(self, interpreter):
        super().__init__()
        self.interpreter = interpreter
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(6)

        # ── Header row ───────────────────────────────────────────────
        header_row = QHBoxLayout()

        title = QLabel("  📦  Workspace")
        title.setStyleSheet("""
            font-weight: bold;
            font-size: 10pt;
            color: #58a6ff;
        """)
        header_row.addWidget(title)
        header_row.addStretch()

        clear_btn = QPushButton("Clear All")
        clear_btn.setProperty("class", "red")
        clear_btn.setFixedHeight(24)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #da3633;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 2px 10px;
                font-size: 9pt;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #f85149; }
        """)
        clear_btn.clicked.connect(self._clear_workspace)
        header_row.addWidget(clear_btn)

        layout.addLayout(header_row)

        # ── Table ─────────────────────────────────────────────────────
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Name", "Type", "Size", "Value"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #161b22;
                alternate-background-color: #1c2128;
                gridline-color: #21262d;
                border: none;
            }
            QTableWidget::item { padding: 3px 6px; }
        """)
        self.table.doubleClicked.connect(self._show_full_value)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._context_menu)

        layout.addWidget(self.table)

        # ── Variable count label ──────────────────────────────────────
        self.count_label = QLabel("  0 variables")
        self.count_label.setStyleSheet("color: #8b949e; font-size: 9pt;")
        layout.addWidget(self.count_label)

    # ── Refresh ───────────────────────────────────────────────────────

    def refresh(self):
        """
        Called after every command.  Reads get_user_variables() from the
        interpreter and rebuilds the table rows.
        """
        variables = self.interpreter.get_user_variables()
        self.table.setRowCount(len(variables))

        for row, (name, val) in enumerate(variables.items()):
            type_str, size_str, preview = _describe(val)

            name_item = QTableWidgetItem(name)
            name_item.setForeground(QColor("#58a6ff"))      # blue names
            name_item.setFont(QFont("Consolas", 9))

            type_item = QTableWidgetItem(type_str)
            type_item.setForeground(QColor("#d29922"))      # gold types

            size_item = QTableWidgetItem(size_str)
            size_item.setForeground(QColor("#8b949e"))

            val_item  = QTableWidgetItem(preview)
            val_item.setForeground(QColor("#e6edf3"))

            for item in (name_item, type_item, size_item, val_item):
                item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter |
                                      Qt.AlignmentFlag.AlignLeft)

            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, type_item)
            self.table.setItem(row, 2, size_item)
            self.table.setItem(row, 3, val_item)

        n = len(variables)
        self.count_label.setText(
            f"  {n} variable{'s' if n != 1 else ''} in workspace"
        )

    # ── Context menu (right-click) ────────────────────────────────────

    def _context_menu(self, pos):
        row = self.table.rowAt(pos.y())
        if row < 0:
            return
        name = self.table.item(row, 0).text()

        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #161b22;
                color: #e6edf3;
                border: 1px solid #30363d;
                border-radius: 4px;
            }
            QMenu::item:selected { background-color: #1f6feb; }
        """)
        view_action   = menu.addAction(f"  View  '{name}'")
        delete_action = menu.addAction(f"  Delete  '{name}'")

        action = menu.exec(self.table.viewport().mapToGlobal(pos))
        if action == delete_action:
            self.interpreter.workspace.pop(name, None)
            self.refresh()
        elif action == view_action:
            self._show_full_value_for(name)

    # ── Double-click: show full value ─────────────────────────────────

    def _show_full_value(self, index):
        name = self.table.item(index.row(), 0).text()
        self._show_full_value_for(name)

    def _show_full_value_for(self, name: str):
        val = self.interpreter.workspace.get(name)
        if val is None:
            return

        dlg = QDialog(self)
        dlg.setWindowTitle(f"Variable: {name}")
        dlg.resize(500, 350)
        layout = QVBoxLayout(dlg)

        te = QTextEdit()
        te.setReadOnly(True)
        te.setFont(QFont("Consolas", 10))
        te.setStyleSheet("""
            QTextEdit {
                background-color: #161b22;
                color: #e6edf3;
                border: 1px solid #30363d;
                border-radius: 4px;
                padding: 8px;
            }
        """)
        te.setPlainText(f"{name} =\n\n{repr(val)}")
        layout.addWidget(te)

        btn = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        btn.rejected.connect(dlg.reject)
        layout.addWidget(btn)

        dlg.exec()

    # ── Clear all user variables ──────────────────────────────────────

    def _clear_workspace(self):
        self.interpreter.reset()
        self.refresh()
