"""Bande-son du film « Bouge avant que ça bouille ! ». Usage : python grenouille_audio.py build/grenouille.json build/grenouille.wav
Le film commence par une petite musique de bain (marimba et bulles), écrite pour lui. Elle s'arrête d'un coup, comme un disque qu'on raye, et la musique de l'utilisateur (musique_defaut.py) prend la place : sa basse tombe sur « casserole ! ».
Elle s'arrête sur « elle cuit », repart sur « c'est faux ! », se tait pour « le cerveau », retombe sur « tu restes ! », se coupe net sur « qu'on cuit » : silence, il ne reste que le feu. Elle remonte avec l'eau qui bout et sa basse tombe sur « bouge ! ». À la fin, la petite musique et elle jouent ensemble."""
import json, os, sys
import soundfile as sf
import musique_defaut as md
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "grenouille"); bus = ouvre(N); ZK = "zik"; bus[ZK] = np.zeros((N, 2)); bus.pop("faux")
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def voyelle(f, d, f1, f2): u = T(d); n = max(3, int(5200 / np.min(f))); ph = np.cumsum(np.broadcast_to(f, u.shape)) / SR; s_ = sum(np.sin(2 * np.pi * h * ph + h) / h ** .7 for h in range(1, n)); return filt(s_, [f1 * .75, f1 * 1.3], "band") + .7 * filt(s_, [f2 * .82, f2 * 1.2], "band")      # une voix sans mots
touche = lambda g=1.0: bruit(.030, 1800, 7000) * np.exp(-T(.030) * 130) * g + bois(520, .03, 110)[:len(T(.030))] * .6 * g      # une touche de clavier
def bulle_(g, f0=(260, 720), l=(.05, .11)): d_ = g.uniform(*l); f = g.uniform(*f0); return bords(chute_(f, f * g.uniform(1.5, 2.2), d_), .006, .02)      # une bulle qui éclate : une note qui file vers le haut
def marimba(n, d=1.1): u = T(d); f = midi(n); return (np.sin(2 * np.pi * f * u) * np.exp(-u * 5.5) + .30 * np.sin(2 * np.pi * f * 3.93 * u) * np.exp(-u * 16) + .08 * np.sin(2 * np.pi * f * 9.2 * u) * np.exp(-u * 38)) * np.minimum(1, u / .002)
def croa_(f, d=.34, g=0):      # une grenouille : un grain rapide qui monte, en deux temps
    u = T(d); gr = .5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(34, 58, len(u))) / SR)); gr = filt(gr, 420, o=1); return filt(np.tanh(1.4 * voyelle(f * (1 + .35 * u / d), d, 640, 1650)) * (.12 + .88 * gr), [260, 4000], "band") * np.sin(np.pi * np.minimum(1, u / d)) ** .5
GAM = md.GAMME; rg = np.random.default_rng(24); TPS, BASSE = md.TPS, md.BASSE
# ---------- la petite musique de bain : une mélodie à nous, dans la tonalité de la musique de l'utilisateur, une note tous les demi-temps ----------
AIR = [(0, 78), (1, 83), (2, 87), (4, 85), (5, 83), (6, 87), (8, 90), (9, 88), (10, 87), (11, 83), (12, 85), (14, 88), (15, 87), (16, 83), (18, 87), (20, 90), (22, 95)]; MAIN = [(0, 59), (3, 66), (4, 71), (6, 66), (8, 64), (11, 71), (12, 73), (14, 66), (16, 59), (19, 66), (20, 71), (22, 75)]
def bain(t0, fin, g=1.0):      # de t0 à fin
    b_ = np.zeros((N, 2))
    for l, a in ((AIR, .20), (MAIN, .19)):
        for q, n in l:
            t = t0 + (q + (.12 if q % 2 else 0)) * TPS / 2      # un léger balancement
            if t < fin: x = marimba(n) * a * g; j = int(t * SR); x = x[:N - j]; w = .5 + .20 * np.sin(q * 1.7); b_[j:j + len(x), 0] += x * (1 - w); b_[j:j + len(x), 1] += x * w
    return b_
nappe_ = lambda l, d: sum(np.sin(2 * np.pi * midi(n) * r * T(d) + r) * a for n in l for r, a in ((1, 1), (1.004, .8), (2.001, .18))) / len(l)
bc = bain(.03, X["sauf"], 1.30); L_ = int((X["sauf"] + .02) * SR)
for t_, l in ((0, (59, 66, 71)), (4 * TPS, (64, 68, 71)), (6 * TPS, (66, 70, 73)), (8 * TPS, (59, 66, 71))):
    if t_ < X["sauf"] - .1: x = bords(nappe_(l, 2.3 * TPS * 2), .25, .5) * .040; j = int(t_ * SR); x = x[:N - j]; bc[j:j + len(x)] += x[:, None]
r_ = piece(bc * .5, N, 1.3, 5.0); bc = bc + r_ * .45; nz = int(.26 * SR); u = np.linspace(0, 1, nz); idx = L_ - nz + np.cumsum(1 - .97 * u ** 1.3)      # elle ralentit d'un coup, comme un disque qu'on retient
bc2 = bc[:L_].copy(); [bc2.__setitem__((slice(L_ - nz, L_), c_), np.interp(idx, np.arange(N), bc[:, c_])) for c_ in (0, 1)]; bc2[-200:] *= np.linspace(1, 0, 200)[:, None]; bus["doux"] = np.zeros((N, 2)); bus["doux"][:L_] += bc2; bus["doux"][int(X["mare"] * SR):] += (lambda q: q + piece(q * .5, N, 1.6, 4.0) * .7)(bain(X["mare"] + .10, X["toi2"] + 1.2, .85))[int(X["mare"] * SR):]
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "bulles": pose(B, t, seme(np.random.default_rng(3 + int(t)), int(7 * d), d, lambda q: bulle_(q, (620, 1500), (.03, .06)), 1.0, .1), .085 * k, 0, .3); u = T(d); pose(B, t, bords(filt(bruit(d, 300, 2200), 900) * (.6 + .4 * np.sin(2 * np.pi * .8 * u)), .1, .2), .045 * k, 0, .3)
    elif y == "soupir": u = T(.75); pose(B, t, bords(filt(bruit(.75, 400, 3200), [600, 2400], "band") * np.sin(np.pi * u / .75) ** 1.3, .02, .1), .16 * k, -.1, .3)
    elif y == "scratch": u = T(.30); x = filt(bruit(.30, 300, 7000) * (1 + .8 * np.sign(np.sin(2 * np.pi * 21 * u))), [500, 5200], "band"); pose(B, t - .22, bords(x[:len(T(.22))] * np.linspace(.2, 1, len(T(.22))), .01, .01), .55, 0, .05); pose(B, t - .10, bords(chute_(1900, 240, .13), .004, .02), .22, .1, .05); pose(B, t, explose(2.0), .72, 0, .28); pose(B, t, coup(0, 1.3), .60, 0, .2)      # la coupure
    elif y == "gaz": u = T(d); pose(B, t, bords(filt(bruit(d, 60, 1500), [90, 620], "band") * (.72 + .28 * np.sin(2 * np.pi * 9.3 * u + 2 * np.sin(2 * np.pi * 1.7 * u))) + .30 * filt(bruit(d, 1200, 5000), [1500, 3800], "band") * (.6 + .4 * np.sin(2 * np.pi * 13 * u)), .15, .2), .30 * k, 0, .08)      # une flamme de gaz
    elif y == "allume": pose(B, t - .16, seme(np.random.default_rng(5), 4, .13, lambda q: bois(1900, .02, 160), 1, .05), .35 * k, .1, .1); u = T(.70); pose(B, t, bords(filt(bruit(.70, 80, 2600), 1100) * np.exp(-u * 5.5), .02, .15), .85 * k, 0, .2); pose(B, t, grave(.6, 52, 8, 90), .55 * k, 0, .1)      # clic, clic, fwouf
    elif y == "glouglou": pose(B, t, bords(seme(np.random.default_rng(int(t * 11)), int(15 * d), d, lambda q: bulle_(q), 1.0, .1), .08, .12), .17 * k, 0, .15)
    elif y == "bout": pose(B, t, bords(seme(np.random.default_rng(77), int(46 * d), d, lambda q: bulle_(q, (180, 620)), .75, .1), .1, .2), .26 * k, 0, .12); u = T(d); pose(B, t, bords(filt(bruit(d, 50, 900), 420) * np.linspace(.25, 1, len(u)) * (.75 + .25 * np.sin(2 * np.pi * 11 * u)), .2, .15), .80 * k, 0, .1)
    elif y == "gresille": pose(B, t, bords(seme(rg, int(60 * d), d, lambda q: bruit(.012, 2500, 9000) * np.exp(-T(.012) * 260), 1.0, .05), .02, .1), .34 * k, 0, .15); pose(B, t, bords(bruit(d, 3000, 8000) * np.exp(-T(d) * 2.5), .01, .1), .10 * k, 0, .2)
    elif y == "croa": f_ = (172, 214, 190, 236)[i % 4]; pose(B, t, croa_(f_, .20), .20 * k, p, .3); pose(B, t + .21, croa_(f_ * 1.12, .34), .26 * k, p, .3)
    elif y == "plouf": u = T(.55); pose(B, t, bords(filt(bruit(.55, 200, 6000), 2600) * np.exp(-u * 8), .004, .1), .62 * k, p, .25); pose(B, t, grave(.30, 62, 13, 130), .60 * k, p, .1); pose(B, t + .05, bords(chute_(240, 760, .13), .01, .04), .20 * k, p, .25); pose(B, t + .16, seme(np.random.default_rng(int(t * 13)), 16, .55, lambda q: bulle_(q, (700, 1700), (.02, .05)), 1.5, .1), .17 * k, p, .3)
    elif y == "froid": [pose(Q, t + .035 * j, cloche(midi(n_), 1.3, 6), .055, -.4 + .2 * j, .6) for j, n_ in enumerate((95, 90, 87, 83, 78))]
    elif y == "elan": pose(B, t - .04, air(.34, .45, 260, 3400), .26 * k, 0, .1)
    elif y == "impact": pose(B, t, explose(2.0), .74 * k, 0, .28); pose(B, t, coup(0, 1.3), .62 * k, 0, .25)
    elif y == "fouet": pose(B, t - .15, air(.44, .36, 300, 4800), .40 * k, p, .12)      # l'air déplacé par la caméra, au plus fort à l'instant de la coupure
    elif y == "monte": u = T(d); pose(B, t, bords(sum(np.sin(2 * np.pi * np.cumsum(np.geomspace(f_, f_ * 1.5, len(u))) / SR) for f_ in (123.5, 185, 247.3)) / 3 * np.linspace(.1, 1, len(u)) ** 1.6, .1, .04), .10 * k, 0, .4)      # la chaleur monte sans prévenir
    elif y == "coup": pose(B, t, coup(i), (.60 + .05 * i) * k, 0, .22)
    elif y == "projo": pose(B, t, bois(310, .09, 50), .55, .2, .4); pose(B, t, bords(filt(bruit(.5, 100, 900), 500) * np.exp(-T(.5) * 7), .005, .1), .40, .2, .4)
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34 * k, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60 * k, 0, .4)
    elif y == "extrait": u = T(.55); pose(B, t, bords(chute_(150, 520, .55) * (1 + .4 * np.sin(2 * np.pi * 19 * u)), .05, .02) * np.linspace(.3, 1, len(u)), .13 * k, 0, .2)
    elif y == "bouchon": pose(B, t, bords(chute_(420, 1050, .06), .002, .015), .42 * k, 0, .3); pose(B, t, bois(330, .10, 40), .55 * k, 0, .3)      # plop
    elif y == "juste": [pose(Q, t + .045 * j, cloche(midi(n_), 1.4, 5), .13 * k, -.2 + .2 * j, .4) for j, n_ in enumerate(((83, 87, 92), (80, 87))[i])]
    elif y == "eteint": pose(B, t, bords(chute_(1250, 190, .55), .01, .2), .075, 0, .5); pose(B, t, grave(.8, 42, 5, 80), .45, 0, .3)
    elif y == "clavier": pose(B, t, seme(np.random.default_rng(9), int(11 * d), d, lambda q: touche(), 1.0, .05), .40 * k, -.1, .15)
    elif y == "rires":      # des gens qui se moquent, sans mots
        for v_, (f_, p_) in enumerate(((205, -.5), (150, 0), (255, .5))):
            g_ = np.random.default_rng(71 + v_); a = .05 * v_
            while a < d - .10: l_ = .10; pose(B, t + a, bords(voyelle(f_ * (1 + .12 * np.sin(np.pi * T(l_) / l_)) * (1 - .12 * a / d), l_, 780, 1250) * np.sin(np.pi * T(l_) / l_) ** .7, .01, .03), .036, p_, .3); a += g_.uniform(.14, .19)
    elif y == "tele": u = T(d); pose(B, t, bords(voyelle(118 * (1 + .06 * np.sin(2 * np.pi * 1.9 * u) + .05 * np.sin(2 * np.pi * 3.1 * u)), d, 520, 1400) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 2.3 * u))), .05, .1), .028 * k, .4, .25); pose(B, t, bords(bruit(d, 2500, 7000), .05, .1), .012 * k, .4, .1)      # la télé qui parle toute seule
    elif y == "degre": pose(Q, t, cloche(midi((78, 80, 82, 83, 85)[i]), .7, 9), .13, -.3, .25); pose(B, t, bois(760 + 60 * i, .04, 80), .42, -.3, .15)
    elif y == "faible": [pose(Q, t + .10 * j, cloche(midi(n_), .8, 8), .07, 0, .4) for j, n_ in enumerate((82, 80))]
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42 * k, p, .2)
    elif y == "vide": u = T(d); pose(B, t, bords(np.sin(2 * np.pi * 46.25 * u) * .7 + np.sin(2 * np.pi * 69.3 * u + 1) * .3, .6, .4), .15 * k, 0, .4); pose(B, t, bords(filt(bruit(d, 60, 500), 240), .4, .4), .22 * k, 0, .3)
    elif y == "siffle": u = T(d); f = np.geomspace(620, 1950, len(u)) * (1 + .010 * np.sin(2 * np.pi * 7 * u)); pose(B, t, bords((np.sin(2 * np.pi * np.cumsum(f) / SR) + .35 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)) * np.linspace(.05, 1, len(u)) ** 1.5 + .25 * bruit(d, 2500, 8000) * np.linspace(.05, 1, len(u)), .1, .03), .060 * k, .2, .3)      # la bouilloire
    elif y == "pave": pose(B, t, bords(chute_(180 + 40 * i, 520 + 90 * i, .12), .004, .03), .22 * k, 0, .15); pose(B, t + .04, bois(210 + 40 * i, .14, 30), .62 * k, 0, .2); pose(Q, t + .04, cloche(midi((83, 87, 90)[i]), 1.1, 6), .11 * k, 0, .4)
    elif y == "pied": pose(B, t, bois(120 + 10 * (i % 2), .14, 32), .52 * k, 0, .15); pose(B, t, bruit(.07, 300, 2600) * np.exp(-T(.07) * 48), .18 * k, 0, .1)
    elif y == "vent": u = T(d); pose(B, t, bords(filt(bruit(d, 90, 1200), [140, 700], "band") * (.6 + .4 * np.sin(2 * np.pi * .37 * u + 1) * np.sin(2 * np.pi * .13 * u)), .3, .4), .38 * k, -.2, .4); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(520 + 90 * np.sin(2 * np.pi * .31 * u)) / SR) * (.4 + .6 * np.sin(2 * np.pi * .23 * u) ** 2), .5, .5), .010 * k, .3, .6)
    elif y == "haleine": u = T(.55); pose(B, t, bords(filt(bruit(.55, 500, 5200), [900, 3600], "band") * np.sin(np.pi * u / .55) ** 1.2, .02, .1), .10 * k, 0, .3)
    elif y == "tete": pose(B, t, air(.30, .5, 500, 3000), .14, -.2, .15)
    elif y == "inspire": u = T(d); pose(B, t, bords(filt(bruit(d, 500, 6500), [800, 4600], "band") * np.linspace(.1, 1, len(u)) ** 1.4, .05, .05), .17 * k, 0, .3)
    elif y == "perce": pose(B, t, explose(2.0), .80 * k, 0, .25); pose(B, t - .05, air(.5, .25, 5200, 500), .36, 0, .15); [pose(Q, t + .03 * j, cloche(midi(n_), 1.2, 5), .10, -.5 + .2 * j, .4) for j, n_ in enumerate((80, 83, 87, 92, 95))]
    elif y == "couleurs": pose(B, t - .30, air(.40, .85, 300, 6000), .36, 0, .15); pose(B, t, explose(2.2), .60, 0, .3); [pose(Q, t + .032 * j, cloche(midi(n_), 1.5, 4), .11, -.6 + .2 * j, .45) for j, n_ in enumerate((71, 75, 78, 83, 87, 90, 95))]
    elif y == "titre": pose(B, t, coup(0, 1.4), .58, 0, .35)
    else: raise SystemExit("bruitage inconnu : " + y)
# ---------- la musique de l'utilisateur, et une batterie sur son tempo ----------
joue = lambda *l: md.joue(pose, ZK, *l); retenue = np.ones(N); P_ = lambda x, a, b: min(1, max(0, (x - a) / (b - a)))
def bat(t0, a, b_, g=1.0):      # de a à b_, sur la grille qui part de t0
    pas = TPS / 2
    for j in range(int(np.ceil((a - t0) / pas - .02)), int((b_ - t0) / pas) + 1):
        t = t0 + j * pas; q = j % 8
        if t > b_ - .05: break
        if q in (0, 5) or q == 3: pose(MU, t, grave(.30, 50, 11, 130), .62 * g, 0, .05)
        if q in (2, 6): pose(MU, t, claque(), .42 * g, .05, .25); pose(MU, t, bruit(.16, 700, 5200) * np.exp(-T(.16) * 22), .22 * g, 0, .2)
        pose(MU, t, charley(.03 + .05 * (q % 2), 100), .10 * g, .35, .05)
def retient(a, b_, g): i0, i1 = int((a - .02) * SR), int((b_ - .01) * SR); retenue[i0:i1] = np.minimum(retenue[i0:i1], g)
# 1. les couleurs meurent : elle entre d'un coup, et sa basse tombe sur « casserole ! » ; elle raconte l'histoire à mi-voix et s'arrête sur « elle cuit »
g0 = X["cass"]; joue(X["sauf"], X["cuit"] + .30, md.depuis(g0, X["sauf"]), .80, .01, .25); choc(X["sauf"], 1.0); choc(g0, 1.15); bat(g0, g0, X["conn"] - .05); retient(X["conn"], X["chauf"], .74); choc(X["froide"], .7); retient(X["chauf"], X["cuit"], .64); choc(X["cuit"], 1.0)
# 2. « c'est faux ! » : la basse retombe pile dessus ; la batterie porte la grenouille qui se sauve ; tout se tait avant « le cerveau »
g0 = X["faux"]; fin2 = X["celle"] + .02; joue(X["faux0"], fin2, md.depuis(g0, X["faux0"]), .80, .02, .10); choc(g0, 1.15); bat(g0, g0, X["annee"] - .05); choc(X["barre"], .9); retient(X["annee"], X["une"], .62); choc(X["annee"], .7); bat(g0, X["cherch"], X["une"] - .1, .55); retient(X["une"], X["celle"], .42)
# 3. « toi » : elle revient, et sa basse tombe sur « tu restes ! » ; elle se coupe net après « qu'on cuit »
g0 = X["restes"]; fin3 = X["cuit2"] + .46; joue(X["toi"], fin3, md.depuis(g0, X["toi"]), .80, .10, .04); choc(X["toi"], .7); choc(g0, 1.15); bat(g0, g0, X["chaque"] - .05); retient(X["toi"], X["et"], .75); [choc(X[q], g_) for q, g_ in (("vide", .8), ("rab", 1.0), ("soirs", .9))]; retient(X["chaque"], X["dis"], .60); bat(g0, X["chaque"], X["dis"], .45); retient(X["dis"], X["cest"], .72); a_, pas_ = X["dis"], TPS / 2
while a_ < X["cuit2"] - .06: pose(MU, a_, grave(.24, 54, 13, 130), .50, 0, .05); pose(MU, a_, claque(), .10 + .26 * P_(a_, X["dis"], X["cuit2"]), 0, .2); pas_ = max(TPS / 8, TPS / 2 * (1 - .78 * P_(a_, X["cest"], X["cuit2"]))); a_ += pas_
choc(X["cuit2"], 1.2)
# 4. le silence : il ne reste que le feu. Puis l'eau bout, elle remonte, et sa basse tombe sur « bouge ! »
g0 = X["bouge"]; t0 = X["alors"]; joue(t0, X["mare"] - .02, md.depuis(g0, t0), .82, .45, .10); choc(X["bouille"], .9); choc(g0, 1.25); bat(g0, g0, X["froid"] - .05); [choc(X[q], .8) for q in ("p1", "p2", "p3")]; choc(X["dehors"], 1.1); retient(X["froid"], X["juste"], .46); retient(X["juste"], X["air"], .60); choc(X["air"], .7)
# 5. la mare : la petite musique revient, elles jouent ensemble, et la basse tombe sur « c'est toi »
g0 = X["toi2"]; t0 = X["mare"]; joue(t0, DUR - .02, md.depuis(g0, t0), .82, .10, .12); retient(t0, X["parce"], .50); retient(X["parce"], X["toi2"], .70); choc(g0, 1.2); bat(g0, g0, DUR - .9, .95); choc(X["titre"], .8)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; voix = voix_micro(v, N) * .95; v = voix.mean(1)      # la voix garde ses nuances : ni saturée ni nivelée
bus["reverb"] += voix * .035; 
for a, b_ in ((0, X["sauf"]), (X["celle"], X["toi"]), (X["pers"], X["alors"]), (X["mare"], X["parce"])): i0, i1 = int(a * SR), int(b_ * SR); bus["reverb"][i0:i1] += voix[i0:i1] * .05
rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .72 * np.clip(env / .055, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X[k_] + .02, X[k_] + .45, g_) for g_, l in ((.34, ("cass", "faux", "restes", "cuit2", "bouge", "toi2")), (.42, ("barre", "cuit", "rab", "soirs", "bouille", "dehors", "vide")), (.50, ("sauf", "froide", "p1", "p2", "p3", "feu", "une", "cerv", "choisie")), (.60, ("conn", "chauf", "annee", "restee", "enleve", "toi", "et", "boulot", "potes", "canape", "degre", "cava", "supp", "comme", "eteind", "froid2", "douter", "air"))) for k_ in l): vide[int(a * SR):int(b_ * SR)] = np.minimum(vide[int(a * SR):int(b_ * SR)], g)      # la voix passe devant
lent = filt(np.clip(env / .05, 0, 1), 1.6, o=1)[:, None].clip(0, 1); zik = md.sous_la_voix(bus[ZK], lent) * filt(retenue, 14, o=1)[:, None].clip(0, 1.4)      # elle baisse en douceur sous la voix, sans pomper
fond = (bus[MU] * 1.10 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); dx = bus["doux"] * (1 - .30 * lent); fond = filt(fond, 26, "high") * .74 + dx * .80 + zik * .74 * filt(.5 + .5 * vide, 12, o=1)[:, None]; mix = fond + voix * 1.12
mix[-int(.03 * SR):] *= np.linspace(1, .0, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.06) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", zik), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .022; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
