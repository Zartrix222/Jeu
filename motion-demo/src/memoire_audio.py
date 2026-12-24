"""Bande-son du film « memoire ». Usage : python memoire_audio.py build/memoire.json build/memoire.wav
Trois notes = trois mots : le même motif accompagne les cartes au début, à la réponse, et reste en suspens à la fin."""
import json, os, sys
import soundfile as sf
from synthe import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(__file__), "..", "assets", "memoire")
bus = {k: np.zeros((N, 2)) for k in ("musique", "bruit", "motif", "reverb")}
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]; p = (np.clip(pan, -1, 1) + 1) * np.pi / 4; st = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.414 * g
    bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
def pince(n, d=.5, c=2600):                          # corde pincée douce
    t = T(d); f = midi(n); x = sum(np.sin(2 * np.pi * f * h * t + h) / h ** 1.15 for h in range(1, 9)); return filt(x, c) * np.exp(-t * 9) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .05)
def verre(n, d=2.4): t = T(d); f = midi(n); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.4) + .35 * np.sin(2 * np.pi * f * 2.756 * t) * np.exp(-t * 7) + .16 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)) * np.minimum(1, t / .002) * np.minimum(1, (d - t) / .2)
def charley(d=.05, k=95): return filt(rng.standard_normal(int(d * SR)), 7500, "high") * np.exp(-T(d) * k)
def claque(): t = T(.16); return filt(rng.standard_normal(len(t)), [900, 5200], "band") * (np.exp(-t * 45) + .6 * np.exp(-np.abs(t - .012) * 300))
MOTIF = (76, 80, 83); B = "bruit"; GAMME = (64, 68, 71, 73, 76, 80, 83, 85, 88, 92)
for s in I["sons"]:
    t, y, i = s["t"], s["type"], s.get("i", 0); p = (i % 3 - 1) * .45
    if y == "carte": k = s["k"]; pose("motif", t + .1, verre(MOTIF[k]), .27, (k - 1) * .45, .9); pose("motif", t + .1, verre(MOTIF[k] - 12), .14, (k - 1) * .3, .5); pose(B, t - .04, air(.3, .45, 500, 4200), .2, (k - 1) * .4); pose(B, t + .1, grave(.35, 60, 15, 70), .26)
    elif y == "retourne": pose(B, t, air(.24, .4, 700, 3600), .13, (s["k"] - 1) * .4); pose(B, t + .2, clic(900), .12, (s["k"] - 1) * .4)
    elif y == "passe": pose(B, t, air(s["d"] * 1.3, .45, 300, 4200), .27, 0, .2)
    elif y == "fenetre": pose(B, t, air(.62, .55, 180, 3000), .25, 0, .2); pose(B, t + .44, grave(.4, 52, 12, 60), .24, 0, .1)
    elif y == "pose": pose(B, t, grave(.45, 55, 11, 65), .34, 0, .15); pose(B, t, clic(1300), .12, 0, .2)
    elif y == "jette": pose(B, t, air(.2, .3, 900, 3800), .12, p); pose(B, t, clic(700 + 60 * (i % 5), .03), .15, p)
    elif y == "garde": pose(B, t, verre(88, 1.2), .11, p, .5); pose(B, t + .07, verre(92, 1.2), .11, p, .5)
    elif y == "chute": u = T(s["d"]); f = np.interp(u / s["d"], [0, 1], [620, 300] if not s.get("b") else [300, 230]); pose(B, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, u / .08) * np.minimum(1, (s["d"] - u) / .25), .07, 0, .5)
    elif y == "grain": pose(B, t, clic(500 + 900 * rng.random(), .02), .12, rng.uniform(-.2, .8), .1); pose(B, t + .3 + .04 * rng.random(), clic(260, .03, 160), .1, rng.uniform(0, .8))
    elif y == "distribue": pose(B, t, air(.18, .35, 900, 5000), .17, (i - 1.5) * .3); pose(B, t + .12, clic(1000 + 120 * i), .16, (i - 1.5) * .3)
    elif y == "eventail": [pose(B, t + .05 * k, clic(1500 + 150 * k, .02), .12, (k - 2) * .25) for k in range(5)]
    elif y == "chapitre": n = s["n"]; pose(B, t, grave(.6, 50, 9, 80), .5, 0, .2); pose("motif", t, pince(64 + (0, 4, 7, 12)[n], .9, 3600), .2, 0, .7); pose("motif", t + .09, pince(76 + (0, 4, 7, 12)[n], .9, 4200), .16, 0, .7)
    elif y == "range": pose(B, t, air(.35, .5, 500, 3000), .13)
    elif y == "saut": pose(B, t, filt(np.sin(2 * np.pi * np.cumsum(np.interp(T(.16), [0, .16], [260, 520])) / SR), 2000) * np.exp(-T(.16) * 14), .16, -.4, .2)
    elif y == "serrure": pose(B, t, clic(2100, .05, 90), .3, .1, .3); pose(B, t + .03, clic(1300, .05, 90), .24, .1, .3)
    elif y == "cliquet": [pose(B, t + .055 * k, clic(1700 - 80 * k, .03), .2, .1, .2) for k in range(4)]; pose(B, t + .24, grave(.2, 95, 22, 60), .36, .1, .2)
    elif y == "porte": pose(B, t, air(.8, .3, 260, 2400), .17, .1, .6); [pose("motif", t + .1 + .06 * k, verre(n, 2.6), .12, -.3 + .2 * k, 1.1) for k, n in enumerate((71, 76, 80, 83, 88))]
    elif y == "chiffre": pose(B, t, clic(900 + 170 * i, .03), .2, -.5 + .1 * i, .1)
    elif y == "trop": u = T(.42); pose(B, t, filt(np.sign(np.sin(2 * np.pi * 92 * u)) + np.sign(np.sin(2 * np.pi * 97 * u)), 620) * np.minimum(1, u / .01) * np.minimum(1, (.42 - u) / .2), .09, 0, .1)
    elif y == "paquet": pose(B, t, grave(.25, 85, 18, 70), .3, -.4 + .2 * i); pose("motif", t, pince((64, 68, 71, 76, 80)[i], .6, 3800), .15, -.4 + .2 * i, .4)
    elif y == "rebond": u = T(.24); pose(B, t, np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, .24], [330, 760 + 120 * i])) / SR) * np.exp(-u * 7), .15, -.4 + .4 * i, .3); pose("motif", t + .2, verre((80, 83, 88)[i], 1.8), .17, -.4 + .4 * i, .7)
    elif y == "feutre": pose(B, t, filt(rng.standard_normal(int(.17 * SR)), [1500, 4200], "band") * np.hanning(int(.17 * SR)), .07, -.4)
    elif y == "muscle": [pose("motif", t + .07 * k, pince(n, .7, 4200), .16, .3, .5) for k, n in enumerate((64, 68, 71, 76, 80, 83))]; pose(B, t, grave(.5, 55, 9, 80), .4, .2)
    elif y == "seconde": pose(B, t, clic(1250 if i % 2 else 1050, .05, 130), .34, 0, .5)
    elif y == "zero": pose(B, t, grave(1.0, 44, 6, 80), .62, 0, .4); pose(B, t, clic(1700, .05, 100), .3, 0, .6)
    elif y == "attente": pose(B, t, clic(1050 + 100 * (i % 3), .05, 120), .24, ((i % 3) - 1) * .5, .6); pose(B, t, grave(.3, 48, 16, 50), .3)
    elif y == "clic": pose(B, t, clic(2300, .02), .3, .4)
    elif y == "envoi": pose(B, t, air(.45, .35, 500, 5200), .22, .4, .2); pose(B, t + .3, verre(83, 1.0), .12, .4, .4)
    elif y == "message": pose(B, t, verre(76, 1.0), .15, .4, .4); pose(B, t + .09, verre(71, 1.0), .15, .4, .4)
    elif y == "notif": pose(B, t, verre(83, 1.6), .15, 0, .7); pose(B, t + .11, verre(88, 1.6), .15, 0, .7)
    elif y == "touche": pose(B, t, clic(1100 + 250 * rng.random(), .025), .15, -.2 + .03 * i, .1)
for k in (0, 1): pose("motif", DUR - 1.75 + .3 * k, verre(MOTIF[k], 1.7), .15, (k - 1) * .3, .9)          # la troisième note manque

# ---------- musique : mi majeur, le tempo tombe juste sur la question ----------
def nappe(t0, d, notes, g, coupe, att=.8, rel=1.2):
    t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose("musique", t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.6 for h in range(1, 6)) * env, coupe) * g, .045, pn, .45)
D0, D1 = X["facile"], X["question"]; mes = max(1, round((D1 - D0) * 112 / 240)); b = (D1 - D0) / mes / 4
ACC = ([40, 56, 59, 64, 68], [37, 56, 59, 64, 68], [45, 57, 61, 64, 68], [35, 54, 59, 63, 66]); CREUX = [(X["reste"] - .05, X["triche"]), (X["image"], X["image"] + 2.2)]
nappe(0, D0 - .3, [40, 52, 59, 64, 68], .8, 800, 1.2, .6)
for k in range(int((D0 - .6) / b)): pose("musique", .3 + k * b, clic(1900 if k % 4 else 2500, .02), .05, .5 * (-1) ** k, .3)
def rythme(t0, t1, k0=0, plein=True):
    k = 0
    while t0 + k * b < t1 - .05:
        t = t0 + k * b; m = (k // 4 + k0) % 4; ac = ACC[m]; creux = any(a <= t < z for a, z in CREUX); u = .8 if t < X["courbe"] else 1
        if k % 4 == 0: nappe(t, 4 * b - .1, ac[1:], .5 * u, 1300, .25, .5)
        if not creux and plein:
            pose("musique", t, grave(.36, 47, 12, 85), .40 * u)
            if k % 2: pose("musique", t, claque(), .055, 0, .3)
            pose("musique", t + b / 2, charley(), .055, .3); [pose("musique", t + b * q, charley(.04, 130), .022, -.35) for q in (.25, .75)]
        for q, g in ((0, 1), (.75, .7), (1.5, .8)) if k % 2 == 0 and not creux else (): v = T(b * .6); pose("musique", t + q * b, np.tanh(1.6 * np.sin(2 * np.pi * midi(ac[0]) * v)) * np.exp(-v * 4.5) * np.minimum(1, v * 250) * np.minimum(1, (b * .6 - v) / .03), .20 * g * u)
        for q in range(4): n = ac[1 + (k * 4 + q) * 3 % 4] + 12 * (1 + (q == 2)); pose("musique", t + b * q / 4, pince(n, .4, 1700 + 900 * u * (1 - creux)), (.034 if not creux else .022) * (1 if q % 2 == 0 else .7), .55 * np.sin(k * 1.3 + q), .5)
        k += 1
rythme(D0, D1); nappe(D1, X["reponse"] - D1 - .2, [40, 52, 59], .55, 500, .3, .5)
nappe(X["reponse"], X["travail"] - X["reponse"], [40, 52, 59, 64, 68, 71], .75, 1500, .3, .8); rythme(X["travail"], X["demain"])
nappe(X["demain"], DUR - X["demain"] - .4, [45, 57, 61, 64, 71], .75, 1300, .4, 1.0)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; v = traite_voix(v, N); voix = np.stack([v, v], 1); bus["reverb"] += voix * .03
rev = piece(bus["reverb"], N, 1.6, 4.2); env = filt(np.abs(v), 5, o=1); duck = (1 - .58 * np.clip(env / .07, 0, 1))[:, None]
fond = bus["musique"] * .92 * duck + (bus["bruit"] * .72 + bus["motif"] * .85) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck); mix = fond + voix
mix[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None] ** 1.4; mix = np.tanh(mix * 1.12) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.0f} s à {60 / b:.1f} bpm | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
