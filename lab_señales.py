import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sounddevice as sd
import soundfile as sf
import threading
import time
from scipy import signal
import os

class AudioFilterLab:
    def __init__(self, root):
        self.root = root
        self.root.title("Laboratorio DSP - Filtro de Media Móvil")
        self.root.geometry("1200x800")
        
        # Variables de audio
        self.audio_data = None
        self.filtered_audio = None
        self.sample_rate = 44100
        self.recording = False
        self.duration = 5
        self.filter_length = 5
        
        # Variables de Nyquist
        self.nyquist_frequencies = [8000, 22050, 44100, 88200]  # Hz
        self.current_nyquist_idx = 2  # 44100 Hz por defecto
        
        self.setup_gui()
        
    def setup_gui(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configuración de grabación
        config_frame = ttk.LabelFrame(main_frame, text="Configuración de Grabación", padding="10")
        config_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(config_frame, text="Duración (s):").grid(row=0, column=0, padx=5)
        self.duration_var = tk.StringVar(value="5")
        ttk.Entry(config_frame, textvariable=self.duration_var, width=10).grid(row=0, column=1, padx=5)
        
        ttk.Label(config_frame, text="Longitud del filtro (M):").grid(row=0, column=2, padx=5)
        self.filter_var = tk.StringVar(value="5")
        ttk.Entry(config_frame, textvariable=self.filter_var, width=10).grid(row=0, column=3, padx=5)
        
        # Controles de grabación
        record_frame = ttk.LabelFrame(main_frame, text="Grabación de Audio", padding="10")
        record_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.record_btn = ttk.Button(record_frame, text="🎤 Grabar Audio", command=self.start_recording)
        self.record_btn.grid(row=0, column=0, padx=5)
        
        self.load_btn = ttk.Button(record_frame, text="📁 Cargar Archivo", command=self.load_audio_file)
        self.load_btn.grid(row=0, column=1, padx=5)
        
        self.status_label = ttk.Label(record_frame, text="Listo para grabar")
        self.status_label.grid(row=0, column=2, padx=10)
        
        # Controles de filtrado
        filter_frame = ttk.LabelFrame(main_frame, text="Procesamiento", padding="10")
        filter_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(filter_frame, text="🔧 Aplicar Filtro", command=self.apply_moving_average).grid(row=0, column=0, padx=5)
        ttk.Button(filter_frame, text="🔊 Reproducir Original", command=self.play_original).grid(row=0, column=1, padx=5)
        ttk.Button(filter_frame, text="🔊 Reproducir Filtrada", command=self.play_filtered).grid(row=0, column=2, padx=5)
        
        # Control de frecuencia de Nyquist
        nyquist_frame = ttk.LabelFrame(main_frame, text="Criterio de Nyquist", padding="10")
        nyquist_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(nyquist_frame, text="Frecuencia de muestreo:").grid(row=0, column=0, padx=5)
        self.nyquist_var = tk.StringVar(value="44100")
        nyquist_combo = ttk.Combobox(nyquist_frame, textvariable=self.nyquist_var, 
                                    values=["8000", "22050", "44100", "88200"], width=15)
        nyquist_combo.grid(row=0, column=1, padx=5)
        
        ttk.Button(nyquist_frame, text="🔄 Cambiar Frecuencia", 
                  command=self.change_sample_rate).grid(row=0, column=2, padx=5)
        
        # Información de Nyquist
        self.nyquist_info = ttk.Label(nyquist_frame, text="", foreground="blue")
        self.nyquist_info.grid(row=1, column=0, columnspan=3, pady=5)
        self.update_nyquist_info()
        
        # Gráficos
        self.setup_plots(main_frame)
        
    def setup_plots(self, parent):
        # Frame para gráficos
        plot_frame = ttk.Frame(parent)
        plot_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        # Crear figura con subplots
        self.fig, ((self.ax1, self.ax2), (self.ax3, self.ax4)) = plt.subplots(2, 2, figsize=(12, 8))
        self.fig.suptitle('Análisis de Señal de Audio - Filtro de Media Móvil', fontsize=14)
        
        # Canvas para matplotlib
        self.canvas = FigureCanvasTkAgg(self.fig, plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Inicializar plots vacíos
        self.ax1.set_title('Señal Original en Tiempo')
        self.ax1.set_xlabel('Tiempo (s)')
        self.ax1.set_ylabel('Amplitud')
        
        self.ax2.set_title('Señal Filtrada en Tiempo')
        self.ax2.set_xlabel('Tiempo (s)')
        self.ax2.set_ylabel('Amplitud')
        
        self.ax3.set_title('Espectro de Frecuencia - Original')
        self.ax3.set_xlabel('Frecuencia (Hz)')
        self.ax3.set_ylabel('Magnitud (dB)')
        
        self.ax4.set_title('Espectro de Frecuencia - Filtrada')
        self.ax4.set_xlabel('Frecuencia (Hz)')
        self.ax4.set_ylabel('Magnitud (dB)')
        
        plt.tight_layout()
        
    def start_recording(self):
        if self.recording:
            return
            
        try:
            self.duration = float(self.duration_var.get())
            self.recording = True
            self.record_btn.config(state='disabled')
            self.status_label.config(text="🔴 Grabando...")
            
            # Grabar en un hilo separado
            thread = threading.Thread(target=self.record_audio)
            thread.start()
            
        except ValueError:
            messagebox.showerror("Error", "Duración debe ser un número")
            
    def record_audio(self):
        try:
            # Añadir ruido blanco para simular condiciones reales
            self.audio_data = sd.rec(int(self.duration * self.sample_rate), 
                                   samplerate=self.sample_rate, 
                                   channels=1, dtype='float64')
            sd.wait()
            
            # Añadir ruido blanco controlado
            noise_level = 0.05  # 5% de ruido
            noise = np.random.normal(0, noise_level, self.audio_data.shape)
            self.audio_data = self.audio_data.flatten() + noise.flatten()
            
            self.root.after(0, self.recording_complete)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error de Grabación", str(e)))
            self.recording = False
            self.record_btn.config(state='normal')
            self.status_label.config(text="Error en grabación")
            
    def recording_complete(self):
        self.recording = False
        self.record_btn.config(state='normal')
        self.status_label.config(text=f"✅ Audio grabado ({len(self.audio_data)/self.sample_rate:.1f}s)")
        self.plot_original_signal()
        
    def load_audio_file(self):
        file_path = filedialog.askopenfilename(
            title="Seleccionar archivo de audio",
            filetypes=[("Archivos WAV", "*.wav"), ("Archivos FLAC", "*.flac"), 
                      ("Todos los archivos", "*.*")]
        )
        
        if file_path:
            try:
                self.audio_data, self.sample_rate = sf.read(file_path)
                if len(self.audio_data.shape) > 1:  # Convertir a mono si es estéreo
                    self.audio_data = np.mean(self.audio_data, axis=1)
                
                self.status_label.config(text=f"✅ Archivo cargado ({len(self.audio_data)/self.sample_rate:.1f}s)")
                self.plot_original_signal()
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar el archivo: {str(e)}")
                
    def apply_moving_average(self):
        if self.audio_data is None:
            messagebox.showwarning("Advertencia", "Primero grabe o cargue un audio")
            return
            
        try:
            M = int(self.filter_var.get())
            if M < 1:
                raise ValueError("M debe ser mayor que 0")
                
            # Filtro de media móvil: y(n) = (1/M) * Σ(x(n-k)) para k=0 hasta M-1
            self.filtered_audio = self.moving_average_filter(self.audio_data, M)
            
            self.plot_signals()
            self.status_label.config(text=f"✅ Filtro aplicado (M={M})")
            
        except ValueError as e:
            messagebox.showerror("Error", f"Longitud del filtro inválida: {str(e)}")
            
    def moving_average_filter(self, signal, M):
        """
        Implementa el filtro de media móvil
        y(n) = (1/M) * Σ(x(n-k)) para k=0 hasta M-1
        """
        filtered = np.zeros_like(signal)
        
        for n in range(len(signal)):
            sum_samples = 0
            count = 0
            
            # Sumar los M puntos anteriores (incluyendo el actual)
            for k in range(M):
                if n - k >= 0:
                    sum_samples += signal[n - k]
                    count += 1
                    
            # Promediar
            filtered[n] = sum_samples / count
            
        return filtered
        
    def change_sample_rate(self):
        if self.audio_data is None:
            messagebox.showwarning("Advertencia", "Primero grabe o cargue un audio")
            return
            
        try:
            new_rate = int(self.nyquist_var.get())
            
            # Remuestrear la señal
            if new_rate != self.sample_rate:
                # Calcular nuevo número de muestras
                new_length = int(len(self.audio_data) * new_rate / self.sample_rate)
                
                # Remuestrear usando interpolación
                self.audio_data = signal.resample(self.audio_data, new_length)
                self.sample_rate = new_rate
                
                # Si hay señal filtrada, también remuestrearla
                if self.filtered_audio is not None:
                    self.filtered_audio = signal.resample(self.filtered_audio, new_length)
                
                self.update_nyquist_info()
                self.plot_signals() if self.filtered_audio is not None else self.plot_original_signal()
                
                self.status_label.config(text=f"✅ Frecuencia cambiada a {new_rate} Hz")
                
        except ValueError:
            messagebox.showerror("Error", "Frecuencia de muestreo inválida")
            
    def update_nyquist_info(self):
        fs = int(self.nyquist_var.get())
        nyquist_freq = fs / 2
        
        # Estimar frecuencia máxima de voz humana (~4000 Hz)
        voice_max_freq = 4000
        
        if voice_max_freq <= nyquist_freq:
            status = "✅ CUMPLE criterio de Nyquist"
            color = "green"
        else:
            status = "❌ NO CUMPLE criterio de Nyquist - Posible aliasing"
            color = "red"
            
        info_text = f"fs = {fs} Hz | Nyquist = {nyquist_freq} Hz | {status}"
        self.nyquist_info.config(text=info_text, foreground=color)
        
    def plot_original_signal(self):
        if self.audio_data is None:
            return
            
        # Limpiar plots
        self.ax1.clear()
        self.ax3.clear()
        
        # Tiempo
        t = np.arange(len(self.audio_data)) / self.sample_rate
        
        # Plot temporal
        self.ax1.plot(t, self.audio_data, 'b-', alpha=0.7)
        self.ax1.set_title('Señal Original en Tiempo')
        self.ax1.set_xlabel('Tiempo (s)')
        self.ax1.set_ylabel('Amplitud')
        self.ax1.grid(True, alpha=0.3)
        
        # Plot espectral
        freqs, spectrum = self.compute_spectrum(self.audio_data)
        self.ax3.semilogx(freqs, 20 * np.log10(np.abs(spectrum) + 1e-12))
        self.ax3.set_title('Espectro de Frecuencia - Original')
        self.ax3.set_xlabel('Frecuencia (Hz)')
        self.ax3.set_ylabel('Magnitud (dB)')
        self.ax3.grid(True, alpha=0.3)
        
        self.canvas.draw()
        
    def plot_signals(self):
        if self.audio_data is None or self.filtered_audio is None:
            return
            
        # Limpiar todos los plots
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
            
        # Tiempo
        t = np.arange(len(self.audio_data)) / self.sample_rate
        
        # Plots temporales
        self.ax1.plot(t, self.audio_data, 'b-', alpha=0.7, label='Original')
        self.ax1.set_title('Señal Original en Tiempo')
        self.ax1.set_xlabel('Tiempo (s)')
        self.ax1.set_ylabel('Amplitud')
        self.ax1.grid(True, alpha=0.3)
        
        self.ax2.plot(t, self.filtered_audio, 'r-', alpha=0.7, label='Filtrada')
        self.ax2.set_title('Señal Filtrada en Tiempo')
        self.ax2.set_xlabel('Tiempo (s)')
        self.ax2.set_ylabel('Amplitud')
        self.ax2.grid(True, alpha=0.3)
        
        # Plots espectrales
        freqs_orig, spectrum_orig = self.compute_spectrum(self.audio_data)
        freqs_filt, spectrum_filt = self.compute_spectrum(self.filtered_audio)
        
        self.ax3.semilogx(freqs_orig, 20 * np.log10(np.abs(spectrum_orig) + 1e-12), 'b-')
        self.ax3.set_title('Espectro de Frecuencia - Original')
        self.ax3.set_xlabel('Frecuencia (Hz)')
        self.ax3.set_ylabel('Magnitud (dB)')
        self.ax3.grid(True, alpha=0.3)
        
        self.ax4.semilogx(freqs_filt, 20 * np.log10(np.abs(spectrum_filt) + 1e-12), 'r-')
        self.ax4.set_title('Espectro de Frecuencia - Filtrada')
        self.ax4.set_xlabel('Frecuencia (Hz)')
        self.ax4.set_ylabel('Magnitud (dB)')
        self.ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        self.canvas.draw()
        
    def compute_spectrum(self, data):
        """Compute frequency spectrum using FFT"""
        N = len(data)
        fft_data = np.fft.fft(data)
        freqs = np.fft.fftfreq(N, 1/self.sample_rate)
        
        # Solo tomar la mitad positiva
        half_n = N // 2
        return freqs[:half_n], fft_data[:half_n]
        
    def play_original(self):
        if self.audio_data is None:
            messagebox.showwarning("Advertencia", "No hay audio original para reproducir")
            return
            
        try:
            # Normalizar para evitar clipping
            audio_normalized = self.audio_data / np.max(np.abs(self.audio_data))
            sd.play(audio_normalized, samplerate=self.sample_rate)
            self.status_label.config(text="🔊 Reproduciendo original...")
        except Exception as e:
            messagebox.showerror("Error", f"Error al reproducir: {str(e)}")
            
    def play_filtered(self):
        if self.filtered_audio is None:
            messagebox.showwarning("Advertencia", "No hay audio filtrado para reproducir")
            return
            
        try:
            # Normalizar para evitar clipping
            audio_normalized = self.filtered_audio / np.max(np.abs(self.filtered_audio))
            sd.play(audio_normalized, samplerate=self.sample_rate)
            self.status_label.config(text="🔊 Reproduciendo filtrada...")
        except Exception as e:
            messagebox.showerror("Error", f"Error al reproducir: {str(e)}")

def main():
    # Verificar dependencias
    try:
        import sounddevice
        import soundfile
        import matplotlib
        import scipy
    except ImportError as e:
        print(f"Error: Falta instalar dependencias: {e}")
        print("Instale con: pip install sounddevice soundfile matplotlib scipy numpy")
        return
        
    root = tk.Tk()
    app = AudioFilterLab(root)
    
    # Configurar redimensionamiento
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    
    root.mainloop()

if __name__ == "__main__":
    main()