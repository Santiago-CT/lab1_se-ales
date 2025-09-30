# plots.py
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class PlotManager:
    def __init__(self, parent, title="Análisis"):
        self.fig, (self.ax_time, self.ax_freq) = plt.subplots(2, 1, figsize=(12, 6))  # 2 filas, 1 columna
        self.fig.suptitle(title)

        self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def plot_original(self, audio_data, fs):
        t = np.linspace(0, len(audio_data)/fs, len(audio_data))

        # Señal temporal (arriba)
        self.ax_time.clear()
        self.ax_time.plot(t, audio_data, color="blue")
        self.ax_time.set_title("Señal en el tiempo")
        self.ax_time.set_xlabel("Tiempo [s]")
        self.ax_time.set_ylabel("Amplitud")

        # Espectro (abajo)
        self.ax_freq.clear()
        freqs = np.fft.rfftfreq(len(audio_data), 1/fs)
        fft_vals = np.abs(np.fft.rfft(audio_data))
        self.ax_freq.plot(freqs, fft_vals, color="red")
        self.ax_freq.set_title("Espectro de Frecuencia")
        self.ax_freq.set_xlabel("Frecuencia [Hz]")
        self.ax_freq.set_ylabel("Magnitud")

        self.fig.tight_layout()
        self.canvas.draw()
