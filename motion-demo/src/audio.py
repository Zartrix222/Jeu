"""Bande-son entièrement synthétisée (musique, bruitages) + voix off. Usage : python audio.py sortie.wav"""
import os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
SR, DUR = 48000, 27.0
N = int(SR * DUR); rng = np.random.default_rng(7)
A = os.path.join(os.path.dirname(__file__), "..", "assets")
COUPS = [19.5, 20.0, 20.375, 20.75]                         # identiques à film.js
VOIX = [.35, 2.78, 4.7, 5.95, 7.9, 10.7, 13.43, 16.0, 19.45, 22.3]
bus = {k: np.zeros((N, 2)) for k in ("musique", "bruit", "voix", "reverb")}

def T(d): return np.arange(int(d * SR)) / SR
def filt(x, f, kind="low", o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x, axis=0)
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR); x = x[: max(0, N - i)]
    if not len(x): return
    p = (np.clip(pan, -1, 1) + 1) * np.pi / 4
    st = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.414 * g
    bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
midi = lambda n: 440 * 2 ** ((n - 69) / 12)

# ---------- bruitages ----------
def clic(f=2600, d=.03): t = T(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 220) * .6 + rng.standard_normal(len(t)) * np.exp(-t * 700) * .4
def pop(f=420): t = T(.16); return np.sin(2 * np.pi * (f * t + f * .9 * (1 - np.exp(-t * 38)) / 38)) * np.exp(-t * 30)
def impact(p=1.0):
    t = T(1.1); s = np.sin(2 * np.pi * (42 * t + 95 * (1 - np.exp(-t * 26)) / 26)) * np.exp(-t * 5.2)
    n = filt(rng.standard_normal(len(t)), 1800) * np.exp(-t * 34); return np.tanh((s * 1.3 + n * .8) * p)
def souffle(d, pic=.6, f0=300, f1=4200):                    # whoosh : bruit filtré qui passe
    t = T(d); u = t / d; e = np.where(u < pic, (u / pic) ** 2.4, ((1 - u) / (1 - pic)) ** 1.7)
    n = rng.standard_normal(len(t)); out = np.zeros(len(t))
    for i in range(7):
        c = i / 6; f = f0 * (f1 / f0) ** c; out += filt(n, [f * .75, f * 1.3], "band") * np.exp(-((e - c) / .26) ** 2)
    return out * e * 1.6
def passe(t, d, pic=.6, g=.5, sens=1, **k):
    x = souffle(d, pic, **k); p = np.linspace(-.8, .8, len(x)) * sens; i = int(t * SR); x = x[:N - i]; p = p[:len(x)]
    a = (p + 1) * np.pi / 4; st = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.4 * g
    bus["bruit"][i:i + len(x)] += st; bus["reverb"][i:i + len(x)] += st * .25
def marimba(n, d=.7): t = T(d); f = midi(n); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22) + .12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60))

B = "bruit"
pose(B, .0, pop(360), .35, rev=.2); passe(.28, .6, .55, .22)
for i, t in enumerate([.62, .78, 1.0, 1.14, 1.36]): pose(B, t, clic(1500 + 130 * i), .16, -.4 + .2 * i, .2)
pose(B, 1.52, pop(640), .3, .4, .3)
t = T(.5); pose(B, 2.45, np.sin(2 * np.pi * (260 * t + 520 * t ** 2)) * np.exp(-t * 7) * np.minimum(1, t * 90), .22, .3, .5)
passe(2.95, .6, .88, .3); pose(B, 3.5, impact(1.3), .95, rev=.35); pose(B, 3.5, marimba(81), .3, .2, .8)
passe(4.12, .62, .85, .55, f1=6000); pose(B, 4.7, impact(.8), .5, rev=.15)
for i in range(9): pose(B, 5.0 + .4 * (i / 8) ** .8, clic(3200 - 120 * i, .02), .2, .5, .1)
pose(B, 5.41, clic(900, .05), .5, .5, .2); passe(5.45, .6, .55, .75, -1, f1=6500)
for i in range(10): pose(B, 5.88 + i * .025, clic(1900 + 90 * i), .1, -.6 + .13 * i)
for i in range(10):
    k = 6.78 + ((i * 7) % 10) * .042; pose(B, k, clic(700 + 40 * i, .05), .28, -.6 + .13 * i, .15)
    t = T(.2); pose(B, k + .38, np.sin(2 * np.pi * (70 + 6 * i) * t) * np.exp(-t * 28), .24, -.6 + .13 * i)
passe(7.36, .6, .6, .5, f0=120, f1=2200)
for i in range(30): pose(B, 8.0 + 1.55 * i / 30 + rng.uniform(-.012, .012), clic(rng.uniform(1700, 2900), .022), rng.uniform(.09, .19), -.45 + .4 * i / 30, .06)
pose(B, 8.75, pop(300), .4, .4, .2); pose(B, 9.0, pop(760), .3, .35, .4); passe(9.85, .95, .7, .75, f0=140, f1=5000)
io3 = lambda p: np.where(p < .5, 4 * p ** 3, 1 - 4 * (1 - p) ** 3)
g = np.linspace(0, 1, 6001); xs = io3(g)                    # crémaillère : un clic par trait franchi
for i in range(61):
    p = g[min(6000, np.searchsorted(xs, i / 60))]; v = min(1, 12 * min(p, 1 - p) ** 2 / 3 * 1.0)
    pose(B, 11 + 1.5 * p, clic(900 + 2300 * v, .02), .07 + .11 * v, -.8 + 1.6 * i / 60, .08)
pose(B, 12.5, pop(240), .3, .7, .2); passe(12.7, .75, .55, .9, f1=7000)
for i in range(1, 10):                                      # une carte passe devant la bille
    q = 1 - (540 * (10 - i)) / 5400
    if q > 0: ti = 12.95 + 1.9 * (1 - (1 - q) ** (1 / 3)); passe(ti - .09, .2 + .02 * i, .5, .34 - .02 * i, -1, f0=200, f1=2600)
pose(B, 14.88, clic(1100, .05), .35, 0, .4); passe(15.45, .85, .55, .45, f0=160, f1=3200); pose(B, 16.3, clic(1600, .04), .3, .5, .3)
passe(18.05, 1.0, .8, .85, f0=120, f1=6500); pose(B, 18.9, impact(.6), .35, rev=.4)
for t0, n, pn in zip(COUPS, [69, 72, 76, 81], [-.6, -.15, .2, .6]): pose(B, t0, impact(.9), .55, pn, .12); pose(B, t0, marimba(n), .75, pn, .7); pose(B, t0, marimba(n - 12), .4, pn, .3)
pose(B, 21.5, impact(1.4), 1.0, rev=.35); passe(21.4, .75, .3, .55); pose(B, 21.8, pop(300), .3, 0, .2); pose(B, 22.2, clic(1300, .05), .45, .5, .3)
for i in range(22): pose(B, 23.75 + i / 22 + rng.uniform(-.01, .01), clic(rng.uniform(1700, 2900), .022), rng.uniform(.1, .18), -.4 + .5 * i / 22, .06)
pose(B, 24.95, clic(800, .06), .7, .5, .2)
for i, n in enumerate([76, 81, 88]): pose(B, 25.08 + .07 * i, marimba(n, 1.3), .42, .3 + .1 * i, 1.0)

# ---------- musique : 120 bpm, mesures calées sur 3,5 s ----------
ACC = {1.5: "Am", 3.5: "Am", 5.5: "F", 7.5: "C", 9.5: "G", 11.5: "Am", 13.5: "F", 15.5: "C", 17.5: "G", 21.5: "F", 23.5: "G", 25.5: "C"}
NOTES = {"Am": (45, [57, 60, 64, 67, 71]), "F": (41, [57, 60, 64, 65, 72]), "C": (48, [55, 60, 64, 67, 74]), "G": (43, [55, 59, 62, 67, 69])}
pompe = np.ones(N); nappe = np.zeros((N, 2))
kicks = [t for t in np.arange(3.5, 18.0, .5)] + [t for t in np.arange(21.5, 25.5, .5)]
for k in kicks:
    t = T(.34); pose("musique", k, np.sin(2 * np.pi * (46 * t + 110 * (1 - np.exp(-t * 42)) / 42)) * np.exp(-t * 13), .62 if k != 3.5 else 0)
    i = int(k * SR); d = T(.36); j = min(N, i + len(d)); pompe[i:j] = np.minimum(pompe[i:j], (.32 + .68 * (d / .36) ** 1.3)[: j - i])
for k in kicks:
    h = filt(rng.standard_normal(int(.06 * SR)), 7500, "high") * np.exp(-T(.06) * 75); pose("musique", k + .25, h, .16, .25)
    pose("musique", k + .125, h, .05, -.35); pose("musique", k + .375, h, .06, -.2)
    if (k - 3.5) % 1 == .5: t = T(.18); pose("musique", k, filt(rng.standard_normal(len(t)), [900, 5200], "band") * np.exp(-t * 26), .3, 0, .25)
for a, nom in ACC.items():
    basse, notes = NOTES[nom]; d = 2.0 if a < 25 else 1.5; t = T(d + .3); env = np.minimum(1, t / .12) * np.minimum(1, (d + .3 - t) / .3)
    for n in notes:
        for det, pn in ((-.07, -.7), (.0, 0), (.07, .7)):
            f = midi(n + det); x = sum(np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6)) / h ** 1.5 for h in range(1, 7)) * env * .036
            i = int(a * SR); m = min(len(x), N - i); p = (pn + 1) * np.pi / 4; nappe[i:i + m, 0] += x[:m] * np.cos(p); nappe[i:i + m, 1] += x[:m] * np.sin(p)
    if a >= 3.5:
        for s in ([0, .75, 1.25, 1.5] if a < 25 else [0]):
            L = .42 if a < 25 else 1.4; u = T(L); f = midi(basse - 12 if basse > 45 else basse); x = np.tanh(1.8 * np.sin(2 * np.pi * f * u) + .5 * np.sin(4 * np.pi * f * u)) * np.minimum(1, u * 150) * np.exp(-u * 3.2) * np.minimum(1, (L - u) / .03)
            pose("musique", a + s, x, .27)
        for s in range(16 if a < 25 else 0):
            if (s * 5) % 8 in (0, 2, 5, 7): n = notes[(s * 3) % 5] + 12; u = T(.3); pose("musique", a + s * .125, np.sin(2 * np.pi * midi(n) * u) * np.exp(-u * 15), .075, .6 * (-1) ** s, .7)
i = int(1.5 * SR); intro = np.ones(N); intro[: int(3.5 * SR)] = np.linspace(0, .8, int(3.5 * SR)) ** 1.5
nappe *= (pompe * intro)[:, None]; bus["musique"] += filt(nappe, 2600); bus["reverb"] += nappe * .35
t = T(3.5); pose("musique", 0, np.sin(2 * np.pi * 55 * t) * np.minimum(1, t / 1.5) * np.minimum(1, (3.5 - t) / .15), .1)

# ---------- voix : égalisation, compression, placement ----------
for k, t0 in enumerate(VOIX):
    x, sr = sf.read(f"{A}/voice_{k}.wav"); x = resample_poly(x, SR // 1000, sr // 1000); x = filt(x, 85, "high")
    x = x + .35 * filt(x, 3200, "high"); e = np.sqrt(filt(x ** 2, 14).clip(1e-9)); x = x * np.minimum(1, (.09 / e.clip(.03)) ** .45) ; x /= np.abs(x).max()
    n = min(len(x), 600); x[-n:] *= np.linspace(1, 0, n); pose("voix", t0, x, .62, 0, .05)

# ---------- mixage ----------
t = T(1.6); ir = np.stack([rng.standard_normal(len(t)) * np.exp(-t * 4.2) for _ in range(2)], 1); ir = filt(filt(ir, 5200), 260, "high"); ir /= np.sqrt((ir ** 2).sum(0))
rev = np.stack([fftconvolve(bus["reverb"][:, c], ir[:, c])[:N] for c in range(2)], 1)
v = np.abs(bus["voix"]).max(1); env = filt(v, 5, o=1); duck = 1 - .72 * np.clip(env / .10, 0, 1)
fond = bus["musique"] * .56 * duck[:, None] + bus["bruit"] * .60 * (1 - (1 - duck) * .7)[:, None] + rev * .42 * duck[:, None]
mix = fond + bus["voix"]; mix[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None] ** 1.5
mix = np.tanh(mix * 1.05) * .93
sf.write(sys.argv[1], mix, SR, subtype="PCM_24")
masque = env > .05; rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
print(f"crête {np.abs(mix).max():.2f} | voix {rms(bus['voix'][masque]):.1f} dB vs fond {rms(fond[masque]):.1f} dB pendant la voix")
