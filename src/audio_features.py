"""
Ses dosyalarını yükleme ve Log-Mel Spektrogram hesaplama fonksiyonları.
Eğitim, EDA ve canlı demo arayüzü aynı fonksiyonları kullanır.
"""

from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, stft

from config import FMAX, FMIN, HOP_LENGTH, N_FFT, N_MELS, TARGET_SAMPLE_RATE

_MEL_CACHE = {}


def hz_to_mel(hz):
    return 2595.0 * np.log10(1.0 + np.asarray(hz) / 700.0)


def mel_to_hz(mel):
    return 700.0 * (10.0 ** (np.asarray(mel) / 2595.0) - 1.0)


def get_mel_filterbank(
    sr: int = TARGET_SAMPLE_RATE,
    n_fft: int = N_FFT,
    n_mels: int = N_MELS,
    fmin: float = FMIN,
    fmax: float = FMAX,
) -> np.ndarray:
    """Üçgen Mel filtre bankası oluşturur (n_mels, n_fft // 2 + 1)."""
    key = (sr, n_fft, n_mels, fmin, fmax)
    if key in _MEL_CACHE:
        return _MEL_CACHE[key]

    n_freqs = n_fft // 2 + 1
    fft_freqs = np.linspace(0.0, sr / 2.0, n_freqs)
    mel_points = np.linspace(hz_to_mel(fmin), hz_to_mel(min(fmax, sr / 2.0)), n_mels + 2)
    hz_points = mel_to_hz(mel_points)

    fb = np.zeros((n_mels, n_freqs), dtype=np.float32)
    for i in range(n_mels):
        f_left, f_center, f_right = hz_points[i], hz_points[i + 1], hz_points[i + 2]
        left_slope = (fft_freqs - f_left) / max(f_center - f_left, 1e-8)
        right_slope = (f_right - fft_freqs) / max(f_right - f_center, 1e-8)
        fb[i] = np.maximum(0.0, np.minimum(left_slope, right_slope))
        fb[i] *= 2.0 / max(f_right - f_left, 1e-8)

    _MEL_CACHE[key] = fb
    return fb


def load_wav(path: str | Path, target_sr: int = TARGET_SAMPLE_RATE):
    """WAV dosyasını [-1, 1] aralığında mono float32 dizi olarak yükler."""
    sr, data = wavfile.read(path)
    if data.ndim > 1:
        data = data.mean(axis=1)

    if np.issubdtype(data.dtype, np.integer):
        sig = data.astype(np.float32) / float(np.iinfo(data.dtype).max)
    else:
        sig = data.astype(np.float32)

    if sr != target_sr:
        g = np.gcd(sr, target_sr)
        sig = resample_poly(sig, up=target_sr // g, down=sr // g).astype(np.float32)
        sr = target_sr

    sig = sig - np.mean(sig)
    return sig, sr


def compute_log_mel(
    signal: np.ndarray,
    sr: int = TARGET_SAMPLE_RATE,
    n_fft: int = N_FFT,
    hop_length: int = HOP_LENGTH,
    n_mels: int = N_MELS,
    fmin: float = FMIN,
    fmax: float = FMAX,
) -> np.ndarray:
    """1B ses sinyalinden (n_mels, n_frames) boyutunda Log-Mel Spektrogram (dB) üretir."""
    _, _, zxx = stft(
        signal,
        fs=sr,
        window="hann",
        nperseg=n_fft,
        noverlap=n_fft - hop_length,
        boundary=None,
        padded=False,
    )
    power_spec = (np.abs(zxx) ** 2).astype(np.float32)
    mel_fb = get_mel_filterbank(sr=sr, n_fft=n_fft, n_mels=n_mels, fmin=fmin, fmax=fmax)
    mel_spec = np.dot(mel_fb, power_spec)
    log_mel = 10.0 * np.log10(np.maximum(mel_spec, 1e-10))
    return log_mel.astype(np.float32)
