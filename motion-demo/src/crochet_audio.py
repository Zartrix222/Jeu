"""Bande-son du film « crochet ». Usage : python crochet_audio.py build/crochet.json build/crochet.wav
Le motif de la boîte (ré sol si la fa♯) s'arrête une note trop tôt à chaque fois ; le sol qui manque n'arrive qu'à l'ouverture. Silence total pendant l'arrêt sur image."""
import json, os, sys
import soundfile as sf
from synthe import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]; B = "bruit"
A = os.path.join(os.path.dirname(__file__), "..", "assets", "crochet"); bus = {k: np.zeros((N, 2)) for k in ("musique", "bruit", "motif", "reverb")}
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]; p = (np.clip(pan, -1, 1) + 1) * np.pi / 4; st = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.414 * g; bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
def metal(f, d=.9, k=5): t = T(d); return sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * k * (1 + .5 * j)) for j, (r, a) in enumerate(((1, 1), (2.32, .6), (3.87, .4), (5.13, .25)))) * np.minimum(1, t / .002)      # hameçon
def coeur(): x = np.zeros(int(.42 * SR)); a = grave(.2, 52, 22, 55); x[:len(a)] += a; b = grave(.2, 46, 24, 40) * .7; i = int(.17 * SR); x[i:i + len(b)] += b; return x
def bille(v=1): return glisse(210 + 60 * v, 90, .16, 18) + .5 * bois(300, .16, 60)
def coffre(): return bois(170, .16, 26) + .7 * bois(240, .16, 40)
MOTIF = (74, 79, 83, 81, 78)                                                                   # ré sol si la fa♯ : il manque le sol
def motif(t, g, pas=.16, n=5, rev=1.0): [pose("motif", t + pas * k, verre(m, 2.2), g * (1 if k < 4 else 1.15), -.4 + .2 * k, rev) for k, m in enumerate(MOTIF[:n])]
SOL = (67, 71, 74, 79, 83, 86, 91)
for s in I["sons"]:
    t, y, i = s["t"], s["type"], s.get("i", 0); p = (i % 3 - 1) * .5
    if y == "debut": motif(t + .02, .10); pose(B, t, grave(1.0, 43, 5, 60), .40, 0, .3)
    elif y == "secoue": f = s["fort"]; [pose(B, t + dt, coffre(), (.34 if f else .13) * v, (-.7 if not f else 0) + pn, .2) for dt, v, pn in ((0, 1, -.1), (.09, .7, .1), (.19, .5, 0))]; motif(t + .05, .085 if f else .040)
    elif y == "fil": pose(B, t, air(.5, .4, 900, 6000), .06, p, .2); pose("motif", t + .2, metal(880 + 90 * i, .6, 8), .018, p, .8)
    elif y == "crochet": pose(B, t, metal(620 + 95 * i, .9, 6), .055, -.6 + .4 * i, .6); pose(B, t, clic(1800, .04, 100), .12, -.6 + .4 * i)
    elif y == "vol": pose(B, t, air(.72, .5, 260, 4200), .26, -.3, .2); pose(B, t + .60, coffre(), .26, -.7 if not s.get("retour") else 0, .2)
    elif y == "fenetre": pose(B, t, air(.62, .55, 180, 3000), .24, 0, .2); pose(B, t + .44, grave(.4, 52, 12, 60), .24, 0, .1)
    elif y == "tire": pose(B, t - .30, air(.32, .8, 700, 5200), .12, .1); pose(B, t - .04, metal(540, .8, 7), .075, .1, .5); pose(B, t - .02, clic(1500, .05, 90), .26, .1); pose(B, t + .06, air(.55, .62, 240, 4200), .30, .1, .2)
    elif y == "numero": pose(B, t, grave(.7, 48, 8, 80), .60, 0, .2); pose("motif", t, pince(SOL[i] - 12, .9, 3600), .20, 0, .7); pose("motif", t + .10, pince(SOL[i], .9, 4200), .16, 0, .7)
    elif y == "point": pose(B, t, clic(1100, .05, 90), .24, 0, .4)
    elif y == "rebond": pose(B, t, bille(s["v"]), .42 * s["v"] + .08, .5 - .3 * (1 - s["v"]), .25)
    elif y == "rate": pose(B, t + .08, grave(.6, 58, 8, 90), .66, 0, .2); pose(B, t + .08, claque(), .20, 0, .3); [pose("motif", t + .1 + .13 * k, pince(n, .7, 1800), .15, 0, .4) for k, n in enumerate((62, 61, 60))]
    elif y == "oeil": pose(B, t, glisse(500, 1250, .13, 10), .13, .3, .4); pose(B, t + .12, clic(2200, .04, 120), .14, .3, .3)
    elif y == "arrive": k = .5 if s.get("bas") else 1; pose("motif", t, verre(86 if k == 1 else 74, 1.6), .13, .5, .8); pose(B, t, clic(1300 * k, .04, 110), .16, .5)
    elif y == "paupiere": pose(B, t, air(.7, .5, 160, 1500), .22, 0, .5); pose("motif", t + .1, verre(66, 2.8), .10, -.3, 1.0); pose("motif", t + .1, verre(72, 2.8), .08, .3, 1.0)
    elif y == "regard": pose(B, t, grave(1.3, 40, 4, 80), .62, 0, .4); [pose("motif", t, verre(n, 2.4), .07, pn, 1.0) for n, pn in ((78, -.4), (79, .4))]
    elif y == "cil": pose(B, t + .06, air(.14, .4, 700, 2600), .10, 0, .3)
    elif y == "tetine": [pose("motif", t + .09 * k, glisse(520 * r, 700 * r, .12, 14), .10, .5, .4) for k, r in enumerate((1, 1.26))]
    elif y == "mur": [pose(B, t + .06 * k, clic(700 + 70 * (k % 9), .03, 150), .11, .8 * np.sin(k * 2.1), .15) for k in range(12)]; pose(B, t, air(1.0, .5, 220, 3600), .20, 0, .2)
    elif y == "stop": u = T(.30); pose(B, t - .10, np.sin(2 * np.pi * np.cumsum(330 * np.maximum(.05, 1 - u / .30) ** 1.3) / SR) * np.minimum(1, (.30 - u) / .03) + .3 * filt(rng.standard_normal(len(u)), 900) * (1 - u / .30), .22)          # la bande s'arrête
    elif y == "reprise": pose(B, t, grave(.9, 46, 6, 100), .72, 0, .3); pose(B, t, claque(), .22, 0, .3); [pose("motif", t, verre(n, 2.0), .08, pn, .8) for n, pn in ((67, -.4), (74, 0), (79, .4))]
    elif y == "balaye": pose(B, t, air(.62, .6, 260, 5200), .30, .3, .15)
    elif y == "revient": pose(B, t - .02, air(.26, .7, 600, 2600), .20, .2); pose(B, t + .10, bille(1), .34, 0, .3); pose(B, t + .10, metal(560, .6, 9), .05, 0, .4)
    elif y == "barre": [pose(B, t + .75 * (1 - (1 - k / 14) ** .5), clic(600 + 60 * k, .025), .13, -.6 + .08 * k, .1) for k in range(15)]; pose("motif", t + .78, verre(83, 1.8), .12, .4, .7)
    elif y == "boite_dialogue": pose(B, t, glisse(420, 620, .12, 16), .16, 0, .3); pose(B, t + .07, clic(1500, .04, 110), .16)
    elif y == "esquive": pose(B, t, glisse(900, 260, .24, 7), .17, -.4, .4)
    elif y == "clic": pose(B, t, clic(1900, .05, 90), .30, .1, .3); pose("motif", t + .03, verre(86, 1.6), .13, .1, .7)
    elif y == "trouve": pose("motif", t, pince(SOL[i] - 0, .5, 4200), .10, -.6 + .24 * i, .4); pose(B, t, clic(1200 + 120 * i, .03, 130), .10, -.6 + .24 * i)
    elif y == "curseur": pose(B, t, clic(1250, .03, 160), .15, 0, .3)
    elif y == "pas": pose(B, t, grave(.5, 56, 10, 80), .46, 0, .2)
    elif y == "monte": d = s["d"]; u = T(d); pose(B, t, filt(rng.standard_normal(len(u)), [400, 5200], "band") * (u / d) ** 2.4, .16, 0, .3); h = 0; k = 0
    elif y == "ouvre": pose(B, t, coffre(), .46, 0, .3); pose(B, t + .02, grave(1.8, 41, 3, 90), .90, 0, .5); pose(B, t + .05, air(1.6, .25, 300, 6400), .26, 0, .6)
    elif y == "temps": [pose("motif", t + .05 * k, verre(n, 3.4), .13 - .008 * k, -.6 + .2 * k, 1.1) for k, n in enumerate(SOL)]; pose("motif", t, verre(55, 3.2), .14, 0, .8)          # le sol qui manquait
    elif y == "carte": pose(B, t, clic(900 + 80 * i, .03, 140), .12, .8 * np.sin(i * 2.3), .15); pose(B, t, air(.2, .4, 900, 4600), .07, .8 * np.sin(i * 2.3))
    elif y == "coche": pose("motif", t, pince(SOL[i], .6, 4600), .14, -.4 + .2 * i, .5); pose(B, t, clic(1500 + 100 * i, .03, 130), .14, -.4 + .2 * i)
    elif y == "boucle": [pose("motif", t + .07 * k, verre(n, 2.4), .11, -.3 + .2 * k, 1.0) for k, n in enumerate((79, 83, 86, 91))]

# ---------- musique : sol majeur, électronique douce ----------
ACC = ([43, 59, 62, 66, 69], [40, 59, 62, 67, 71], [36, 59, 64, 67, 71], [38, 57, 60, 66, 69])
def nappe(t0, t1, notes, g, coupe, att=.6, rel=.5):
    d = t1 - t0
    if d < .3: return
    t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose("musique", t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.5 for h in range(1, 7)) * env, coupe) * g, .045, pn, .45)
def groove(t0, t1, niveau=1, bpm=112, acc0=0):
    """nombre entier de temps entre t0 et t1 : la mesure tombe sur les raccords. 1 : basse et cordes pincées ; 2 : charley et claque"""
    temps = max(2, round((t1 - t0) * bpm / 60)); b = (t1 - t0) / temps
    for k in range(temps * 4):
        t = t0 + b * k / 4; q = k % 16; ac = ACC[(acc0 + k // 16) % 4]
        if q % 4 == 0: pose("musique", t, grave(.30, 50, 14, 80), .40)
        if q in (0, 3, 6, 10, 13): pose("musique", t, contre(ac[0], min(b * .7, .4)), .20)
        if q % 2 == 0 or q in (7, 13): pose("musique", t, pince(ac[1 + (k * 3 // 2) % 4] + 12 * (q in (6, 13)), .32, 2500 + 500 * niveau), .068, .55 * np.sin(k * 1.7), .35)
        if niveau >= 2 and q % 4 == 2: pose("musique", t, charley(.07, 60), .065, .25)
        if niveau >= 2 and q in (4, 12): pose("musique", t, claque(), .085, -.1, .25)
        if niveau >= 2 and q % 2 == 1: pose("musique", t, charley(.03, 130), .030, -.35)
    for k in range(0, temps, 4): nappe(t0 + b * k, min(t1, t0 + b * (k + 4)), ACC[(acc0 + k // 4) % 4][1:], .34, 700, .15, .25)
nappe(0, X["vol"], [43, 50, 57, 62], .72, 520, .25, .5); [pose("musique", t, coeur(), .30) for t in np.arange(1.0, X["vol"] - .3, 1.07)]
groove(X["crochets"], X["un"], 1); groove(X["un"], X["fixe"] - .1, 2, 112, 2)
[pose("musique", t, clic(900 if k % 2 else 1300, .04, 120), .10, 0, .3) for k, t in enumerate(np.arange(X["fixe"] + .5, X["balle"] - .1, .5))]; nappe(X["fixe"], X["balle"], [38, 45], .5, 260, .8, .06)
groove(X["rejoue"], X["deux"], 2); groove(X["deux"], X["yeux"] - .15, 1, 112, 2)
nappe(X["yeux"], X["bebe"], [40, 47, 54, 55], .85, 620, .4, .2); [pose("musique", t, coeur(), .42) for t in np.arange(X["yeux"] + .5, X["bebe"] - .3, .86)]
nb = max(4, round((X["trois"] - X["bebe"]) / .27)); [pose("musique", X["bebe"] + (X["trois"] - X["bebe"]) * k / nb, verre((79, 83, 86, 83, 88, 86, 83, 81)[k % 8], 1.1), .055, .5 * np.sin(k), .5) for k in range(nb)]; nappe(X["bebe"], X["trois"], [55, 62, 67, 71], .5, 900, .2, .2)
groove(X["trois"], X["mur"], 1); groove(X["mur"], X["stop"], 2, 112)
nappe(X["reprise"], X["quatre"], [40, 52, 59, 62, 67], .8, 760, .1, .3); [pose("musique", t, coeur(), .34) for t in np.arange(X["reprise"] + .55, X["quatre"] - .3, .7)]
groove(X["quatre"], X["barre"], 1); groove(X["barre"], X["cinq"], 2, 120, 2)
nappe(X["cinq"], X["boite"], [38, 45, 57, 60, 66], .8, 640, .3, .3); nappe(X["boite"], X["attend"], [43, 50, 57, 62], .72, 520, .3, .3); [pose("musique", t, coeur(), .32) for t in np.arange(X["boite"] + 1.0, X["monte"] - .2, 1.0)]
nappe(X["attend"], X["ouvre"] - .12, [38, 50, 57, 60, 66], .85, 900, .4, .08); nappe(X["ouvre"] + .3, X["recap"], [31, 43, 55, 62, 67, 71, 74], .80, 1300, .3, .5)
[pose("musique", t, clic(1200, .04, 120), .13, 0, .5) for t in np.arange(np.ceil(X["temps"]), X["recap"], 1.0)]; [pose("musique", t, grave(.3, 50, 14, 60), .26) for t in np.arange(np.ceil(X["temps"]), X["recap"], 1.0)]          # une seconde, un battement
groove(X["recap"], X["fin"], 2); nappe(X["fin"], DUR - .5, [43, 50, 59, 62, 67], .72, 640, .2, .5)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; v = traite_voix(v, N); voix = np.stack([v, v], 1); bus["reverb"] += voix * .03
rev = piece(bus["reverb"], N, 1.8, 3.8); env = filt(np.abs(v), 5, o=1); duck = (1 - .55 * np.clip(env / .07, 0, 1))[:, None]
fond = bus["musique"] * .95 * duck + (bus["bruit"] * .74 + bus["motif"] * .85) * (.42 + .58 * duck) + rev * .45 * (.35 + .65 * duck); mix = fond + voix
a, b = int((X["stop"] + .22) * SR), int((X["reprise"] - .01) * SR); n = int(.05 * SR); mix[a - n:a] *= np.linspace(1, 0, n)[:, None]; mix[a:b] = 0                # vrai silence
mix[-int(.06 * SR):] *= np.linspace(1, 0, int(.06 * SR))[:, None]; mix = np.tanh(mix * 1.12) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
