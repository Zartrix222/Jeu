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
def pince(n, d=.5, c=2600):                          # corde pincée douce
    t = T(d); f = midi(n); x = sum(np.sin(2 * np.pi * f * h * t + h) / h ** 1.15 for h in range(1, 9)); return filt(x, c) * np.exp(-t * 9) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .05)
def verre(n, d=2.4): t = T(d); f = midi(n); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.4) + .35 * np.sin(2 * np.pi * f * 2.756 * t) * np.exp(-t * 7) + .16 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)) * np.minimum(1, t / .002) * np.minimum(1, (d - t) / .2)
def charley(d=.05, k=95): return filt(rng.standard_normal(int(d * SR)), 7500, "high") * np.exp(-T(d) * k)
def claque(): t = T(.16); return filt(rng.standard_normal(len(t)), [900, 5200], "band") * (np.exp(-t * 45) + .6 * np.exp(-np.abs(t - .012) * 300))
def traite_voix(v, N):
    """chaleur, sifflantes adoucies, compression légère"""
    v = np.pad(v, (0, max(0, N - len(v))))[:N]
    v = filt(v, 70, "high"); v = v + .28 * filt(v, [130, 320], "band"); s = filt(v, [5200, 9500], "band"); es = np.sqrt(filt(s ** 2, 60, o=1).clip(1e-10)); v = v - s * np.clip(1 - .022 / es.clip(1e-4), 0, .6)
    e = np.sqrt(filt(v ** 2, 9, o=1).clip(1e-10)); ref = np.percentile(e[e > .01], 75); v = v * np.clip((ref / e.clip(ref * .25)) ** .38, .6, 1.6); return v / np.percentile(np.abs(v), 99.95) * .62
def piece(x, N, duree=1.9, k=3.4):
    """réverbération : petite pièce stéréo"""
    t = T(duree); ir = np.stack([rng.standard_normal(len(t)) * np.exp(-t * k) for _ in range(2)], 1); ir = filt(filt(ir, 4200), 240, "high"); ir /= np.sqrt((ir ** 2).sum(0))
    return np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in range(2)], 1)
# ---------- percussions de bois, contrebasse, vibraphone ----------
def bois(f, d=.12, k=38): t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t * 60)) * np.exp(-t * k) + filt(rng.standard_normal(len(t)), [1200, 5200], "band") * np.exp(-t * 260) * .5
def glisse(f0, f1, d, k=7): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, d], [f0, f1])) / SR) * np.exp(-u * k) * np.minimum(1, u / .004) * np.minimum(1, (d - u) / .02)
def contre(n, d=.5): t = T(d); f = midi(n) * (1 + .012 * np.exp(-t * 40)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .45 * np.sin(2 * ph) * np.exp(-t * 6) + .20 * np.sin(3 * ph) * np.exp(-t * 11) + .10 * np.sin(5 * ph) * np.exp(-t * 20); return np.tanh(1.5 * x * np.exp(-t * 3.6)) * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .04) + filt(rng.standard_normal(len(t)), [700, 2600], "band") * np.exp(-t * 170) * .10
def doigts(): t = T(.14); return filt(rng.standard_normal(len(t)), [1500, 3600], "band") * (np.exp(-t * 62) + .5 * np.exp(-np.abs(t - .009) * 420)) * 1.3
def vibra(n, d=1.1): t = T(d); f = midi(n); return (np.sin(2 * np.pi * f * t) + .28 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 18)) * np.exp(-t * 3.2) * (1 + .22 * np.sin(2 * np.pi * 5.2 * t)) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .1)
def voix_naturelle(v, N):
    """voix parlée laissée vivante : à peine égalisée, à peine tenue (les écarts de force restent), jamais saturée, posée dans une petite pièce"""
    v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = filt(v, 75, "high"); v = v + .14 * filt(v, [140, 320], "band") + .20 * filt(v, [2400, 5200], "band"); s = filt(v, [5600, 9800], "band"); es = np.sqrt(filt(s ** 2, 60, o=1).clip(1e-10)); v = v - s * np.clip(1 - .030 / es.clip(1e-4), 0, .45)
    e = np.sqrt(filt(v ** 2, 5, o=1).clip(1e-10)); ref = np.percentile(e[e > .15 * np.percentile(e, 95)], 70); v = v * np.clip((ref / e.clip(ref * .30)) ** .25, .70, 1.30)
    t = T(.22); r = np.random.default_rng(8); ir = np.stack([r.standard_normal(len(t)) * np.exp(-t * 26) for _ in range(2)], 1); ir[:int(.006 * SR)] = 0; ir = filt(filt(ir, 5200), 260, "high"); ir /= np.sqrt((ir ** 2).sum(0)); v = v / np.percentile(np.abs(v), 99.9) * .62; v = np.where(np.abs(v) > .55, np.sign(v) * (.55 + .20 * np.tanh((np.abs(v) - .55) / .20)), v)
    return np.stack([v + .075 * fftconvolve(v, ir[:, c])[:N] for c in range(2)], 1)
BANDES, MICRO = [(80, 160), (160, 315), (315, 630), (630, 1250), (1250, 2500), (2500, 5000), (5000, 8000), (8000, 12000)], np.array([-20, -5, -8, -7, -7, -11, -17, -19.])      # équilibre grave/aigu d'une voix de vidéo, en dB par bande
def bandes(x, h=1024): F = np.abs(np.fft.rfft(x[: len(x) // h * h].reshape(-1, h) * np.hanning(h), axis=1)) ** 2; e = F.sum(1); F = F[e > np.percentile(e, 95) * 10 ** -2.6].mean(0); f = np.fft.rfftfreq(h, 1 / SR); return np.array([10 * np.log10(F[(f >= a) & (f < b)].sum() + 1e-12) for a, b in BANDES]) - 10 * np.log10(F.sum())
def voix_micro(v, N, force=.75):
    """voix vive, proche du micro : ramenée à l'équilibre d'une voix de vidéo, à peine tenue (les passages doux restent plus doux), crêtes arrondies, petite pièce"""
    v = np.pad(v, (0, max(0, N - len(v))))[:N]; c = [np.sqrt(a * b) for a, b in BANDES]; f = np.fft.rfftfreq(4096, 1 / SR)
    for _ in range(2): g = np.clip((MICRO - bandes(v)) * force, -9, 6); v = fftconvolve(v, np.roll(np.fft.irfft(10 ** (np.interp(np.log(f + 1), np.log(np.r_[20, c, 18000]), np.r_[g[0], g, g[-1]]) / 20)), 2048) * np.hanning(4096))[2048:2048 + N]
    e = np.sqrt(filt(v ** 2, 8, o=1).clip(1e-10)); r = np.percentile(e[e > .15 * np.percentile(e, 95)], 70); v = v * np.clip((r / e.clip(r * .25)) ** .28, .68, 1.35); v = v / np.percentile(np.abs(v), 99.9) * .72; v = np.where(np.abs(v) > .6, np.sign(v) * (.6 + .24 * np.tanh((np.abs(v) - .6) / .24)), v)
    t = T(.2); a = np.random.default_rng(8); ir = np.stack([a.standard_normal(len(t)) * np.exp(-t * 30) for _ in range(2)], 1); ir[:int(.006 * SR)] = 0; ir = filt(filt(ir, 5200), 260, "high"); ir /= np.sqrt((ir ** 2).sum(0)); return np.stack([v + .06 * fftconvolve(v, ir[:, k])[:N] for k in range(2)], 1)
