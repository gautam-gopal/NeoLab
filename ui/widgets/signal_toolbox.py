# ui/widgets/signal_toolbox.py
# ─────────────────────────────────────────────────────────────────────────────
# Signal Processing Toolbox Dialog
#
# Opens as a separate window from the menu.  Has three tabs:
#
#   Tab 1 — Waveform Generator
#       • Choose: Sine, Cosine, Square, Sawtooth, Chirp, AM Signal, Noise
#       • Set frequency, amplitude, duration, sample rate
#       • Press Generate → see time-domain plot + FFT magnitude spectrum
#
#   Tab 2 — FFT Analyser
#       • Type any variable name already in the workspace (e.g. "x")
#       • Press Analyse → see FFT magnitude + phase
#
#   Tab 3 — Filter Design
#       • Choose: Butterworth, FIR (windowed), Chebyshev I, Elliptic
#       • Set filter type (LP / HP / BP / BS), cutoff, order
#       • Press Design → see frequency response (Bode magnitude)
#       • Press Apply  → apply to a workspace signal and see result
# ─────────────────────────────────────────────────────────────────────────────

import numpy as np
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QGroupBox, QLabel, QPushButton, QComboBox, QDoubleSpinBox,
    QSpinBox, QLineEdit, QGridLayout, QSizePolicy, QFrame
)
from PyQt6.QtCore import Qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib
from ui.theme import MPL_STYLE, PLOT_COLORS

matplotlib.rcParams.update(MPL_STYLE)

try:
    from scipy import signal as sp_signal
    from scipy import fft    as sp_fft
    SCIPY_OK = True
except ImportError:
    SCIPY_OK = False


# ── Utility ──────────────────────────────────────────────────────────────────

def _ax_style(ax, title="", xlabel="", ylabel=""):
    ax.set_title(title, pad=6)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.25, linestyle="--", linewidth=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color("#30363d")
    ax.spines["left"].set_color("#30363d")


# ── Main Dialog ───────────────────────────────────────────────────────────────

class SignalToolbox(QDialog):
    def __init__(self, interpreter, parent=None):
        super().__init__(parent)
        self.interp = interpreter
        self.setWindowTitle("Signal Processing Toolbox")
        self.resize(1050, 620)
        self._build_ui()

    # ── Build the tabbed UI ───────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)

        tabs = QTabWidget()

        tabs.addTab(self._waveform_tab(), "🌊  Waveform Generator")
        tabs.addTab(self._fft_tab(),      "📊  FFT Analyser")
        tabs.addTab(self._filter_tab(),   "⚙  Filter Design")

        root.addWidget(tabs)

    # ── Tab helpers ───────────────────────────────────────────────────────

    def _split_panel(self, controls_widget, canvas_widget):
        """Returns a QWidget with controls on the left and canvas on the right."""
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)
        h.addWidget(controls_widget)
        h.addWidget(canvas_widget, stretch=1)
        return w

    def _make_canvas(self) -> tuple[Figure, FigureCanvas]:
        fig = Figure(tight_layout=True)
        canvas = FigureCanvas(fig)
        canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        return fig, canvas

    def _placeholder(self, fig, canvas, msg="Press the button to generate a plot."):
        fig.clear()
        ax = fig.add_subplot(111)
        ax.text(0.5, 0.5, msg, ha="center", va="center",
                fontsize=11, color="#8b949e", transform=ax.transAxes)
        ax.set_axis_off()
        canvas.draw()

    # ════════════════════════════════════════════════════════════════════
    # TAB 1 — Waveform Generator
    # ════════════════════════════════════════════════════════════════════

    def _waveform_tab(self) -> QWidget:
        # ── Controls ──────────────────────────────────────────────────
        ctrl = QFrame()
        ctrl.setFixedWidth(260)
        ctrl.setStyleSheet("QFrame { border: none; }")
        cl = QVBoxLayout(ctrl)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(8)

        grp = QGroupBox("Signal Parameters")
        g = QGridLayout(grp)

        g.addWidget(QLabel("Waveform:"), 0, 0)
        self.wv_wave = QComboBox()
        self.wv_wave.addItems(["Sine", "Cosine", "Square", "Sawtooth",
                                "Chirp (FM)", "AM Signal", "White Noise",
                                "Multi-tone"])
        g.addWidget(self.wv_wave, 0, 1)

        g.addWidget(QLabel("Frequency (Hz):"), 1, 0)
        self.wv_freq = QDoubleSpinBox()
        self.wv_freq.setRange(0.1, 10000); self.wv_freq.setValue(50)
        self.wv_freq.setSuffix(" Hz")
        g.addWidget(self.wv_freq, 1, 1)

        g.addWidget(QLabel("Amplitude:"), 2, 0)
        self.wv_amp = QDoubleSpinBox()
        self.wv_amp.setRange(0.01, 100); self.wv_amp.setValue(1.0)
        g.addWidget(self.wv_amp, 2, 1)

        g.addWidget(QLabel("Duration (s):"), 3, 0)
        self.wv_dur = QDoubleSpinBox()
        self.wv_dur.setRange(0.01, 60); self.wv_dur.setValue(1.0)
        self.wv_dur.setSuffix(" s")
        g.addWidget(self.wv_dur, 3, 1)

        g.addWidget(QLabel("Sample Rate:"), 4, 0)
        self.wv_fs = QSpinBox()
        self.wv_fs.setRange(100, 192000); self.wv_fs.setValue(1000)
        self.wv_fs.setSuffix(" Hz")
        g.addWidget(self.wv_fs, 4, 1)

        g.addWidget(QLabel("Save to var:"), 5, 0)
        self.wv_varname = QLineEdit("sig")
        g.addWidget(self.wv_varname, 5, 1)

        btn_gen = QPushButton("▶  Generate Signal + FFT")
        btn_gen.clicked.connect(self._generate_waveform)
        g.addWidget(btn_gen, 6, 0, 1, 2)

        cl.addWidget(grp)
        cl.addStretch()

        # ── Canvas ────────────────────────────────────────────────────
        self.wv_fig, self.wv_canvas = self._make_canvas()
        self._placeholder(self.wv_fig, self.wv_canvas,
                          "Set parameters and click  ▶ Generate")

        return self._split_panel(ctrl, self.wv_canvas)

    def _generate_waveform(self):
        fs   = self.wv_fs.value()
        dur  = self.wv_dur.value()
        freq = self.wv_freq.value()
        amp  = self.wv_amp.value()
        wave = self.wv_wave.currentText()
        N    = int(fs * dur)
        t    = np.linspace(0, dur, N, endpoint=False)

        # Build the signal
        if   wave == "Sine":
            s = amp * np.sin(2 * np.pi * freq * t)
        elif wave == "Cosine":
            s = amp * np.cos(2 * np.pi * freq * t)
        elif wave == "Square":
            s = amp * np.sign(np.sin(2 * np.pi * freq * t))
        elif wave == "Sawtooth":
            s = amp * (2 * (t * freq - np.floor(t * freq + 0.5)))
        elif wave == "Chirp (FM)":
            if SCIPY_OK:
                s = amp * sp_signal.chirp(t, f0=freq, f1=freq * 5, t1=dur)
            else:
                s = amp * np.sin(2 * np.pi * (freq + freq * 2 * t / dur) * t)
        elif wave == "AM Signal":
            carrier = np.sin(2 * np.pi * freq * t)
            msg     = 0.5 * np.sin(2 * np.pi * (freq / 8) * t)
            s       = amp * (1 + msg) * carrier
        elif wave == "White Noise":
            s = amp * np.random.randn(N)
        else:  # Multi-tone
            s = amp * (np.sin(2*np.pi*freq*t)
                     + 0.5*np.sin(2*np.pi*freq*2*t)
                     + 0.25*np.sin(2*np.pi*freq*3*t))

        # Save to workspace
        vname = self.wv_varname.text().strip() or "sig"
        self.interp.inject(vname, s)
        self.interp.inject("t_" + vname, t)

        # Plot time-domain + FFT
        self.wv_fig.clear()
        ax1 = self.wv_fig.add_subplot(211)
        ax2 = self.wv_fig.add_subplot(212)

        # Time domain — show max 5 cycles
        if freq > 0:
            show = min(N, max(200, int(5 * fs / freq)))
        else:
            show = min(N, 2000)

        ax1.plot(t[:show] * 1000, s[:show], color="#58a6ff", linewidth=1.5)
        ax1.fill_between(t[:show]*1000, 0, s[:show], alpha=0.08, color="#58a6ff")
        _ax_style(ax1, f"{wave}  —  f={freq} Hz  A={amp}", "Time (ms)", "Amplitude")

        # FFT
        half = N // 2
        S    = np.fft.fft(s)
        freqs = np.fft.fftfreq(N, 1/fs)
        mag  = (2/N) * np.abs(S[:half])
        ax2.plot(freqs[:half], mag, color="#3fb950", linewidth=1.5)
        ax2.fill_between(freqs[:half], 0, mag, alpha=0.10, color="#3fb950")
        _ax_style(ax2, "FFT Magnitude Spectrum", "Frequency (Hz)", "|X(f)|")
        ax2.set_xlim(0, fs/2)

        self.wv_canvas.draw()

    # ════════════════════════════════════════════════════════════════════
    # TAB 2 — FFT Analyser
    # ════════════════════════════════════════════════════════════════════

    def _fft_tab(self) -> QWidget:
        ctrl = QFrame()
        ctrl.setFixedWidth(260)
        ctrl.setStyleSheet("QFrame { border: none; }")
        cl = QVBoxLayout(ctrl)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(8)

        grp = QGroupBox("FFT Analysis")
        g = QGridLayout(grp)

        g.addWidget(QLabel("Signal variable:"), 0, 0)
        self.fft_var = QLineEdit("sig")
        g.addWidget(self.fft_var, 0, 1)

        g.addWidget(QLabel("Sample Rate:"), 1, 0)
        self.fft_fs = QSpinBox()
        self.fft_fs.setRange(100, 192000); self.fft_fs.setValue(1000)
        self.fft_fs.setSuffix(" Hz")
        g.addWidget(self.fft_fs, 1, 1)

        btn = QPushButton("📊  Run FFT Analysis")
        btn.setProperty("class", "blue")
        btn.clicked.connect(self._run_fft)
        g.addWidget(btn, 2, 0, 1, 2)

        spec_btn = QPushButton("🌈  Show Spectrogram")
        spec_btn.setProperty("class", "purple")
        spec_btn.setStyleSheet("""
            QPushButton { background-color:#6e40c9; color:white; border:none;
                          padding:6px; border-radius:6px; font-weight:bold; }
            QPushButton:hover { background-color:#8957e5; }
        """)
        spec_btn.clicked.connect(self._run_spectrogram)
        g.addWidget(spec_btn, 3, 0, 1, 2)

        cl.addWidget(grp)
        cl.addStretch()

        self.fft_fig, self.fft_canvas = self._make_canvas()
        self._placeholder(self.fft_fig, self.fft_canvas,
                          "Enter a variable name and click  ▶ Run FFT")

        return self._split_panel(ctrl, self.fft_canvas)

    def _run_fft(self):
        vname = self.fft_var.text().strip()
        s = self.interp.workspace.get(vname)
        if s is None:
            self._placeholder(self.fft_fig, self.fft_canvas,
                               f"Variable  '{vname}'  not found in workspace.")
            return

        s   = np.asarray(s).flatten()
        fs  = self.fft_fs.value()
        N   = len(s)
        t   = np.arange(N) / fs

        S     = np.fft.fft(s)
        freqs = np.fft.fftfreq(N, 1/fs)
        half  = N // 2
        mag   = (2/N) * np.abs(S[:half])
        phase = np.angle(S[:half], deg=True)

        self.fft_fig.clear()
        ax1 = self.fft_fig.add_subplot(311)
        ax2 = self.fft_fig.add_subplot(312)
        ax3 = self.fft_fig.add_subplot(313)

        ax1.plot(t, s, color="#58a6ff", linewidth=1.2)
        _ax_style(ax1, f"Time Domain  —  {vname}", "Time (s)", "Amplitude")

        ax2.plot(freqs[:half], mag, color="#3fb950", linewidth=1.5)
        ax2.fill_between(freqs[:half], 0, mag, alpha=0.1, color="#3fb950")
        _ax_style(ax2, "FFT Magnitude", "Frequency (Hz)", "|X(f)|")
        ax2.set_xlim(0, fs/2)

        ax3.plot(freqs[:half], phase, color="#d29922", linewidth=1.0, alpha=0.8)
        _ax_style(ax3, "FFT Phase", "Frequency (Hz)", "Phase (°)")
        ax3.set_xlim(0, fs/2)

        self.fft_canvas.draw()

    def _run_spectrogram(self):
        vname = self.fft_var.text().strip()
        s = self.interp.workspace.get(vname)
        if s is None:
            return
        s  = np.asarray(s).flatten()
        fs = self.fft_fs.value()

        self.fft_fig.clear()
        ax = self.fft_fig.add_subplot(111)
        spec, freqs, bins, im = ax.specgram(
            s, Fs=fs, cmap="plasma", NFFT=256, noverlap=200, scale="dB"
        )
        self.fft_fig.colorbar(im, ax=ax, label="Power (dB)")
        _ax_style(ax, f"Spectrogram  —  {vname}", "Time (s)", "Frequency (Hz)")
        self.fft_canvas.draw()

    # ════════════════════════════════════════════════════════════════════
    # TAB 3 — Filter Design
    # ════════════════════════════════════════════════════════════════════

    def _filter_tab(self) -> QWidget:
        ctrl = QFrame()
        ctrl.setFixedWidth(260)
        ctrl.setStyleSheet("QFrame { border: none; }")
        cl = QVBoxLayout(ctrl)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(8)

        grp = QGroupBox("Filter Parameters")
        g = QGridLayout(grp)

        g.addWidget(QLabel("Design Method:"), 0, 0)
        self.flt_method = QComboBox()
        self.flt_method.addItems(["Butterworth", "Chebyshev I", "Elliptic",
                                   "FIR (Windowed)"])
        g.addWidget(self.flt_method, 0, 1)

        g.addWidget(QLabel("Filter Type:"), 1, 0)
        self.flt_type = QComboBox()
        self.flt_type.addItems(["Lowpass", "Highpass", "Bandpass", "Bandstop"])
        g.addWidget(self.flt_type, 1, 1)

        g.addWidget(QLabel("Cutoff (Hz):"), 2, 0)
        self.flt_cutoff = QDoubleSpinBox()
        self.flt_cutoff.setRange(1, 10000); self.flt_cutoff.setValue(100)
        self.flt_cutoff.setSuffix(" Hz")
        g.addWidget(self.flt_cutoff, 2, 1)

        g.addWidget(QLabel("Order:"), 3, 0)
        self.flt_order = QSpinBox()
        self.flt_order.setRange(1, 16); self.flt_order.setValue(4)
        g.addWidget(self.flt_order, 3, 1)

        g.addWidget(QLabel("Sample Rate:"), 4, 0)
        self.flt_fs = QSpinBox()
        self.flt_fs.setRange(100, 192000); self.flt_fs.setValue(1000)
        self.flt_fs.setSuffix(" Hz")
        g.addWidget(self.flt_fs, 4, 1)

        g.addWidget(QLabel("Signal variable:"), 5, 0)
        self.flt_var = QLineEdit("sig")
        g.addWidget(self.flt_var, 5, 1)

        g.addWidget(QLabel("Save result to:"), 6, 0)
        self.flt_out = QLineEdit("sig_filt")
        g.addWidget(self.flt_out, 6, 1)

        btn_resp = QPushButton("📈  Plot Frequency Response")
        btn_resp.clicked.connect(self._plot_filter_response)
        g.addWidget(btn_resp, 7, 0, 1, 2)

        btn_apply = QPushButton("⚙  Apply Filter to Signal")
        btn_apply.setProperty("class", "blue")
        btn_apply.setStyleSheet("""
            QPushButton { background-color:#1f6feb; color:white; border:none;
                          padding:6px; border-radius:6px; font-weight:bold; }
            QPushButton:hover { background-color:#388bfd; }
        """)
        btn_apply.clicked.connect(self._apply_filter)
        g.addWidget(btn_apply, 8, 0, 1, 2)

        cl.addWidget(grp)
        cl.addStretch()

        self.flt_fig, self.flt_canvas = self._make_canvas()
        self._placeholder(self.flt_fig, self.flt_canvas,
                          "Design a filter and click the buttons above")

        return self._split_panel(ctrl, self.flt_canvas)

    def _get_filter_coeffs(self):
        """Return (b, a) IIR or (b, 1) FIR coefficients, or None on error."""
        if not SCIPY_OK:
            return None
        fs     = self.flt_fs.value()
        cutoff = self.flt_cutoff.value()
        order  = self.flt_order.value()
        nyq    = fs / 2
        ftype  = {"Lowpass":"low","Highpass":"high",
                  "Bandpass":"bandpass","Bandstop":"bandstop"}[self.flt_type.currentText()]
        method = self.flt_method.currentText()

        if ftype in ("bandpass", "bandstop"):
            wn = [np.clip(cutoff * 0.5 / nyq, 0.01, 0.99),
                  np.clip(cutoff * 1.5 / nyq, 0.01, 0.99)]
        else:
            wn = float(np.clip(cutoff / nyq, 0.01, 0.99))

        try:
            if method == "Butterworth":
                b, a = sp_signal.butter(order, wn, btype=ftype)
            elif method == "Chebyshev I":
                b, a = sp_signal.cheby1(order, 1, wn, btype=ftype)
            elif method == "Elliptic":
                b, a = sp_signal.ellip(order, 1, 40, wn, btype=ftype)
            else:  # FIR windowed
                n_taps = max(order * 4 + 1, 31)
                if ftype in ("bandpass", "bandstop"):
                    wn_fir = [cutoff * 0.5 / nyq, cutoff * 1.5 / nyq]
                else:
                    wn_fir = cutoff / nyq
                b = sp_signal.firwin(n_taps, wn_fir,
                                     pass_zero=(ftype in ("low","bandstop")))
                a = [1.0]
            return b, a
        except Exception as e:
            print(f"Filter error: {e}")
            return None

    def _plot_filter_response(self):
        res = self._get_filter_coeffs()
        if res is None:
            return
        b, a = res
        fs = self.flt_fs.value()
        w, h = sp_signal.freqz(b, a, worN=2000, fs=fs)

        self.flt_fig.clear()
        ax1 = self.flt_fig.add_subplot(211)
        ax2 = self.flt_fig.add_subplot(212)

        ax1.plot(w, 20*np.log10(np.abs(h)+1e-12), color="#58a6ff", linewidth=1.8)
        ax1.axhline(-3, color="#f85149", linestyle="--", linewidth=1, label="-3 dB")
        ax1.axvline(self.flt_cutoff.value(), color="#d29922", linestyle=":",
                    linewidth=1.2, label=f"Cutoff {self.flt_cutoff.value()} Hz")
        ax1.legend()
        _ax_style(ax1,
                  f"{self.flt_method.currentText()} {self.flt_type.currentText()} "
                  f"(order {self.flt_order.value()})",
                  "Frequency (Hz)", "Magnitude (dB)")
        ax1.set_xlim(0, fs/2)

        ax2.plot(w, np.angle(h, deg=True), color="#3fb950", linewidth=1.8)
        _ax_style(ax2, "Phase Response", "Frequency (Hz)", "Phase (°)")
        ax2.set_xlim(0, fs/2)

        self.flt_canvas.draw()

    def _apply_filter(self):
        res = self._get_filter_coeffs()
        if res is None:
            return
        b, a = res
        vname = self.flt_var.text().strip()
        s = self.interp.workspace.get(vname)
        if s is None:
            return

        s_arr   = np.asarray(s).flatten()
        filtered = sp_signal.filtfilt(b, a, s_arr)

        out_name = self.flt_out.text().strip() or "sig_filt"
        self.interp.inject(out_name, filtered)

        fs = self.flt_fs.value()
        t  = np.arange(len(s_arr)) / fs

        self.flt_fig.clear()
        ax = self.flt_fig.add_subplot(111)
        ax.plot(t, s_arr,    color="#8b949e", linewidth=1, alpha=0.5, label="Original")
        ax.plot(t, filtered, color="#f85149", linewidth=1.8,
                label=f"Filtered → saved as  '{out_name}'")
        ax.legend()
        _ax_style(ax, f"Filter Applied to  '{vname}'", "Time (s)", "Amplitude")
        self.flt_canvas.draw()
