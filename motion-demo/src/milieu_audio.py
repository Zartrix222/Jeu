"""Bande-son du film « milieu ». Usage : python milieu_audio.py build/milieu.json build/milieu.wav
La musique a la forme du film : vive au départ, elle descend, se vide au milieu (il ne reste que les grillons), puis remonte.
Le tic du compte à rebours descend la gamme jusqu'au milieu ; celui des dix dernières secondes la remonte, et la dernière note est la première du film, une octave plus haut."""
import json, os, sys
import soundfile as sf
from synthe import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]; B, Q = "bruit", "motif"
A = os.path.join(os.path.dirname(__file__), "..", "assets", "milieu"); bus = {k: np.zeros((N, 2)) for k in ("musique", "bruit", "motif", "reverb")}
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]; p = (np.clip(pan, -1, 1) + 1) * np.pi / 4; st = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.414 * g; bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
def cloche(n, d=1.6): t = T(d); f = midi(n); return sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * k) for r, a, k in ((1, 1, 3), (2.0, .5, 5), (3.01, .35, 8), (4.17, .2, 12))) * np.minimum(1, t / .001)
def bulle(f0, f1, d=.09): return glisse(f0, f1, d, 14)                          # petit bruit mouillé
def snip(): t = T(.11); return filt(rng.standard_normal(len(t)), [3200, 9800], "band") * (np.exp(-t * 70) * .5 + 1.0 * np.exp(-np.abs(t - .055) * 260)) + .25 * np.sin(2 * np.pi * 3650 * t) * np.exp(-np.abs(t - .055) * 160)
def grain(d, f0=300, f1=2400): t = T(d); return filt(rng.standard_normal(len(t)), [f0, f1], "band") * (.55 + .45 * np.sin(2 * np.pi * 17 * t + 2 * np.sin(5 * t)))
def foule(d):
    """des dizaines de petits applaudissements, et quelques « ouh » de flûte"""
    x = np.zeros(int((d + .4) * SR)); n = int(95 * d)
    for t0 in rng.uniform(0, d, n): t = T(.05); c = filt(rng.standard_normal(len(t)), [rng.uniform(900, 1500), rng.uniform(2600, 4200)], "band") * np.exp(-t * rng.uniform(70, 130)); i = int(t0 * SR); x[i:i + len(c)] += c * rng.uniform(.3, 1)
    for t0 in rng.uniform(.05, max(.1, d - .5), 6): c = glisse(rng.uniform(700, 900), rng.uniform(1100, 1500), .32, 5) * .16; i = int(t0 * SR); x[i:i + len(c)] += c
    u = np.arange(len(x)) / SR; return x * np.minimum(1, u / .25) * np.clip((d + .35 - u) / .45, 0, 1)
def grillons(d):
    t = T(d); x = np.zeros(len(t))
    for f, per, dec, g in ((4300, .92, 0, 1), (4650, 1.31, .4, .6)): ph = (t + dec) % per; x += g * np.sin(2 * np.pi * f * t) * (ph < .26) * np.abs(np.sin(2 * np.pi * 19 * ph)) ** 2
    return x * np.minimum(1, t / .4) * np.minimum(1, (d - t) / .3)
def sifflet(n0, n1, d): return glisse(midi(n0), midi(n1), d, 2.2)
DESC = [84, 83, 81, 79, 77, 76, 74, 72, 71, 69, 67, 65, 64, 62, 60, 59, 57, 55, 53, 52, 50, 48, 47, 45]                                  # la gamme de do, du haut vers le bas
for s in I["sons"]:
    t, y, i = s["t"], s["type"], s.get("i", 0); d = s.get("d", 1); p = (i % 3 - 1) * .5
    if y == "monte": pose(B, t, bulle(240, 760, .30), .16, .3, .3); pose(Q, t, sifflet(60, 72, .42), .05, .3, .5)
    elif y == "rentre": pose(B, t, glisse(900, 160, .24, 5), .26, .3, .2); pose(B, t + .05, air(.24, .3, 700, 3000), .12, .3)
    elif y == "pose": pose(B, t, grave(.5, 56, 10, 80), .60, .2, .2); pose(B, t, bois(330, .16, 26), .34, .3, .2); pose(B, t + .15, bois(300, .10, 40), .14, .3, .2)
    elif y == "pop": pose(B, t, bulle(380, 780, .10), .24, 0, .3); pose(B, t + .05, clic(1500, .04, 110), .16)
    elif y == "depart": pose(B, t, cloche(76, 1.2), .12, 0, .5); pose(B, t, clic(1700, .05, 90), .30, 0, .2)
    elif y == "tic": k = min(len(DESC) - 1, int((i - 1) * len(DESC) / 39)); pose(Q, t, pince(DESC[k], .30, 3200), .060 + .0012 * i, .3 * (-1) ** i, .35); pose(B, t, bois(1150 - 12 * i, .05, 80), .045 + .001 * i, .3 * (-1) ** i, .15)
    elif y == "oeil": [pose(B, t + dt, bulle(520 + 120 * k, 980 + 160 * k, .07), .20, .2 + .2 * k, .3) for k, dt in enumerate((0, .09))]
    elif y == "roule": u = T(d); pose(B, t, filt(rng.standard_normal(len(u)), [180, 900], "band") * np.sin(np.pi * u / d) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 6.5 * u))), .42, 0, .15); pose(Q, t, sifflet(67, 76, d), .035, 0, .4)
    elif y == "panneau": pose(B, t, bois(240, .22, 20), .40, 0, .2); pose(B, t, grave(.4, 60, 12, 70), .40); u = T(.5); pose(Q, t + .04, np.sin(2 * np.pi * (210 + 26 * np.sin(2 * np.pi * 13 * u)) * u) * np.exp(-u * 9), .16, 0, .3)
    elif y == "terre": pose(B, t, air(.9, .55, 90, 900), .34, 0, .3); pose(B, t + .40, grave(.7, 44, 7, 60), .40, 0, .2)
    elif y == "creuse": u = T(1.1); pose(B, t, filt(rng.standard_normal(len(u)), [50, 420], "band") * np.sin(np.pi * np.minimum(1, u / 1.1)) ** .7, .62, 0, .25); pose(Q, t, sifflet(76, 52, 1.0), .085, 0, .6)
    elif y in ("zoom", "approche"): pose(B, t, air(.9, .5, 260, 3000), .20, 0, .25)
    elif y == "tombe": pose(B, t - .22, glisse(1100, 420, .22, 3), .055, -.6 + .6 * i, .2); pose(B, t, grave(.4, 62 - 4 * i, 12, 80), .46, -.6 + .6 * i, .15); pose(B, t, bois((420, 520, 360)[i], .14, 30), .30, -.6 + .6 * i, .2)
    elif y == "neuf": [pose(Q, t + .05 * k, verre(n + (0, 2, 4)[i], 1.2), .060, -.6 + .6 * i, .6) for k, n in enumerate((84, 88, 91))]
    elif y == "fusee": pose(B, t, air(.95, .5, 300, 5200), .36, 0, .2); pose(Q, t + .05, sifflet(60, 79, .8), .05, 0, .5)
    elif y == "foule": pose(B, t, foule(d), .15, .35, .35); pose(B, t + .02, foule(d), .11, -.2, .35)
    elif y == "flash": pose(B, t, clic(2600, .03, 160), .16, .2 + .2 * p, .3); pose(Q, t + .02, glisse(3200, 6200, .16, 12), .018, .4 * p, .4)
    elif y == "sprint": [pose(B, t + .075 * k, bois(600 + 26 * k, .05, 70), .10 + .008 * k, -.5 + .06 * k, .1) for k in range(16)]; pose(B, t, air(1.2, .7, 400, 4200), .16, .2, .1)
    elif y == "descend": pose(B, t, air(1.2, .4, 110, 2400), .30, 0, .4); pose(Q, t, sifflet(74, 45, 1.25), .075, 0, .7); pose(B, t + 1.05, grave(.9, 40, 5, 50), .42, 0, .3)
    elif y == "grillon": pose(B, t, grillons(d), .022, .5, .5)
    elif y == "banc": pose(B, t, bois(210, .20, 22), .34, 0, .5); pose(B, t + .10, bois(180, .20, 22), .18, .2, .6)
    elif y == "herbe": u = T(d); pose(B, t, grain(d, 900, 4200) * np.abs(np.sin(17 * u / d)) ** 1.5 * np.sin(np.pi * u / d), .10, .6, .3); pose(B, t + .2, air(d, .5, 200, 900), .13, 0, .4)
    elif y == "trepied": [pose(B, t + .06 * k, clic(700 + 200 * k, .05, 80), .20, .6, .4) for k in range(3)]
    elif y == "zero": [pose(Q, t + .20 * k, vibra(n, .5), .12, .5, .5) for k, n in enumerate((55, 51))]
    elif y == "fenetre": pose(B, t, air(.62, .55, 180, 3000), .22, 0, .2); pose(B, t + .44, grave(.4, 52, 12, 60), .22, 0, .1)
    elif y == "snip": pose(B, t, snip(), .13 if s.get("doux") else .30, .1, .15)
    elif y == "carte": pose(B, t, air(.22, .5, 700, 4200), .11, -.6 + .3 * i); pose(B, t + .10, clic(900 + 120 * i, .04, 100), .18, -.6 + .3 * i, .2)
    elif y == "bien": [pose(Q, t + .08 * k, verre(n, 1.4), .085, -.6 + 1.2 * i, .5) for k, n in enumerate((79, 84))]
    elif y == "coupe": pose(B, t, snip(), .30, -.35 + .08 * i, .15); pose(B, t + .06, glisse(700 - 40 * i, 240, .16, 9), .07, -.35 + .08 * i, .2)
    elif y == "milieu": pose(B, t, grave(1.6, 38, 3.4, 120), .95, 0, .4); pose(B, t, claque(), .22, 0, .4); [pose(Q, t, cloche(n, 2.6), .085, pn, .9) for n, pn in ((45, 0), (52, -.4), (57, .4))]; pose(B, t + .9, grillons(1.4), .018, .5, .5)
    elif y == "sort": pose(B, t, glisse(170, 980, .24, 4), .24, 0, .2); [pose(Q, t + .22 + .07 * k, verre(n, 1.1), .075, .2 * k, .5) for k, n in enumerate((76, 79, 84))]
    elif y == "sort2": pose(B, t, glisse(200, 900, .18, 5), .14, -.7, .2)
    elif y == "recule": pose(B, t, air(1.0, .45, 200, 2200), .20, 0, .3)
    elif y == "mesure": pose(B, t, glisse(420, 760, .35, 4), .07, 0, .3); [pose(B, t + .40, clic(1200, .04, 100), .16, pn, .2) for pn in (-.7, .7)]
    elif y == "gouffre": pose(Q, t, sifflet(64, 45, 1.3), .07, -.6, .9); pose(B, t + .25, air(1.8, .5, 90, 500), .22, 0, .5)
    elif y == "quatre": pose(B, t, grave(.6, 52, 8, 60), .34); [pose(B, t + .10 + .12 * k, bulle(300 + 70 * k, 560 + 110 * k, .13), .20, -.6 + .4 * k, .3) for k in range(4)]
    elif y == "saut": u = T(.34); pose(Q, t, np.sin(2 * np.pi * np.cumsum((210 + 34 * i) * (1 + 1.1 * u / .34) + 18 * np.sin(2 * np.pi * 24 * u)) / SR) * np.exp(-u * 6), .20, -.7 + .4 * i, .25)
    elif y == "atterrit": pose(B, t, bois(300 + 40 * i, .12, 36), .26, -.5 + .4 * i, .2); pose(Q, t, vibra((72, 76, 79, 84)[i], .9), .13, -.5 + .4 * i, .5)
    elif y == "livre": pose(B, t, grave(.9, 42, 6, 110), .85, .4, .3); pose(B, t, bois(120, .3, 14), .42, .4, .2); pose(B, t + .02, air(.35, .2, 300, 2600), .16, .4)
    elif y == "chapitre": pose(B, t, bulle(420, 1050, .14), .22, .1, .3); pose(B, t + .08, air(.30, .4, 900, 5200), .10, .1); [pose(Q, t + .12 + .07 * k, verre(n, 1.0), .06, 0, .5) for k, n in enumerate((79, 83, 86))]
    elif y == "lampe": pose(B, t, clic(800, .06, 60), .34, .2, .3); u = T(.8); pose(B, t, filt(np.sign(np.sin(2 * np.pi * 100 * u)), [200, 1800], "band") * np.exp(-u * 6) * (1 - .8 * ((u > .10) & (u < .16))), .05, .2, .2); [pose(Q, t + .16, cloche(n, 1.8), .06, .2, .7) for n in (76, 83)]
    elif y == "yeux": pose(B, t, glisse(620, 1080, .12, 8), .13, -.2, .3); pose(B, t + .10, glisse(1080, 700, .10, 9), .09, .2, .3)
    elif y == "bloc": pose(B, t, bois(500 + 40 * i, .10, 40), .28, -.6 + .13 * i, .2); pose(Q, t, vibra((60, 62, 64, 65, 67, 69, 71, 72, 74, 76)[i] + 12, 1.0), .15, -.6 + .13 * i, .5)
    elif y == "ferme": pose(B, t, air(.5, .4, 2600, 260), .20, .3, .2)
    elif y == "dix": pose(B, t, grave(.9, 50, 6, 110), .62, 0, .3); pose(B, t, claque(), .22, 0, .3); [pose(Q, t, cloche(n, 1.6), .075, 0, .6) for n in (72, 79)]
    elif y == "tac": pose(Q, t, vibra((60, 62, 64, 65, 67, 69, 71, 72, 74, 76)[i] + 12, 1.0), .13, .3 * (-1) ** i, .5); pose(B, t, bois(900 + 40 * i, .06, 70), .10, .3 * (-1) ** i, .15)
    elif y == "plonge": pose(B, t, air(1.1, .45, 140, 1900), .22, 0, .4); pose(Q, t, sifflet(72, 55, 1.0), .05, 0, .7)
    elif y == "espoir": pose(B, t, glisse(230, 820, .30, 4), .12, 0, .3); [pose(Q, t + .12 * k, verre(n, 2.0), .070, -.3 + .2 * k, .8) for k, n in enumerate((67, 72, 76, 79))]
    elif y == "arrivee": pose(B, t, claque(), .20, .6, .4); pose(B, t, glisse(900, 2400, .18, 8), .06, .6, .4); pose(B, t, foule(.45), .10, .4, .5); [pose(Q, t + .03 * k, cloche(n, 1.0), .085, .5 - .2 * k, .6) for k, n in enumerate((72, 76, 79, 84))]

# ---------- musique ----------
def nappe(t0, t1, notes, g, coupe, att=.6, rel=.5):
    d = t1 - t0
    if d < .3: return
    t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose("musique", t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.5 for h in range(1, 7)) * env, coupe) * g, .045, pn, .45)
def mesure(t0, t1, bpm): k = max(4, round((t1 - t0) * bpm / 60)); return k, (t1 - t0) / k                      # nombre entier de temps : les raccords tombent juste
HAUT = ((48, 60, 64, 67), (45, 60, 64, 69), (41, 60, 65, 69), (43, 59, 62, 67))                                    # do, la m, fa, sol
BASSE = ((45, 57, 60, 64), (41, 57, 60, 65), (38, 57, 62, 65), (40, 56, 59, 64))                                    # la m, fa, ré m, mi
RIFF = (0, 2, 1, 3, 2, 1, 3, 2)
def marche(t0, t1, accords, niveau=1, bpm=118, dep=0, oct=12, g=1.0):
    """petit pas d'escargot : contrebasse sautillante, cordes pincées, sifflement"""
    if t1 - t0 < 1: return
    n, b = mesure(t0, t1, bpm)
    for k in range(n * 2):
        t = t0 + b * k / 2 + (b * .07 if k % 2 else 0); q = k % 8; ac = accords[(dep + k // 8) % 4]
        if q in (0, 3, 4, 6): pose("musique", t, contre(ac[0] - 12 * (ac[0] > 47) + (0, 0, 0, 7, 0, 0, 7, 0)[q], min(.42, b * .8)), .24 * g)
        pose("musique", t, pince(ac[1 + RIFF[q] % 3] + oct * (RIFF[q] == 3 or q == 0), .30, 2900), (.105 if q % 2 else .125) * g, .5 * np.sin(k * 1.9), .3)
        if niveau >= 1 and q % 4 == 2: pose("musique", t, doigts(), .14 * g, .25, .3)
        if niveau >= 2: pose("musique", t, charley(.04, 110), (.055 if q % 2 else .03) * g, -.3)
        if niveau >= 2 and q % 4 == 0: pose("musique", t, grave(.26, 50, 15, 80), .36 * g)
        if niveau >= 2 and q in (0, 3, 6): pose("musique", t, vibra(ac[1 + q // 3] + 12, .6), .075 * g, .3, .4)
        if niveau >= 3 and q % 4 == 2: pose("musique", t, claque(), .13 * g, 0, .25)
marche(X["depart"], X["forme"], BASSE, 1, 112); nappe(X["forme"], X["debut"], [48, 55, 60, 64], .55, 700, .4, .3); marche(X["forme"] + .9, X["debut"], HAUT, 1, 116)
marche(X["debut"], X["fin"], HAUT, 2, 124); marche(X["fin"], X["bas"], HAUT, 3, 136, 2); nappe(X["sprint"], X["bas"], [60, 64, 67, 72], .40, 1500, .6, .2)
nappe(X["bas"] + .5, X["test"], [33, 45, 52, 55, 60], .75, 430, .9, .4)
marche(X["test"], X["coins"], BASSE, 1, 108, g=.9); marche(X["coins"], X["milieu"] - .12, BASSE, 2, 116, 2, 0)
nappe(X["milieu"] + .05, X["la"], [33, 40, 45, 52], .80, 380, .4, .4)
marche(X["la"] + .1, X["astuce"], BASSE, 1, 104, g=.8); marche(X["astuce"], X["gouffre"], HAUT, 1, 114); nappe(X["gouffre"], X["semaine"], [33, 45, 51, 57], .75, 420, .3, .2)
marche(X["semaine"] + .1, X["livre"], HAUT, 2, 128); marche(X["livre"], X["rue"], HAUT, 2, 120, 1); marche(X["rue"], X["deux"], BASSE, 1, 112, 1); nappe(X["lampe"], X["deux"], [53, 60, 64, 69], .55, 1200, .3, .4)
marche(X["deux"], X["preuve"], HAUT, 2, 122); marche(X["preuve"], X["dix"], HAUT, 1, 122, 2)
marche(X["dix"], X["jour"], HAUT, 3, 132); nappe(X["dix"], X["jour"], [60, 64, 67, 72], .42, 1500, .5, .3)
nappe(X["jour"], X["plonge"] + .3, [41, 53, 57, 60, 64], .75, 800, .4, .5); nappe(X["plonge"] + .3, X["espoir"], [45, 52, 57, 60, 64], .70, 620, .4, .4); nappe(X["espoir"], DUR - .35, [36, 48, 55, 60, 64, 67], .80, 1100, .5, .3)
for k, t in enumerate(np.arange(X["jour"] + .3, DUR - .9, .46)): pose("musique", t, verre((72, 76, 79, 77, 76, 72, 69, 72, 74, 76, 79, 84, 83, 79, 84, 88, 86, 84)[k % 18], 1.8), .050, .4 * np.sin(k * 2), .8)
pose("motif", .0, vibra(72, 1.4), .10, 0, .6); pose("motif", .0, contre(36, .5), .30, 0, .2)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; v = traite_voix(filt(v, 85, "high", o=4), N); voix = np.stack([v, v], 1); bus["reverb"] += voix * .03
rev = piece(bus["reverb"], N, 1.7, 3.9); env = filt(np.abs(v), 5, o=1); duck = (1 - .55 * np.clip(env / .07, 0, 1))[:, None]
fond = bus["musique"] * .84 * duck + (bus["bruit"] * .74 + bus["motif"] * .85) * (.42 + .58 * duck) + rev * .43 * (.35 + .65 * duck); mix = fond + voix
mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]; mix = np.tanh(mix * 1.12) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:8s} ensemble {db(mix[z]):6.1f} dB, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
