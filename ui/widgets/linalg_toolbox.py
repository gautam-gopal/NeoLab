# ui/widgets/linalg_toolbox.py
# ─────────────────────────────────────────────────────────────────────────────
# Linear Algebra Toolbox Dialog
#
# Tab 1 — Matrix Operations
#   • Paste a matrix A (and optionally B)
#   • Click any operation: Inverse, Determinant, Eigenvalues, SVD, Rank,
#     Transpose, LU decomposition, QR decomposition, Solve Ax=b
#   • Results shown in the output panel
#
# Tab 2 — Matrix Visualiser
#   • Heatmap of any matrix in the workspace
#   • Eigenvalue plot on the complex plane
# ─────────────────────────────────────────────────────────────────────────────

import numpy as np
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QGroupBox, QLabel, QPushButton, QComboBox, QGridLayout,
    QSizePolicy, QFrame, QTextEdit, QPlainTextEdit, QLineEdit,
    QSplitter
)
from PyQt6.QtGui  import QFont, QColor
from PyQt6.QtCore import Qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib
from ui.theme import MPL_STYLE

matplotlib.rcParams.update(MPL_STYLE)

try:
    import scipy.linalg as sp_linalg
    SCIPY_OK = True
except ImportError:
    SCIPY_OK = False

# ── Matrix parsing ─────────────────────────────────────────────────────────────

def _parse_matrix(text: str) -> np.ndarray:
    """
    Parse a matrix from a text box.
    Rows are separated by newlines, elements by spaces or commas.
    Example:
        1 2 3
        4 5 6
        7 8 9
    """
    rows = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        # Accept comma or space separated
        elements = [float(x.strip()) for x in line.replace(",", " ").split()
                    if x.strip()]
        rows.append(elements)
    return np.array(rows)


def _fmt(val) -> str:
    """Format a numpy value for display."""
    if isinstance(val, np.ndarray):
        return np.array2string(val, precision=6, suppress_small=True,
                               separator="  ", prefix="  ")
    return str(val)


# ── Preset matrices ────────────────────────────────────────────────────────────

PRESETS = {
    "2×2 Identity":       "1 0\n0 1",
    "3×3 Identity":       "1 0 0\n0 1 0\n0 0 1",
    "Hilbert 3×3":        "1.0000 0.5000 0.3333\n0.5000 0.3333 0.2500\n0.3333 0.2500 0.2000",
    "Rotation 45°":       "0.7071 -0.7071\n0.7071  0.7071",
    "Symmetric 3×3":      "4 2 1\n2 5 3\n1 3 6",
    "Vandermonde 3×3":    "1 1 1\n1 2 4\n1 3 9",
    "Singular (no inv.)": "1 2 3\n4 5 6\n7 8 9",
    "Diagonal":           "3 0 0\n0 7 0\n0 0 2",
}

PRESETS_B = {
    "Column vector [1,2,3]": "1\n2\n3",
    "Column vector [4,5,6]": "4\n5\n6",
    "Column vector [1,1,1]": "1\n1\n1",
    "2×2 matrix":            "1 2\n3 4",
    "Custom":                "",
}


# ── Main Dialog ────────────────────────────────────────────────────────────────

class LinAlgToolbox(QDialog):
    def __init__(self, interpreter, parent=None):
        super().__init__(parent)
        self.interp = interpreter
        self.setWindowTitle("Linear Algebra Toolbox")
        self.resize(1100, 680)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        tabs = QTabWidget()
        tabs.addTab(self._ops_tab(),  "🔢  Matrix Operations")
        tabs.addTab(self._viz_tab(),  "📊  Matrix Visualiser")
        root.addWidget(tabs)

    # ════════════════════════════════════════════════════════════════════
    # TAB 1 — Matrix Operations
    # ════════════════════════════════════════════════════════════════════

    def _ops_tab(self) -> QWidget:
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # ── Left: matrix inputs ──────────────────────────────────────────
        left = QWidget()
        left.setFixedWidth(380)
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0); ll.setSpacing(8)

        # Matrix A
        grp_a = QGroupBox("Matrix  A")
        ga = QVBoxLayout(grp_a)

        row_a = QHBoxLayout()
        lbl_pa = QLabel("Preset:")
        self.preset_a = QComboBox()
        self.preset_a.addItems(["Custom"] + list(PRESETS.keys()))
        self.preset_a.currentTextChanged.connect(
            lambda t: self.mat_a.setPlainText(PRESETS.get(t, ""))
        )
        row_a.addWidget(lbl_pa); row_a.addWidget(self.preset_a)
        ga.addLayout(row_a)

        self.mat_a = QPlainTextEdit("4 2 1\n2 5 3\n1 3 6")
        self.mat_a.setFont(QFont("Consolas", 10))
        self.mat_a.setFixedHeight(110)
        self.mat_a.setStyleSheet("""
            QPlainTextEdit {
                background:#161b22; color:#e6edf3;
                border:1px solid #30363d; border-radius:4px;
                font-family:Consolas; font-size:10pt; padding:6px;
            }
        """)
        self.mat_a.setPlaceholderText("Enter rows on separate lines:\n1 2 3\n4 5 6\n7 8 9")
        ga.addWidget(self.mat_a)
        ll.addWidget(grp_a)

        # Matrix B (for multiply / solve)
        grp_b = QGroupBox("Matrix / Vector  B  (for multiply and Solve)")
        gb = QVBoxLayout(grp_b)

        row_b = QHBoxLayout()
        self.preset_b = QComboBox()
        self.preset_b.addItems(list(PRESETS_B.keys()))
        self.preset_b.currentTextChanged.connect(
            lambda t: self.mat_b.setPlainText(PRESETS_B.get(t, ""))
        )
        row_b.addWidget(QLabel("Preset:")); row_b.addWidget(self.preset_b)
        gb.addLayout(row_b)

        self.mat_b = QPlainTextEdit("1\n2\n3")
        self.mat_b.setFont(QFont("Consolas", 10))
        self.mat_b.setFixedHeight(90)
        self.mat_b.setStyleSheet(self.mat_a.styleSheet())
        gb.addWidget(self.mat_b)
        ll.addWidget(grp_b)

        # Operation buttons
        ops_grp = QGroupBox("Operations")
        og = QGridLayout(ops_grp)

        ops = [
            ("Determinant",         self._op_det,    "",         0, 0),
            ("Inverse  (A⁻¹)",      self._op_inv,    "",         0, 1),
            ("Eigenvalues",         self._op_eig,    "blue",     1, 0),
            ("SVD",                 self._op_svd,    "blue",     1, 1),
            ("Rank",                self._op_rank,   "",         2, 0),
            ("Transpose  (Aᵀ)",     self._op_trans,  "",         2, 1),
            ("LU Decomposition",    self._op_lu,     "purple",   3, 0),
            ("QR Decomposition",    self._op_qr,     "purple",   3, 1),
            ("A × B  (Multiply)",   self._op_mul,    "orange",   4, 0),
            ("Solve  Ax = B",       self._op_solve,  "orange",   4, 1),
            ("Matrix Power  A²",    self._op_power,  "",         5, 0),
            ("Condition Number",    self._op_cond,   "",         5, 1),
        ]

        for text, slot, style, row, col in ops:
            btn = QPushButton(text)
            btn.clicked.connect(slot)
            if style == "blue":
                btn.setStyleSheet("""
                    QPushButton { background-color:#1f6feb; color:white; border:none;
                                  padding:6px; border-radius:6px; font-weight:bold; }
                    QPushButton:hover { background-color:#388bfd; }
                """)
            elif style == "purple":
                btn.setStyleSheet("""
                    QPushButton { background-color:#6e40c9; color:white; border:none;
                                  padding:6px; border-radius:6px; font-weight:bold; }
                    QPushButton:hover { background-color:#8957e5; }
                """)
            elif style == "orange":
                btn.setStyleSheet("""
                    QPushButton { background-color:#9e6a03; color:white; border:none;
                                  padding:6px; border-radius:6px; font-weight:bold; }
                    QPushButton:hover { background-color:#d29922; }
                """)
            og.addWidget(btn, row, col)

        ll.addWidget(ops_grp)

        # Save result control
        save_row = QHBoxLayout()
        save_row.addWidget(QLabel("Save result as:"))
        self.save_var = QLineEdit("result")
        save_row.addWidget(self.save_var)
        save_btn = QPushButton("Save to Workspace")
        save_btn.setStyleSheet("""
            QPushButton { background-color:#21262d; color:#e6edf3; border:1px solid #30363d;
                          border-radius:4px; padding:4px 10px; font-size:9pt; }
            QPushButton:hover { background-color:#30363d; }
        """)
        save_btn.clicked.connect(self._save_result)
        save_row.addWidget(save_btn)
        ll.addLayout(save_row)
        splitter.addWidget(left)

        # ── Right: output ────────────────────────────────────────────────
        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)

        rl.addWidget(QLabel("  Result:"))
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 10))
        self.output.setStyleSheet("""
            QTextEdit {
                background-color: #161b22;
                color: #3fb950;
                border: 1px solid #30363d;
                border-radius: 4px;
                padding: 10px;
                font-family: Consolas, monospace;
                font-size: 10pt;
            }
        """)
        self.output.setPlaceholderText("Results will appear here...")
        rl.addWidget(self.output, stretch=1)

        splitter.addWidget(right)
        splitter.setSizes([380, 700])

        w = QWidget()
        QVBoxLayout(w).addWidget(splitter)
        return w

    # ── Operation helpers ─────────────────────────────────────────────────

    def _get_A(self):
        try:
            return _parse_matrix(self.mat_a.toPlainText())
        except Exception as ex:
            self._show(f"⚠ Error parsing Matrix A:\n{ex}")
            return None

    def _get_B(self):
        try:
            return _parse_matrix(self.mat_b.toPlainText())
        except Exception as ex:
            self._show(f"⚠ Error parsing Matrix B:\n{ex}")
            return None

    def _show(self, text: str, color: str = "#3fb950"):
        self.output.setStyleSheet(f"""
            QTextEdit {{
                background-color: #161b22; color: {color};
                border: 1px solid #30363d; border-radius: 4px;
                padding: 10px; font-family: Consolas; font-size: 10pt;
            }}
        """)
        self.output.setPlainText(text)
        self._last_result = None

    def _show_result(self, title: str, result):
        self._last_result = result
        if isinstance(result, tuple):
            parts = [f"{title}\n{'─'*50}"]
            labels = ["Component 1", "Component 2", "Component 3"]
            if title.startswith("Eigenvalue"):
                labels = ["Eigenvalues  λ", "Eigenvectors  V"]
            elif title.startswith("LU"):
                labels = ["P  (Permutation)", "L  (Lower triangular)", "U  (Upper triangular)"]
            elif title.startswith("QR"):
                labels = ["Q  (Orthogonal)", "R  (Upper triangular)"]
            elif title.startswith("SVD"):
                labels = ["U", "Σ  (singular values)", "Vᵀ"]
            for lbl, val in zip(labels, result):
                parts.append(f"\n{lbl}:\n{_fmt(val)}")
            self.output.setPlainText("\n".join(parts))
        else:
            self.output.setPlainText(f"{title}\n{'─'*50}\n\n{_fmt(result)}")
        self.output.setStyleSheet("""
            QTextEdit {
                background-color: #161b22; color: #3fb950;
                border: 1px solid #30363d; border-radius: 4px;
                padding: 10px; font-family: Consolas; font-size: 10pt;
            }
        """)

    def _save_result(self):
        if not hasattr(self, "_last_result") or self._last_result is None:
            return
        name = self.save_var.text().strip() or "result"
        self.interp.inject(name, self._last_result)
        self._show(f"✓ Saved as  '{name}'  in workspace", "#58a6ff")

    # ── Individual operations ─────────────────────────────────────────────

    def _op_det(self):
        A = self._get_A()
        if A is None: return
        try:
            d = np.linalg.det(A)
            self._last_result = d
            self._show_result(f"Determinant  of  {A.shape[0]}×{A.shape[1]}  matrix", d)
        except Exception as e:
            self._show(f"⚠ {e}", "#f85149")

    def _op_inv(self):
        A = self._get_A()
        if A is None: return
        try:
            inv = np.linalg.inv(A)
            self._show_result("Inverse  A⁻¹", inv)
        except np.linalg.LinAlgError:
            self._show("⚠ Matrix is singular — inverse does not exist.\n\n"
                       f"Determinant ≈ {np.linalg.det(A):.6g}", "#f85149")

    def _op_eig(self):
        A = self._get_A()
        if A is None: return
        try:
            vals, vecs = np.linalg.eig(A)
            self._last_result = vals
            self._show_result("Eigenvalue Decomposition  A = V Λ V⁻¹", (vals, vecs))
        except Exception as e:
            self._show(f"⚠ {e}", "#f85149")

    def _op_svd(self):
        A = self._get_A()
        if A is None: return
        try:
            U, S, Vt = np.linalg.svd(A)
            self._last_result = S
            self._show_result("SVD  A = U Σ Vᵀ", (U, S, Vt))
        except Exception as e:
            self._show(f"⚠ {e}", "#f85149")

    def _op_rank(self):
        A = self._get_A()
        if A is None: return
        r = np.linalg.matrix_rank(A)
        self._last_result = r
        self._show_result(f"Rank  of  {A.shape[0]}×{A.shape[1]}  matrix", r)

    def _op_trans(self):
        A = self._get_A()
        if A is None: return
        self._show_result("Transpose  Aᵀ", A.T)

    def _op_lu(self):
        A = self._get_A()
        if A is None: return
        if not SCIPY_OK:
            self._show("⚠ SciPy not installed (needed for LU).", "#f85149")
            return
        try:
            P, L, U = sp_linalg.lu(A)
            self._last_result = (P, L, U)
            self._show_result("LU Decomposition  PA = LU", (P, L, U))
        except Exception as e:
            self._show(f"⚠ {e}", "#f85149")

    def _op_qr(self):
        A = self._get_A()
        if A is None: return
        try:
            Q, R = np.linalg.qr(A)
            self._last_result = (Q, R)
            self._show_result("QR Decomposition  A = QR", (Q, R))
        except Exception as e:
            self._show(f"⚠ {e}", "#f85149")

    def _op_mul(self):
        A = self._get_A()
        B = self._get_B()
        if A is None or B is None: return
        try:
            C = A @ B
            self._show_result("A × B", C)
        except Exception as e:
            self._show(f"⚠ {e}\n\nCheck that A has as many columns as B has rows.", "#f85149")

    def _op_solve(self):
        A = self._get_A()
        B = self._get_B()
        if A is None or B is None: return
        try:
            x = np.linalg.solve(A, B.flatten())
            self._show_result("Solution  x  of  Ax = B", x)
        except np.linalg.LinAlgError as e:
            self._show(f"⚠ {e}", "#f85149")

    def _op_power(self):
        A = self._get_A()
        if A is None: return
        try:
            A2 = A @ A
            self._show_result("A²  =  A × A", A2)
        except Exception as e:
            self._show(f"⚠ {e}", "#f85149")

    def _op_cond(self):
        A = self._get_A()
        if A is None: return
        c = np.linalg.cond(A)
        self._last_result = c
        note = ("Well-conditioned." if c < 100
                else "Moderately ill-conditioned." if c < 1e6
                else "Severely ill-conditioned — results may be inaccurate.")
        self._show_result("Condition Number", c)
        self.output.append(f"\n→ {note}")

    # ════════════════════════════════════════════════════════════════════
    # TAB 2 — Matrix Visualiser
    # ════════════════════════════════════════════════════════════════════

    def _viz_tab(self) -> QWidget:
        w = QWidget()
        layout = QHBoxLayout(w)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Controls
        ctrl = QFrame()
        ctrl.setFixedWidth(260)
        ctrl.setStyleSheet("QFrame { border: none; }")
        cl = QVBoxLayout(ctrl)
        cl.setContentsMargins(0, 0, 0, 0); cl.setSpacing(8)

        grp = QGroupBox("Visualise a Workspace Matrix")
        g = QGridLayout(grp)

        g.addWidget(QLabel("Variable name:"), 0, 0)
        self.viz_var = QLineEdit("A")
        g.addWidget(self.viz_var, 0, 1)

        heatmap_btn = QPushButton("🔥  Heatmap")
        heatmap_btn.clicked.connect(self._viz_heatmap)
        g.addWidget(heatmap_btn, 1, 0, 1, 2)

        eig_btn = QPushButton("●  Eigenvalue Plot")
        eig_btn.setStyleSheet("""
            QPushButton { background-color:#1f6feb; color:white; border:none;
                          padding:6px; border-radius:6px; font-weight:bold; }
            QPushButton:hover { background-color:#388bfd; }
        """)
        eig_btn.clicked.connect(self._viz_eigenvalues)
        g.addWidget(eig_btn, 2, 0, 1, 2)

        sing_btn = QPushButton("📉  Singular Values Bar")
        sing_btn.setStyleSheet("""
            QPushButton { background-color:#6e40c9; color:white; border:none;
                          padding:6px; border-radius:6px; font-weight:bold; }
            QPushButton:hover { background-color:#8957e5; }
        """)
        sing_btn.clicked.connect(self._viz_singular)
        g.addWidget(sing_btn, 3, 0, 1, 2)

        cl.addWidget(grp)
        cl.addStretch()
        layout.addWidget(ctrl)

        # Canvas
        self.viz_fig = Figure(tight_layout=True)
        self.viz_canvas = FigureCanvas(self.viz_fig)
        self.viz_canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        ax = self.viz_fig.add_subplot(111)
        ax.text(0.5, 0.5, "Enter a variable name and click a visualisation button",
                ha="center", va="center", fontsize=11, color="#8b949e",
                transform=ax.transAxes)
        ax.set_axis_off()
        self.viz_canvas.draw()

        layout.addWidget(self.viz_canvas, stretch=1)
        return w

    def _get_viz_matrix(self):
        name = self.viz_var.text().strip()
        val  = self.interp.workspace.get(name)
        if val is None:
            return None, name
        return np.asarray(val), name

    def _viz_heatmap(self):
        M, name = self._get_viz_matrix()
        if M is None:
            return
        self.viz_fig.clear()
        ax = self.viz_fig.add_subplot(111)
        im = ax.imshow(M, cmap="RdYlBu_r", aspect="auto")
        self.viz_fig.colorbar(im, ax=ax)
        ax.set_title(f"Heatmap  —  {name}  ({M.shape[0]}×{M.shape[1]})")
        ax.set_xlabel("Column")
        ax.set_ylabel("Row")
        # Label cells if small enough
        if M.shape[0] <= 8 and M.shape[1] <= 8:
            for i in range(M.shape[0]):
                for j in range(M.shape[1]):
                    ax.text(j, i, f"{M[i,j]:.2g}", ha="center", va="center",
                            fontsize=8, color="white",
                            fontweight="bold")
        self.viz_canvas.draw()

    def _viz_eigenvalues(self):
        M, name = self._get_viz_matrix()
        if M is None:
            return
        try:
            vals, _ = np.linalg.eig(M)
        except Exception:
            return
        self.viz_fig.clear()
        ax = self.viz_fig.add_subplot(111)
        theta = np.linspace(0, 2*np.pi, 300)
        ax.plot(np.cos(theta), np.sin(theta), "--", color="#30363d", linewidth=1)
        ax.axhline(0, color="#21262d", linewidth=0.8)
        ax.axvline(0, color="#21262d", linewidth=0.8)
        ax.scatter(np.real(vals), np.imag(vals), s=120,
                   color="#f85149", zorder=5, label="Eigenvalues")
        for v in vals:
            ax.annotate(f" {v:.3g}", (np.real(v), np.imag(v)),
                        fontsize=8, color="#e6edf3")
        ax.legend()
        ax.set_title(f"Eigenvalues  —  {name}")
        ax.set_xlabel("Real")
        ax.set_ylabel("Imaginary")
        ax.grid(True, alpha=0.2, linestyle="--")
        ax.set_facecolor("#161b22")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color("#30363d")
        ax.spines["left"].set_color("#30363d")
        self.viz_canvas.draw()

    def _viz_singular(self):
        M, name = self._get_viz_matrix()
        if M is None:
            return
        _, S, _ = np.linalg.svd(M)
        self.viz_fig.clear()
        ax = self.viz_fig.add_subplot(111)
        bars = ax.bar(range(1, len(S)+1), S, color="#58a6ff",
                      edgecolor="#30363d", alpha=0.85)
        for bar, val in zip(bars, S):
            ax.text(bar.get_x() + bar.get_width()/2,
                    bar.get_height() + S.max()*0.01,
                    f"{val:.3g}", ha="center", va="bottom",
                    fontsize=9, color="#8b949e")
        ax.set_title(f"Singular Values  —  {name}")
        ax.set_xlabel("Index")
        ax.set_ylabel("σ")
        ax.grid(True, axis="y", alpha=0.2, linestyle="--")
        ax.set_facecolor("#161b22")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color("#30363d")
        ax.spines["left"].set_color("#30363d")
        self.viz_canvas.draw()
