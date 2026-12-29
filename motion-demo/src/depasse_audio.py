"""Bande-son du film « Dépasse-toi ! ». Usage : python depasse_audio.py build/depasse.json build/depasse.wav
D'abord une vie parfaite (musique de salon, décor qui tombe du ciel, pluie de cœurs), qu'une panne arrête net. Puis la musique de l'utilisateur (musique_defaut.py), avec une batterie calée sur son tempo :
sa basse entre sur « Mais non ! » ; à la surface, avec le canard, elle est toute douce, et la basse retombe quand il pédale ; elle se retient à chaque question (« Sa voiture ? ») et revient à la réponse (« Louée ! ») ; le poteau la coupe.
« Écoute-moi » : elle est seule, sa basse tombe sur « tu les fais » ; « Toi. » : plus rien ; « Hier. » : elle repart, et court jusqu'au bout."""
import json, os, sys
import soundfile as sf
import musique_defaut as md
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "depasse"); bus = ouvre(N); ZK = "zik"; bus[ZK] = np.zeros((N, 2))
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
    elif y == "bling": [pose("faux" if t < X["non"] else B, t + .035 * j, cloche(f, .9, 6), .11, -.2 + .2 * j, .4) for j, f in enumerate((2093, 3136, 4186) if t < X["non"] else (midi(92), midi(99), midi(104)))]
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
    elif y == "plein": pose(B, t, explose(2.0), .55, 0, .3); [pose(Q, t + .045 * j, cloche(midi(n_), 1.4, 4), .10, -.6 + .2 * j, .4) for j, n_ in enumerate((80, 83, 87, 92, 95, 99, 104))]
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
    elif y == "accord": [pose(Q, t + .04 * j, cloche(midi(n_), 1.2, 5), .09, -.6 + .2 * j, .4) for j, n_ in enumerate((75, 80, 83, 87, 92, 95))]
    elif y == "presence": [pose(Q, t + .16 * j, vibra(n_, 1.8), .10, .5 - .15 * j, .6) for j, n_ in enumerate((68, 71, 75, 83))]
    elif y == "petitpas": pose(B, t, bois(330 + 60 * i, .07, 52), .20 * k, .15 * (-1) ** i, .15); pose(B, t, grave(.09, 120, 34, 70), .20 * k)
    elif y == "stylo": [pose(B, t + .13 * j, bords(bruit(.09, 2600, 7600) * (.5 + .5 * np.sin(2 * np.pi * 38 * T(.09))), .01, .03), .16, .5 * (-1) ** j, .1) for j in range(6)]
    elif y == "froisse": pose(B, t, seme(np.random.default_rng(43), 34, .26, lambda g: bruit(.03, 1800, 8000) * np.exp(-T(.03) * 90), 1.0, .1), .22, .1, .1); pose(B, t + .16, glisse(620, 360, .10, 12), .12, .2, .2)
    elif y == "manche": pose(B, t, bois(420, .16, 26), .95, 0, .2); pose(B, t, tole(260, .35, 16), .22, 0, .25); u = T(.62); pose(B, t + .03, bords(np.sin(2 * np.pi * np.cumsum(190 + 70 * np.exp(-u * 5) * np.sin(2 * np.pi * 21 * u)) / SR) * np.exp(-u * 5), .004, .1), .26, .1, .25)
    elif y == "toc": pose(B, t, bois(180, .14, 30), .75, .1, .2); pose(B, t, grave(.16, 82, 22, 90), .5)
    elif y == "nuit": [pose(B, t + a, bords(np.sin(2 * np.pi * 4150 * T(.16)) * (np.sin(2 * np.pi * 31 * T(.16)) > 0), .02, .04), .014, .6 * np.sin(j * 2.1), .5) for j, a in enumerate(np.arange(0, d, .74))]
    elif y == "etincelles": pose(B, t, seme(np.random.default_rng(47), int(26 * d), d, lambda g: cloche(g.uniform(1900, 4600), .3, 16), 1.0), .05, 0, .4)
    else: raise SystemExit("bruitage inconnu : " + y)
f = bus.pop("faux"); i0, i1 = int(X["coupe"] * SR), int((X["non"] - .01) * SR); n = i1 - i0; u = np.arange(n) / n; ph = i0 + np.cumsum((1 - u) ** 1.4); f[i0:i1] = np.stack([np.interp(ph, np.arange(N), f[:, c].copy()) for c in range(2)], 1) * (1 - u[:, None] ** 3); f[i1:] = 0; bus[MU] += f * .72      # panne de courant : tout ralentit et s'arrête
# ---------- la musique de l'utilisateur, et une batterie sur son tempo ----------
TPS, BASSE = md.TPS, md.BASSE; joue = lambda *l: md.joue(pose, ZK, *l); retenue = np.ones(N)
def bat(t0, a, b_, g=1.0, vite=False, roule=False):      # de a à b_, sur la grille qui part de t0 ; vite : il pédale comme un fou
    pas = TPS / 4 if vite else TPS / 2
    for j in range(int(np.ceil((a - t0) / pas - .02)), int((b_ - t0) / pas) + 1):
        t = t0 + j * pas; q = j % 8
        if t > b_ - .05: break
        if vite:
            if q % 4 == 0: pose(MU, t, grave(.26, 50, 13, 130), .62 * g, 0, .05)
            if q % 4 == 2: pose(MU, t, claque(), .30 * g, .05, .2)
            pose(MU, t, charley(.03, 130), .11 * g, .4 * (-1) ** j, .05); pose(MU, t, bois(520 + 90 * (j % 3), .04, 90), .10 * g, -.4 * (-1) ** j, .1); continue
        if q in (0, 5) or q == 3: pose(MU, t, grave(.30, 50, 11, 130), .62 * g, 0, .05)
        if q in (2, 6): pose(MU, t, claque(), .42 * g, .05, .25); pose(MU, t, bruit(.16, 700, 5200) * np.exp(-T(.16) * 22), .22 * g, 0, .2)
        pose(MU, t, charley(.03 + .05 * (q % 2), 100), .10 * g, .35, .05)
def retient(a, b_, g): i0, i1, w = int((a - .02) * SR), int((b_ - .01) * SR), int(.03 * SR); retenue[i0:i1] = np.minimum(retenue[i0:i1], g)
# 1. « Mais non ! » : elle entre d'un coup ; dans le lit, elle reste seule
choc(X["non"], .9); joue(X["non"], X["canard"] - .02, BASSE, .72, .004, .30); bat(X["non"], X["non"], X["lit"] - .10); choc(X["vitrine"], .8); choc(X["nul"], .8)
# 2. le canard : le début, tout doux, à la surface ; la basse tombe quand il pédale
t0 = max(X["canard"] + .05, X["pedale"] - BASSE + .02); g0 = X["pedale"]; joue(t0, X["boum"] + .04, md.depuis(g0, t0), .72, .12, .02)
retenue[int((X["canard"] - .02) * SR):int((g0 - .10) * SR)] = 1.35; choc(g0, 1.0); bat(g0, g0, X["autres"] - .05, 1.0, True); choc(X["pareil"], .8); bat(g0, X["pareil"], X["cherch"] - .05, .9, True); choc(X["vois"], .7); bat(g0, X["vois"], X["voiture"] - .10)
for q, a, b_ in (("voiture", "louee", "abdos"), ("abdos", "dessin", "couple"), ("couple", "tete", "compare")): retient(X[q], X[a], .22); choc(X[a], .8); bat(g0, X[a], X[b_] - .06)      # une question, tout se retient ; la réponse, tout revient
choc(X["affiche"] + .10, .9); bat(g0, X["affiche"] + .10, X["plus"] - .05)
a, d, j = X["plus"] + .25, X["boum"] - X["plus"] - .35, 0
while a < X["boum"] - .12: q = (a - X["plus"]) / d; pose(MU, a, claque(), .08 + .24 * q ** 1.5, .2 * (-1) ** j, .12); a += .26 * (1 - .62 * min(1, q)); j += 1      # on regarde à côté, ça s'emballe… boum, plus rien
choc(X["boum"] + .05, 1.0)
# 3. « Regarde devant ! » : elle repart
choc(X["devant"], .8); joue(X["devant"], X["calme"] - .02, BASSE, .74, .004, .10); bat(X["devant"], X["devant"], X["calme"] - .15); choc(X["route"], .7); choc(X["course"], .8)
# 4. le moment sérieux : elle est seule ; la basse tombe sur « tu les fais », et tout s'arrête sur « Toi. »
t0 = max(X["calme"] + .30, X["fais"] - BASSE + .02); joue(t0, X["toi"], md.depuis(X["fais"], t0), .90, .40, .02); choc(X["toi"], .9)
# 5. « Hier. » : elle repart, et court
choc(X["hier"], 1.0); joue(X["hier"], X["trois"], BASSE, .72, .004, .02); bat(X["hier"], X["hier"], X["alors"] - .1); bat(X["hier"], X["leve"], X["trois"] - .05); choc(X["leve"], .7); choc(X["cours"], .8)
[choc(X[a], .8) for a in ("trois", "deux", "un")]; choc(X["vasy"], .9)
a, j = X["vasy"], 0
while a < X["fin"] - .06: q = (a - X["vasy"]) / (X["fin"] - X["vasy"]); pose(MU, a, grave(.24, 52 + 10 * q, 13, 130), .50, 0, .05) if j % 2 == 0 else None; pose(MU, a, claque(), .12 + .30 * q, .15 * (-1) ** j, .15); a += TPS / 4; j += 1
# 6. il dépasse celui d'hier
choc(X["fin"], 1.0); joue(X["fin"] + .02, DUR - .02, BASSE, .82, .004, .9); bat(X["fin"] + .02, X["fin"], DUR - 1.0, 1.05)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; voix = voix_micro(v, N) * .95; v = voix.mean(1)      # la voix garde ses nuances : ni saturée ni nivelée
bus["reverb"] += voix * .035; bus["reverb"][:int(X["non"] * SR)] += voix[:int(X["non"] * SR)] * .06; i0, i1 = int(X["calme"] * SR), int(X["alors"] * SR); bus["reverb"][i0:i1] += voix[i0:i1] * .035; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .72 * np.clip(env / .055, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X["calme"] + .02, X["an"] - .1, .60), (X["fin"] - .02, X["fin"] + .55, .60), *((X[k] + .02, X[k] + .42, .55) for k in ("trois", "deux", "un")), *((X[k] + .02, X[k] + .45, g_) for g_, l in ((.45, ("boum", "gal")), (.50, ("alors", "nul", "vitrine", "vois", "devant", "toi", "course")), (.55, ("hier", "fou", "louee", "dessin", "tete", "pareil", "affiche", "leve", "cours")), (.66, ("non", "pasvie", "pedale", "autres", "cherch", "verif", "amis", "voiture", "abdos", "couple", "brouillon", "cote", "route", "seul", "adv", "pose", "vasy"))) for k in l)): vide[int(a * SR):int(b_ * SR)] = g      # la voix passe devant
lent = filt(np.clip(env / .05, 0, 1), 1.6, o=1)[:, None].clip(0, 1); zik = md.sous_la_voix(bus[ZK], lent) * filt(retenue, 14, o=1)[:, None].clip(0, 1.4)      # elle baisse en douceur sous la voix, sans pomper
fond = (bus[MU] * 1.10 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high") * .74 + zik * .74 * filt(.5 + .5 * vide, 12, o=1)[:, None]; mix = fond + voix * 1.12
mix[-int(.03 * SR):] *= np.linspace(1, .0, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.06) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", zik), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .022; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
