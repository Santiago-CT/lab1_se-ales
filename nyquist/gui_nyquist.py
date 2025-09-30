# gui_nyquist.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from audio_manager import AudioManager
from plots import PlotManager
from utils import normalize_audio
from scipy import signal

class NyquistGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("DSP - Criterio de Nyquist / Remuestreo")
        self.root.geometry("1200x800")

        self.audio_manager = AudioManager(sample_rate=44100)
        self.duration_var = tk.StringVar(value="5")
        self.nyquist_var = tk.StringVar(value="44100")

        self._build()

    def _build(self):
        main = ttk.Frame(self.root, padding=10); main.grid(row=0, column=0, sticky="nsew")

        cfg = ttk.LabelFrame(main, text="Grabación", padding=10); cfg.grid(row=0, column=0, columnspan=3, sticky="ew")
        ttk.Label(cfg, text="Duración (s):").grid(row=0, column=0, padx=5)
        ttk.Entry(cfg, textvariable=self.duration_var, width=10).grid(row=0, column=1, padx=5)

        rec = ttk.LabelFrame(main, text="Audio", padding=10); rec.grid(row=1, column=0, columnspan=3, sticky="ew", pady=5)
        ttk.Button(rec, text="🎤 Grabar", command=self.start_recording).grid(row=0, column=0, padx=5)
        ttk.Button(rec, text="📁 Cargar", command=self.load_audio_file).grid(row=0, column=1, padx=5)
        ttk.Button(rec, text="🔊 Reproducir", command=self.play_audio).grid(row=0, column=2, padx=5)
        self.status = ttk.Label(rec, text="Listo"); self.status.grid(row=0, column=3, padx=10)

        nyq = ttk.LabelFrame(main, text="Nyquist / Remuestreo", padding=10); nyq.grid(row=2, column=0, columnspan=3, sticky="ew")
        ttk.Label(nyq, text="fs (Hz):").grid(row=0, column=0, padx=5)
        ttk.Combobox(nyq, textvariable=self.nyquist_var, values=["8000","11025","16000","22050","32000","44100","48000","88200","96000"], width=15)\
            .grid(row=0, column=1, padx=5)
        ttk.Button(nyq, text="🔄 Cambiar fs", command=self.change_fs).grid(row=0, column=2, padx=5)
        self.nyquist_info = ttk.Label(nyq, text="", foreground="blue")
        self.nyquist_info.grid(row=1, column=0, columnspan=3, pady=5)

        plot_frame = ttk.Frame(main); plot_frame.grid(row=3, column=0, columnspan=3, sticky="nsew", pady=10)
        self.plot = PlotManager(plot_frame, title="Análisis - Nyquist / Remuestreo")

        self.root.grid_rowconfigure(3, weight=1); self.root.grid_columnconfigure(0, weight=1)

        self._update_nyquist_label(int(self.audio_manager.sample_rate))

    def _update_nyquist_label(self, fs):
        nyq = fs / 2
        voice_max = 4000
        if voice_max <= nyq:
            text, color = f"fs = {fs} Hz | Nyquist = {nyq:.1f} Hz | ✅ Cumple para voz (~4 kHz)", "green"
        else:
            text, color = f"fs = {fs} Hz | Nyquist = {nyq:.1f} Hz | ❌ No cumple (aliasing)", "red"
        self.nyquist_info.config(text=text, foreground=color)

    def start_recording(self):
        try:
            dur = float(self.duration_var.get())
            self.status.config(text="🔴 Grabando...")
            self.audio_manager.record_audio(dur, callback=self._record_done)
        except ValueError:
            messagebox.showerror("Error", "Duración inválida.")

    def _record_done(self):
        self.status.config(text="✅ Grabado")
        self.plot.plot_original(self.audio_manager.audio_data, self.audio_manager.sample_rate)
        self._update_nyquist_label(int(self.audio_manager.sample_rate))

    def load_audio_file(self):
        path = filedialog.askopenfilename(
            title="Seleccionar audio",
            filetypes=[("WAV/FLAC", "*.wav *.flac"), ("Todos", "*.*")]
        )
        if not path: return
        try:
            self.audio_manager.load_audio_file(path)
            self.status.config(text="✅ Archivo cargado")
            self.plot.plot_original(self.audio_manager.audio_data, self.audio_manager.sample_rate)
            self._update_nyquist_label(int(self.audio_manager.sample_rate))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def play_audio(self):
        if self.audio_manager.audio_data is None:
            messagebox.showwarning("Atención", "No hay audio.")
            return
        self.audio_manager.play_audio(normalize_audio(self.audio_manager.audio_data))
        self.status.config(text="🔊 Reproduciendo")

    def change_fs(self):
        if self.audio_manager.audio_data is None:
            messagebox.showwarning("Atención", "Primero graba o carga audio.")
            return
        try:
            new_fs = int(self.nyquist_var.get())
            old_fs = self.audio_manager.sample_rate
            new_len = int(len(self.audio_manager.audio_data) * new_fs / old_fs)
            self.audio_manager.audio_data = signal.resample(self.audio_manager.audio_data, new_len)
            self.audio_manager.sample_rate = new_fs
            self.plot.plot_original(self.audio_manager.audio_data, new_fs)
            self._update_nyquist_label(new_fs)
            self.status.config(text=f"✅ fs = {new_fs} Hz")
        except Exception as e:
            messagebox.showerror("Error", str(e))
