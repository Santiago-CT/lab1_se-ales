# plots.py
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from utils import compute_spectrum
try:
    from scipy.signal import welch
    _HAS_SCIPY = True
except Exception:
    _HAS_SCIPY = False

class PlotManager:
    def __init__(self, parent, max_points=2000, title='Análisis de Señal de Audio'):
        self.max_points = max_points
        self.fig, ((self.ax1, self.ax2), (self.ax3, self.ax4)) = plt.subplots(2, 2, figsize=(12, 8))
        self.canvas = FigureCanvasTkAgg(self.fig, parent)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.fig.suptitle(title)

        # Pequeñas mejoras visuales
        for ax in (self.ax1, self.ax2, self.ax3, self.ax4):
            ax.grid(True, alpha=0.25)

    def _downsample(self, y):
        n = len(y)
        if n <= self.max_points:
            x = np.arange(n)
            return x, y
        idx = np.linspace(0, n - 1, self.max_points, dtype=int)
        return idx, y[idx]

    def _smooth_spectrum(self, audio, fs):
        """
        Usa Welch si está disponible para un espectro menos variante.
        Fallback: FFT normal desde utils.
        """
        if _HAS_SCIPY:
            f, Pxx = welch(audio, fs=fs, nperseg=min(4096, max(256, len(audio)//8)))
            # Magnitud en dB
            mag_db = 10 * np.log10(Pxx + 1e-18)
            return f, mag_db
        else:
            f, S = compute_spectrum(audio, fs)
            mag_db = 20 * np.log10(np.abs(S) + 1e-12)
            return f, mag_db

    def plot_original(self, audio, sample_rate):
        self.ax1.clear(); self.ax3.clear()
        x, y = self._downsample(audio)
        self.ax1.plot(x, y)
        self.ax1.set_title("Tiempo (original, decimada)")
        self.ax1.set_xlabel("muestras"); self.ax1.set_ylabel("amplitud")

        freqs, mag_db = self._smooth_spectrum(audio, sample_rate)
        self.ax3.semilogx(freqs, mag_db)
        self.ax3.set_title("Espectro (dB)")
        self.ax3.set_xlabel("Hz"); self.ax3.set_ylabel("dB")

        self._touchup(); self.canvas.draw()

    def plot_signals(self, audio, filtered, sample_rate):
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]: ax.clear()

        x1, y1 = self._downsample(audio)
        x2, y2 = self._downsample(filtered)

        self.ax1.plot(x1, y1)
        self.ax1.set_title("Tiempo (original, decimada)")
        self.ax1.set_xlabel("muestras"); self.ax1.set_ylabel("amplitud")

        self.ax2.plot(x2, y2)
        self.ax2.set_title("Tiempo (filtrada, decimada)")
        self.ax2.set_xlabel("muestras"); self.ax2.set_ylabel("amplitud")

        f1, m1 = self._smooth_spectrum(audio, sample_rate)
        f2, m2 = self._smooth_spectrum(filtered, sample_rate)

        self.ax3.semilogx(f1, m1)
        self.ax3.set_title("Espectro original (dB)")
        self.ax3.set_xlabel("Hz"); self.ax3.set_ylabel("dB")

        self.ax4.semilogx(f2, m2)
        self.ax4.set_title("Espectro filtrada (dB)")
        self.ax4.set_xlabel("Hz"); self.ax4.set_ylabel("dB")

        self._touchup(); self.canvas.draw()

    def _touchup(self):
        for ax in (self.ax1, self.ax2, self.ax3, self.ax4):
            ax.grid(True, alpha=0.25)
        self.fig.tight_layout(rect=[0, 0, 1, 0.96])
