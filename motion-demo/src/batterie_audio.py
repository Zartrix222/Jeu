"""Bande-son du film « Recharge ! ». Usage : python batterie_audio.py build/batterie.json build/batterie.wav
D'abord une fausse alerte (grondement, bips de batterie faible, compte à rebours), coupée net comme une panne de courant ; puis le synthé, en mi mineur, avec un dessin en rebonds ;
presque rien pour la phrase calme ; et quand il se recharge, la musique passe en majeur et monte avec le niveau."""
import json, os, sys
import soundfile as sf
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "batterie"); bus = ouvre(N)
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def grele(g, n, d, f0, f1, k, pw=1.0):      # beaucoup de petits chocs : éclats, briques
    nn = len(T(d + .3)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = bois(g.uniform(f0, f1), .10, k) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "tension":
        u = T(d + .5); q = np.minimum(1, u / d)
        for n_, g in ((28, .34), (35, .22), (29, .12)): pose("faux", t, filt(sum(np.sin(2 * np.pi * midi(n_) * h * u + h) / h ** 1.1 for h in range(1, 14)), 520) * (.45 + .55 * q) * (.75 + .25 * np.sin(2 * np.pi * 1.6 * u)), g, 0, .3)
        for n_, pn in ((76, -.6), (77, .6), (83, 0)): pose("faux", t, filt(sum(np.sin(2 * np.pi * midi(n_) * h * (1 + .0018 * e) * u + h * n_) / h for h in range(1, 9) for e in (-1, 1)), 4200) * q ** 1.6 * (.6 + .4 * np.sin(2 * np.pi * 8 * u + n_)), .030, pn, .5)
    elif y == "alerte": [pose("faux", t + a, bip(f, .13) + .35 * bip(f * 2.01, .13), .20, 0, .25) for a, f in ((0, 988), (.16, 740))]; pose("faux", t, grave(.35, 55, 11, 60), .55)
    elif y == "faible": [pose(Q, t + a, bip(f, .075), .085 * k, .15, .2) for a, f in ((0, 988), (.10, 740))]
    elif y == "rebours": pose("faux", t, bip(660 * 2 ** (i / 12), .16) + .4 * bip(1320 * 2 ** (i / 12), .16), .22, 0, .25); pose(B, t, tole(170 - 16 * i, .7, 9), .26, .5 * (-1) ** i, .5); pose(B, t, grave(.5, 60 - 4 * i, 8, 130), .75, 0, .3)
    elif y == "panne": u = T(.60); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(np.geomspace(210, 24, len(u)) * h) / SR) / h for h in range(1, 10)), 2400), .005, .12), .30, 0, .3); pose(B, t, tole(120, .6, 10), .30, 0, .4)
    elif y == "envol": pose(B, t - .04, air(.55, .35, 400, 5200), .46, -.5, .2); pose(B, t, bords(chute_(420, 1500, .45) * (.5 + .5 * np.sin(2 * np.pi * 11 * T(.45))), .02, .15), .10, -.5, .3); pose(B, t, tole(620, .4, 16), .14, -.2, .2)
    elif y == "vidange": u = T(d); pose(B, t, bords(chute_(900, 90, d) * (.55 + .45 * np.sin(2 * np.pi * np.cumsum(np.linspace(26, 9, len(u))) / SR)), .01, .08), .22, 0, .25); pose(B, t, air(d, .2, 2600, 160), .26, 0, .2)
    elif y == "fouet": pose(B, t - .06, air(.34, .55, 300, 4600), .36, p, .12)
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "coup": pose(B, t, coup(i), .64 + .05 * i, 0, .22)
    elif y == "pas": pose(B, t, bois(120 + 26 * (i % 2), .10, 40), .30 * k, .2 * (-1) ** i, .15); pose(B, t, grave(.14, 70, 24, 90), .34 * k)
    elif y == "branche":      # la fiche s'enfonce : clac, arc électrique, petite montée
        pose(B, t, bois(240, .10, 34), .50 * k, 0, .15); pose(B, t, tole(420, .45, 13), .22 * k, 0, .3); u = T(.42); g = np.random.default_rng(31 + int(t)); x = filt(np.sign(np.sin(2 * np.pi * 100 * u)) * (g.random(len(u)) > .35), [900, 7000], "band") * np.exp(-u * 9); pose(B, t + .01, x, .17 * k, .2, .25); [pose(Q, t + .07 + .06 * j, vibra(n_, .6), .13 * k, -.3 + .2 * j, .3) for j, n_ in enumerate((76, 80, 83, 88))]
    elif y == "charge": u = T(d); q = u / d; pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(110 * 2 ** (2.2 * q) * h) / SR) / h for h in range(1, 9)), 3200) * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(9 + 14 * q) / SR)), .04, .08), .085 * k, 0, .25)
    elif y == "page": pose(B, t - .10, air(.24, .5, 700, 3800), .28, .5 * (-1) ** i, .2); pose(B, t, bois(330 + 40 * i, .06, 55), .22, 0, .2)
    elif y == "chuteair": pose(B, t, bords(chute_(1500, 260, .30), .02, .04), .10 * k, 0, .2); pose(B, t, air(.30, .75, 260, 2400), .34 * k, 0, .1)
    elif y == "tasse": [pose(B, t + .012 * j, cloche(f, .7, 7), .16, -.2 + .2 * j, .25) for j, f in enumerate((1240, 1710, 2380))]; [pose(B, t + .05 + .045 * j, glisse(500 + 170 * (j % 3), 1100 + 140 * (j % 4), .07, 14), .10, .7 * np.sin(j * 2.1), .2) for j in range(8)]
    elif y == "plusun": pose(Q, t, bip(1319, .10), .13, -.1, .3); pose(Q, t + .09, bip(1568, .16), .13, .1, .3)      # tout ça pour 1 %
    elif y == "tic": [pose(B, t + d * j / s["n"], clic(1900 if j % 2 else 1500, .03, 190), .20, .3 * (-1) ** j, .25) for j in range(s["n"])]
    elif y == "nuit": n_ = (76, 74, 71, 69, 67, 66, 64, 62, 59, 57, 55, 54, 52, 47)[i]; pose(Q, t, vibra(n_ + 12, .5), .13, .6 * np.sin(i * 1.7), .25); pose(B, t, bois(900 - 50 * i, .05, 60), .16, .6 * np.sin(i * 1.7), .15)
    elif y == "cran": pose(B, t, bois(620 + 35 * (i % 5), .05, 70), .17, .4 * (-1) ** i, .3); pose(B, t, clic(2600, .02, 260), .10, 0, .2)
    elif y == "sursaut": pose(B, t, bords(chute_(240, 900, .13), .005, .04), .16, 0, .3); pose(B, t, bois(300, .08, 40), .24, 0, .2)
    elif y == "bulle": pose(B, t, glisse(360 + 60 * i, 820 + 90 * i, .11, 9), .20, -.2 + .2 * i, .3); pose(B, t + .09, glisse(520 + 60 * i, 1100 + 90 * i, .09, 10), .13, .2, .3)
    elif y == "reveil":      # deux cloches qu'un marteau frappe vite
        a = 0; j = 0
        while a < d: pose(B, t + a, cloche(2093 if j % 2 else 1760, .16, 26), .085, .35 * (-1) ** j, .2); a += .038; j += 1
    elif y == "matelas": pose(B, t, grave(.5, 62, 9, 110), .80 * k, 0, .2); pose(B, t, bruit(.25, 120, 900) * np.exp(-T(.25) * 20), .55 * k, 0, .2); u = T(.5); pose(B, t + .02, bords(np.sin(2 * np.pi * np.cumsum(250 + 60 * np.sin(2 * np.pi * 9 * u)) / SR) * np.exp(-u * 8), .01, .1), .12 * k, .2, .2)
    elif y == "cogne": pose(B, t, bois(150, .3, 20), .70, 0, .25); pose(B, t, grave(.3, 70, 14, 110), .60); pose(B, t + .10, bois(210, .12, 34), .20, .2, .2)
    elif y == "feu": u = T(d); g = filt(rng.standard_normal(len(u)), [180, 2600], "band") * (.6 + .4 * np.abs(filt(rng.standard_normal(len(u)), 14)) * 9).clip(0, 1.6); pose(B, t, bords(g, .06, .15), .26, 0, .2); pose(B, t, air(.5, .25, 300, 3200), .34, 0, .2)
    elif y == "mouche": u = T(d); f = 212 * (1 + .10 * np.sin(2 * np.pi * 1.7 * u) + .05 * np.sin(2 * np.pi * 4.3 * u)); x = bords(filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + .6 * np.sin(2 * np.pi * np.cumsum(f * 3) / SR), [500, 3600], "band"), .05, .08); w = .5 + .45 * np.sin(3.1 * (u + t)); pose(B, t, np.stack([x * (1 - w), x * w], 1), .10, 0, .1)
    elif y == "brise": pose(B, t, grele(np.random.default_rng(40 + i), 60, .45, 1400, 4200, 60, 1.8), .16, 0, .25); [pose(B, t + .01 * j, cloche(1500 + 430 * j, .5, 11), .09, -.4 + .27 * j, .3) for j in range(4)]
    elif y == "creux": [pose(B, t + a, tole(98, 1.4, 4), g, pn, .9) for a, g, pn in ((0, .26, 0), (.24, .12, -.6), (.46, .06, .6))]      # il sonne creux
    elif y == "toux": pose(B, t, moteur(d, .9 * k, .02, .10), .62, .1, .2); pose(B, t + d * .6, bruit(.22, 200, 1400) * np.exp(-T(.22) * 18), .45 * k, .1, .3)
    elif y == "grince": u = T(.6); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum((150 - 50 * u / .6 + 10 * np.sin(2 * np.pi * 21 * u)) * h) / SR) / h for h in range(1, 14)), [400, 2800], "band") * (.6 + .4 * np.sin(2 * np.pi * 21 * u)), .08, .15), .17, .2, .4)
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "point": pose(Q, t, vibra((64, 67, 71)[i], .9), .11, -.3 + .3 * i, .5)
    elif y == "pointfin": [pose(Q, t + .10 * j, vibra(n_, .8), .08, .3 - .3 * j, .5) for j, n_ in enumerate((71, 67, 64))]
    elif y == "ecran": pose(B, t, tole(820, .35, 20), .20, 0, .2); pose(B, t, bois(170, .15, 26), .50, 0, .2); u = T(.30); pose(B, t + .02, filt(np.sign(np.sin(2 * np.pi * 100 * u)), [400, 5000], "band") * (np.sin(2 * np.pi * 27 * u) > 0) * np.exp(-u * 6), .11, .2, .2); pose(B, t + .30, bords(chute_(760, 90, .25), .005, .05), .10, 0, .2)
    elif y == "inter": pose(B, t, bois(420 - 22 * i, .05, 60), .40, .7 * np.sin(i * 2.2), .2); pose(B, t, clic(1500, .03, 200), .30, .7 * np.sin(i * 2.2), .2); pose(B, t, grave(.16, 80 - 3 * i, 20, 60), .30)
    elif y == "niveau": u = T(.40); q = u / .4; f0 = (165, 247, 330)[i]; pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(f0 * 2 ** (1 - (1 - q) ** 3) * h) / SR) / h for h in range(1, 8)), 4200), .01, .1), .12, 0, .3); [pose(Q, t + .05 * j, vibra(n_ + (0, 5, 12)[i], .7), .13, -.3 + .2 * j, .3) for j, n_ in enumerate((64, 68, 71, 76))]
    elif y == "plein": pose(B, t, explose(2.0), .55, 0, .3); [pose(Q, t + .045 * j, cloche(midi(n_), 1.4, 4), .10, -.6 + .2 * j, .4) for j, n_ in enumerate((79, 83, 86, 91, 95, 98, 103))]
    elif y == "matin":      # deux oiseaux
        g = np.random.default_rng(51); [pose(B, t + .10 + a, bords(np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * np.sin(2 * np.pi * v * T(.09)))) / SR), .01, .03), .075, pn, .5) for a, f, v, pn in ((0, 3100, 9, -.6), (.11, 3500, 11, -.6), (.22, 3250, 9, -.6), (.42, 2700, 13, .6), (.52, 2950, 10, .6), (.66, 3600, 9, -.5))]
    elif y == "ressort": u = T(.34); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(np.geomspace(170, 720, len(u)) * (1 + .10 * np.sin(2 * np.pi * 22 * u))) / SR), .01, .06), .22, 0, .2); pose(B, t, air(.36, .5, 300, 3600), .30, 0, .2)
    elif y == "montee":
        u = T(d); q = u / d; x = np.stack([filt(rng.standard_normal(len(u)), [500, 7000], "band") * q ** 2.2 for _ in range(2)], 1); pose(B, t, bords(x, .05, .02), .20); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(82.4 * h * 2 ** (1.6 * q)) / SR) / h for h in (1, 2, 3, 4)), 2600) * q ** 1.4, .05, .02), .10, 0, .2)
        j = 0; a = 0
        while a < d - .05: pose(MU, t + a, claque(), .05 + .20 * (a / d) ** 1.5, .15 * (-1) ** j, .1); a += .24 * (1 - .62 * a / d); j += 1
    elif y == "perce": pose(B, t, explose(3.0), .98, 0, .2); [pose(B, t + .02 * j, tole(300 + 130 * j, .5, 12), .09, -.5 + .25 * j, .2) for j in range(5)]
    elif y == "briques": pose(B, t, grele(np.random.default_rng(61), 190, d, 110, 620, 34, 1.7), .30, 0, .2); pose(B, t, bruit(d, 90, 900) * np.exp(-T(d) * 3), .30, 0, .3)
    elif y == "air": pose(B, t, air(max(.5, d if d < 1 else .6), .6, 240, 4200), .42, 0, .2)
    else: raise SystemExit("bruitage inconnu : " + y)
f = bus.pop("faux"); i0, i1 = int(X["coupe"] * SR), int((X["non"] - .01) * SR); n = i1 - i0; u = np.arange(n) / n; ph = i0 + np.cumsum((1 - u) ** 1.4); f[i0:i1] = np.stack([np.interp(ph, np.arange(N), f[:, c].copy()) for c in range(2)], 1) * (1 - u[:, None] ** 3); f[i1:] = 0; bus[MU] += f * .72      # panne de courant : tout ralentit et s'arrête
# ---------- la vraie musique : mi mineur, un dessin qui rebondit ----------
MIN = ((40, 47, 52, 55, 59, 64, 67, 71), (36, 43, 48, 52, 55, 60, 64, 67), (33, 40, 45, 52, 57, 60, 64, 69), (35, 42, 47, 51, 54, 59, 63, 66))      # mi mineur, do, la mineur, si
MAJ = ((36, 43, 48, 52, 55, 60, 64, 67), (38, 45, 50, 54, 57, 62, 66, 69), (40, 47, 52, 55, 59, 64, 67, 71), (43, 50, 55, 59, 62, 67, 71, 74))      # do, ré, mi mineur, sol : ça monte
BOND = (1, 5, 3, 5, 2, 6, 4, 6, 3, 7, 5, 7, 4, 6, 3, 5); PAS = .117
def tourne(t0, t1, prog, g=1.0, c0=2600, c1=None, **o): synthe(t0, t1, prog, g, c0, c1, pas=PAS, vague=BOND, **o)
choc(X["non"], .8); tourne(X["non"], X["toi"] - .03, MIN[2:], .95, 2400, 4600); choc(X["toi"], .9); nappe(X["toi"] + .1, X["trois2"] - .05, [40, 47], .9, 460, .05, .08); choc(X["trois2"], .8); tourne(X["trois2"] + .3, X["tontel"], MIN, .85, 1800, 2600)
tourne(X["tontel"], X["panique"], MIN[1:], .95, 2400, 3600); choc(X["panique"], .5); tourne(X["panique"], X["cours"], MIN[2:], .95, 3400, 4200); tourne(X["cours"], X["branche"], MIN[3:], 1.0, 4200, 5200); nappe(X["branche"], X["fiche"] - .02, [35, 42, 47], .9, 700, .03, .04); choc(X["fiche"], .6); tourne(X["fiche"], X["et"], MAJ, .95, 3800, 5000)
choc(X["et"], .9); nappe(X["et"], X["mois"] - .04, [40, 47], .9, 440, .04, .06); tourne(X["mois"], X["quoi"], MIN, .95, 2400, 3800); nappe(X["quoi"], X["cafe"], [35, 42, 47], .9, 520, .04, .05); choc(X["cafe"] + .10, .7); tourne(X["cafe"] + .45, X["cherch"], MIN[2:], .8, 2000, 3000)
tourne(X["cherch"], X["six"], MIN, .85, 1800, 2800, basse=.7); tourne(X["six"], X["plus"], MIN[1:], .85, 2400, 3000, basse=.7); choc(X["plus"], .6); tourne(X["plus"] + .1, X["deux"], MIN[1:], .85, 2600, 3200, basse=.7); tourne(X["deux"], X["fin"], MIN[2:], .95, 4200, 1800)
nappe(X["fin"], X["blanche"] - .04, [35, 42, 47], 1.0, 520, .04, .06); choc(X["blanche"], .9); tourne(X["blanche"] + .1, X["pire"], MIN, .95, 2200, 3400); nappe(X["pire"], X["ils"] - .03, [36, 43], .9, 480, .04, .05); tourne(X["ils"], X["compte"], MIN[1:], .95, 2800, 3800); choc(X["compte"], .9); tourne(X["compte"], X["lever"], MIN[2:], 1.0, 4200, 5200)
for j, (a, b_) in enumerate((("lever", "conc"), ("conc", "enerve"), ("enerve", "mais"))): choc(X[a], .5); tourne(X[a], X[b_] - .02, MIN[j:], .92 + .04 * j, 2600 + 500 * j, 3200 + 700 * j)
nappe(X["mais"], X["nul"] - .03, [40, 47, 52], .9, 700, .03, .04); choc(X["nul"], .8); tourne(X["nul"], X["fain"], MIN[1:], 1.0, 3400, 4200); choc(X["fain"], .8); tourne(X["fain"], X["vide"] - .04, MIN[3:], 1.0, 4200, 5000); choc(X["vide"], 1.0); nappe(X["vide"] + .1, X["fusee"] - .03, [28, 40], .9, 360, .1, .08)      # « t'es vide » : la musique se vide aussi
tourne(X["fusee"], X["sans"], MIN, .95, 2400, 3600); tourne(X["sans"], X["decolle"], MIN[1:], .9, 3400, 2200); tourne(X["decolle"], X["dormir"], MIN[3:], .85, 2200, 1100); tourne(X["dormir"], X["plein"], MIN[2:], .95, 2200, 3800); choc(X["plein"] + .16, .8); tourne(X["plein"] + .16, X["calme"] - .05, MAJ, 1.0, 3400, 5600)
# presque rien : il parle doucement ; une nappe qui respire, puis le synthé revient de loin
nappe(X["quand"], X["forme"] + .4, [40, 47, 55], .55, 420, 1.0, .6); nappe(X["cherches"] + .1, X["ce"] - .15, [36, 43, 52, 55], .70, 520, 1.0, .10)
choc(X["ce"], .7); tourne(X["ce"], X["lache"], MIN[1:], .9, 1600, 3000); nappe(X["lache"], X["lache"] + .42, [35, 42, 47, 51], .9, 900, .03, .03); choc(X["lache"] + .44, .9); choc(X["eteins"], .6); tourne(X["eteins"], X["couche"], MIN[2:], 1.0, 4600, 1500); nappe(X["couche"], X["couche"] + .28, [38, 45], .8, 600, .02, .03); choc(X["couche"] + .30, .7); tourne(X["couche"] + .30, X["rech"], MIN[3:], .85, 1400, 2200)
nappe(X["rech"], X["rech"] + .18, [35, 42], .8, 600, .02, .02); choc(X["rech"] + .20, .8); tourne(X["rech"] + .20, X["dix"], MAJ, .95, 1500, 2600)
for j, (a, b_) in enumerate((("dix", "cinqu"), ("cinqu", "cent"), ("cent", "demain"))): choc(X[a], .6); tourne(X[a], X[b_] - .02, MAJ[j + 1:], 1.0 + .03 * j, 2600 + 1200 * j, 3600 + 1200 * j)      # la musique monte avec le niveau
tourne(X["demain"], X["leves"], MAJ[2:], .9, 1700, 3000); tourne(X["leves"], X["tout"], MAJ, 1.0, 3000, 4800, mesures=1); tourne(X["tout"], X["casse"] - .03, MAJ[1:], 1.05, 4800, 6800, mesures=1)
FIN = (MAJ[3], MAJ[1], MAJ[2], MAJ[0]); tourne(X["casse"] + .02, DUR - .02, FIN, 1.15, 5600, 7000, basse=1.1, mesures=1); b = 16 * PAS
for k in range(int((DUR - X["casse"]) / b) + 1):
    t = X["casse"] + .04 + b * k; ac = FIN[k % 4]
    if t < DUR - .3: nappe(t, min(DUR - .1, t + b), ac[1:6], 1.25, 3200, .04, .08); [pose(MU, t, cuivre(n_, min(b, DUR - t)), .055, pn, .4) for n_, pn in ((ac[1], 0), (ac[2], -.4), (ac[3], .4), (ac[5], 0))]

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; calme = np.zeros(N); calme[int((X["calme"] + .2) * SR):int((X["ce"] - .1) * SR)] = 1; calme = np.clip(filt(calme, 6, o=1), 0, 1); calme[:int(X["non"] * SR)] = 1; v = traite_voix(filt(v, 95, "high", o=4), N); crie = np.tanh(2.1 * (v + .35 * filt(v, [2200, 5200], "band"))) * .60; v = v * calme * (.92 + .16 * (np.arange(N) < X["non"] * SR)) + crie * (1 - calme)      # quand il crie : voix plus dense et plus tranchante
voix = np.stack([v, v], 1); bus["reverb"] += voix * .05; bus["reverb"][:int(X["non"] * SR)] += voix[:int(X["non"] * SR)] * .10; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .62 * np.clip(env / .08, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X["calme"] + .02, X["quand"] - .1, .55), (X["casse"] + .03, X["casse"] + .55, .66), (X["eteins"] + .45, X["couche"] - .03, .55), (X["eteins"] + .02, X["eteins"] + .45, .50), *((X[k] + .02, X[k] + .45, .72) for k in ("bat", "trois", "toi", "trois2", "panique", "cafe", "plus", "blanche", "compte", "nul", "fain", "vide", "couche", "rech", "dix", "cinqu", "cent", "leves"))): vide[int(a * SR):int(b_ * SR)] = g      # la voix passe devant
bus[MU] += .35 * filt(bus[MU], 2600, "high", 1)
fond = (bus[MU] * 1.14 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high"); mix = fond + voix * 1.08
mix[-int(.03 * SR):] *= np.linspace(1, .3, int(.03 * SR))[:, None]; mix = np.tanh(mix * .88) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", bus[MU] * .5), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
