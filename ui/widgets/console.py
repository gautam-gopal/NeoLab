# ui/widgets/console.py
# ─────────────────────────────────────────────────────────────────────────────
# The Command Window — the heart of NeoLab.
#
# Displays a coloured terminal where the user types Python/NumPy commands.
# Output appears in green, errors in red, just like a real terminal.
#
# Features:
#   • Full Python REPL via code.InteractiveConsole
#   • Multi-line block support (for-loops, functions, if-statements)
#   • ↑ / ↓ arrow keys to navigate command history
#   • Backspace protection (can't delete the prompt)
#   • insert_command() lets other widgets paste a command in
# ─────────────────────────────────────────────────────────────────────────────

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPlainTextEdit, QLabel
from PyQt6.QtGui    import (QTextCursor, QTextCharFormat, QColor, QFont,
                             QKeyEvent)
from PyQt6.QtCore   import Qt, pyqtSignal

# ── Prompt strings ─────────────────────────────────────────────────────────
PROMPT      = ">> "       # normal prompt
PROMPT_MORE = ".. "       # shown when waiting for more input (multi-line)

# ── Welcome banner ──────────────────────────────────────────────────────────
BANNER = """\
╔══════════════════════════════════════════════════════════════╗
║      NeoLab  v1.0  —  Scientific Computing Environment      ║
║      Python  ·  NumPy  ·  SciPy  ·  Matplotlib             ║
╠══════════════════════════════════════════════════════════════╣
║  Type  help()     for a quick command reference             ║
║  Type  clear()    to reset this console                     ║
║  Use   ↑  /  ↓    to browse command history                 ║
╚══════════════════════════════════════════════════════════════╝
"""


class ConsoleWidget(QPlainTextEdit):
    """
    A coloured terminal widget built on QPlainTextEdit.

    Signals
    -------
    command_executed(str)
        Emitted after every successfully entered command.
        Connected to the main window so the Workspace Browser refreshes.
    """

    command_executed = pyqtSignal(str)

    def __init__(self, interpreter):
        super().__init__()
        self.interpreter = interpreter

        # Command history: stores every line the user pressed Enter on
        self._history: list[str] = []
        self._hist_idx: int = -1      # -1 means "not browsing history"
        self._saved_line: str = ""    # saves what was typed before ↑ browsing

        # ── Appearance ─────────────────────────────────────────────────
        self.setStyleSheet("""
            QPlainTextEdit {
                background-color: #0d1117;
                color: #e6edf3;
                font-family: 'Consolas', 'JetBrains Mono', 'Courier New', monospace;
                font-size: 11pt;
                border: 1px solid #30363d;
                border-radius: 6px;
                padding: 10px;
                selection-background-color: #1f6feb;
                selection-color: #ffffff;
            }
        """)
        self.setCursorWidth(2)

        # ── Print the welcome banner ────────────────────────────────────
        self._append_colored(BANNER, "#58a6ff")   # blue banner
        self._write_prompt()

    # ───────────────────────────────────────────────────────────────────
    # Internal helpers
    # ───────────────────────────────────────────────────────────────────

    def _append_colored(self, text: str, color: str):
        """Append text in a specific colour without moving the cursor weirdly."""
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        cursor.setCharFormat(fmt)
        cursor.insertText(text)

        # Reset format to default
        fmt.setForeground(QColor("#e6edf3"))
        cursor.setCharFormat(fmt)
        self.setTextCursor(cursor)

    def _write_prompt(self):
        """Write the prompt on a new line and move cursor to end."""
        prompt = PROMPT_MORE if self.interpreter.needs_more_input() else PROMPT
        self._append_colored("\n" + prompt, "#3fb950")   # green prompt
        self._move_to_end()

    def _move_to_end(self):
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.setTextCursor(cursor)
        self.ensureCursorVisible()

    def _prompt_start_pos(self) -> int:
        """
        Returns the document position right after the last prompt string.
        This is the start of the editable area on the current line.
        """
        text = self.toPlainText()
        # Look for last occurrence of either prompt
        for p in (PROMPT_MORE, PROMPT):
            idx = text.rfind(p)
            if idx != -1:
                return idx + len(p)
        return len(text)

    def _current_input(self) -> str:
        """Return whatever the user has typed after the last prompt."""
        return self.toPlainText()[self._prompt_start_pos():]

    def _replace_input(self, new_text: str):
        """Replace the user's current input with new_text (used for history)."""
        cursor = self.textCursor()
        cursor.setPosition(self._prompt_start_pos())
        cursor.movePosition(QTextCursor.MoveOperation.End,
                            QTextCursor.MoveMode.KeepAnchor)
        cursor.insertText(new_text)
        self._move_to_end()

    # ───────────────────────────────────────────────────────────────────
    # Public API used by other widgets
    # ───────────────────────────────────────────────────────────────────

    def insert_command(self, cmd: str):
        """Paste a command string into the input area (from history panel etc.)."""
        self._move_to_end()
        self._replace_input(cmd)
        self.setFocus()

    def run_command(self, cmd: str):
        """Programmatically run a command as if the user typed it."""
        self._move_to_end()
        self._replace_input(cmd)
        self._execute_current_input()

    # ───────────────────────────────────────────────────────────────────
    # Command execution
    # ───────────────────────────────────────────────────────────────────

    def _execute_current_input(self):
        line = self._current_input().rstrip("\n")
        self._move_to_end()

        # Built-in console commands
        if line.strip().lower() in ("help()", "help"):
            self._show_help()
            self._write_prompt()
            return
        if line.strip().lower() in ("clear()", "clear"):
            self.clear()
            self._append_colored(BANNER, "#58a6ff")
            self._write_prompt()
            return

        # Track non-empty lines in history
        if line.strip():
            self._history.append(line)
            self._hist_idx = -1
            self._saved_line = ""

        # Execute through the interpreter
        output, error, _more = self.interpreter.push(line)

        # Show stdout output in white
        if output:
            self._append_colored("\n" + output.rstrip(), "#e6edf3")

        # Show errors in red
        if error:
            self._append_colored("\n" + error.rstrip(), "#f85149")

        # Emit signal so workspace refreshes
        self.command_executed.emit(line)

        self._write_prompt()

    # ───────────────────────────────────────────────────────────────────
    # Keyboard handling
    # ───────────────────────────────────────────────────────────────────

    def keyPressEvent(self, event: QKeyEvent):
        key = event.key()

        # For any printable key, snap cursor to the editable area first
        if key not in (Qt.Key.Key_Return, Qt.Key.Key_Enter,
                       Qt.Key.Key_Up, Qt.Key.Key_Down,
                       Qt.Key.Key_Backspace, Qt.Key.Key_Left,
                       Qt.Key.Key_Home):
            if self.textCursor().position() < self._prompt_start_pos():
                self._move_to_end()

        # ── Enter ──────────────────────────────────────────────────────
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self._execute_current_input()
            return

        # ── ↑  previous history ────────────────────────────────────────
        if key == Qt.Key.Key_Up:
            if not self._history:
                return
            if self._hist_idx == -1:
                self._saved_line = self._current_input()
                self._hist_idx = len(self._history) - 1
            elif self._hist_idx > 0:
                self._hist_idx -= 1
            self._replace_input(self._history[self._hist_idx])
            return

        # ── ↓  next history ────────────────────────────────────────────
        if key == Qt.Key.Key_Down:
            if self._hist_idx == -1:
                return
            if self._hist_idx < len(self._history) - 1:
                self._hist_idx += 1
                self._replace_input(self._history[self._hist_idx])
            else:
                self._hist_idx = -1
                self._replace_input(self._saved_line)
            return

        # ── Backspace  —  protect the prompt ──────────────────────────
        if key == Qt.Key.Key_Backspace:
            if self.textCursor().position() <= self._prompt_start_pos():
                return

        # ── Left / Home  —  don't go past the prompt ──────────────────
        if key == Qt.Key.Key_Left:
            if self.textCursor().position() <= self._prompt_start_pos():
                return

        if key == Qt.Key.Key_Home:
            cur = self.textCursor()
            cur.setPosition(self._prompt_start_pos())
            self.setTextCursor(cur)
            return

        # All other keys: default behaviour
        super().keyPressEvent(event)

    def mousePressEvent(self, event):
        # Allow clicking anywhere to read, typing snaps back via keyPressEvent
        super().mousePressEvent(event)

    # ───────────────────────────────────────────────────────────────────
    # Help text
    # ───────────────────────────────────────────────────────────────────

    def _show_help(self):
        help_text = """
┌────────────────────────────────────────────────────────────────────┐
│                     NeoLab Command Reference                       │
├─────────────────────┬──────────────────────────────────────────────┤
│  MATRICES           │                                              │
│  eye(n)             │  n×n identity matrix                         │
│  zeros(m,n)         │  m×n zero matrix                            │
│  ones(m,n)          │  m×n ones matrix                            │
│  A = array([[1,2],  │  define a 2×2 matrix                        │
│             [3,4]]) │                                              │
│  A @ B              │  matrix multiply                            │
│  inv(A)             │  matrix inverse                             │
│  det(A)             │  determinant                                │
│  eig(A)             │  eigenvalues and eigenvectors               │
│  solve(A, b)        │  solve A·x = b                              │
├─────────────────────┼──────────────────────────────────────────────┤
│  SIGNALS            │                                              │
│  t = linspace(0,1,1000)            │  time vector 0–1 s           │
│  x = sin(2*pi*50*t)                │  50 Hz sine wave             │
│  F = fft(x)                        │  Fast Fourier Transform      │
│  freqs = fftfreq(len(t), 1/1000)   │  frequency axis              │
├─────────────────────┼──────────────────────────────────────────────┤
│  PLOTTING           │  (use the Plot menu or toolbox buttons)      │
│  plot(t, x)         │  line plot                                  │
│  scatter(x, y)      │  scatter plot                               │
│  hist(data)         │  histogram                                  │
├─────────────────────┼──────────────────────────────────────────────┤
│  CONSOLE COMMANDS   │  clear()  ·  help()                         │
└─────────────────────┴──────────────────────────────────────────────┘"""
        self._append_colored(help_text, "#58a6ff")
