# core/interpreter.py
# ─────────────────────────────────────────────────────────────────────────────
# This file is the "brain" of NeoLab.
#
# Python's built-in `code.InteractiveConsole` is used as the REPL engine.
# It behaves exactly like Python's interactive prompt:
#   • It handles multi-line blocks (for-loops, functions, if-statements).
#   • It maintains state between commands (variables stay in memory).
#   • It gives proper SyntaxError / traceback messages.
#
# We wrap it here to:
#   1. Pre-load NumPy, SciPy, and helper functions into the workspace.
#   2. Capture stdout / stderr so text can be shown in the GUI console.
#   3. Expose get_user_variables() so the Workspace Browser can refresh.
# ─────────────────────────────────────────────────────────────────────────────

import code        # Python standard library – interactive console
import sys
import io
import traceback
import numpy as np

# Optional scipy – we handle gracefully if not installed
try:
    import scipy.linalg   as sp_linalg
    import scipy.signal   as sp_signal
    import scipy.fft      as sp_fft
    import scipy.integrate as sp_integrate
    SCIPY_OK = True
except ImportError:
    SCIPY_OK = False


class NeoLabInterpreter:
    """
    Wraps code.InteractiveConsole with a pre-loaded scientific workspace.

    Usage:
        interp = NeoLabInterpreter()
        output, error, needs_more = interp.push("x = np.linspace(0, 2*pi, 100)")
    """

    def __init__(self):
        # ── Build the workspace dictionary ────────────────────────────────
        # Everything placed here is available as a top-level name in the
        # command window.  The user can type  sin(pi/2)  without  np.sin().
        self.workspace = {
            # ── NumPy namespace ──────────────────────────────────────────
            "np":        np,

            # ── Constants ────────────────────────────────────────────────
            "pi":        np.pi,
            "e":         np.e,
            "inf":       np.inf,
            "nan":       np.nan,
            "j":         1j,

            # ── Array creation ────────────────────────────────────────────
            "array":     np.array,
            "zeros":     np.zeros,
            "ones":      np.ones,
            "eye":       np.eye,
            "linspace":  np.linspace,
            "arange":    np.arange,
            "logspace":  np.logspace,
            "rand":      np.random.rand,
            "randn":     np.random.randn,
            "diag":      np.diag,
            "hstack":    np.hstack,
            "vstack":    np.vstack,

            # ── Trigonometry ──────────────────────────────────────────────
            "sin":       np.sin,
            "cos":       np.cos,
            "tan":       np.tan,
            "asin":      np.arcsin,
            "acos":      np.arccos,
            "atan":      np.arctan,
            "atan2":     np.arctan2,

            # ── Math ──────────────────────────────────────────────────────
            "sqrt":      np.sqrt,
            "abs":       np.abs,
            "exp":       np.exp,
            "log":       np.log,
            "log2":      np.log2,
            "log10":     np.log10,
            "floor":     np.floor,
            "ceil":      np.ceil,
            "round":     np.round,
            "sign":      np.sign,
            "mod":       np.mod,
            "conj":      np.conj,
            "real":      np.real,
            "imag":      np.imag,
            "angle":     np.angle,

            # ── Linear algebra ────────────────────────────────────────────
            "inv":       np.linalg.inv,
            "det":       np.linalg.det,
            "eig":       np.linalg.eig,
            "svd":       np.linalg.svd,
            "norm":      np.linalg.norm,
            "rank":      np.linalg.matrix_rank,
            "solve":     np.linalg.solve,
            "pinv":      np.linalg.pinv,
            "chol":      np.linalg.cholesky,
            "dot":       np.dot,
            "cross":     np.cross,
            "kron":      np.kron,
            "transpose": np.transpose,

            # ── Statistics ───────────────────────────────────────────────
            "sum":       np.sum,
            "mean":      np.mean,
            "std":       np.std,
            "var":       np.var,
            "max":       np.max,
            "min":       np.min,
            "median":    np.median,
            "cumsum":    np.cumsum,
            "diff":      np.diff,
            "sort":      np.sort,
            "unique":    np.unique,

            # ── Signal / FFT ──────────────────────────────────────────────
            "fft":       np.fft.fft,
            "ifft":      np.fft.ifft,
            "fftfreq":   np.fft.fftfreq,
            "fftshift":  np.fft.fftshift,
            "fft2":      np.fft.fft2,

            # ── Shape manipulation ────────────────────────────────────────
            "shape":     np.shape,
            "reshape":   np.reshape,
            "size":      np.size,
            "flatten":   lambda x: np.asarray(x).flatten(),
            "length":    len,

            # ── Polynomials ───────────────────────────────────────────────
            "poly":      np.poly,
            "roots":     np.roots,
            "polyval":   np.polyval,
            "polyfit":   np.polyfit,

            # ── Python builtins handy in math context ─────────────────────
            "print":     print,
            "range":     range,
            "len":       len,
            "list":      list,
            "int":       int,
            "float":     float,
            "str":       str,
            "type":      type,
        }

        # Add SciPy if available
        if SCIPY_OK:
            self.workspace.update({
                "sp_linalg":   sp_linalg,
                "sp_signal":   sp_signal,
                "sp_fft":      sp_fft,
                "sp_integrate": sp_integrate,

                # Linear algebra shortcuts
                "lu":          sp_linalg.lu,
                "qr":          sp_linalg.qr,
                "schur":       sp_linalg.schur,
                "expm":        sp_linalg.expm,

                # Signal shortcuts
                "butter":      sp_signal.butter,
                "filtfilt":    sp_signal.filtfilt,
                "freqz":       sp_signal.freqz,
                "chirp":       sp_signal.chirp,
                "tf":          sp_signal.TransferFunction,
                "bode":        sp_signal.bode,
                "step_resp":   sp_signal.step,

                # Integration shortcuts
                "quad":        sp_integrate.quad,
                "solve_ivp":   sp_integrate.solve_ivp,
                "odeint":      sp_integrate.odeint,
            })

        # ── Remember which names were pre-loaded ──────────────────────────
        # get_user_variables() filters these out so the workspace only
        # shows variables the user actually created.
        self._builtin_keys = set(self.workspace.keys())

        # ── Create the InteractiveConsole with our workspace ──────────────
        # When the user types  x = 5  in the console, Python adds  x -> 5
        # into self.workspace automatically (same dict object).
        self.console = code.InteractiveConsole(locals=self.workspace)

        # Tracks whether we're mid-block (e.g., inside a for-loop)
        self._needs_more = False

    # ─────────────────────────────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────────────────────────────

    def push(self, line: str):
        """
        Send one line of code to the interpreter.

        Returns
        -------
        output  : str  – anything printed to stdout
        error   : str  – any error / traceback text
        more    : bool – True if the interpreter is waiting for more input
                         (e.g. after  'for i in range(3):'  )
        """
        # Redirect stdout and stderr to string buffers
        old_out, old_err = sys.stdout, sys.stderr
        buf_out = io.StringIO()
        buf_err = io.StringIO()
        sys.stdout = buf_out
        sys.stderr = buf_err

        try:
            # console.push() returns True if more input is needed
            self._needs_more = self.console.push(line)
        finally:
            sys.stdout = old_out
            sys.stderr = old_err

        return buf_out.getvalue(), buf_err.getvalue(), self._needs_more

    def needs_more_input(self) -> bool:
        """True when the console is waiting to complete a multi-line block."""
        return self._needs_more

    def get_user_variables(self) -> dict:
        """
        Returns only variables the *user* has created, not the builtins.
        Used by the Workspace Browser to fill its table.
        """
        return {
            k: v
            for k, v in self.workspace.items()
            if k not in self._builtin_keys and not k.startswith("_")
        }

    def inject(self, name: str, value):
        """Inject a value into the workspace from another widget."""
        self.workspace[name] = value

    def reset(self):
        """Clear all user variables (keep builtins)."""
        for k in list(self.workspace.keys()):
            if k not in self._builtin_keys:
                del self.workspace[k]
        # Re-create the console so its internal state is also fresh
        self.console = code.InteractiveConsole(locals=self.workspace)
        self._needs_more = False
