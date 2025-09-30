# audio_manager.py
import numpy as np
import sounddevice as sd
import soundfile as sf
import threading

class AudioManager:
    def __init__(self, sample_rate=44100, channels=1, dtype='float64'):
        self.sample_rate = sample_rate
        self.channels = channels
        self.dtype = dtype
        self.audio_data = None
        self.filtered_audio = None
        self.recording = False

    def record_audio(self, duration, callback=None, device=None):
        """
        Graba audio REAL desde el dispositivo de entrada.
        - duration: segundos
        - device: índice o nombre del dispositivo (opcional)
        """
        def task():
            try:
                self.recording = True
                self.audio_data = sd.rec(
                    int(duration * self.sample_rate),
                    samplerate=self.sample_rate,
                    channels=self.channels,
                    dtype=self.dtype,
                    device=device
                )
                sd.wait()
                # A plano mono si es estéreo
                if self.audio_data.ndim > 1:
                    self.audio_data = self.audio_data.mean(axis=1)
                else:
                    self.audio_data = self.audio_data.flatten()
            finally:
                self.recording = False
                if callback:
                    callback()
        threading.Thread(target=task, daemon=True).start()

    def load_audio_file(self, filepath):
        data, sr = sf.read(filepath, always_2d=False)
        self.sample_rate = sr
        if data.ndim > 1:
            data = data.mean(axis=1)
        self.audio_data = data.astype(self.dtype, copy=False)

    def play_audio(self, audio):
        """
        Reproduce el arreglo 'audio' con sample_rate actual.
        """
        if audio is None or len(audio) == 0:
            raise RuntimeError("No hay audio para reproducir.")
        sd.stop()
        sd.play(audio, samplerate=self.sample_rate)
