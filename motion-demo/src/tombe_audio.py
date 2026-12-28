"""Bande-son du film « Relève-toi ! ». Usage : python tombe_audio.py build/tombe.json build/tombe.wav
D'abord une fausse bonne méthode (petite musique joyeuse, pluie de croix, cloche de verre), qu'une panne arrête net ; puis le synthé, en do mineur, à 128 à la minute :
son dessin tombe de tout son long, puis remonte note par note. À la fin il ne fait plus que monter, comme l'escalier."""
import json, os, sys
import soundfile as sf
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "tombe"); bus = ouvre(N)
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def tinte(f, d=.45): t = T(d); return sum(np.sin(2 * np.pi * f * r * t + r) * a * np.exp(-t * k) for r, a, k in ((1, 1, 13), (1.47, .7, 17), (2.09, .55, 22), (2.56, .4, 28), (3.9, .25, 40))) * np.minimum(1, t / .0008)      # une pièce
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def couic(f): t = T(.13); q = t / .13; return np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.sin(np.pi * q))) / SR) * np.sin(np.pi * q) ** .7 * (1 + .3 * np.sin(2 * np.pi * 2 * f * t))      # un petit jouet qu'on presse
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "joie":      # petite musique de jeu télévisé : do, fa, sol, en notes pincées
        b = .15
        for j in range(int(d / b)):
            ac = ((60, 64, 67, 72), (65, 69, 72, 77), (67, 71, 74, 79))[(j // 8) % 3]; pose("faux", t + j * b, pince(ac[(0, 2, 1, 3, 2, 1, 3, 2)[j % 8]] + 12, .5, 5200), .16, .4 * (-1) ** j, .25)
            if j % 4 == 0: pose("faux", t + j * b, contre(ac[0] - 24, .5), .34, 0, .05); pose("faux", t + j * b, grave(.3, 52, 12, 90), .45)
            if j % 4 == 2: pose("faux", t + j * b, claque(), .30, .1, .15); [pose("faux", t + j * b, cuivre(n_, .16), .045, pn, .3) for n_, pn in zip(ac[:3], (-.5, 0, .5))]
            pose("faux", t + j * b, charley(.04, 110), .10, .3, .05)
    elif y == "caisse": [pose("faux", t + .07 * j, cloche(f, .9, 6), .17, -.2 + .4 * j, .4) for j, f in enumerate((2093, 2637))]; pose("faux", t, tole(520, .35, 18), .16, 0, .2)
    elif y == "inquiet":
        u = T(d); q = np.minimum(1, u / (d * .8))
        for n_, g in ((33, .34), (40, .20), (34, .12)): pose("faux", t, bords(filt(sum(np.sin(2 * np.pi * midi(n_) * h * u + h) / h ** 1.1 for h in range(1, 14)), 520) * (.4 + .6 * q), .05, .02), g, 0, .3)
        for n_, pn in ((76, -.6), (77, .6)): pose("faux", t, bords(filt(sum(np.sin(2 * np.pi * midi(n_) * h * (1 + .0018 * e) * u + h * n_) / h for h in range(1, 9) for e in (-1, 1)), 4200) * q ** 1.4 * (.6 + .4 * np.sin(2 * np.pi * 8 * u + n_)), .05, .02), .030, pn, .5)
    elif y == "panne": u = T(.60); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(np.geomspace(210, 24, len(u)) * h) / SR) / h for h in range(1, 10)), 2400), .005, .12), .30, 0, .3); pose(B, t, tole(120, .6, 10), .30, 0, .4)
    elif y == "fouet": pose(B, t - .06, air(.34, .55, 300, 4600), .36, p, .12)
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "coup": pose(B, t, coup(i), .64 + .05 * i, 0, .22)
    elif y == "pas": pose(B, t, bois(120 + 26 * (i % 2), .10, 40), .30 * k, .2 * (-1) ** i, .15); pose(B, t, grave(.14, 70, 24, 90), .34 * k)
    elif y == "chuteair": pose(B, t, bords(chute_(1500, 260, .30), .02, .04), .10 * k, 0, .2); pose(B, t, air(.30, .75, 260, 2400), .34 * k, 0, .1)
    elif y == "bulle": pose(B, t, glisse(360 + 60 * i, 820 + 90 * i, .11, 9), .20, -.2 + .2 * i, .3); pose(B, t + .09, glisse(520 + 60 * i, 1100 + 90 * i, .09, 10), .13, .2, .3)
    elif y == "grince": u = T(.6); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum((150 - 50 * u / .6 + 10 * np.sin(2 * np.pi * 21 * u)) * h) / SR) / h for h in range(1, 14)), [400, 2800], "band") * (.6 + .4 * np.sin(2 * np.pi * 21 * u)), .08, .15), .17, .2, .4)
    elif y == "rebours": pose(B, t, bip(660 * 2 ** (i / 12), .16) + .4 * bip(1320 * 2 ** (i / 12), .16), .22, 0, .25); pose(B, t, tole(170 - 16 * i, .7, 9), .26, .5 * (-1) ** i, .5); pose(B, t, grave(.5, 60 - 4 * i, 8, 130), .75, 0, .3)
    elif y == "plein": pose(B, t, explose(2.0), .55, 0, .3); [pose(Q, t + .045 * j, cloche(midi(n_), 1.4, 4), .10, -.6 + .2 * j, .4) for j, n_ in enumerate((79, 83, 86, 91, 95, 98, 103))]
    elif y == "montee":
        u = T(d); q = u / d; x = np.stack([filt(rng.standard_normal(len(u)), [500, 7000], "band") * q ** 2.2 for _ in range(2)], 1); pose(B, t, bords(x, .05, .02), .20); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(82.4 * h * 2 ** (1.6 * q)) / SR) / h for h in (1, 2, 3, 4)), 2600) * q ** 1.4, .05, .02), .10, 0, .2)
        j = 0; a = 0
        while a < d - .05: pose(MU, t + a, claque(), .05 + .20 * (a / d) ** 1.5, .15 * (-1) ** j, .1); a += .24 * (1 - .62 * a / d); j += 1
    elif y == "perce": pose(B, t, explose(3.0), .98, 0, .2); [pose(B, t + .02 * j, tole(300 + 130 * j, .5, 12), .09, -.5 + .25 * j, .2) for j in range(5)]
    elif y == "tole": pose(B, t, tole(330, .7, 8), .24, 0, .4)
    elif y == "retourne": pose(B, t - .05, air(.36, .5, 300, 5200), .46, 0, .2); [pose(B, t + .06 + .03 * j, cloche(f, .7, 8), .12, -.3 + .3 * j, .35) for j, f in enumerate((1320, 1760, 2640))]
    elif y == "gong": pose(B, t, tole(82, 2.0, 2.6), .42, 0, .6); [pose(B, t + .04 * j, cloche(660 + 210 * j, .8, 7), .08, -.4 + .4 * j, .4) for j in range(3)]
    elif y == "tampon": pose(B, t, bois(140, .22, 24), .72, 0, .2); pose(B, t, bruit(.18, 200, 2400) * np.exp(-T(.18) * 26), .50, 0, .15)
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "atterrit": pose(B, t, grave(.5, 56, 9, 110), .80 * k, 0, .2); pose(B, t, bruit(.25, 120, 1100) * np.exp(-T(.25) * 20), .45 * k, 0, .2)
    elif y == "bascule": pose(B, t, air(d + .1, .55, 160, 1900), .46, 0, .2); pose(B, t + d * .3, seme(np.random.default_rng(23), 60, d * .6, lambda g: bois(g.uniform(900, 2600), .06, 70)), .10, 0, .2)
    elif y == "accord": [pose(Q, t + .04 * j, cloche(midi(n_), 1.2, 5), .09, -.6 + .2 * j, .4) for j, n_ in enumerate((77, 81, 84, 89, 93, 96))]
    elif y == "presence": [pose(Q, t + .16 * j, vibra(n_, 1.8), .10, .5 - .15 * j, .6) for j, n_ in enumerate((69, 72, 76, 83))]
    elif y == "croix": pose("faux", t, seme(np.random.default_rng(31), 80, d, lambda g: bois(g.uniform(300, 900), .10, 42) + .35 * tinte(g.uniform(900, 1700), .10), .8), .20, 0, .2)
    elif y == "balaye": pose("faux", t - .05, air(.6, .3, 400, 6000), .55, .3, .2); [pose("faux", t + .05 * j, cloche(midi(n_), 1.1, 5), .12, -.5 + .2 * j, .4) for j, n_ in enumerate((79, 83, 86, 91, 95))]
    elif y == "fauteuil": pose("faux", t, grave(.30, 74, 16, 80), .7); pose("faux", t, bruit(.22, 150, 1300) * np.exp(-T(.22) * 18), .45, 0, .15); pose("faux", t + .30, bords(chute_(300, 190, .16) * (.6 + .4 * np.sin(2 * np.pi * 40 * T(.16))), .01, .05), .13, .1, .2)
    elif y == "descend": pose("faux", t, bords(chute_(1300, 420, .46), .03, .06), .09, 0, .3)
    elif y == "dome": pose("faux", t, cloche(1046, 1.6, 4), .20, 0, .5); pose("faux", t + .01, cloche(1568, 1.2, 5), .10, .2, .5); pose("faux", t, grave(.4, 52, 10, 90), .55)
    elif y == "buzz": u = T(.34); pose("faux", t + .1, bords(np.sign(np.sin(2 * np.pi * (196 - 34 * i) * u)) * .5 + np.sin(2 * np.pi * (196 - 34 * i) * u), .005, .04), .09, 0, .15)
    elif y == "ecg": pose(B, t, bip(988, .10), .20, .15, .3)
    elif y == "plat": pose(B, t, bords(bip(988, d), .01, .12), .12, 0, .3)
    elif y == "vent": pose(B, t, bords(np.stack([filt(rng.standard_normal(len(T(d))), [260, 1500], "band") * (.6 + .4 * np.sin(2 * np.pi * 1.3 * T(d) + pn)) for pn in (0, 1.4)], 1), .08, .12), .16, 0, .1)
    elif y == "culbutes": pose(B, t, seme(np.random.default_rng(37), int(44 * d), d, lambda g: grave(.16, g.uniform(110, 190), 26, 90) * .8 + np.pad(couic(g.uniform(620, 980)) * .35, (0, len(T(.16))))[:len(T(.16))]), .30, 0, .2)
    elif y == "petitpas": pose(B, t, bois(330 + 60 * i, .07, 52), .20 * k, .15 * (-1) ** i, .15); pose(B, t, grave(.09, 120, 34, 70), .20 * k)
    elif y == "stylo": [pose(B, t + .13 * j, bords(bruit(.09, 2600, 7600) * (.5 + .5 * np.sin(2 * np.pi * 38 * T(.09))), .01, .03), .16, .5 * (-1) ** j, .1) for j in range(6)]
    elif y == "flop": pose(B, t, bruit(.14, 160, 1500) * np.exp(-T(.14) * 30), .42, 0, .12); pose(B, t, grave(.18, 96, 20, 90), .50); pose(B, t + .01, couic(560 * 2 ** (i / 14)), .13, .3 * (-1) ** i, .2)
    elif y == "effort": u = T(d); q = u / d; pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum((150 + 210 * q ** 1.5) * h * (1 + .012 * np.sin(2 * np.pi * 13 * u))) / SR) / h for h in range(1, 8)), 1900) * (.4 + .6 * q), .04, .05), .13, 0, .25)
    elif y == "froisse": pose(B, t, seme(np.random.default_rng(43), 34, .26, lambda g: bruit(.03, 1800, 8000) * np.exp(-T(.03) * 90), 1.0, .1), .22, .1, .1); pose(B, t + .16, glisse(620, 360, .10, 12), .12, .2, .2)
    elif y == "larmes": u = T(d); pose(B, t, bords(np.stack([filt(rng.standard_normal(len(u)), [1200, 5200], "band") * (.6 + .4 * np.sin(2 * np.pi * 11 * u + pn)) for pn in (0, 2)], 1), .04, .10), .13, 0, .15); [pose(B, t + a, bords(chute_(720, 430, .30) * (1 + .25 * np.sin(2 * np.pi * 12 * T(.30))), .02, .08), .11, -.2, .3) for a in (.10, .44) if a + .3 < d]
    elif y == "manche": pose(B, t, bois(420, .16, 26), .95, 0, .2); pose(B, t, tole(260, .35, 16), .22, 0, .25); u = T(.62); pose(B, t + .03, bords(np.sin(2 * np.pi * np.cumsum(190 + 70 * np.exp(-u * 5) * np.sin(2 * np.pi * 21 * u)) / SR) * np.exp(-u * 5), .004, .1), .26, .1, .25)
    elif y == "pouf": pose(B, t, bruit(.40, 200, 3600) * np.exp(-T(.40) * 11), .42, 0, .25); pose(B, t, glisse(980, 240, .22, 8), .16, 0, .3)
    elif y == "toc": pose(B, t, bois(180, .14, 30), .75, .1, .2); pose(B, t, grave(.16, 82, 22, 90), .5)
    elif y == "bloc": pose(B, t, grave(.40, 62 + 5 * i, 11, 120), .85, 0, .2); pose(B, t, bois(150 + 26 * i, .16, 28), .60, .2, .2); pose(B, t, tole(170 + 30 * i, .4, 14), .14, .2, .3)
    elif y == "marche":      # une note par marche : elles montent, comme lui
        g_ = (60, 63, 65, 67, 70); n_ = 60 + (i // 5) * 12 + (0, 3, 5, 7, 10)[i % 5] if not s.get("f") else (60, 62, 63, 65, 67, 68, 70, 72, 74, 75, 77, 79, 80, 82, 84, 86, 87, 89, 91, 92, 94, 96)[min(i, 21)]
        pose(Q, t, vibra(n_, .7), .20, .3 * (-1) ** i, .3); pose(B, t, bois(240 + 14 * i, .08, 46), .30, .1, .15); pose(B, t, grave(.12, 84, 26, 80), .34)
    elif y == "nuit": [pose(B, t + a, bords(np.sin(2 * np.pi * 4150 * T(.16)) * (np.sin(2 * np.pi * 31 * T(.16)) > 0), .02, .04), .014, .6 * np.sin(j * 2.1), .5) for j, a in enumerate(np.arange(0, d, .74))]
    elif y == "point": [pose(Q, t + .02 * j, vibra((67, 70, 75)[i] + 12 * j, 1.2), .13 - .05 * j, .3 - .1 * i, .5) for j in range(2)]
    elif y == "cascade": n_ = int(d / .045); [pose(Q, t + d * j / n_, cloche(midi((60, 62, 63, 65, 67, 68, 70, 72)[j % 8] + 12 * (j // 8)), .5, 10), .07, .6 * np.sin(j), .3) for j in range(n_)]
    elif y == "etincelles": pose(B, t, seme(np.random.default_rng(47), int(26 * d), d, lambda g: cloche(g.uniform(1900, 4600), .3, 16), 1.0), .05, 0, .4)
    else: raise SystemExit("bruitage inconnu : " + y)
f = bus.pop("faux"); i0, i1 = int(X["coupe"] * SR), int((X["non"] - .01) * SR); n = i1 - i0; u = np.arange(n) / n; ph = i0 + np.cumsum((1 - u) ** 1.4); f[i0:i1] = np.stack([np.interp(ph, np.arange(N), f[:, c].copy()) for c in range(2)], 1) * (1 - u[:, None] ** 3); f[i1:] = 0; bus[MU] += f * .72      # panne de courant : tout ralentit et s'arrête
# ---------- la vraie musique : do mineur, 128 à la minute ; le dessin tombe, puis se relève ----------
MIN = ((36, 48, 51, 55, 60, 63, 67, 72), (32, 44, 51, 56, 60, 63, 68, 72), (29, 41, 48, 53, 56, 60, 65, 68), (31, 43, 50, 55, 59, 62, 67, 71))      # do mineur, la bémol, fa mineur, sol
MAJ = ((32, 44, 51, 56, 60, 63, 68, 72), (34, 46, 53, 58, 62, 65, 70, 74), (36, 48, 55, 60, 63, 67, 72, 75), (39, 51, 55, 58, 63, 67, 70, 75))      # la bémol, si bémol, do mineur, mi bémol : ça monte
TOMBE = (7, 5, 3, 1, 1, 2, 3, 4, 7, 4, 2, 1, 2, 3, 5, 6); GRIMPE = (1, 2, 3, 2, 3, 4, 3, 4, 5, 4, 5, 6, 5, 6, 7, 6); PAS = .1172
def tourne(t0, t1, prog, g=1.0, c0=2600, c1=None, v=TOMBE, **o): synthe(t0, t1, prog, g, c0, c1, pas=PAS, vague=v, **o)
def bloc(a, b_, prog, g=.95, c0=2600, c1=None, ch=.6, trou=.02, **o):      # un coup, puis le synthé
    choc(X[a], ch) if ch else None; tourne(X[a], X[b_] - trou, prog, g, c0, c1, **o)
bloc("non", "zvie", MIN, .95, 2400, 3600, .9); choc(X["zvie"], 1.0); nappe(X["zvie"], X["peur"] - .04, [36, 43, 48], .8, 420, .04, .05); bloc("peur", "mais3", MIN[1:], .8, 1700, 2600, 0); bloc("mais3", "regarde", MIN[2:], 1.0, 3200, 4600, .9)
bloc("regarde", "cherch", MIN, .85, 2000, 3000, .3); bloc("cherch", "dix", MIN[1:], .9, 2800, 3800, 0); bloc("dix", "dix2", MIN[2:], 1.0, 3400, 5200, .9); choc(X["dix2"], 1.0); bloc("dix2", "crois", MIN[3:], 1.0, 4600, 3000, 0); nappe(X["crois"], X["non7"] - .10, [32, 44, 51, 56], .85, 520, .05, .05)
bloc("non7", "releve", MIN, .95, 2000, 4400, .9); choc(X["releve"], 1.0); tourne(X["releve"], X["toi8"] - .04, MAJ, 1.05, 4800, 5600, v=GRIMPE)
for j, (a, b_) in enumerate((("toi8", "rateau"), ("rateau", "note"), ("note", "nul"))): bloc(a, b_, MIN[j:], .90 + .03 * j, 2400 + 400 * j, 3200 + 400 * j, .7)
choc(X["nul"] + .16, 1.0); nappe(X["nul"], X["pas9"] - .04, [31, 43, 50], .9, 480, .04, .05); bloc("pas9", "train", MIN[2:], .95, 2600, 4000, .8); choc(X["train"] + .28, .9); tourne(X["train"], X["mur"] - .03, MAJ, 1.0, 3800, 4800, v=GRIMPE)
bloc("mur", "cest10", MIN[3:], .85, 1800, 2400, .7); nappe(X["cest10"], X["cest10"] + .40, [31, 43], .8, 700, .05, .04); choc(X["cest10"] + .40, 1.0); tourne(X["cest10"] + .40, X["rate"] - .02, MAJ[1:], 1.05, 4200, 5200, v=GRIMPE)
for j, (a, b_) in enumerate((("rate", "encore"), ("encore", "haut"))): bloc(a, b_, MAJ[j:], .95 + .03 * j, 2600 + 600 * j, 3600 + 700 * j, .8, v=GRIMPE)
choc(X["haut"] + .10, .8); tourne(X["haut"], X["calme"] - .05, MAJ[2:], 1.05, 4400, 5600, v=GRIMPE)
# presque rien : il parle doucement
nappe(X["calme"] + .5, X["combien"] + .3, [36, 48, 55, 63], .60, 420, 1.0, .8); nappe(X["combien"], X["deuxf"] + .3, [32, 44, 51, 60], .62, 460, .8, .8); nappe(X["deuxf"], X["bb13"] + .3, [29, 41, 48, 56], .65, 520, .7, .7); nappe(X["bb13"], X["alors"] - .10, [31, 43, 50, 58, 62], .75, 640, .8, .10)
bloc("alors", "retourne", MIN[1:], .9, 1600, 2800, .7); bloc("retourne", "tombe", MIN[2:], 1.0, 3000, 4600, .7); choc(X["tombe"] + .16, 1.0); nappe(X["tombe"] + .16, X["releve2"] + .06, [31, 43, 50], .9, 460, .04, .04); choc(X["releve2"] + .10, 1.0); tourne(X["releve2"] + .10, X["cette"] - .03, MAJ, 1.05, 4800, 5600, v=GRIMPE)
bloc("cette", "zero", MIN[1:], .9, 2200, 3000, .5); choc(X["zero"] + .12, .9); nappe(X["zero"] + .12, X["tu15"] - .03, [31, 43], .85, 520, .04, .05); tourne(X["tu15"], X["tout"], MAJ, .95, 2600, 3600, v=GRIMPE); choc(X["tout"], .8); tourne(X["tout"], X["trois"] - .02, MAJ[1:], 1.05, 3800, 5400, v=GRIMPE)
for j, (a, b_) in enumerate((("trois", "deux"), ("deux", "un"), ("un", "vasy"))): choc(X[a], .8); nappe(X[a], X[b_] - .03, [[34, 46, 53], [34, 46, 58], [34, 46, 62]][j], .9, 700 + 300 * j, .03, .05)
choc(X["vasy"], .9); tourne(X["vasy"], X["chute"] + .02, MAJ[1:], 1.05, 3200, 6000, v=GRIMPE, mesures=1)
FIN = MAJ; t0 = X["fin"] + .02; tourne(t0, DUR - .02, FIN, 1.15, 5600, 7000, v=GRIMPE, basse=1.1, mesures=1); b = 16 * PAS
for k in range(int((DUR - t0) / b) + 1):
    t = t0 + .02 + b * k; ac = FIN[k % 4]
    if t < DUR - .3: nappe(t, min(DUR - .1, t + b), ac[1:6], 1.25, 3200, .04, .08); [pose(MU, t, cuivre(n_, min(b, DUR - t)), .055, pn, .4) for n_, pn in ((ac[1], 0), (ac[2], -.4), (ac[3], .4), (ac[5], 0))]

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; calme = np.zeros(N); calme[int((X["calme"] + .2) * SR):int((X["alors"] - .1) * SR)] = 1; calme = np.clip(filt(calme, 6, o=1), 0, 1); calme[:int(X["non"] * SR)] = 1; v = traite_voix(filt(v, 95, "high", o=4), N); crie = np.tanh(2.1 * (v + .35 * filt(v, [2200, 5200], "band"))) * .60; v = v * calme * (.92 + .16 * (np.arange(N) < X["non"] * SR)) + crie * (1 - calme)      # quand il crie : voix plus dense et plus tranchante
voix = np.stack([v, v], 1); bus["reverb"] += voix * .05; bus["reverb"][:int(X["non"] * SR)] += voix[:int(X["non"] * SR)] * .10; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .62 * np.clip(env / .08, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X["calme"] + .02, X["truc"] - .1, .60), (X["chute"] + .02, X["fin"] + .55, .60), *((X[k] + .02, X[k] + .42, .55) for k in ("trois", "deux", "un")), *((X[k] + .02, X[k] + .45, g_) for g_, l in ((.38, ("marche",)), (.50, ("tombe", "rate", "dix2")), (.58, ("releve2", "haut2", "train", "encore", "nul", "zero", "non7", "zech")), (.70, ("non", "zess2", "zvie", "mais3", "mill", "dix", "il", "releve", "refus", "rateau", "note", "pas9", "pasmur", "monte", "haut", "alors", "debout", "retourne", "tout", "vasy"))) for k in l)): vide[int(a * SR):int(b_ * SR)] = g      # la voix passe devant
bus[MU] += .35 * filt(bus[MU], 2600, "high", 1)
fond = (bus[MU] * 1.14 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high"); mix = fond + voix * 1.08
mix[-int(.03 * SR):] *= np.linspace(1, .3, int(.03 * SR))[:, None]; mix = np.tanh(mix * .88) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", bus[MU] * .5), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
