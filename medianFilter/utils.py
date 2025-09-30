# utils.py
import numpy as np

def compute_spectrum(data, sample_rate):
    """Devuelve frecuencias y espectro usando FFT (mitad positiva)."""
    N = len(data)
    fft_data = np.fft.rfft(data)
    freqs = np.fft.rfftfreq(N, 1/sample_rate)
    return freqs, fft_data

def normalize_audio(audio):
    """Normaliza para evitar clipping."""
    peak = np.max(np.abs(audio)) + 1e-12
    return audio / peak
