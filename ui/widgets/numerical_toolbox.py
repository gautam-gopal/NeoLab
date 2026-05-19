# ui/widgets/numerical_toolbox.py
# ─────────────────────────────────────────────────────────────────────────────
# Numerical Analysis Toolbox Dialog
#
# Tab 1 — ODE Solver (solve_ivp  ≈  MATLAB's ode45)
#   • Choose from preset ODEs or enter your own
#   • Set initial conditions and time span
#   • Select solver: RK45, RK23, DOP853, BDF, Radau
#   • Press Solve → see phase portrait + time-domain solution
#
# Tab 2 — Numerical Integration (quad  ≈  MATLAB's integral)
#   • Enter a function f(x)
#   • Set integration limits a, b
#   • Press Integrate → shows area under the curve + result
# ─────────────────────────────────────────────────────────────────────────────

import numpy as np
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QGroupBox, QLabel, QPushButton, QComboBox, QDoubleSpinBox,
    QSpinBox, QLineEdit, QGridLayout, QSizePolicy, QFrame,
    QTextEdit, QPlainTextEdit
)
from PyQt6.QtCore import Qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib
from ui.theme import MPL_STYLE

matplotlib.rcParams.update(MPL_STYLE)

try:
    from scipy.integrate import solve_ivp, quad
    SCIPY_OK = True
except ImportError:
    SCIPY_OK = False


def _ax_style(ax, title="", xlabel="", ylabel=""):
    ax.set_title(title, pad=6)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.25, linestyle="--", linewidth=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color("#30363d")
    ax.spines["left"].set_color("#30363d")


# ── Preset ODEs ───────────────────────────────────────────────────────────────

ODE_PRESETS = {
    "Simple Harmonic Oscillator (mass-spring)": {
        "code": "def f(t, y):\n    return [y[1], -y[0]]",
        "y0":   "1.0, 0.0",
        "t_span": "0, 20",
        "desc": "d²x/dt² = -x   (undamped oscillator)\ny[0]=position, y[1]=velocity"
    },
    "Damped Oscillator": {
        "code": "def f(t, y):\n    zeta = 0.2   # damping ratio\n    return [y[1], -2*zeta*y[0] - y[0]]",
        "y0":   "2.0, 0.0",
        "t_span": "0, 30",
        "desc": "d²x/dt² = -2ζω₀ẋ - ω₀²x   (ζ=0.2)"
    },
    "Logistic Growth": {
        "code": "def f(t, y):\n    r, K = 1.0, 10.0\n    return [r * y[0] * (1 - y[0]/K)]",
        "y0":   "0.5",
        "t_span": "0, 15",
        "desc": "dy/dt = r·y·(1 - y/K)\nr=growth rate, K=carrying capacity"
    },
    "Van der Pol Oscillator": {
        "code": "def f(t, y):\n    mu = 1.0\n    return [y[1], mu*(1 - y[0]**2)*y[1] - y[0]]",
        "y0":   "2.0, 0.0",
        "t_span": "0, 30",
        "desc": "Non-linear oscillator with limit cycle\nmu=1.0 (nonlinearity parameter)"
    },
    "Lorenz System (Chaos)": {
        "code": "def f(t, y):\n    s,r,b = 10, 28, 8/3\n    return [s*(y[1]-y[0]), y[0]*(r-y[2])-y[1], y[0]*y[1]-b*y[2]]",
        "y0":   "1.0, 0.0, 0.0",
        "t_span": "0, 40",
        "desc": "The famous chaotic Lorenz attractor\nσ=10, ρ=28, β=8/3"
    },
    "RC Circuit (1st Order)": {
        "code": "def f(t, y):\n    R, C, V_in = 1000, 1e-3, 5.0\n    return [(V_in - y[0]) / (R*C)]",
        "y0":   "0.0",
        "t_span": "0, 10",
        "desc": "dV_c/dt = (V_in - V_c)/(RC)\nR=1kΩ, C=1mF, V_in=5V"
    },
    "Custom (edit the code box)": {
        "code": "def f(t, y):\n    # y is a list of state variables\n    # return a list of derivatives\n    return [-y[0]]",
        "y0":   "1.0",
        "t_span": "0, 10",
        "desc": "Write your own ODE."
    },
}

INTEGRATION_PRESETS = {
    "sin(x)  from 0 to π": ("np.sin(x)", "0", "3.14159", "≈ 2.0"),
    "x²  from 0 to 1":     ("x**2",      "0", "1",       "= 1/3 ≈ 0.3333"),
    "e^(-x²)  from 0 to ∞": ("np.exp(-x**2)", "0", "100", "≈ √π/2 ≈ 0.8862"),
    "1/x  from 1 to e":     ("1/x",       "1", "2.71828", "= 1.0"),
    "sin(x)/x  (sinc)":     ("np.sinc(x/np.pi)", "0", "20", "≈ π/2"),
    "Custom":               ("",          "",  "",         ""),
}


class NumericalToolbox(QDialog):
    def __init__(self, interpreter, parent=None):
        super().__init__(parent)
        self.interp = interpreter
        self.setWindowTitle("Numerical Analysis Toolbox")
        self.resize(1050, 640)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        tabs = QTabWidget()
        tabs.addTab(self._ode_tab(),     "📐  ODE Solver  (solve_ivp / ode45)")
        tabs.addTab(self._integ_tab(),   "∫   Numerical Integration  (quad)")
        root.addWidget(tabs)

    def _split(self, ctrl, canvas):
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0); h.setSpacing(8)
        h.addWidget(ctrl)
        h.addWidget(canvas, stretch=1)
        return w

    def _make_canvas(self):
        fig = Figure(tight_layout=True)
        c = FigureCanvas(fig)
        c.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        return fig, c

    def _placeholder(self, fig, canvas, msg="Press the button to compute."):
        fig.clear()
        ax = fig.add_subplot(111)
        ax.text(0.5, 0.5, msg, ha="center", va="center",
                fontsize=11, color="#8b949e", transform=ax.transAxes)
        ax.set_axis_off()
        canvas.draw()

    # ════════════════════════════════════════════════════════════════════
    # TAB 1 — ODE Solver
    # ════════════════════════════════════════════════════════════════════

    def _ode_tab(self):
        ctrl = QFrame()
        ctrl.setFixedWidth(310)
        ctrl.setStyleSheet("QFrame { border: none; }")
        cl = QVBoxLayout(ctrl)
        cl.setContentsMargins(0, 0, 0, 0); cl.setSpacing(8)

        # Preset selector
        preset_grp = QGroupBox("Preset ODEs")
        pg = QGridLayout(preset_grp)
        self.ode_preset = QComboBox()
        self.ode_preset.addItems(list(ODE_PRESETS.keys()))
        self.ode_preset.currentTextChanged.connect(self._load_ode_preset)
        pg.addWidget(self.ode_preset, 0, 0)

        self.ode_desc = QLabel("")
        self.ode_desc.setWordWrap(True)
        self.ode_desc.setStyleSheet("color:#8b949e; font-size:8pt; padding:4px;")
        pg.addWidget(self.ode_desc, 1, 0)
        cl.addWidget(preset_grp)

        # Code editor
        code_grp = QGroupBox("ODE Definition  f(t, y)")
        cg = QVBoxLayout(code_grp)
        self.ode_code = QPlainTextEdit()
        self.ode_code.setFixedHeight(100)
        self.ode_code.setFont(__import__("PyQt6.QtGui", fromlist=["QFont"]).QFont("Consolas", 9))
        self.ode_code.setStyleSheet("""
            QPlainTextEdit {
                background-color: #161b22;
                color: #e6edf3;
                border: 1px solid #30363d;
                font-family: Consolas, monospace;
                font-size: 9pt;
                padding: 6px;
            }
        """)
        cg.addWidget(self.ode_code)
        cl.addWidget(code_grp)

        # Parameters
        param_grp = QGroupBox("Solver Parameters")
        pp = QGridLayout(param_grp)

        pp.addWidget(QLabel("Initial conditions y0\n(comma-separated):"), 0, 0)
        self.ode_y0 = QLineEdit("1.0, 0.0")
        pp.addWidget(self.ode_y0, 0, 1)

        pp.addWidget(QLabel("Time span (t_start, t_end):"), 1, 0)
        self.ode_tspan = QLineEdit("0, 20")
        pp.addWidget(self.ode_tspan, 1, 1)

        pp.addWidget(QLabel("Solver method:"), 2, 0)
        self.ode_method = QComboBox()
        self.ode_method.addItems(["RK45", "RK23", "DOP853", "BDF", "Radau"])
        pp.addWidget(self.ode_method, 2, 1)

        pp.addWidget(QLabel("Save result as:"), 3, 0)
        self.ode_outvar = QLineEdit("ode_sol")
        pp.addWidget(self.ode_outvar, 3, 1)

        cl.addWidget(param_grp)

        solve_btn = QPushButton("▶  Solve ODE")
        solve_btn.clicked.connect(self._solve_ode)
        cl.addWidget(solve_btn)

        self.ode_result_label = QLabel("")
        self.ode_result_label.setWordWrap(True)
        self.ode_result_label.setStyleSheet("""
            background:#161b22; border:1px solid #30363d; border-radius:4px;
            padding:6px; color:#3fb950; font-size:9pt; font-family:Consolas;
        """)
        cl.addWidget(self.ode_result_label)
        cl.addStretch()

        self.ode_fig, self.ode_canvas = self._make_canvas()
        self._placeholder(self.ode_fig, self.ode_canvas,
                          "Select a preset and click  ▶ Solve ODE")

        # Load first preset
        self._load_ode_preset(self.ode_preset.currentText())

        return self._split(ctrl, self.ode_canvas)

    def _load_ode_preset(self, name: str):
        p = ODE_PRESETS.get(name, {})
        self.ode_code.setPlainText(p.get("code", ""))
        self.ode_y0.setText(p.get("y0", "1.0"))
        self.ode_tspan.setText(p.get("t_span", "0, 10"))
        self.ode_desc.setText(p.get("desc", ""))

    def _solve_ode(self):
        if not SCIPY_OK:
            self.ode_result_label.setText("SciPy not installed.")
            return

        # Parse y0
        try:
            y0 = [float(x.strip()) for x in self.ode_y0.text().split(",")]
        except ValueError:
            self.ode_result_label.setText("⚠ Invalid initial conditions.")
            return

        # Parse t_span
        try:
            parts = self.ode_tspan.text().split(",")
            t_span = (float(parts[0].strip()), float(parts[1].strip()))
        except Exception:
            self.ode_result_label.setText("⚠ Invalid time span.")
            return

        # Compile the ODE function
        code_str = self.ode_code.toPlainText()
        local_ns: dict = {"np": np}
        try:
            exec(code_str, {"np": np, "__builtins__": __builtins__}, local_ns)
            f_func = local_ns.get("f")
            if f_func is None:
                self.ode_result_label.setText("⚠ Function 'f' not found in code.")
                return
        except Exception as ex:
            self.ode_result_label.setText(f"⚠ Code error:\n{ex}")
            return

        # Solve
        method = self.ode_method.currentText()
        try:
            t_eval = np.linspace(t_span[0], t_span[1], 2000)
            sol = solve_ivp(f_func, t_span, y0, method=method,
                            t_eval=t_eval, dense_output=True)
        except Exception as ex:
            self.ode_result_label.setText(f"⚠ Solver error:\n{ex}")
            return

        # Save to workspace
        out = self.ode_outvar.text().strip() or "ode_sol"
        self.interp.inject(out + "_t", sol.t)
        self.interp.inject(out + "_y", sol.y)

        n_states = sol.y.shape[0]
        self.ode_result_label.setText(
            f"✓ Solved  ({sol.message})\n"
            f"States: {n_states}   Points: {len(sol.t)}\n"
            f"Saved:  {out}_t  and  {out}_y"
        )

        # Plot
        self.ode_fig.clear()
        colors = ["#58a6ff", "#3fb950", "#f85149", "#d29922", "#8957e5"]

        if n_states == 1:
            ax = self.ode_fig.add_subplot(111)
            ax.plot(sol.t, sol.y[0], color=colors[0], linewidth=1.8)
            ax.fill_between(sol.t, 0, sol.y[0], alpha=0.08, color=colors[0])
            _ax_style(ax, "ODE Solution  y(t)", "Time (t)", "y(t)")

        elif n_states == 2:
            ax1 = self.ode_fig.add_subplot(211)
            ax2 = self.ode_fig.add_subplot(212)

            ax1.plot(sol.t, sol.y[0], color=colors[0], linewidth=1.8, label="y₀")
            ax1.plot(sol.t, sol.y[1], color=colors[1], linewidth=1.8, label="y₁")
            ax1.legend()
            _ax_style(ax1, "Time Domain Solution", "Time (t)", "State")

            # Phase portrait
            ax2.plot(sol.y[0], sol.y[1], color=colors[2], linewidth=1.2)
            ax2.plot(sol.y[0][0], sol.y[1][0], "o", color=colors[3],
                     ms=8, label="Start", zorder=5)
            ax2.legend()
            _ax_style(ax2, "Phase Portrait  (y₁ vs y₀)", "y₀", "y₁")

        elif n_states == 3:
            # 3D Lorenz-style
            ax = self.ode_fig.add_subplot(111, projection="3d")
            ax.set_facecolor("#161b22")
            self.ode_fig.patch.set_facecolor("#0d1117")
            ax.plot(sol.y[0], sol.y[1], sol.y[2],
                    color=colors[0], linewidth=0.7, alpha=0.85)
            ax.set_title("3D Phase Portrait", color="#e6edf3")
            ax.set_xlabel("y₀", color="#8b949e")
            ax.set_ylabel("y₁", color="#8b949e")
            ax.set_zlabel("y₂", color="#8b949e")
            ax.tick_params(colors="#8b949e")
        else:
            ax = self.ode_fig.add_subplot(111)
            for i in range(n_states):
                ax.plot(sol.t, sol.y[i],
                        color=colors[i % len(colors)],
                        linewidth=1.5, label=f"y{i}")
            ax.legend()
            _ax_style(ax, "ODE Solution", "Time (t)", "State")

        self.ode_canvas.draw()

    # ════════════════════════════════════════════════════════════════════
    # TAB 2 — Numerical Integration
    # ════════════════════════════════════════════════════════════════════

    def _integ_tab(self):
        ctrl = QFrame()
        ctrl.setFixedWidth(310)
        ctrl.setStyleSheet("QFrame { border: none; }")
        cl = QVBoxLayout(ctrl)
        cl.setContentsMargins(0, 0, 0, 0); cl.setSpacing(8)

        preset_grp = QGroupBox("Preset Functions")
        pg = QVBoxLayout(preset_grp)
        self.integ_preset = QComboBox()
        self.integ_preset.addItems(list(INTEGRATION_PRESETS.keys()))
        self.integ_preset.currentTextChanged.connect(self._load_integ_preset)
        pg.addWidget(self.integ_preset)
        cl.addWidget(preset_grp)

        param_grp = QGroupBox("Integration Parameters")
        pp = QGridLayout(param_grp)

        pp.addWidget(QLabel("f(x) ="), 0, 0)
        self.integ_expr = QLineEdit("np.sin(x)")
        pp.addWidget(self.integ_expr, 0, 1)

        pp.addWidget(QLabel("Lower limit  a:"), 1, 0)
        self.integ_a = QLineEdit("0")
        pp.addWidget(self.integ_a, 1, 1)

        pp.addWidget(QLabel("Upper limit  b:"), 2, 0)
        self.integ_b = QLineEdit("3.14159")
        pp.addWidget(self.integ_b, 2, 1)

        cl.addWidget(param_grp)

        integ_btn = QPushButton("∫  Compute Integral")
        integ_btn.clicked.connect(self._compute_integral)
        cl.addWidget(integ_btn)

        self.integ_result = QTextEdit()
        self.integ_result.setReadOnly(True)
        self.integ_result.setMaximumHeight(120)
        self.integ_result.setStyleSheet("""
            QTextEdit {
                background:#161b22; border:1px solid #30363d;
                color:#3fb950; font-family:Consolas; font-size:10pt; padding:8px;
            }
        """)
        cl.addWidget(self.integ_result)
        cl.addStretch()

        self.integ_fig, self.integ_canvas = self._make_canvas()
        self._placeholder(self.integ_fig, self.integ_canvas,
                          "Enter f(x) and limits, then click  ∫ Compute")

        self._load_integ_preset(self.integ_preset.currentText())
        return self._split(ctrl, self.integ_canvas)

    def _load_integ_preset(self, name):
        p = INTEGRATION_PRESETS.get(name, ("", "", "", ""))
        self.integ_expr.setText(p[0])
        self.integ_a.setText(p[1])
        self.integ_b.setText(p[2])

    def _compute_integral(self):
        if not SCIPY_OK:
            self.integ_result.setPlainText("SciPy not installed.")
            return

        expr = self.integ_expr.text().strip()
        try:
            a = float(self.integ_a.text().strip())
            b = float(self.integ_b.text().strip())
        except ValueError:
            self.integ_result.setPlainText("⚠ Invalid limits.")
            return

        try:
            def f(x):
                return eval(expr, {"np": np, "x": x, "__builtins__": __builtins__})
            result, error = quad(f, a, b)
        except Exception as ex:
            self.integ_result.setPlainText(f"⚠ Error:\n{ex}")
            return

        self.integ_result.setPlainText(
            f"∫ f(x) dx  from  {a}  to  {b}\n\n"
            f"  Result  =  {result:.10f}\n"
            f"  Est. error  ≈  {error:.2e}"
        )

        # Plot the function with shaded area
        x_plot = np.linspace(min(a, b), max(a, b), 600)
        try:
            y_plot = np.array([f(xi) for xi in x_plot])
        except Exception:
            return

        x_shade = np.linspace(a, b, 600)
        y_shade = np.array([f(xi) for xi in x_shade])

        self.integ_fig.clear()
        ax = self.integ_fig.add_subplot(111)

        # Wider context
        margin = abs(b - a) * 0.3
        x_wide = np.linspace(a - margin, b + margin, 800)
        try:
            y_wide = np.array([f(xi) for xi in x_wide])
            ax.plot(x_wide, y_wide, color="#58a6ff", linewidth=2, label="f(x)")
        except Exception:
            ax.plot(x_plot, y_plot, color="#58a6ff", linewidth=2, label="f(x)")

        ax.fill_between(x_shade, 0, y_shade, alpha=0.3, color="#3fb950",
                        label=f"∫ = {result:.6f}")
        ax.axhline(0, color="#30363d", linewidth=0.8)
        ax.axvline(a, color="#d29922", linestyle="--", linewidth=1.2, alpha=0.8)
        ax.axvline(b, color="#d29922", linestyle="--", linewidth=1.2, alpha=0.8)
        ax.legend()
        _ax_style(ax, f"∫ f(x) dx  from  {a:.4g}  to  {b:.4g}",
                  "x", "f(x)")
        self.integ_canvas.draw()
