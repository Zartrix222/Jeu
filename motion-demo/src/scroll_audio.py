"""Bande-son du film « scroll ». Usage : python scroll_audio.py build/scroll.json build/scroll.wav
Les instants viennent du film lui-même (src/partition.js) : image et son ne peuvent pas se décaler."""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
I = json.load(open(sys.argv[1])); SR = 48000; DUR = float(I["duree"]); N = int(SR * DUR); rng = np.random.default_rng(5)
A = os.path.join(os.path.dirname(__file__), "..", "assets", "scroll")
bus = {k: np.zeros((N, 2)) for k in ("musique", "bruit", "reverb")}
T = lambda d: np.arange(max(1, int(d * SR))) / SR
filt = lambda x, f, k="low", o=2: sosfilt(butter(o, f, k, fs=SR, output="sos"), x, axis=0)
midi = lambda n: 440 * 2 ** ((n - 69) / 12)
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]; p = (np.clip(pan, -1, 1) + 1) * np.pi / 4; st = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.414 * g
    bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
def clic(f, d=.03, k=230): t = T(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * k) * .6 + filt(rng.standard_normal(len(t)), 6000) * np.exp(-t * 700) * .35
def air(d, pic, f0, f1):
    t = T(d); u = t / d; e = np.where(u < pic, (u / pic) ** 2, ((1 - u) / (1 - pic)) ** 1.8); n = rng.standard_normal(len(t)); out = np.zeros(len(t))
    for i in range(6): c = i / 5; f = f0 * (f1 / f0) ** c; out += filt(n, [f * .72, f * 1.35], "band") * np.exp(-((e - c) / .28) ** 2)
    return out * e
def piano(n, d=3.2, doux=1.0):
    t = T(d); f = midi(n); return sum(np.sin(2 * np.pi * f * h * (1 + .0002 * h * h) * t) * a * np.exp(-t * (1.1 + .75 * h)) for h, a in ((1, 1), (2, .42 * doux), (3, .16 * doux), (4, .07 * doux))) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .2)
def grave(d=.8, f=44, k=6, h=90): t = T(d); return np.tanh(1.2 * np.sin(2 * np.pi * (f * t + h * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * k))
B = "bruit"
for s in I["sons"]:
    t, y = s["t"], s["type"]
    if y == "cran": pose(B, t, clic(1500 * s.get("f", 1) + 300, .025), .16, .2, .08)
    elif y == "tic": pose(B, t, clic(1900), .2, 0, .3)
    elif y == "pose": pose(B, t, grave(.5, 55, 10, 60), .32, 0, .2)
    elif y == "glisse": pose(B, t, air(s["d"] * 1.25, .4, 350 * s.get("f", 1), 3800), .26, .15, .15); pose(B, t + .02, clic(900, .03), .1, .3)
    elif y == "plonge": pose(B, t, air(s["d"] * 1.3, .6, 160, 3200), .34, 0, .3)
    elif y == "monte": pose(B, t, air(s["d"] * 1.4, .5, 120, 1800), .3, 0, .5)
    elif y == "notif":
        for k, n in enumerate((79, 84)): pose(B, t + .09 * k, piano(n, 1.4, .6), .3, .3, .7)
    elif y == "vibre": u = T(.42); pose(B, t, filt(np.sign(np.sin(2 * np.pi * 150 * u)), 420) * (np.sin(2 * np.pi * 11.5 * u) > -.2) * np.minimum(1, (.42 - u) / .1), .1)
    elif y == "levier": [pose(B, t + .03 * k, clic(520 + 60 * k, .04, 120), .2, .7, .1) for k in range(8)]; pose(B, t + .27, grave(.4, 70, 14, 80), .4, .6, .15)
    elif y == "roue": pose(B, t, clic((1100, 1250, 1400)[s["j"]], .02), .085, (-.5, 0, .5)[s["j"]], .05)
    elif y == "arret": pose(B, t, grave(.35, 80, 16, 70), .36, (-.5, 0, .5)[s["j"]], .15); pose(B, t, piano((76, 76, 70)[s["j"]], 1.3, .8), (.3, .3, .34)[s["j"]], (-.4, 0, .4)[s["j"]], .5)
    elif y == "lampe": pose(B, t, clic(1200, .04), .2, .5, .4)
    elif y == "etoile": pose(B, t, piano([88, 83, 81, 76, 78, 81, 83, 86, 88][s["i"]], 1.8, .3), .085, -.5 + .12 * s["i"], 1.3)
    elif y == "trait": pose(B, t, air(s["d"], .7, 1800, 6500), .05, 0, .6)
    elif y == "choc": pose(B, t, grave(.9, 46, 7, 70), .7, 0, .35); pose(B, t, filt(rng.standard_normal(int(.2 * SR)), 900) * np.exp(-T(.2) * 40), .5, 0, .2)
    elif y == "souffle":
        for a, d, g, f in ((t, s["d"], .2, (260, 1500)), (t + s["d"] + .05, s["d2"], .17, (180, 900))): pose(B, a, air(d, .55, *f), g, 0, .5)
    elif y == "cadran": [pose(B, t + s["d"] * (1 - (1 - k / 60) ** (1 / 3)), clic(2400 + 8 * k, .015), .03, -.6 + .02 * k) for k in range(60)]
    elif y == "seconde": pose(B, t, clic(1050 if s["i"] % 2 else 1250, .05, 130), .15, 0, .5)

# ---------- musique ----------
OUT, STOP, POSE, SOUF, CHR = I["ciel"], I["arret"], I["pose"], I["souffle"], I["chrono"]
def nappe(t0, d, notes, g, coupe, att=1.2, rel=1.6):
    t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)):
            x = sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.7 for h in range(1, 6)); pose("musique", t0, filt(x * env, coupe) * g, .05, pn, .5)
# 1. nerveux : pouls sourd à 104 bpm, basse, charley discret, qui se densifie jusqu'à la machine à sous
b = 60 / 104; k = 0
while .95 + k * b < OUT - .15:
    t = .95 + k * b; u = t / OUT; pose("musique", t, grave(.4, 48, 11, 70), .34 + .12 * u)
    if t > 2: pose("musique", t + b / 2, filt(rng.standard_normal(int(.05 * SR)), 7000, "high") * np.exp(-T(.05) * 90), .035 + .05 * u, .3)
    if u > .35: [pose("musique", t + b * q, filt(rng.standard_normal(int(.04 * SR)), 8000, "high") * np.exp(-T(.04) * 120), .03 * u, -.3) for q in (.25, .75)]
    n = [45, 45, 48, 43][(k // 4) % 4]; v = T(b * .8); pose("musique", t, np.tanh(1.5 * np.sin(2 * np.pi * midi(n) * v)) * np.exp(-v * 5) * np.minimum(1, v * 200), .1 + .05 * u)
    if t > 2.2: pose("musique", t + b * (k % 2) / 2, piano([69, 72, 76, 74, 72, 79, 76, 71][k % 8], .7, .5), .05 + .035 * u, .5 * (-1) ** k, .5)
    k += 1
nappe(0, OUT - .5, [45, 57, 60, 64], .5, 900, 2.5, .6)
# 2. dehors : nappe chaude et piano, plus aucun rythme
for i, (a, z, ac, pn) in enumerate(((OUT + .15, 5.2, [41, 53, 57, 60, 64], [72, 76, 69]), (OUT + 5.2, 4.6, [45, 52, 57, 60, 67], [71, 67, 64]), (OUT + 9.6, max(1, POSE - OUT - 9.6), [43, 50, 55, 59, 62], [67, 74]))):
    nappe(a, z, ac, .62, 1500, 1.4, 2.0); [pose("musique", a + .4 + 1.35 * q, piano(n), .13, .35 * (-1) ** q, .9) for q, n in enumerate(pn)]
# 3. respirer : accord majeur qui s'ouvre et se referme avec la bille
nappe(POSE + .2, SOUF + 5.2 - POSE, [48, 55, 60, 64, 67, 74], .72, 1900, 2.2, 2.4); [pose("musique", SOUF + x, piano(n, 4), .13, p, 1.0) for x, n, p in ((.1, 72, -.2), (1.2, 76, .2), (2.4, 79, 0), (3.5, 74, -.2))]
nappe(CHR - 1.6, DUR - CHR + .4, [48, 52, 55, 60, 67], .66, 1700, 1.4, 1.0); [pose("musique", CHR - 1.0 + x, piano(n, 4), .13, 0, 1.0) for x, n in ((0, 72), (.5, 79), (1.0, 84))]

# ---------- voix douce : chaleur, sifflantes adoucies, compression légère, petite pièce ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; v = np.pad(v, (0, max(0, N - len(v))))[:N]
v = filt(v, 70, "high"); v = v + .28 * filt(v, [130, 320], "band"); s = filt(v, [5200, 9500], "band"); es = np.sqrt(filt(s ** 2, 60, o=1).clip(1e-10)); v = v - s * np.clip(1 - .022 / es.clip(1e-4), 0, .6)
e = np.sqrt(filt(v ** 2, 9, o=1).clip(1e-10)); ref = np.percentile(e[e > .01], 75); v = v * np.clip((ref / e.clip(ref * .25)) ** .38, .6, 1.6); v = v / np.percentile(np.abs(v), 99.95) * .62
voix = np.stack([v, v], 1); bus["reverb"] += voix * .045
t = T(1.9); ir = np.stack([rng.standard_normal(len(t)) * np.exp(-t * 3.4) for _ in range(2)], 1); ir = filt(filt(ir, 4200), 240, "high"); ir /= np.sqrt((ir ** 2).sum(0))
rev = np.stack([fftconvolve(bus["reverb"][:, c], ir[:, c])[:N] for c in range(2)], 1)
env = filt(np.abs(v), 4, o=1); duck = (1 - .62 * np.clip(env / .07, 0, 1))[:, None]
fond = bus["musique"] * .95 * duck + bus["bruit"] * .72 * (.35 + .65 * duck) + rev * .5 * (.3 + .7 * duck); mix = fond + voix
mix[-int(.7 * SR):] *= np.linspace(1, 0, int(.7 * SR))[:, None] ** 1.4; mix = np.tanh(mix * 1.12) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.0f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
