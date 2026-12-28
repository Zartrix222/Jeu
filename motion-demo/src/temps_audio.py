"""Bande-son du film « Dépense tout ! ». Usage : python temps_audio.py build/temps.json build/temps.wav
D'abord une fausse bonne nouvelle (petite musique joyeuse, pluie de pièces, tiroir-caisse), que minuit fait tourner court ; puis le synthé, en la mineur, à 120 à la minute :
un battement toutes les demi-secondes, comme une horloge, et un dessin qui retombe comme du sable. À la fin, le dessin s'inverse : il monte."""
import json, os, sys
import soundfile as sf
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "temps"); bus = ouvre(N)
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def tinte(f, d=.45): t = T(d); return sum(np.sin(2 * np.pi * f * r * t + r) * a * np.exp(-t * k) for r, a, k in ((1, 1, 13), (1.47, .7, 17), (2.09, .55, 22), (2.56, .4, 28), (3.9, .25, 40))) * np.minimum(1, t / .0008)      # une pièce
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def coule_(d, k=1.0):      # du sable qui coule : un souffle très aigu, plein de petits grains
    n = len(T(d)); x = np.stack([filt(rng.standard_normal(n), [2600, 9500], "band") * (.55 + .45 * np.abs(filt(rng.standard_normal(n), 60)) * 6).clip(0, 1.7) for _ in range(2)], 1); return bords(x + .5 * np.stack([filt(rng.standard_normal(n), [700, 2400], "band") for _ in range(2)], 1), .05, .10) * k
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "joie":      # petite musique de jeu télévisé : do, fa, sol, en notes pincées
        b = .15
        for j in range(int(d / b)):
            ac = ((60, 64, 67, 72), (65, 69, 72, 77), (67, 71, 74, 79))[(j // 8) % 3]; pose("faux", t + j * b, pince(ac[(0, 2, 1, 3, 2, 1, 3, 2)[j % 8]] + 12, .5, 5200), .16, .4 * (-1) ** j, .25)
            if j % 4 == 0: pose("faux", t + j * b, contre(ac[0] - 24, .5), .34, 0, .05); pose("faux", t + j * b, grave(.3, 52, 12, 90), .45)
            if j % 4 == 2: pose("faux", t + j * b, claque(), .30, .1, .15); [pose("faux", t + j * b, cuivre(n_, .16), .045, pn, .3) for n_, pn in zip(ac[:3], (-.5, 0, .5))]
            pose("faux", t + j * b, charley(.04, 110), .10, .3, .05)
    elif y == "pluie": pose("faux", t, seme(np.random.default_rng(11), s["n"], d, lambda g: tinte(g.uniform(2300, 5200), .28)), .11, 0, .25)
    elif y == "compte":      # le compteur qui défile
        a = 0; j = 0; bu = "faux" if s.get("a") else B
        while a < d: pose(bu, t + a, bip((880 if s.get("a") else 1200) * 2 ** (a / d), .03) + .5 * clic(3000, .03, 300), .12, .25 * (-1) ** j, .1); a += .036; j += 1
    elif y == "caisse": [pose("faux", t + .07 * j, cloche(f, .9, 6), .17, -.2 + .4 * j, .4) for j, f in enumerate((2093, 2637))]; pose("faux", t, tole(520, .35, 18), .16, 0, .2)
    elif y == "inquiet":
        u = T(d); q = np.minimum(1, u / (d * .8))
        for n_, g in ((33, .34), (40, .20), (34, .12)): pose("faux", t, bords(filt(sum(np.sin(2 * np.pi * midi(n_) * h * u + h) / h ** 1.1 for h in range(1, 14)), 520) * (.4 + .6 * q), .05, .02), g, 0, .3)
        for n_, pn in ((76, -.6), (77, .6)): pose("faux", t, bords(filt(sum(np.sin(2 * np.pi * midi(n_) * h * (1 + .0018 * e) * u + h * n_) / h for h in range(1, 9) for e in (-1, 1)), 4200) * q ** 1.4 * (.6 + .4 * np.sin(2 * np.pi * 8 * u + n_)), .05, .02), .030, pn, .5)
    elif y == "tictac": [pose("faux", t + .125 * j, bois(1500 if j % 2 else 1150, .07, 60) + .6 * clic(2400, .07, 200), .42, .25 * (-1) ** j, .35) for j in range(max(1, int(d / .125)))]
    elif y == "minuit": u = T(2.6); pose("faux", t, sum(np.sin(2 * np.pi * 131 * r * u + r) * a * np.exp(-u * q_) for r, a, q_ in ((.5, .8, .8), (1, 1, 1.2), (1.19, .7, 1.6), (1.5, .5, 2), (2, .7, 2.4), (2.74, .4, 4), (4.1, .3, 6))) * np.minimum(1, u / .002), .30, 0, .5); pose("faux", t, grave(.9, 44, 5, 110), .8)
    elif y == "vidange": pose("faux", t, seme(np.random.default_rng(13), 90, d, lambda g: tinte(g.uniform(1800, 4600), .16)[::-1], .8, .2), .13, 0, .25); u = T(d); pose("faux", t, bords(chute_(900, 90, d) * (.55 + .45 * np.sin(2 * np.pi * np.cumsum(np.linspace(26, 9, len(u))) / SR)), .01, .08), .14, 0, .25)
    elif y == "panne": u = T(.60); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(np.geomspace(210, 24, len(u)) * h) / SR) / h for h in range(1, 10)), 2400), .005, .12), .30, 0, .3); pose(B, t, tole(120, .6, 10), .30, 0, .4)
    elif y == "fouet": pose(B, t - .06, air(.34, .55, 300, 4600), .36, p, .12)
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "coup": pose(B, t, coup(i), .64 + .05 * i, 0, .22)
    elif y == "pas": pose(B, t, bois(120 + 26 * (i % 2), .10, 40), .30 * k, .2 * (-1) ** i, .15); pose(B, t, grave(.14, 70, 24, 90), .34 * k)
    elif y == "chuteair": pose(B, t, bords(chute_(1500, 260, .30), .02, .04), .10 * k, 0, .2); pose(B, t, air(.30, .75, 260, 2400), .34 * k, 0, .1)
    elif y == "tic": [pose(B, t + d * j / s["n"], clic(1900 if j % 2 else 1500, .03, 190), .20, .3 * (-1) ** j, .25) for j in range(s["n"])]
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
    elif y == "monte": pose(B, t, air(.5, .75, 200, 3000), .30, .4, .2); pose(B, t, bords(chute_(160, 520, .45), .02, .05), .10, .3, .2)
    elif y == "egal": [pose(Q, t + a, vibra(n_, .7), .15, pn, .35) for a, n_, pn in ((0, 76, -.6), (0, 81, -.6), (.10, 76, .6), (.10, 81, .6))]
    elif y == "empile": [pose(B, t + d * j / s["n"], tinte(2500 + 140 * j, .22), .20, .4 * (-1) ** j, .15) for j in range(s["n"])]
    elif y == "roule": u = T(.24); pose(B, t, bords(filt(rng.standard_normal(len(u)), [1800, 4200], "band") * (.5 + .5 * np.sin(2 * np.pi * 34 * u)), .02, .05), .22, .2, .1)
    elif y == "piece": [pose(B, t + a, tinte(f, .5), g, .3 + .1 * j, .4) for j, (a, f, g) in enumerate(((0, 2950, .44), (.24, 3050, .28), (.40, 3120, .18), (.50, 3180, .11), (.57, 3220, .07)))]
    elif y == "jete": pose(B, t - .30, air(.24, .5, 500, 3200), .13, -.3, .1); pose(B, t, tole(410 + 57 * (i * 7 % 9), .30, 20), .15, .4, .2); pose(B, t, bois(260 + 40 * (i % 4), .08, 44), .24, .4, .1); pose(B, t + .01, cloche(1900 + 170 * (i * 5 % 7), .25, 18), .05, .4, .2)
    elif y == "gong": pose(B, t, tole(82, 2.0, 2.6), .42, 0, .6); [pose(B, t + .04 * j, cloche(660 + 210 * j, .8, 7), .08, -.4 + .4 * j, .4) for j in range(3)]
    elif y == "questions": [pose(B, t + d * (j / 12) ** .8, glisse(420 + 38 * (j * 5 % 12), 820 + 60 * (j * 5 % 12), .09, 11), .15, .8 * np.sin(j * 2.3), .3) for j in range(12)]
    elif y == "poids": pose(B, t, bois(110, .3, 18), .66 * k, 0, .25); pose(B, t, grave(.45, 58, 10, 120), .85 * k, 0, .2); pose(B, t + .02, tole(190, .6, 12), .18 * k, 0, .3)
    elif y == "annee": pose(Q, t, vibra((69, 72, 74, 76, 81)[i], .9), .20, -.4 + .2 * i, .4); pose(B, t, bois(700 + 50 * i, .05, 60), .22, 0, .2)
    elif y == "retrait": pose(B, t, bords(chute_(620, 180, .26), .01, .06), .15, .1, .25); pose(B, t, air(.3, .3, 2400, 300), .22, 0, .2)
    elif y == "soupir": pose(B, t, air(.7, .35, 1700, 260), .30, .2, .3)
    elif y == "coeur": pose(B, t, grave(.24, 62, 16, 60), .80 * k, 0, .1)
    elif y == "eteint": u = T(.55); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(np.geomspace(520, 110, len(u)) * h) / SR) / h for h in range(1, 6)), 2200), .01, .15), .16, 0, .35); pose(Q, t, vibra(68, .9), .10, -.3, .4); pose(Q, t + .13, vibra(64, .9), .10, .3, .4)
    elif y == "sable": pose(B, t, coule_(d), .10 * k, 0, .12)
    elif y == "vitre": pose(B, t, bois(330 + 40 * (i % 2), .16, 26), .46, .2 * (-1) ** i, .3); pose(B, t, cloche(1480 + 90 * (i % 2), .35, 14), .07, .2 * (-1) ** i, .4)
    elif y == "tampon": pose(B, t, bois(140, .22, 24), .72, 0, .2); pose(B, t, bruit(.18, 200, 2400) * np.exp(-T(.18) * 26), .50, 0, .15)
    elif y == "gerbe": pose(B, t, explose(1.6), .45, 0, .3); pose(B, t, coule_(1.4) * np.exp(-T(1.4) * 1.6)[:, None], .34, 0, .3); pose(B, t, seme(np.random.default_rng(17), 70, 1.1, lambda g: cloche(g.uniform(1700, 4200), .3, 16), 1.6), .07, 0, .4)
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "lent": pose(B, t, bois(900 if i % 2 else 680, .08, 55), .16, .3 * (-1) ** i, .6)      # l'horloge, au ralenti : une seconde, une vraie
    elif y == "presence": [pose(Q, t + .16 * j, vibra(n_, 1.8), .10, .5 - .15 * j, .6) for j, n_ in enumerate((69, 72, 76, 83))]
    elif y == "point": [pose(Q, t + .09 * j, vibra((72, 76, 79)[j], .9), .09, -.4 + .1 * j, .5) for j in range(3)]
    elif y == "atterrit": pose(B, t, grave(.5, 56, 9, 110), .80 * k, 0, .2); pose(B, t, bruit(.25, 120, 1100) * np.exp(-T(.25) * 20), .45 * k, 0, .2)
    elif y == "sonne": [pose(B, t + a, bords((np.sin(2 * np.pi * 440 * T(.17)) + np.sin(2 * np.pi * 554 * T(.17))) * (.6 + .4 * np.sin(2 * np.pi * 24 * T(.17))), .008, .03), .17, 0, .35) for a in (.02, .24, .46)]; [pose(Q, t + .05 * j, vibra(n_, .8), .12, -.4 + .25 * j, .3) for j, n_ in enumerate((69, 76, 81, 84))]
    elif y == "lancer": pose(B, t - .06, air(.75, .22, 500, 6200), .50, .2, .25); [pose(Q, t + .05 * j, vibra(n_, .8), .12, -.3 + .2 * j, .3) for j, n_ in enumerate((71, 76, 79, 83))]
    elif y == "bascule": pose(B, t, air(d + .1, .55, 160, 1900), .46, 0, .2); pose(B, t + d * .3, seme(np.random.default_rng(23), 60, d * .6, lambda g: bois(g.uniform(900, 2600), .06, 70)), .10, 0, .2)
    elif y == "accord": [pose(Q, t + .04 * j, cloche(midi(n_), 1.2, 5), .09, -.6 + .2 * j, .4) for j, n_ in enumerate((77, 81, 84, 89, 93, 96))]
    elif y == "brise": pose(B, t, seme(np.random.default_rng(41), 160, .9, lambda g: cloche(g.uniform(1500, 5200), .35, 14), 2.2), .15, 0, .35); [pose(B, t + .01 * j, cloche(1500 + 430 * j, .7, 9), .09, -.4 + .2 * j, .3) for j in range(5)]
    elif y == "vague": n_ = len(T(d)); q = np.minimum(1, T(d) / 1.2); x = np.stack([(1.6 * filt(rng.standard_normal(n_), [60, 420], "band") + .5 * filt(rng.standard_normal(n_), [900, 5200], "band")) * (.7 + .3 * np.sin(2 * np.pi * .8 * T(d) + pn)) for pn in (0, 1.2)], 1); pose(B, t, bords(x * q[:, None], .05, .1), .16, 0, .1)
    else: raise SystemExit("bruitage inconnu : " + y)
f = bus.pop("faux"); i0, i1 = int(X["coupe"] * SR), int((X["non"] - .01) * SR); n = i1 - i0; u = np.arange(n) / n; ph = i0 + np.cumsum((1 - u) ** 1.4); f[i0:i1] = np.stack([np.interp(ph, np.arange(N), f[:, c].copy()) for c in range(2)], 1) * (1 - u[:, None] ** 3); f[i1:] = 0; bus[MU] += f * .72      # panne de courant : tout ralentit et s'arrête
# ---------- la vraie musique : la mineur, 120 à la minute, le dessin retombe comme du sable ----------
MIN = ((33, 45, 48, 52, 57, 60, 64, 69), (29, 41, 48, 53, 57, 60, 65, 69), (38, 45, 50, 53, 57, 62, 65, 69), (28, 40, 47, 52, 56, 59, 64, 68))      # la mineur, fa, ré mineur, mi
MAJ = ((29, 41, 48, 53, 57, 60, 65, 69), (31, 43, 50, 55, 59, 62, 67, 71), (33, 45, 52, 57, 60, 64, 69, 72), (36, 48, 52, 55, 60, 64, 67, 72))      # fa, sol, la mineur, do : ça monte
SABLE = (7, 5, 6, 4, 5, 3, 4, 2, 7, 4, 5, 3, 6, 3, 4, 2); MONTE = (1, 3, 2, 4, 3, 5, 4, 6, 5, 7, 6, 7, 4, 6, 5, 7); PAS = .125
def tourne(t0, t1, prog, g=1.0, c0=2600, c1=None, v=SABLE, **o): synthe(t0, t1, prog, g, c0, c1, pas=PAS, vague=v, **o)
def horloge(t0, t1, g=1.0):      # tic, tac : une demi-seconde
    for j in range(int((t1 - t0) / (4 * PAS)) + 1):
        if t0 + 4 * PAS * j < t1 - .05: pose(MU, t0 + 4 * PAS * j, bois(1240 if j % 2 else 930, .07, 58) + .5 * clic(2300, .07, 220), .13 * g, .35 * (-1) ** j, .25)
def bloc(a, b_, prog, g=.95, c0=2600, c1=None, ch=.6, trou=.02, **o):      # un coup, puis le synthé et l'horloge
    choc(X[a], ch) if ch else None; tourne(X[a], X[b_] - trou, prog, g, c0, c1, **o); horloge(X[a], X[b_])
bloc("non", "sec", MIN[3:], .95, 2400, 3400, .9); bloc("sec", "meme", MIN, 1.0, 3600, 4800, .9); bloc("meme", "pareil", MIN[1:], .9, 2200, 3200, .4); bloc("pareil", "argent", MIN[2:], .95, 3800, 4600, .9); bloc("argent", "perds", MIN, .85, 2000, 2800, 0); nappe(X["perds"], X["parles"] - .04, [28, 40, 47], .9, 520, .04, .05); bloc("parles", "temps", MIN[1:], .95, 3000, 4200, .7)
choc(X["temps"], 1.0); nappe(X["temps"], X["jettes"] - .03, [33, 40, 45], .9, 480, .04, .05); bloc("jettes", "dis", MIN[2:], 1.0, 2800, 4400, .5); nappe(X["dis"], X["vu"] - .10, [28, 40], .8, 420, .04, .05); bloc("vu", "cherch", MIN, 1.0, 4400, 3000, 1.0)
bloc("cherch", "coup", MIN[1:], .80, 1700, 2600, 0, basse=.7); bloc("coup", "annees", MIN[3:], .85, 2000, 3000, 0); choc(X["erreurs"], .7); bloc("annees", "jamais", MIN[2:], .85, 1800, 4200, 0); bloc("jamais", "appel", MIN, 1.0, 4600, 3000, 1.0)
for j, (a, b_) in enumerate((("appel", "projet"), ("projet", "aime"), ("aime", "toidis"))): bloc(a, b_, MIN[j + 1:], .92 + .03 * j, 2600 + 500 * j, 3200 + 500 * j, .7)
tourne(X["toidis"], X["non2"] - .05, MAJ, .75, 1700, 2400, v=MONTE, basse=.6); choc(X["non2"], 1.0); nappe(X["non2"] + .05, X["le"] - .02, [28, 40, 47], .9, 600, .05, .05); bloc("le", "lui", MIN, .9, 2400, 3400, .5); bloc("lui", "garde", MIN[3:], 1.0, 3800, 5000, 1.0)
for j, (a, b_) in enumerate((("garde", "remb"), ("remb", "depense"))): bloc(a, b_, MIN[j + 1:], .95, 3000 + 600 * j, 3800 + 700 * j, .7)
choc(X["depense"] + .16, 1.0); tourne(X["depense"] + .16, X["calme"] - .05, MAJ, 1.05, 5200, 2200, v=MONTE)
# presque rien : il parle doucement ; une nappe qui respire, une horloge lente
nappe(X["calme"] + .5, X["sais"] + .3, [33, 45, 52, 60], .60, 420, 1.0, .8); nappe(X["sais"], X["vois"] + .4, [29, 41, 48, 57], .65, 480, .8, .8); nappe(X["vois"], X["alors"] - .10, [31, 43, 50, 59, 62], .75, 620, .8, .10)
bloc("alors", "appelle", MIN[1:], .9, 1600, 3200, .7); tourne(X["appelle"] + .14, X["lance"], MAJ, 1.0, 3400, 4200, v=MONTE); choc(X["appelle"] + .14, .8); tourne(X["lance"] + .18, X["ose"], MAJ[1:], 1.0, 4000, 4800, v=MONTE); choc(X["lance"] + .18, .8); choc(X["ose"] + .10, 1.0); tourne(X["ose"] + .10, X["video"] - .03, MAJ[2:], 1.05, 5000, 6000, v=MONTE)
bloc("video", "cinquante", MIN[2:], .85, 2000, 3400, .4); bloc("cinquante", "elles", MIN[3:], .95, 4000, 3600, .9); bloc("elles", "jam", MIN, .8, 2600, 1800, 0); choc(X["jam"], .9); nappe(X["jam"], X["mais2"] - .03, [33, 40, 45], .9, 440, .04, .05)
tourne(X["mais2"], X["atoi"], MAJ, .9, 1500, 3400, v=MONTE); choc(X["proch"] + .22, .6); choc(X["atoi"], .8); tourne(X["atoi"], X["trois"], MAJ[1:], 1.0, 3800, 4800, v=MONTE)
for j, (a, b_) in enumerate((("trois", "deux"), ("deux", "un"), ("un", "vasy"))): choc(X[a], .8); nappe(X[a], X[b_] - .03, [[31, 43, 50], [31, 43, 55], [31, 43, 59]][j], .9, 700 + 300 * j, .03, .05)
tourne(X["vasy"], X["toutf"] - .03, MAJ[1:], 1.0, 2400, 6400, v=MONTE, mesures=1)
FIN = (MAJ[0], MAJ[1], MAJ[2], MAJ[3]); t0 = X["toutf"] + .02; tourne(t0, DUR - .02, FIN, 1.15, 5600, 7000, v=MONTE, basse=1.1, mesures=1); b = 16 * PAS; horloge(t0, DUR - .3, 1.3)
for k in range(int((DUR - t0) / b) + 1):
    t = t0 + .02 + b * k; ac = FIN[k % 4]
    if t < DUR - .3: nappe(t, min(DUR - .1, t + b), ac[1:6], 1.25, 3200, .04, .08); [pose(MU, t, cuivre(n_, min(b, DUR - t)), .055, pn, .4) for n_, pn in ((ac[1], 0), (ac[2], -.4), (ac[3], .4), (ac[5], 0))]

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; calme = np.zeros(N); calme[int((X["calme"] + .2) * SR):int((X["alors"] - .1) * SR)] = 1; calme = np.clip(filt(calme, 6, o=1), 0, 1); calme[:int(X["non"] * SR)] = 1; v = traite_voix(filt(v, 95, "high", o=4), N); crie = np.tanh(2.1 * (v + .35 * filt(v, [2200, 5200], "band"))) * .60; v = v * calme * (.92 + .16 * (np.arange(N) < X["non"] * SR)) + crie * (1 - calme)      # quand il crie : voix plus dense et plus tranchante
voix = np.stack([v, v], 1); bus["reverb"] += voix * .05; bus["reverb"][:int(X["non"] * SR)] += voix[:int(X["non"] * SR)] * .10; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .62 * np.clip(env / .08, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X["calme"] + .02, X["ya"] - .1, .60), (X["toutf"] + .03, X["toutf"] + .50, .60), (X["jam"] + .02, X["jam"] + .50, .55), (X["refus"], X["refus"] + .35, .66), *((X[k] + .02, X[k] + .42, .55) for k in ("trois", "deux", "un")), *((X[k] + .02, X[k] + .45, .72) for k in ("sec", "pareil", "perds", "temps", "vu", "erreurs", "jamais", "journee", "parles", "jettes", "non2", "appel", "projet", "aime", "lui", "garde", "remb", "depense", "appelle", "lance", "ose", "cinquante", "atoi", "vasy"))): vide[int(a * SR):int(b_ * SR)] = g      # la voix passe devant
bus[MU] += .35 * filt(bus[MU], 2600, "high", 1)
fond = (bus[MU] * 1.14 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high"); mix = fond + voix * 1.08
mix[-int(.03 * SR):] *= np.linspace(1, .3, int(.03 * SR))[:, None]; mix = np.tanh(mix * .88) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", bus[MU] * .5), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
