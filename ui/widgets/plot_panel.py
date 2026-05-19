# ui/widgets/plot_panel.py
# ─────────────────────────────────────────────────────────────────────────────
# Plot Panel
#
# An embedded Matplotlib figure that lives inside the main window.
# Provides pre-defined functions (plot, scatter, hist, plot3d …) that are
# injected into the interpreter workspace so the user can type commands like:
#
#   >> t = linspace(0, 2*pi, 200)
#   >> plot(t, sin(t))
#   >> plot3d()       ← shows a demo 3D surface
#
# The NavigationToolbar below the canvas lets the user pan, zoom, and save.
# ─────────────────────────────────────────────────────────────────────────────

import numpy as np
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from PyQt6.QtCore    import Qt

from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg    as FigureCanvas,
    NavigationToolbar2QT as NavigationToolbar,
)
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d import Axes3D  # needed for 3D plots
import matplotlib
from ui.theme import MPL_STYLE, PLOT_COLORS

matplotlib.rcParams.update(MPL_STYLE)
matplotlib.rcParams["axes.prop_cycle"] = matplotlib.cycler(color=PLOT_COLORS)


class PlotPanel(QWidget):
    """
    The embedded matplotlib canvas widget.

    After construction, call inject_into(interpreter) so that  plot(),
    scatter(), etc. become available inside the command window.
    """

    def __init__(self):
        super().__init__()
        self._is_3d = False
        self._setup_ui()

    # ── UI construction ──────────────────────────────────────────────────

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        # Title bar
        title_row = QHBoxLayout()
        title = QLabel("  📈  Plot Window")
        title.setStyleSheet("font-weight: bold; font-size: 10pt; color: #58a6ff;")
        title_row.addWidget(title)
        title_row.addStretch()

        clear_btn = QPushButton("Clear Plot")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #21262d;
                color: #8b949e;
                border: 1px solid #30363d;
                border-radius: 4px;
                padding: 2px 10px;
                font-size: 9pt;
            }
            QPushButton:hover { color: #e6edf3; background-color: #30363d; }
        """)
        clear_btn.setFixedHeight(24)
        clear_btn.clicked.connect(self.clear_plot)
        title_row.addWidget(clear_btn)
        layout.addLayout(title_row)

        # Create the Matplotlib figure and canvas
        self.fig = Figure(tight_layout=True)
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setStyleSheet("background-color: #0d1117;")

        # Navigation toolbar (pan / zoom / save / home)
        self.toolbar = NavigationToolbar(self.canvas, self)
        self.toolbar.setStyleSheet("""
            QToolBar {
                background-color: #161b22;
                border: 1px solid #30363d;
                border-radius: 4px;
                spacing: 2px;
                padding: 2px;
            }
            QToolButton {
                background-color: transparent;
                color: #e6edf3;
                border: none;
                border-radius: 3px;
                padding: 3px;
            }
            QToolButton:hover { background-color: #21262d; }
            QToolButton:checked { background-color: #1f6feb; }
        """)

        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas, stretch=1)

        # Initial "empty" placeholder
        self._draw_placeholder()

    # ── Placeholder ───────────────────────────────────────────────────────

    def _draw_placeholder(self):
        self.fig.clear()
        self._is_3d = False
        ax = self.fig.add_subplot(111)
        ax.text(0.5, 0.5,
                "Use  plot(x, y)  in the console\n"
                "or open a Toolbox from the menu",
                ha="center", va="center", fontsize=11,
                color="#8b949e", transform=ax.transAxes, linespacing=2)
        ax.set_axis_off()
        self.canvas.draw()

    # ── Helper: style an axes ─────────────────────────────────────────────

    @staticmethod
    def _style(ax, title="", xlabel="", ylabel="", grid=True):
        if title:  ax.set_title(title)
        if xlabel: ax.set_xlabel(xlabel)
        if ylabel: ax.set_ylabel(ylabel)
        if grid:
            ax.grid(True, alpha=0.25, linestyle="--", linewidth=0.6)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color("#30363d")
        ax.spines["left"].set_color("#30363d")

    def _get_ax(self, projection=None):
        """Return a fresh axes, clearing the figure first."""
        self.fig.clear()
        if projection:
            ax = self.fig.add_subplot(111, projection=projection)
            self._is_3d = True
        else:
            ax = self.fig.add_subplot(111)
            self._is_3d = False
        return ax

    # ── Public plotting functions injected into the workspace ─────────────

    def plot(self, x, y=None, *args, label=None, title="", xlabel="x",
             ylabel="y", **kwargs):
        """2-D line plot.  Usage:  plot(x, y)  or  plot(y)"""
        ax = self._get_ax()
        if y is None:
            y, x = np.asarray(x), np.arange(len(x))
        kw = dict(linewidth=1.8)
        kw.update(kwargs)
        line = ax.plot(np.asarray(x), np.asarray(y), *args, **kw)
        if label:
            line[0].set_label(label)
            ax.legend()
        self._style(ax, title=title, xlabel=xlabel, ylabel=ylabel)
        self.canvas.draw()

    def scatter(self, x, y, c=None, s=30, title="", xlabel="x",
                ylabel="y", **kwargs):
        """Scatter plot.  Usage:  scatter(x, y)"""
        ax = self._get_ax()
        ax.scatter(np.asarray(x), np.asarray(y), c=c, s=s,
                   alpha=0.75, **kwargs)
        self._style(ax, title=title, xlabel=xlabel, ylabel=ylabel)
        self.canvas.draw()

    def stem(self, x, y=None, title="", xlabel="x", ylabel="y"):
        """Stem plot (discrete signals).  Usage:  stem(t, x)"""
        ax = self._get_ax()
        if y is None:
            y, x = np.asarray(x), np.arange(len(x))
        markerline, stemlines, baseline = ax.stem(
            np.asarray(x), np.asarray(y))
        markerline.set_color("#58a6ff")
        stemlines.set_color("#58a6ff")
        baseline.set_color("#30363d")
        self._style(ax, title=title, xlabel=xlabel, ylabel=ylabel)
        self.canvas.draw()

    def hist(self, data, bins=30, title="Histogram", xlabel="Value",
             ylabel="Count", **kwargs):
        """Histogram.  Usage:  hist(data)  or  hist(data, bins=50)"""
        ax = self._get_ax()
        ax.hist(np.asarray(data).flatten(), bins=bins,
                color="#58a6ff", alpha=0.8, edgecolor="#30363d", **kwargs)
        self._style(ax, title=title, xlabel=xlabel, ylabel=ylabel)
        self.canvas.draw()

    def bar(self, x, height, title="Bar Chart", xlabel="Category",
            ylabel="Value", **kwargs):
        """Bar chart.  Usage:  bar(['A','B','C'], [1,2,3])"""
        ax = self._get_ax()
        x_ = np.asarray(x) if not isinstance(x, (list,)) else x
        bars = ax.bar(x_, np.asarray(height), color="#58a6ff",
                      edgecolor="#30363d", alpha=0.85, **kwargs)
        self._style(ax, title=title, xlabel=xlabel, ylabel=ylabel)
        self.canvas.draw()

    def subplot_plot(self, rows: int, cols: int, plots: list):
        """
        Multi-subplot. plots is a list of dicts:
            {'x': ..., 'y': ..., 'title': ..., 'color': ...}
        Example:
            subplot_plot(2, 1, [{'x':t,'y':sin(t),'title':'sin'},
                                {'x':t,'y':cos(t),'title':'cos'}])
        """
        self.fig.clear()
        self._is_3d = False
        for i, p in enumerate(plots, 1):
            ax = self.fig.add_subplot(rows, cols, i)
            color = p.get("color", PLOT_COLORS[i % len(PLOT_COLORS)])
            ax.plot(np.asarray(p["x"]), np.asarray(p["y"]),
                    color=color, linewidth=1.8)
            self._style(ax,
                        title=p.get("title", ""),
                        xlabel=p.get("xlabel", "x"),
                        ylabel=p.get("ylabel", "y"))
        self.fig.tight_layout()
        self.canvas.draw()

    def plot3d(self, X=None, Y=None, Z=None, title="3D Surface"):
        """
        3D surface plot.
        Called with no arguments → shows a demo surface.
        Usage:  plot3d(X, Y, Z)  where X,Y,Z are 2-D arrays from meshgrid.
        """
        self.fig.clear()
        self._is_3d = True
        ax = self.fig.add_subplot(111, projection="3d")
        ax.set_facecolor("#161b22")
        self.fig.patch.set_facecolor("#0d1117")

        if X is None or Y is None or Z is None:
            # Default demo: sinc surface
            x = np.linspace(-5, 5, 60)
            y = np.linspace(-5, 5, 60)
            X, Y = np.meshgrid(x, y)
            R = np.sqrt(X**2 + Y**2) + 1e-9
            Z = np.sin(R) / R

        surf = ax.plot_surface(
            np.asarray(X), np.asarray(Y), np.asarray(Z),
            cmap="plasma", edgecolor="none", alpha=0.9
        )
        self.fig.colorbar(surf, ax=ax, shrink=0.5, aspect=10,
                          label="Z value")
        ax.set_title(title, color="#e6edf3")
        ax.set_xlabel("X", color="#8b949e")
        ax.set_ylabel("Y", color="#8b949e")
        ax.set_zlabel("Z", color="#8b949e")
        ax.tick_params(colors="#8b949e")
        self.canvas.draw()

    def clear_plot(self):
        """Clear the canvas back to placeholder."""
        self._draw_placeholder()

    # ── Inject into interpreter workspace ────────────────────────────────

    def inject_into(self, interpreter):
        """
        Adds  plot, scatter, hist, stem, bar, subplot_plot, plot3d
        into the interpreter workspace so the user can call them directly
        from the command window.
        """
        funcs = {
            "plot":          self.plot,
            "scatter":       self.scatter,
            "stem":          self.stem,
            "hist":          self.hist,
            "bar":           self.bar,
            "subplot_plot":  self.subplot_plot,
            "plot3d":        self.plot3d,
            "clf":           self.clear_plot,
        }
        for name, fn in funcs.items():
            interpreter.inject(name, fn)
            interpreter._builtin_keys.add(name)   # hide from workspace table
