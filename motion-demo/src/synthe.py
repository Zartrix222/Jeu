"""Instruments partagés par les bandes-son : tout est synthétisé, aucun échantillon."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; rng = np.random.default_rng(5)
T = lambda d: np.arange(max(1, int(d * SR))) / SR
filt = lambda x, f, k="low", o=2: sosfilt(butter(o, f, k, fs=SR, output="sos"), x, axis=0)
midi = lambda n: 440 * 2 ** ((n - 69) / 12)
def clic(f, d=.03, k=230): t = T(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * k) * .6 + filt(rng.standard_normal(len(t)), 6000) * np.exp(-t * 700) * .35
def air(d, pic, f0, f1):
    t = T(d); u = t / d; e = np.where(u < pic, (u / pic) ** 2, ((1 - u) / (1 - pic)) ** 1.8); n = rng.standard_normal(len(t)); out = np.zeros(len(t))
    for i in range(6): c = i / 5; f = f0 * (f1 / f0) ** c; out += filt(n, [f * .72, f * 1.35], "band") * np.exp(-((e - c) / .28) ** 2)
    return out * e
def piano(n, d=3.2, doux=1.0):
    t = T(d); f = midi(n); return sum(np.sin(2 * np.pi * f * h * (1 + .0002 * h * h) * t) * a * np.exp(-t * (1.1 + .75 * h)) for h, a in ((1, 1), (2, .42 * doux), (3, .16 * doux), (4, .07 * doux))) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .2)
def grave(d=.8, f=44, k=6, h=90): t = T(d); return np.tanh(1.2 * np.sin(2 * np.pi * (f * t + h * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * k))
def traite_voix(v, N):
    """chaleur, sifflantes adoucies, compression légère"""
    v = np.pad(v, (0, max(0, N - len(v))))[:N]
    v = filt(v, 70, "high"); v = v + .28 * filt(v, [130, 320], "band"); s = filt(v, [5200, 9500], "band"); es = np.sqrt(filt(s ** 2, 60, o=1).clip(1e-10)); v = v - s * np.clip(1 - .022 / es.clip(1e-4), 0, .6)
    e = np.sqrt(filt(v ** 2, 9, o=1).clip(1e-10)); ref = np.percentile(e[e > .01], 75); v = v * np.clip((ref / e.clip(ref * .25)) ** .38, .6, 1.6); return v / np.percentile(np.abs(v), 99.95) * .62
def piece(x, N, duree=1.9, k=3.4):
    """réverbération : petite pièce stéréo"""
    t = T(duree); ir = np.stack([rng.standard_normal(len(t)) * np.exp(-t * k) for _ in range(2)], 1); ir = filt(filt(ir, 4200), 240, "high"); ir /= np.sqrt((ir ** 2).sum(0))
    return np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in range(2)], 1)
