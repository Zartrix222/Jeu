"""Bande-son du film « Dépasse-toi ! ». Usage : python depasse_audio.py build/depasse.json build/depasse.wav
D'abord une vie parfaite (musique de salon, décor qui tombe du ciel, pluie de cœurs), qu'une panne arrête net ; puis le synthé, en sol mineur, à 132 à la minute :
son dessin pédale, une note en bas, une note en haut. À la surface, avec le canard, il se tait presque ; sous l'eau il s'affole ; à la fin il court et il monte."""
import json, os, sys
import soundfile as sf
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "depasse"); bus = ouvre(N)
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def tinte(f, d=.45): t = T(d); return sum(np.sin(2 * np.pi * f * r * t + r) * a * np.exp(-t * k) for r, a, k in ((1, 1, 13), (1.47, .7, 17), (2.09, .55, 22), (2.56, .4, 28), (3.9, .25, 40))) * np.minimum(1, t / .0008)      # une pièce
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def couic(f): t = T(.13); q = t / .13; return np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.sin(np.pi * q))) / SR) * np.sin(np.pi * q) ** .7 * (1 + .3 * np.sin(2 * np.pi * 2 * f * t))      # un petit jouet qu'on presse
alea_ = lambda x: abs(np.sin(x * 127.1 + 11.7) * 43758.5453) % 1
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "salon":      # musique d'ambiance de vidéo parfaite : accords moelleux, basse ronde, claquements de doigts
        b = .13
        for j in range(int(d / b)):
            ac = ((65, 69, 72, 76), (67, 71, 74, 77), (64, 67, 71, 74), (69, 72, 76, 79))[(j // 8) % 4]; q = j % 8
            if q in (0, 3, 6): [pose("faux", t + j * b, pince(n_ + 12, .7, 3600), .085, -.45 + .3 * m_, .3) for m_, n_ in enumerate(ac)]; [pose("faux", t + j * b, cuivre(n_, .13), .028, pn, .3) for n_, pn in zip(ac[1:], (-.5, 0, .5))]
            if q in (0, 5): pose("faux", t + j * b, contre(ac[0] - 24, .45), .36, 0, .05)
            if q == 0: pose("faux", t + j * b, grave(.3, 52, 12, 90), .48)
            if q == 4: pose("faux", t + j * b, claque(), .30, .1, .2)
            pose("faux", t + j * b, charley(.03 + .03 * (q % 4 == 2), 120), .09, .3 * (-1) ** j, .05)
    elif y == "carton": pose("faux", t, bruit(.16, 180, 2200) * np.exp(-T(.16) * 30), .42, -.2 + .2 * i, .15); pose("faux", t, grave(.24, 82 - 8 * i, 16, 90), .62); pose("faux", t, bois(230 - 30 * i, .12, 34), .30, .1, .15)
    elif y == "bling": [pose("faux" if t < X["non"] else B, t + .035 * j, cloche(f, .9, 6), .11, -.2 + .2 * j, .4) for j, f in enumerate((2093, 3136, 4186))]
    elif y == "cadre": pose("faux", t - .30, air(.34, .8, 400, 5200), .34, .5, .1); pose("faux", t, tole(620, .4, 14), .14, 0, .3); pose("faux", t, bois(300, .10, 40), .34, 0, .15)
    elif y == "declic": [pose(k_, t + a, bruit(.035, 1400, 9000) * np.exp(-T(.035) * g), .62, 0, .08) for k_ in [("faux" if t < X["non"] else B)] for a, g in ((0, 110), (.055, 70))]
    elif y == "likes": [pose("faux", t + d * (j / 22) ** 1.2, glisse(700 + 420 * alea_(j), 1300 + 700 * alea_(j + .5), .09, 14), .085, .8 * np.sin(j * 2.4), .2) for j in range(22)]
    elif y == "plaque": pose(B, t, bruit(.20, 140, 2600) * np.exp(-T(.20) * 24), .62, -.3 + .3 * i, .25); pose(B, t, grave(.28, 70, 15, 90), .58); pose(B, t - .20, air(.22, .9, 200, 1500), .22, -.3 + .3 * i, .1)
    elif y == "eau": pose(B, t, bords(np.stack([filt(rng.standard_normal(len(T(d))), [260, 1700], "band") * (.45 + .55 * np.sin(2 * np.pi * .8 * T(d) + pn) ** 2) for pn in (0, 1.2)], 1), .12, .15), .075 * k, 0, .15); [pose(B, t + a, glisse(420 + 260 * alea_(j), 760 + 300 * alea_(j + .3), .07, 16), .050 * k, .7 * np.sin(2.3 * j), .4) for j, a in enumerate(np.arange(.1, d - .1, .31))]
    elif y == "coin":      # le canard : une anche courte, un peu nasale
        for a, h in ((0, 1), (.19, .93))[: 1 + i]: u = T(.15); q = u / .15; pose(B, t + a, bords(filt(sum(np.sin(2 * np.pi * np.cumsum((330 - 90 * q) * h * m_) / SR + m_) / m_ ** .6 for m_ in range(1, 15)), [650, 3000], "band") * np.sin(np.pi * q ** .7), .006, .03), .17 * k, .15, .2)
    elif y == "plonge": pose(B, t - .05, air(.55, .35, 2600, 160), .46, 0, .15); pose(B, t + .15, bruit(.35, 90, 700) * np.exp(-T(.35) * 9), .55, 0, .25); [pose(B, t + .22 + .05 * j, glisse(300 + 90 * j, 620 + 130 * j, .08, 14), .09, .5 * (-1) ** j, .3) for j in range(5)]
    elif y == "sort": pose(B, t - .10, air(.36, .7, 200, 3400), .36, 0, .15); [pose(B, t + .05 * j + .06, glisse(900 - 90 * j, 1500 - 60 * j, .05, 22), .06, .6 * (-1) ** j, .3) for j in range(5)]
    elif y == "brasse": pose(B, t, bruit(.085, 220 + 60 * (i % 2), 1250) * np.sin(np.pi * T(.085) / .085), .34 * k, .45 * (-1) ** i, .12); pose(B, t + .02, glisse(260 + 40 * i, 470 + 60 * i, .055, 20), .12 * k, -.4 * (-1) ** i, .2)
    elif y == "chaine": pose(B, t, seme(np.random.default_rng(53), 26, .40, lambda g: tole(g.uniform(700, 1500), .17, 30), .8), .22, 0, .3); [pose(B, t + .10 * j, tole(96 - 8 * j, .8, 9), .26, .5 * (j - 1), .35) for j in range(3)]
    elif y == "moteur": u = T(.85); q = u / .85; pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum((62 + 150 * q ** .8 + 3 * np.sin(2 * np.pi * 27 * u)) * h) / SR + h) / h ** .8 for h in range(1, 16)), 1700) * (1 - q) ** .7, .02, .1), .17, 0, .15); pose(B, t, bruit(.30, 1200, 5200) * np.exp(-T(.30) * 9), .20, -.4, .15)
    elif y == "feutre": [pose(B, t + .085 * j, bords(np.sin(2 * np.pi * np.cumsum(np.geomspace(*((2300, 2900) if j % 2 else (2900, 2250)), len(T(.07)))) / SR) * (.6 + .4 * rng.random(len(T(.07)))), .008, .02), .050, -.2, .15) for j in range(7)]
    elif y == "casse": [pose(B, t + a, tole(f, .30, 20), .20, pn, .3) for a, f, pn in ((0, 1250, -.3), (.05, 1700, .3), (.11, 980, 0))]; pose(B, t, bruit(.10, 1500, 9000) * np.exp(-T(.10) * 40), .40, 0, .2)
    elif y == "etoiles": [pose(B, t + a, cloche(1500 * 2 ** ((0, 4, 7, 12, 7, 4)[j % 6] / 12), .28, 16), .060, .7 * np.sin(5.2 * a), .3) for j, a in enumerate(np.arange(0, d, .12))]
    elif y == "tremplin": u = T(.7); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(150 + 40 * np.exp(-u * 4) * np.sin(2 * np.pi * 17 * u)) / SR) * np.exp(-u * 6), .003, .1), .30, 0, .3); pose(B, t, bois(170, .16, 26), .50, 0, .2)
    elif y == "plouf": pose(B, t, bruit(.85, 160, 3800) * np.exp(-T(.85) * 5.5), .62, 0, .35); pose(B, t, grave(.6, 58, 8, 90), .75, 0, .2); [pose(B, t + .12 + .06 * j, glisse(320 + 100 * alea_(j), 760 + 300 * alea_(j + .4), .09, 13), .09, .7 * np.sin(2 * j), .4) for j in range(9)]
    elif y == "eteint": pose(B, t, bords(chute_(1200, 260, .22), .005, .05), .13, 0, .3); pose(B, t, bois(260, .09, 44), .45, -.3, .15)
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
    elif y == "accord": [pose(Q, t + .04 * j, cloche(midi(n_), 1.2, 5), .09, -.6 + .2 * j, .4) for j, n_ in enumerate((77, 81, 84, 89, 93, 96))]
    elif y == "presence": [pose(Q, t + .16 * j, vibra(n_, 1.8), .10, .5 - .15 * j, .6) for j, n_ in enumerate((69, 72, 76, 83))]
    elif y == "petitpas": pose(B, t, bois(330 + 60 * i, .07, 52), .20 * k, .15 * (-1) ** i, .15); pose(B, t, grave(.09, 120, 34, 70), .20 * k)
    elif y == "stylo": [pose(B, t + .13 * j, bords(bruit(.09, 2600, 7600) * (.5 + .5 * np.sin(2 * np.pi * 38 * T(.09))), .01, .03), .16, .5 * (-1) ** j, .1) for j in range(6)]
    elif y == "froisse": pose(B, t, seme(np.random.default_rng(43), 34, .26, lambda g: bruit(.03, 1800, 8000) * np.exp(-T(.03) * 90), 1.0, .1), .22, .1, .1); pose(B, t + .16, glisse(620, 360, .10, 12), .12, .2, .2)
    elif y == "manche": pose(B, t, bois(420, .16, 26), .95, 0, .2); pose(B, t, tole(260, .35, 16), .22, 0, .25); u = T(.62); pose(B, t + .03, bords(np.sin(2 * np.pi * np.cumsum(190 + 70 * np.exp(-u * 5) * np.sin(2 * np.pi * 21 * u)) / SR) * np.exp(-u * 5), .004, .1), .26, .1, .25)
    elif y == "toc": pose(B, t, bois(180, .14, 30), .75, .1, .2); pose(B, t, grave(.16, 82, 22, 90), .5)
    elif y == "nuit": [pose(B, t + a, bords(np.sin(2 * np.pi * 4150 * T(.16)) * (np.sin(2 * np.pi * 31 * T(.16)) > 0), .02, .04), .014, .6 * np.sin(j * 2.1), .5) for j, a in enumerate(np.arange(0, d, .74))]
    elif y == "etincelles": pose(B, t, seme(np.random.default_rng(47), int(26 * d), d, lambda g: cloche(g.uniform(1900, 4600), .3, 16), 1.0), .05, 0, .4)
    else: raise SystemExit("bruitage inconnu : " + y)
f = bus.pop("faux"); i0, i1 = int(X["coupe"] * SR), int((X["non"] - .01) * SR); n = i1 - i0; u = np.arange(n) / n; ph = i0 + np.cumsum((1 - u) ** 1.4); f[i0:i1] = np.stack([np.interp(ph, np.arange(N), f[:, c].copy()) for c in range(2)], 1) * (1 - u[:, None] ** 3); f[i1:] = 0; bus[MU] += f * .72      # panne de courant : tout ralentit et s'arrête
# ---------- la vraie musique : sol mineur, 132 à la minute ; calme à la surface, affolée sous l'eau ----------
MIN = ((31, 43, 46, 50, 55, 58, 62, 67), (27, 39, 46, 51, 55, 58, 63, 67), (24, 36, 48, 51, 55, 60, 63, 67), (26, 38, 45, 50, 54, 57, 62, 66))      # sol mineur, mi bémol, do mineur, ré
MAJ = ((27, 39, 46, 51, 55, 58, 63, 67), (29, 41, 48, 53, 57, 60, 65, 69), (31, 43, 50, 55, 58, 62, 67, 70), (34, 46, 53, 58, 62, 65, 70, 74))      # mi bémol, fa, sol mineur, si bémol : ça monte
PALMES = (1, 5, 2, 6, 1, 5, 3, 7, 1, 5, 2, 6, 3, 7, 2, 6); COURSE = (1, 4, 2, 5, 3, 6, 4, 7, 3, 6, 4, 7, 5, 6, 7, 6); PAS = .11364
def tourne(t0, t1, prog, g=1.0, c0=2600, c1=None, v=PALMES, **o): synthe(t0, t1, prog, g, c0, c1, pas=PAS, vague=v, **o)
def bloc(a, b_, prog, g=.95, c0=2600, c1=None, ch=.6, trou=.02, **o):      # un coup, puis le synthé
    choc(X[a], ch) if ch else None; tourne(X[a], X[b_] - trou, prog, g, c0, c1, **o)
bloc("non", "vitrine", MIN, .95, 2400, 3400, .9); choc(X["vitrine"], .9); tourne(X["vitrine"], X["lit"] - .04, MIN[1:], 1.0, 3400, 4400); nappe(X["lit"], X["nul"] - .02, [31, 43, 50, 58], .85, 520, .05, .05); choc(X["nul"], .8); nappe(X["nul"], X["canard"] - .06, [26, 38, 45], .9, 460, .04, .06)
nappe(X["canard"], X["dessous"] + .1, [39, 46, 55, 62, 67], .55, 900, .25, .20)      # à la surface : presque une berceuse
for j, n_ in enumerate((67, 70, 74, 79, 74, 70, 72, 75, 79, 82, 79, 75)):
    if X["canard"] + .10 + .227 * j < X["dessous"]: pose(MU, X["canard"] + .10 + .227 * j, pince(n_, .8, 2600), .13, .35 * (-1) ** j, .4)
nappe(X["dessous"], X["plonge"] + .1, [38, 45, 50], .7, 500, .05, .05); tourne(X["plonge"] + .20, X["pedale"], MIN[3:], .8, 700, 2200); bloc("pedale", "autres", MIN, 1.1, 3000, 5400, 1.0, mesures=1)
bloc("autres", "pareil", MIN[1:], .85, 1600, 2400, .6); bloc("pareil", "cherch", MIN[2:], 1.05, 3400, 5000, .9); bloc("cherch", "amis", MIN, .90, 2200, 3400, .6); bloc("amis", "vois", MIN[1:], .85, 2000, 2800, .3); bloc("vois", "voiture", MIN[2:], 1.0, 2400, 4400, .8)
for j, (a, m_, b_) in enumerate((("voiture", "louee", "abdos"), ("abdos", "dessin", "couple"), ("couple", "tete", "compare"))): nappe(X[a], X[m_] - .02, [[31, 43, 50, 55], [27, 39, 51, 58], [24, 36, 51, 60]][j], .85, 900 + 200 * j, .03, .04); choc(X[a], .5); bloc(m_, b_, MIN[j:], 1.0, 3000 + 400 * j, 4200 + 400 * j, .9)
bloc("compare", "affiche", MIN[1:], .85, 1700, 2600, .4); choc(X["affiche"] + .10, 1.0); tourne(X["affiche"] + .10, X["plus"] - .05, MAJ, 1.0, 3600, 4800, v=COURSE); bloc("plus", "boum", MIN[2:], .9, 2000, 4200, .3, .0); choc(X["boum"] + .05, 1.0); nappe(X["boum"] + .05, X["devant"] - .05, [26, 38, 45], .9, 430, .03, .06)
bloc("devant", "route", MIN, .95, 2200, 3600, .8); choc(X["route"], .9); tourne(X["route"], X["course"] - .02, MAJ, 1.0, 3400, 4600, v=COURSE); choc(X["course"], .8); tourne(X["course"], X["calme"] - .05, MAJ[1:], 1.05, 4200, 5600, v=COURSE)
# presque rien : il parle doucement
nappe(X["calme"] + .5, X["an"] + .3, [31, 43, 50, 58], .60, 420, 1.0, .7); nappe(X["an"], X["peur"] + .3, [27, 39, 46, 55], .62, 460, .8, .8); nappe(X["peur"], X["fais"] + .1, [24, 36, 48, 55, 60], .65, 480, .7, .3); nappe(X["fais"] + .05, X["ca"] + .4, [29, 41, 53, 57, 65], .75, 900, .2, .6); nappe(X["ca"], X["seul"] - .08, [34, 46, 53, 58, 65], .70, 700, .5, .10)
for j, n_ in enumerate((65, 69, 72, 77, 81)): pose(MU, X["ca"] + .10 + .30 * j, pince(n_, 1.2, 2400), .10, .4 * (-1) ** j, .5)
bloc("seul", "toi", MIN[1:], .95, 1800, 3000, .8); nappe(X["toi"], X["hier"] - .03, [31, 43, 50], .9, 620, .03, .04); choc(X["toi"], .9); choc(X["hier"], 1.0); tourne(X["hier"], X["alors"] - .04, MIN[2:], 1.0, 3400, 4600)
bloc("alors", "leve", MIN[1:], .80, 1700, 2600, .35); choc(X["leve"], .9); tourne(X["leve"], X["cours"], MAJ, .95, 2600, 3800, v=COURSE); choc(X["cours"], .9); tourne(X["cours"], X["trois"] - .03, MAJ[1:], 1.05, 3800, 5400, v=COURSE)
for j, (a, b_) in enumerate((("trois", "deux"), ("deux", "un"), ("un", "vasy"))): choc(X[a], .8); nappe(X[a], X[b_] - .03, [[29, 41, 48], [29, 41, 53], [29, 41, 57]][j], .9, 700 + 300 * j, .03, .05)
choc(X["vasy"], .9); tourne(X["vasy"], X["fin"] - .02, MIN[:1] + MIN[3:], 1.05, 2800, 5600, mesures=1)
FIN = MAJ; t0 = X["fin"] + .02; tourne(t0, DUR - .02, FIN, 1.15, 5600, 7000, v=COURSE, basse=1.1, mesures=1); b = 16 * PAS
for k in range(int((DUR - t0) / b) + 1):
    t = t0 + .02 + b * k; ac = FIN[k % 4]
    if t < DUR - .3: nappe(t, min(DUR - .1, t + b), ac[1:6], 1.25, 3200, .04, .08); [pose(MU, t, cuivre(n_, min(b, DUR - t)), .055, pn, .4) for n_, pn in ((ac[1], 0), (ac[2], -.4), (ac[3], .4), (ac[5], 0))]

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; calme = np.zeros(N); calme[int((X["calme"] + .2) * SR):int((X["seul"] - .1) * SR)] = 1; calme = np.clip(filt(calme, 6, o=1), 0, 1); calme[:int(X["non"] * SR)] = 1; v = traite_voix(filt(v, 95, "high", o=4), N); crie = np.tanh(2.1 * (v + .35 * filt(v, [2200, 5200], "band"))) * .60; v = v * calme * (.92 + .16 * (np.arange(N) < X["non"] * SR)) + crie * (1 - calme)      # quand il crie : voix plus dense et plus tranchante
voix = np.stack([v, v], 1); bus["reverb"] += voix * .05; bus["reverb"][:int(X["non"] * SR)] += voix[:int(X["non"] * SR)] * .10; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .62 * np.clip(env / .08, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X["calme"] + .02, X["an"] - .1, .60), (X["fin"] - .02, X["fin"] + .55, .60), *((X[k] + .02, X[k] + .42, .55) for k in ("trois", "deux", "un")), *((X[k] + .02, X[k] + .45, g_) for g_, l in ((.45, ("boum", "gal")), (.50, ("alors", "nul", "vitrine", "vois", "devant", "toi", "course")), (.55, ("hier", "fou", "louee", "dessin", "tete", "pareil", "affiche", "leve", "cours")), (.66, ("non", "pasvie", "pedale", "autres", "cherch", "verif", "amis", "voiture", "abdos", "couple", "brouillon", "cote", "route", "seul", "adv", "pose", "vasy"))) for k in l)): vide[int(a * SR):int(b_ * SR)] = g      # la voix passe devant
bus[MU] += .35 * filt(bus[MU], 2600, "high", 1)
fond = (bus[MU] * 1.14 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high"); mix = fond + voix * 1.08
mix[-int(.03 * SR):] *= np.linspace(1, .3, int(.03 * SR))[:, None]; mix = np.tanh(mix * .88) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", bus[MU] * .5), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
