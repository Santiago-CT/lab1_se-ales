import numpy as np

def moving_average_filter(signal, M):
    """
    Implementa el filtro de media móvil
    y(n) = (1/M) * Σ(x(n-k)) para k=0 hasta M-1
    """
    filtered = np.zeros_like(signal)
    
    for n in range(len(signal)):
        sum_samples = 0
        count = 0
        for k in range(M):
            if n - k >= 0:
                sum_samples += signal[n - k]
                count += 1
        filtered[n] = sum_samples / count
        
    return filtered
