# gui_moving_average.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from audio_manager import AudioManager
from moving_median_filter import moving_average_filter
from plots import PlotManager
from utils import normalize_audio

class MovingAverageGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("DSP - Filtro de Media Móvil")
        self.root.geometry("1200x800")

        self.audio_manager = AudioManager(sample_rate=44100)
        self.filtered_audio = None

        self.duration_var = tk.StringVar(value="5")
        self.filter_var = tk.StringVar(value="5")

        self._build()

    def _build(self):
        main = ttk.Frame(self.root, padding=10); main.grid(row=0, column=0, sticky="nsew")

        cfg = ttk.LabelFrame(main, text="Grabación", padding=10); cfg.grid(row=0, column=0, columnspan=2, sticky="ew")
        ttk.Label(cfg, text="Duración (s):").grid(row=0, column=0, padx=5)
        ttk.Entry(cfg, textvariable=self.duration_var, width=10).grid(row=0, column=1, padx=5)

        rec = ttk.LabelFrame(main, text="Audio", padding=10); rec.grid(row=1, column=0, columnspan=2, sticky="ew", pady=5)
        ttk.Button(rec, text="🎤 Grabar", command=self.start_recording).grid(row=0, column=0, padx=5)
        ttk.Button(rec, text="📁 Cargar", command=self.load_audio_file).grid(row=0, column=1, padx=5)
        self.status = ttk.Label(rec, text="Listo"); self.status.grid(row=0, column=2, padx=10)

        filt = ttk.LabelFrame(main, text="Media Móvil", padding=10); filt.grid(row=2, column=0, columnspan=2, sticky="ew", pady=5)
        ttk.Label(filt, text="M:").grid(row=0, column=0, padx=5)
        ttk.Entry(filt, textvariable=self.filter_var, width=10).grid(row=0, column=1, padx=5)
        ttk.Button(filt, text="🔧 Aplicar", command=self.apply_filter).grid(row=0, column=2, padx=5)
        ttk.Button(filt, text="🔊 Original", command=self.play_original).grid(row=0, column=3, padx=5)
        ttk.Button(filt, text="🔊 Filtrada", command=self.play_filtered).grid(row=0, column=4, padx=5)

        plot_frame = ttk.Frame(main); plot_frame.grid(row=3, column=0, columnspan=2, sticky="nsew", pady=10)
        self.plot = PlotManager(plot_frame, title="Análisis - Media Móvil")

        self.root.grid_rowconfigure(3, weight=1); self.root.grid_columnconfigure(0, weight=1)

    def start_recording(self):
        try:
            duration = float(self.duration_var.get())
            self.status.config(text="🔴 Grabando...")
            self.audio_manager.record_audio(duration, callback=self._record_done)
        except ValueError:
            messagebox.showerror("Error", "Duración inválida.")

    def _record_done(self):
        self.status.config(text="✅ Grabado")
        self.plot.plot_original(self.audio_manager.audio_data, self.audio_manager.sample_rate)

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
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def apply_filter(self):
        if self.audio_manager.audio_data is None:
            messagebox.showwarning("Atención", "Primero graba o carga audio.")
            return
        try:
            M = int(self.filter_var.get())
            if M <= 0:
                raise ValueError("M debe ser > 0")
            self.filtered_audio = moving_average_filter(self.audio_manager.audio_data, M)
            self.plot.plot_signals(self.audio_manager.audio_data, self.filtered_audio, self.audio_manager.sample_rate)
            self.status.config(text=f"✅ Filtro aplicado (M={M})")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def play_original(self):
        if self.audio_manager.audio_data is None:
            messagebox.showwarning("Atención", "No hay audio.")
            return
        self.audio_manager.play_audio(normalize_audio(self.audio_manager.audio_data))
        self.status.config(text="🔊 Original")

    def play_filtered(self):
        if self.filtered_audio is None:
            messagebox.showwarning("Atención", "No hay audio filtrado.")
            return
        self.audio_manager.play_audio(normalize_audio(self.filtered_audio))
        self.status.config(text="🔊 Filtrada")
