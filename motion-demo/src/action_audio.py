"""Bande-son du film « Action ! ». Usage : python action_audio.py build/action.json build/action.wav
D'abord une fausse bande-annonce de film d'horreur (bourdon, coups de cuivre, violons qui crissent), que « Coupez ! » arrête comme un disque rayé. Un blanc, puis la musique de l'utilisateur (musique_defaut.py), avec une batterie calée sur son tempo :
sa basse entre sur « Ce film, c'est toi qui le tournes » ; elle se retient à chaque question et revient à chaque réponse ; pendant l'étude, pas de batterie ; elle revient sur « Neuf sur dix ».
Dans la salle vide, il n'y a d'abord que le projecteur ; elle entre toute seule, sa basse tombe sur « jamais arrivés » ; « non plus » : plus rien, on n'entend que les rêves s'éteindre. « Change de film ! » : elle repart ; « Silence ! » la coupe, « Action ! » la relance jusqu'au bout."""
import json, os, sys
import soundfile as sf
import musique_defaut as md
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "action"); bus = ouvre(N); ZK = "zik"; bus[ZK] = np.zeros((N, 2)); F = "faux"; ou = lambda t: F if t < X["coupez"] - .01 else B
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def voyelle(f, d, f1, f2, dur=1.0): u = T(d); n = max(3, int(5200 / np.min(f))); ph = np.cumsum(np.broadcast_to(f, u.shape)) / SR; s_ = sum(np.sin(2 * np.pi * h * ph + h) / h ** .7 for h in range(1, n)); return filt(s_, [f1 * .75, f1 * 1.3], "band") + .7 * filt(s_, [f2 * .82, f2 * 1.2], "band")      # la voix de la petite peur : un couinement avec une bouche
def claps(): t = T(.22); b = np.zeros(len(t)); x = bois(620, .14, 46); b[: len(x)] = x; return b + bruit(.22, 900, 9000)[: len(t)] * np.exp(-t * 70) * 1.1 + .5 * np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 60)      # deux planches de bois
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "bande":      # un bourdon qui rampe, une horloge, un cœur
        u = T(d); q = u / d; bd = sum(np.sin(2 * np.pi * midi(n_ + e) * u * (1 + .004 * np.sin(2 * np.pi * .3 * u)) + e * 9) for n_, e in ((32, 0), (32, .12), (44, -.09), (39, .06), (45, .05))) * (.30 + .5 * q); g_ = filt(rng.standard_normal(len(u)), [60, 420], "band") * (.8 + 2.0 * q ** 2); pose(F, t, bords(filt(np.tanh(bd * .9), 900) + g_ * .5, .25, .1), .22, 0, .35)
        a, j = .35, 0
        while a < d - .3: pose(F, a, bois(1900 if j % 2 else 1500, .05, 90), .10, .5 * (-1) ** j, .5); a += .5; j += 1
        a = .5
        while a < d - .4: [pose(F, a + e, grave(.26, 46, 15, 80), g__) for e, g__ in ((0, .50), (.19, .34))]; a += 1.0 - .45 * a / d
    elif y == "braam":      # le grand coup de cuivre des bandes-annonces
        dd = (1.7, 2.2, 1.6)[i]; u = T(dd); n_ = (32, 32, 33)[i]; b_ = sum(scie(n_ + e, dd, 1500 + 700 * i, .11, 26) * g_ for e, g_ in ((0, 1), (12, .8), (7, .45), (24, .30))); pose(F, t, np.tanh(b_ * (.55 + .2 * i)) * np.minimum(1, u / .02) * np.exp(-u * (1.5 - .2 * i)), .40 + .05 * i, 0, .45); pose(F, t, coup(i, 1.6), .62, 0, .4)
    elif y == "rideau": pose(F, t, bords(np.stack([filt(rng.standard_normal(len(T(.9))), [260, 2600], "band") * (.6 + .4 * np.sin(2 * np.pi * 9 * T(.9) + e)) for e in (0, 1.4)], 1), .10, .35), .16, 0, .25); [pose(F, t + .07 * j, cloche(2400 + 190 * (j % 3), .10, 40), .06, .7 * (-1) ** j, .2) for j in range(8)]
    elif y == "souffle": u = T(d); q = u / d; pose(ou(t), t, bords(np.stack([filt(rng.standard_normal(len(u)), [300, 6500], "band") * q ** 2.4 for _ in range(2)], 1), .03, .015), .26, 0, .1); pose(ou(t), t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(82.4 * h * 2 ** (1.4 * q)) / SR) / h for h in (1, 2, 3, 4)), 2400) * q ** 1.6, .03, .015), .11, 0, .2)
    elif y == "notif": [pose(F, t + a, cloche(f, .55, 9), .20, -.2, .35) for a, f in ((0, 1661), (.11, 1244))]; pose(F, t + .02, grave(.2, 95, 22, 70), .3)
    elif y == "strident":      # les violons du couteau
        a, j = 0, 0
        while a < d - .05: u = T(.17); [pose(F, t + a, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(midi(n_) * h * (1 + .010 * np.sin(2 * np.pi * 23 * u) + .03 * np.exp(-u * 60))) / SR + h) / h ** .8 for h in range(1, 9)), [700, 9000], "band") * np.exp(-u * 7), .004, .03), .075, pn, .35) for n_, pn in ((91, -.6), (92, .6), (97, -.2), (98, .3))]; a += .175; j += 1
    elif y == "disque": u = T(.42); q = u / .42; f = 240 + 1500 * np.abs(np.sin(2 * np.pi * (1.35 * q) ** .8 * 1.2)); pose(B, t, bords(filt(rng.standard_normal(len(u)), [300, 7000], "band") * (.25 + .75 * np.abs(np.sin(np.pi * 2.4 * q ** .7))) + .8 * filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), [300, 5200], "band"), .004, .06) * (1 - q) ** .5, .30, 0, .08)
    elif y == "larsen": u = T(.34); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(2350 + 260 * u / .34) / SR) * (.8 + .2 * np.sin(2 * np.pi * 47 * u)), .05, .16), .050 * k, -.4, .5)
    elif y == "lampe": [pose(B, t + a, bruit(.04, 900, 8000) * np.exp(-T(.04) * g_), .75, .2, .1) for a, g_ in ((0, 90), (.045, 60))]; pose(B, t, bois(240, .10, 40), .55, .2, .15); pose(B, t + .02, bords(chute_(130, 48, .55), .01, .3), .30, 0, .1)
    elif y == "couine":      # la petite peur : « hou ? », « hiii », « yip ! »
        u = T((.34, .42, .16)[i]); q = u / u[-1]; f = ((430 + 210 * q ** 1.6), (760 + 40 * np.sin(2 * np.pi * 19 * u) - 120 * q), (620 + 520 * np.sin(np.pi * q)))[i]; x = voyelle(f, u[-1] + 1 / SR, *((520, 1100), (560, 2300), (720, 1700))[i])[: len(u)]; pose(B, t, bords(x * np.sin(np.pi * q ** .75) ** .6, .015, .05), (.17, .12, .19)[i] * k, .15, .22)
    elif y == "projo":      # le projecteur : seize images par seconde, un moteur, un souffle
        a = 0
        while a < d - .03: pose(B, t + a, bruit(.022, 1300, 6500) * np.exp(-T(.022) * 150), (.075 + .02 * rng.random()) * k, -.35, .06); pose(B, t + a + .029, bois(410, .03, 120), .055 * k, -.3, .05); a += .0587
        u = T(d); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * 50 * h * u + h) / h for h in range(1, 9)), 500) + .7 * filt(rng.standard_normal(len(u)), [160, 900], "band"), .08, .08), .030 * k, -.2)
    elif y == "clap": pose(B, t, claps(), (.62, .66, .70, .95)[i], 0, (.22, .22, .22, .40)[i]); pose(B, t, bois(330, .12, 40), .55, 0, .2)
    elif y == "gargouille": [pose(B, t + a, bords(filt(np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.sin(2 * np.pi * w * T(e)))) / SR) + .5 * bruit(e, 90, 420), 900), .03, .06), .26, 0, .1) for a, f, w, e in ((0, 92, 11, .30), (.26, 120, 17, .20), (.44, 78, 9, .34))]
    elif y == "deroule": a = np.linspace(0, d, 26) ** 1.05; [pose(B, t + e, bruit(.030, 1400, 7600) * np.exp(-T(.030) * 90), .24 * (.6 + .4 * rng.random()), .3, .08) for e in a]; pose(B, t, air(d, .8, 500, 4200), .22, .3, .1)
    elif y == "erreur": [pose(B, t + a, bords(filt(np.sign(np.sin(2 * np.pi * f * T(.13))), 2200), .004, .03), .11, .1, .15) for a, f in ((0, 208), (.16, 156))]
    elif y == "pluie": u = T(d); pose(B, t, bords(np.stack([filt(rng.standard_normal(len(u)), [1500, 9000], "band") for _ in range(2)], 1), .10, .10), .040); pose(B, t, seme(np.random.default_rng(71), int(24 * d), d, lambda g: glisse(g.uniform(900, 1800), g.uniform(1900, 3000), .04, 40), 1.0, .1), .06, 0, .35)
    elif y == "pop": pose(B, t, glisse(300 + 45 * i, 820 + 70 * i, .08, 16), .22, -.5 + .11 * i, .2); pose(B, t + .55, bois(260 + 18 * i, .07, 50), .16, -.5 + .11 * i, .12); pose(B, t + .05, bords(voyelle(700 + 38 * i + 260 * np.sin(np.pi * T(.10) / .10), .10, 700, 1900), .01, .03), .06, -.5 + .11 * i, .2)
    elif y == "loupe": [pose(Q, t + a, vibra(n_, .5), .075, -.5 + a / d, .35) for a, n_ in zip(np.arange(0, d, .1175 * 2), (68, 71, 75, 71, 76, 75, 71, 68, 71, 75, 80, 83, 80, 75))]; pose(B, t, air(d, .5, 400, 1600), .10, 0, .2)
    elif y == "eclate": pose(B, t, bruit(.16, 500, 8000) * np.exp(-T(.16) * 34), .50, -.6 + .3 * (i % 5), .22); pose(B, t, grave(.20, 92, 20, 110), .50); pose(Q, t, cloche(midi((68, 71, 75, 80, 83, 87, 92, 95, 99)[i]), .7, 8), .17, -.6 + .3 * (i % 5), .35)
    elif y == "grogne": u = T(d); q = u / d; pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum((58 + 9 * np.sin(2 * np.pi * 3 * u)) * h) / SR + h) / h ** .5 for h in range(1, 22)) * (.55 + .45 * np.sin(2 * np.pi * 27 * u)) + 2.0 * bruit(d, 90, 700)[: len(u)] * (.5 + .5 * np.sin(2 * np.pi * 27 * u)), 1300), .10, .05), .075, 0, .3)
    elif y == "goutte": pose(B, t, glisse(900 - 90 * i, 1900 - 130 * i, .055, 26), .11, .1 * (-1) ** i, .7)
    elif y == "efface": pose(B, t, air(1.1, .12, 4200, 200), .34, 0, .5); pose(B, t, grave(1.6, 41, 3.2, 70), .55, 0, .4)
    elif y == "naissance": pose(Q, t, vibra((75, 80, 83, 87)[i], 1.5), .11, .5 - .33 * i, .6); pose(B, t, seme(np.random.default_rng(80 + i), 7, .3, lambda g: cloche(g.uniform(2400, 4800), .3, 16), 1.0), .05, 0, .4)
    elif y == "eteint": pose(B, t, bruit(.05, 1200, 9000) * np.exp(-T(.05) * 80), .30, .5 - .33 * i, .35); pose(B, t + .08, bruit(.03, 1200, 9000) * np.exp(-T(.03) * 90), .20, .5 - .33 * i, .3); pose(Q, t + .02, bords(chute_(midi((87, 83, 80, 75)[i]), midi((87, 83, 80, 75)[i] - 7), .45), .005, .2), .055, .5 - .33 * i, .6); pose(B, t, bois(230 - 20 * i, .10, 40), .50, .3 - .2 * i, .45)
    elif y == "creve":      # la toile qui se déchire, puis l'explosion
        u = T(.30); pose(B, t - .10, bords(filt(rng.standard_normal(len(u)), [1100, 9500], "band") * (.4 + .6 * (np.sin(2 * np.pi * 70 * u + 6 * np.sin(2 * np.pi * 9 * u)) > -.2)), .01, .10), .40, 0, .1); pose(B, t, explose(2.6), .70, 0, .25); pose(B, t + .02, seme(np.random.default_rng(91), 40, .7, lambda g: bruit(.05, 1500, 8000) * np.exp(-T(.05) * 60), 1.4, .1), .22, 0, .25); [pose(Q, t + .035 * j, cloche(midi(n_), 1.2, 5), .09, -.6 + .2 * j, .4) for j, n_ in enumerate((75, 80, 83, 87, 92, 95))]
    elif y == "moteurcine":      # la caméra démarre : les claquements accélèrent, une note monte
        a = 0
        while a < d - .02: q = a / d; pose(B, t + a, bruit(.024, 1200, 7000) * np.exp(-T(.024) * 130), .10 + .16 * q, -.2, .08); pose(B, t + a + .02, bois(380 + 120 * q, .03, 110), .10 + .08 * q, -.2, .05); a += .16 * (1 - .72 * min(1, 1.3 * q))
        u = T(d); q = u / d; pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(52 * h * 2 ** (2.0 * q ** .8)) / SR + h) / h for h in range(1, 10)), 2200) * (.3 + .7 * q), .03, .02), .11, 0, .15)
    elif y == "bulle": pose(B, t, glisse(360 + 60 * i, 820 + 90 * i, .11, 9), .20, -.2 + .2 * i, .3); pose(B, t + .09, glisse(520 + 60 * i, 1100 + 90 * i, .09, 10), .13, .2, .3)
    elif y == "toc": pose(B, t, bois(180, .14, 30), .75, .1, .2); pose(B, t, grave(.16, 82, 22, 90), .5)
    elif y == "chuteair": pose(B, t, bords(chute_(1500, 260, .30), .02, .04), .10 * k, 0, .2); pose(B, t, air(.30, .75, 260, 2400), .34 * k, 0, .1)
    elif y == "casse": [pose(B, t + a, tole(f, .30, 20), .20, pn, .3) for a, f, pn in ((0, 1250, -.3), (.05, 1700, .3), (.11, 980, 0))]; pose(B, t, bruit(.10, 1500, 9000) * np.exp(-T(.10) * 40), .40, 0, .2)
    elif y == "atterrit": pose(B, t, grave(.5, 56, 9, 110), .80 * k, 0, .2); pose(B, t, bruit(.25, 120, 1100) * np.exp(-T(.25) * 20), .45 * k, 0, .2)
    elif y == "accord": [pose(Q, t + .04 * j, cloche(midi(n_), 1.2, 5), .09, -.6 + .2 * j, .4) for j, n_ in enumerate((75, 80, 83, 87, 92, 95))]
    elif y == "gong": pose(B, t, tole(82, 2.0, 2.6), .42, 0, .6); [pose(B, t + .04 * j, cloche(660 + 210 * j, .8, 7), .08, -.4 + .4 * j, .4) for j in range(3)]
    elif y == "nuit": [pose(B, t + a, bords(np.sin(2 * np.pi * 4150 * T(.16)) * (np.sin(2 * np.pi * 31 * T(.16)) > 0), .02, .04), .014, .6 * np.sin(j * 2.1), .5) for j, a in enumerate(np.arange(0, d, .74))]
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "fouet": pose(B, t - .06, air(.34, .55, 300, 4600), .36, p, .12)
    elif y == "coup": pose(B, t, coup(i), .64 + .05 * i, 0, .22)
    elif y == "tampon": pose(B, t, bois(140, .22, 24), .72, 0, .2); pose(B, t, bruit(.18, 200, 2400) * np.exp(-T(.18) * 26), .50, 0, .15)
    elif y == "stylo": [pose(B, t + .13 * j, bords(bruit(.09, 2600, 7600) * (.5 + .5 * np.sin(2 * np.pi * 38 * T(.09))), .01, .03), .16, .5 * (-1) ** j, .1) for j in range(6)]
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "presence": [pose(Q, t + .10 * j, vibra(n_, 1.6), .12, .5 - .15 * j, .6) for j, n_ in enumerate((68, 71, 75, 83))]
    elif y == "petitpas": pose(B, t, bois(330 + 60 * i, .07, 52), .20 * k, .15 * (-1) ** i, .15); pose(B, t, grave(.09, 120, 34, 70), .20 * k)
    elif y == "pas": pose(B, t, bois(120 + 26 * (i % 2), .10, 40), .30 * k, .2 * (-1) ** i, .15); pose(B, t, grave(.14, 70, 24, 90), .34 * k)
    elif y == "plein": pose(B, t, explose(2.0), .55, 0, .3); [pose(Q, t + .045 * j, cloche(midi(n_), 1.4, 4), .10, -.6 + .2 * j, .4) for j, n_ in enumerate((80, 83, 87, 92, 95, 99, 104))]
    elif y == "perce": pose(B, t, explose(3.0), .98, 0, .2); [pose(B, t + .02 * j, tole(300 + 130 * j, .5, 12), .09, -.5 + .25 * j, .2) for j in range(5)]
    else: raise SystemExit("bruitage inconnu : " + y)
f = bus.pop(F); i0, i1 = int((X["coupez"] - .04) * SR), int((X["coupez"] + .36) * SR); n = i1 - i0; u = np.arange(n) / n; ph = i0 + np.cumsum((1 - u) ** 1.6); f[i0:i1] = np.stack([np.interp(ph, np.arange(N), f[:, c].copy()) for c in range(2)], 1) * (1 - u[:, None] ** 2); f[i1:] = 0; bus[MU] += f * .80      # « Coupez ! » : la bande ralentit et s'arrête
# ---------- la musique de l'utilisateur, et une batterie sur son tempo ----------
TPS, BASSE = md.TPS, md.BASSE; joue = lambda *l: md.joue(pose, ZK, *l); retenue = np.ones(N)
def bat(t0, a, b_, g=1.0):      # de a à b_, sur la grille qui part de t0
    pas = TPS / 2
    for j in range(int(np.ceil((a - t0) / pas - .02)), int((b_ - t0) / pas) + 1):
        t = t0 + j * pas; q = j % 8
        if t > b_ - .05: break
        if q in (0, 5) or q == 3: pose(MU, t, grave(.30, 50, 11, 130), .62 * g, 0, .05)
        if q in (2, 6): pose(MU, t, claque(), .42 * g, .05, .25); pose(MU, t, bruit(.16, 700, 5200) * np.exp(-T(.16) * 22), .22 * g, 0, .2)
        pose(MU, t, charley(.03 + .05 * (q % 2), 100), .10 * g, .35, .05)
def retient(a, b_, g): i0, i1 = int((a - .02) * SR), int((b_ - .01) * SR); retenue[i0:i1] = np.minimum(retenue[i0:i1], g)
# 1. « Ce film, c'est toi » : elle entre d'un coup ; la nuit, elle reste seule ; une question, elle se retient ; la réponse, elle revient
g0 = X["cefilm"]; choc(g0, .9); joue(g0, X["assis"] + .10, BASSE, .72, .004, .60); bat(g0, g0, X["tete"] - .05); choc(X["toi"], .7)
for q, a, b_ in (("rep", "fini", "ventre"), ("ventre", "test", "faute"), ("faute", "vis", "gens")): retient(X[q], X[a], .25); choc(X[a], .8); bat(g0, X[a], X[b_] - .06)
retient(X["gens"], X["neuf"], .62); bat(g0, X["neuf"], X["dixieme"] - .05); choc(X["neuf"], 1.0); choc(X["jam1"], .8); retient(X["dixieme"], X["bah"], .22); choc(X["bah"], .8); bat(g0, X["bah"], X["assis"] - .35, .9)
# 2. le moment sérieux : d'abord le projecteur seul ; elle entre toute seule, la basse tombe sur « jamais arrivés », et tout s'arrête sur « non plus »
t0 = max(X["assis"] + .70, X["jamais"] - BASSE + .02); joue(t0, X["nonplus"] + .02, md.depuis(X["jamais"], t0), .90, .50, .02); choc(X["nonplus"], .55)
# 3. « Change de film ! » : elle repart ; la petite peur la retient un instant ; « Silence ! » la coupe
g0 = X["change"]; choc(g0, 1.0); joue(g0, X["sil"] - .02, BASSE, .74, .004, .04); bat(g0, g0, X["sors"] - .05); choc(X["sors"], .7); bat(g0, X["sors"], X["salle"] - .10); choc(X["salle"] + .04, 1.0); bat(g0, X["salle"], X["peur"] - .05); retient(X["peur"], X["emm"], .30); choc(X["emm"], .8); bat(g0, X["emm"], X["sil"] - .10)
# 4. « Action ! »
g0 = X["act"] + .06; choc(g0, 1.0); joue(g0, DUR - .02, BASSE, .84, .004, .9); bat(g0, g0, DUR - .9, 1.05); choc(X["titre"], .9)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; voix = voix_micro(v, N) * .95; v = voix.mean(1)      # la voix garde ses nuances : ni saturée ni nivelée
bus["reverb"] += voix * .035; bus["reverb"][:int(X["coupez"] * SR)] += voix[:int(X["coupez"] * SR)] * .16; i0, i1 = int(X["assis"] * SR), int(X["alors"] * SR); bus["reverb"][i0:i1] += voix[i0:i1] * .06; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .72 * np.clip(env / .055, 0, 1))[:, None]; vide = np.ones(N)      # la salle de cinéma résonne un peu plus
for a, b_, g in ((X["assis"] + .02, X["pour"] - .1, .70), (X["emm"] - .02, X["emm"] + .62, .34), *((X[k_] + .02, X[k_] + .45, g_) for g_, l in ((.45, ("coupez", "coup2")), (.50, ("neuf", "alors", "change", "jamais", "nonplus", "act")), (.55, ("cine", "flip", "parle", "fini", "test", "vis", "jam1", "bah", "titre")), (.66, ("cefilm", "toi", "tete", "deuxh", "gens", "cherch", "verif", "dixieme", "encore", "sors", "peur", "elle", "clap", "mot"))) for k_ in l)): vide[int(a * SR):int(b_ * SR)] = g      # la voix passe devant
lent = filt(np.clip(env / .05, 0, 1), 1.6, o=1)[:, None].clip(0, 1); zik = md.sous_la_voix(bus[ZK], lent) * filt(retenue, 14, o=1)[:, None].clip(0, 1.4)      # elle baisse en douceur sous la voix, sans pomper
fond = (bus[MU] * 1.10 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high") * .74 + zik * .74 * filt(.5 + .5 * vide, 12, o=1)[:, None]; mix = fond + voix * 1.12
mix[-int(.03 * SR):] *= np.linspace(1, .0, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.06) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", zik), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .022; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
