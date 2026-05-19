# ui/app.py
# ─────────────────────────────────────────────────────────────────────────────
# Main Application Window
#
# Layout (left to right):
#
#  ┌──────────────────────────────────────────────────────────────────┐
#  │  Menu Bar   (File · Toolboxes · Plot · Help)                    │
#  ├──────────────────┬───────────────────────────────────────────────┤
#  │                  │  Tabs:                                        │
#  │  Left Sidebar    │   [Console]  [Plot Window]                    │
#  │  ─────────────   │                                               │
#  │  • Workspace     │   ← The user works here                      │
#  │    Browser       │                                               │
#  │  ─────────────   │                                               │
#  │  • Command       │                                               │
#  │    History       │                                               │
#  │                  │                                               │
#  ├──────────────────┴───────────────────────────────────────────────┤
#  │  Status Bar                                                      │
#  └──────────────────────────────────────────────────────────────────┘
# ─────────────────────────────────────────────────────────────────────────────

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter,
    QTabWidget, QLabel, QListWidget, QGroupBox, QToolBar, QStatusBar,
    QMessageBox, QListWidgetItem
)
from PyQt6.QtGui   import QAction, QFont, QIcon, QColor
from PyQt6.QtCore  import Qt, pyqtSlot

from core.interpreter              import NeoLabInterpreter
from ui.widgets.console            import ConsoleWidget
from ui.widgets.workspace          import WorkspaceBrowser
from ui.widgets.plot_panel         import PlotPanel
from ui.widgets.signal_toolbox     import SignalToolbox
from ui.widgets.numerical_toolbox  import NumericalToolbox
from ui.widgets.linalg_toolbox     import LinAlgToolbox


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NeoLab  —  Scientific Computing Environment  v1.0")
        self.resize(1400, 860)

        # ── Create the interpreter (shared by all widgets) ───────────────
        self.interpreter = NeoLabInterpreter()

        # ── Create the main widgets ──────────────────────────────────────
        self.console   = ConsoleWidget(self.interpreter)
        self.workspace = WorkspaceBrowser(self.interpreter)
        self.plot      = PlotPanel()

        # Inject plot functions into the interpreter workspace
        self.plot.inject_into(self.interpreter)

        # ── Wire signals ─────────────────────────────────────────────────
        # Every time the user executes a command, refresh the workspace table
        self.console.command_executed.connect(self._on_command)

        # ── Build UI ─────────────────────────────────────────────────────
        self._build_menu()
        self._build_toolbar()
        self._build_central()
        self._build_statusbar()

    # ═══════════════════════════════════════════════════════════════════
    # Menu bar
    # ═══════════════════════════════════════════════════════════════════

    def _build_menu(self):
        mb = self.menuBar()

        # ── File ──────────────────────────────────────────────────────
        file_menu = mb.addMenu("  File  ")

        act_clear_ws = QAction("Clear Workspace", self)
        act_clear_ws.setShortcut("Ctrl+Shift+C")
        act_clear_ws.triggered.connect(self.workspace._clear_workspace)
        file_menu.addAction(act_clear_ws)

        act_clear_con = QAction("Clear Console", self)
        act_clear_con.setShortcut("Ctrl+L")
        act_clear_con.triggered.connect(
            lambda: self.console.run_command("clear()")
        )
        file_menu.addAction(act_clear_con)

        file_menu.addSeparator()

        act_quit = QAction("Exit  NeoLab", self)
        act_quit.setShortcut("Ctrl+Q")
        act_quit.triggered.connect(self.close)
        file_menu.addAction(act_quit)

        # ── Toolboxes ─────────────────────────────────────────────────
        tb_menu = mb.addMenu("  Toolboxes  ")

        act_signal = QAction("📊  Signal Processing Toolbox", self)
        act_signal.setShortcut("Ctrl+1")
        act_signal.triggered.connect(self._open_signal)
        tb_menu.addAction(act_signal)

        act_linalg = QAction("🔢  Linear Algebra Toolbox", self)
        act_linalg.setShortcut("Ctrl+2")
        act_linalg.triggered.connect(self._open_linalg)
        tb_menu.addAction(act_linalg)

        act_num = QAction("📐  Numerical Analysis Toolbox", self)
        act_num.setShortcut("Ctrl+3")
        act_num.triggered.connect(self._open_numerical)
        tb_menu.addAction(act_num)

        # ── Plot ──────────────────────────────────────────────────────
        plot_menu = mb.addMenu("  Plot  ")

        act_clf = QAction("Clear Plot", self)
        act_clf.triggered.connect(self.plot.clear_plot)
        plot_menu.addAction(act_clf)

        plot_menu.addSeparator()

        quick_plots = [
            ("Demo: Sine Wave",      "t=linspace(0,2*pi,500); plot(t, sin(t))"),
            ("Demo: Cos + Sin",      "t=linspace(0,4*pi,500); plot(t,sin(t)); plot(t,cos(t))"),
            ("Demo: 3D Surface",     "plot3d()"),
            ("Demo: Random Scatter", "scatter(randn(200), randn(200))"),
            ("Demo: Histogram",      "hist(randn(1000), bins=40)"),
        ]
        for label, cmd in quick_plots:
            act = QAction(label, self)
            act.triggered.connect(lambda checked, c=cmd: self.console.run_command(c))
            plot_menu.addAction(act)

        # ── Examples ──────────────────────────────────────────────────
        ex_menu = mb.addMenu("  Examples  ")

        examples = [
            ("Matrix Inverse",
             "A = array([[2,1],[5,3]])\ninv(A)"),
            ("FFT of Sine Wave",
             "fs=1000; t=linspace(0,1,fs,endpoint=False)\nx=sin(2*pi*50*t)+0.5*sin(2*pi*120*t)\nF=fft(x)\nfreqs=fftfreq(len(t),1/fs)\nstem(freqs[:len(freqs)//2], abs(F[:len(F)//2])*2/len(F))"),
            ("Eigenvalue Demo",
             "A = array([[4,2,1],[2,5,3],[1,3,6]])\nvals, vecs = eig(A)\nprint('Eigenvalues:', vals)"),
            ("ODE: Mass-Spring",
             "# Open the Numerical Analysis Toolbox (Ctrl+3)\n# and select 'Simple Harmonic Oscillator'"),
            ("Lorenz Attractor",
             "# Open the Numerical Analysis Toolbox (Ctrl+3)\n# and select 'Lorenz System (Chaos)'"),
            ("Signal Filtering",
             "# Open the Signal Processing Toolbox (Ctrl+1)\n# Tab: Filter Design → Butterworth Lowpass"),
        ]
        for label, cmd in examples:
            act = QAction(label, self)
            act.triggered.connect(lambda checked, c=cmd: self.console.run_command(c))
            ex_menu.addAction(act)

        # ── Help ──────────────────────────────────────────────────────
        help_menu = mb.addMenu("  Help  ")

        act_help = QAction("Command Reference", self)
        act_help.setShortcut("F1")
        act_help.triggered.connect(lambda: self.console.run_command("help()"))
        help_menu.addAction(act_help)

        act_about = QAction("About NeoLab", self)
        act_about.triggered.connect(self._about)
        help_menu.addAction(act_about)

    # ═══════════════════════════════════════════════════════════════════
    # Toolbar (quick-access buttons)
    # ═══════════════════════════════════════════════════════════════════

    def _build_toolbar(self):
        tb = QToolBar("Quick Access")
        tb.setMovable(False)
        self.addToolBar(tb)

        buttons = [
            ("📊  Signal Toolbox",    self._open_signal,    "Signal Processing Toolbox  (Ctrl+1)"),
            ("🔢  Linear Algebra",    self._open_linalg,    "Linear Algebra Toolbox  (Ctrl+2)"),
            ("📐  Numerical Analysis",self._open_numerical, "Numerical Analysis — ODE & Integration  (Ctrl+3)"),
            ("|",  None, None),   # separator
            ("📈  Demo: Sine",        lambda: self.console.run_command(
                "t=linspace(0,2*pi,500); plot(t,sin(t))"), "Plot a sine wave"),
            ("🌐  Demo: 3D Plot",     lambda: self.console.run_command("plot3d()"),
             "Demo 3D surface"),
            ("|",  None, None),
            ("🧹  Clear Console",     lambda: self.console.run_command("clear()"),
             "Clear the console  (Ctrl+L)"),
            ("🗑  Clear Workspace",   self.workspace._clear_workspace,
             "Delete all workspace variables  (Ctrl+Shift+C)"),
        ]

        for label, slot, tip in buttons:
            if label == "|":
                tb.addSeparator()
                continue
            act = QAction(label, self)
            if tip:
                act.setToolTip(tip)
            if slot:
                act.triggered.connect(slot)
            tb.addAction(act)

    # ═══════════════════════════════════════════════════════════════════
    # Central widget (sidebar + tabs)
    # ═══════════════════════════════════════════════════════════════════

    def _build_central(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(6, 6, 6, 6)
        root.setSpacing(6)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(splitter)

        # ── LEFT SIDEBAR ─────────────────────────────────────────────
        sidebar = self._build_sidebar()
        splitter.addWidget(sidebar)

        # ── RIGHT: TAB WIDGET ────────────────────────────────────────
        self.tabs = QTabWidget()

        # Tab 1: Console
        self.tabs.addTab(self.console, "  ⌨   Console  ")

        # Tab 2: Plot Window
        self.tabs.addTab(self.plot, "  📈  Plot Window  ")

        splitter.addWidget(self.tabs)
        splitter.setSizes([300, 1100])

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setFixedWidth(300)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # Header
        header = QLabel("   🔬  NeoLab")
        header.setStyleSheet("""
            background-color: #1f6feb;
            color: #ffffff;
            font-size: 13pt;
            font-weight: bold;
            padding: 10px 12px;
            border-radius: 6px;
        """)
        layout.addWidget(header)

        # ── Workspace browser (takes most of the space) ───────────────
        layout.addWidget(self.workspace, stretch=3)

        # ── Command History ───────────────────────────────────────────
        hist_grp = QGroupBox("  Command History")
        hist_layout = QVBoxLayout(hist_grp)
        hist_layout.setContentsMargins(4, 4, 4, 4)

        self.history_list = QListWidget()
        self.history_list.setStyleSheet("""
            QListWidget {
                background-color: #161b22;
                border: none;
                font-family: Consolas, monospace;
                font-size: 9pt;
            }
            QListWidget::item { padding: 2px 6px; color: #8b949e; }
            QListWidget::item:selected { background-color: #1f6feb; color: white; }
            QListWidget::item:hover { background-color: #21262d; color: #e6edf3; }
        """)
        # Double-click injects the command into the console
        self.history_list.itemDoubleClicked.connect(
            lambda item: self.console.insert_command(item.text())
        )
        hist_layout.addWidget(self.history_list)
        layout.addWidget(hist_grp, stretch=1)

        return sidebar

    # ═══════════════════════════════════════════════════════════════════
    # Status bar
    # ═══════════════════════════════════════════════════════════════════

    def _build_statusbar(self):
        sb = self.statusBar()
        self.status_left  = QLabel("  Ready  —  NeoLab v1.0")
        self.status_right = QLabel("Python · NumPy · SciPy · Matplotlib  ")
        sb.addWidget(self.status_left, stretch=1)
        sb.addPermanentWidget(self.status_right)

    # ═══════════════════════════════════════════════════════════════════
    # Slots
    # ═══════════════════════════════════════════════════════════════════

    @pyqtSlot(str)
    def _on_command(self, cmd: str):
        """Called after every command.  Refreshes workspace + history."""
        # Refresh workspace table
        self.workspace.refresh()

        # Add to history (skip blank, skip duplicates of last entry)
        cmd = cmd.strip()
        if cmd and (self.history_list.count() == 0 or
                    self.history_list.item(self.history_list.count()-1).text() != cmd):
            item = QListWidgetItem(cmd)
            item.setForeground(QColor("#8b949e"))
            self.history_list.addItem(item)
            self.history_list.scrollToBottom()

        # Update status bar
        n_vars = len(self.interpreter.get_user_variables())
        self.status_left.setText(
            f"  {n_vars} variable{'s' if n_vars != 1 else ''} in workspace"
        )

    # ═══════════════════════════════════════════════════════════════════
    # Toolbox launchers
    # ═══════════════════════════════════════════════════════════════════

    def _open_signal(self):
        dlg = SignalToolbox(self.interpreter, self)
        dlg.exec()
        self.workspace.refresh()

    def _open_linalg(self):
        dlg = LinAlgToolbox(self.interpreter, self)
        dlg.exec()
        self.workspace.refresh()

    def _open_numerical(self):
        dlg = NumericalToolbox(self.interpreter, self)
        dlg.exec()
        self.workspace.refresh()

    # ═══════════════════════════════════════════════════════════════════
    # About dialog
    # ═══════════════════════════════════════════════════════════════════

    def _about(self):
        QMessageBox.about(self, "About NeoLab",
            "<h2 style='color:#58a6ff'>NeoLab  v1.0</h2>"
            "<p><b>Scientific Computing Environment</b></p>"
            "<p>A MATLAB-inspired desktop application built on:</p>"
            "<ul>"
            "<li><b>Python</b> — core language</li>"
            "<li><b>NumPy</b> — array mathematics and linear algebra</li>"
            "<li><b>SciPy</b> — signal processing, ODE solvers, integration</li>"
            "<li><b>Matplotlib</b> — 2D and 3D data visualisation</li>"
            "<li><b>PyQt6</b> — desktop GUI framework</li>"
            "</ul>"
            "<p>Developed by: Dipti Mondal · Disha Ghosh · Gautam Gopal</p>"
            "<p>Guru Nanak Institute of Technology, 2026</p>"
        )
