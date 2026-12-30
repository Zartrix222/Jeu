"""Bande-son du film « Sors du troupeau ! ». Usage : python troupeau_audio.py build/troupeau.json build/troupeau.wav
Le film commence par une berceuse de boîte à musique, écrite pour lui. Elle s'arrête d'un coup, comme un disque qu'on raye, et la musique de l'utilisateur (musique_defaut.py) prend la place : sa basse tombe sur « c'est toi ! ».
Elle se tait sur « pourquoi ? », revient sur « tu suis ! », se coupe pour « ils voulaient juste pas être tout seuls », retombe sur « une seule ! », se coupe net quand tu t'arrêtes au bord. À la fin, la berceuse et elle jouent ensemble."""
import json, os, sys
import soundfile as sf
import musique_defaut as md
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "troupeau"); bus = ouvre(N); ZK = "zik"; bus[ZK] = np.zeros((N, 2)); bus.pop("faux")
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def voyelle(f, d, f1, f2): u = T(d); n = max(3, int(5200 / np.min(f))); ph = np.cumsum(np.broadcast_to(f, u.shape)) / SR; s_ = sum(np.sin(2 * np.pi * h * ph + h) / h ** .7 for h in range(1, n)); return filt(s_, [f1 * .75, f1 * 1.3], "band") + .7 * filt(s_, [f2 * .82, f2 * 1.2], "band")      # une voix sans mots
touche = lambda g=1.0: bruit(.030, 1800, 7000) * np.exp(-T(.030) * 130) * g + bois(520, .03, 110)[:len(T(.030))] * .6 * g      # une touche de téléphone
def boite(n, d=1.9, k=2.6): u = T(d); f = midi(n); return sum(np.sin(2 * np.pi * f * r * u) * a * np.exp(-u * q) for r, a, q in ((1, 1, k), (2.0, .22, k * 1.8), (5.40, .16, 13), (8.9, .05, 24))) * np.minimum(1, u / .0015)      # une lame de boîte à musique
def bele_(f, d, g=0):      # un mouton : une voix nasale qui tremble
    u = T(d); r_ = np.random.default_rng(g); tr = .5 + .5 * np.sin(2 * np.pi * (8.2 + r_.uniform(-.8, .8)) * u + 1); f_ = f * (1 + .10 * np.sin(np.pi * u / d) + .035 * tr); return filt(np.tanh(1.6 * (voyelle(f_, d, 760, 1750) * (.35 + .65 * tr))) + .10 * r_.standard_normal(len(u)) * tr, [300, 4200], "band") * np.sin(np.pi * np.minimum(1, u / d * 1.02)) ** .55
def sabot_(i, k=1.0): return bois((210, 245, 190, 230)[i % 4], .10, 42) * .8 * k
GAM = md.GAMME; rg = np.random.default_rng(23); TPS, BASSE = md.TPS, md.BASSE
# ---------- la berceuse : une mélodie à nous, dans la tonalité de la musique de l'utilisateur, une note tous les demi-temps ----------
AIR = [(0, 87), (2, 83), (3, 85), (4, 87), (6, 90), (8, 88), (10, 85), (11, 87), (12, 88), (14, 92), (16, 90), (18, 87), (19, 85), (20, 83)]; MAIN = [(0, 59), (1, 66), (2, 71), (3, 66), (4, 63), (5, 66), (6, 71), (7, 66), (8, 64), (9, 68), (10, 73), (11, 68), (12, 61), (13, 68), (14, 73), (15, 68), (16, 59), (17, 66), (18, 71), (19, 75), (20, 71), (21, 66), (22, 59)]
def berceuse(t0, fin, g=1.0, bus_=None):      # de t0 à fin
    b_ = np.zeros((N, 2)); n_ = 0
    for k_, l, a in ((1.0, AIR, .15), (.55, MAIN, .13)):
        for q, n in l:
            t = t0 + q * TPS / 2
            if t < fin: x = boite(n) * a * g; j = int(t * SR); x = x[:N - j]; w = .5 + .18 * np.sin(q * 1.7); b_[j:j + len(x), 0] += x * (1 - w); b_[j:j + len(x), 1] += x * w
    return b_
nappe_ = lambda l, d: sum(np.sin(2 * np.pi * midi(n) * r * T(d) + r) * a for n in l for r, a in ((1, 1), (1.004, .8), (2.001, .18))) / len(l)
bc = berceuse(.03, X["et"], 1.30); L_ = int((X["et"] + .02) * SR)
for t_, l in ((0, (59, 66, 71)), (4 * TPS, (64, 68, 71)), (6 * TPS, (61, 68, 73)), (8 * TPS, (59, 66, 71))):
    if t_ < X["et"] - .1: x = bords(nappe_(l, 2.3 * TPS * 2), .25, .5) * .040; j = int(t_ * SR); x = x[:N - j]; bc[j:j + len(x)] += x[:, None]
r_ = piece(bc * .5, N, 1.3, 5.0); bc = bc + r_ * .55; nz = int(.26 * SR); u = np.linspace(0, 1, nz); idx = L_ - nz + np.cumsum(1 - .97 * u ** 1.3)      # la boîte à musique ralentit d'un coup, comme un disque qu'on retient
bc2 = bc[:L_].copy(); [bc2.__setitem__((slice(L_ - nz, L_), c_), np.interp(idx, np.arange(N), bc[:, c_])) for c_ in (0, 1)]; bc2[-200:] *= np.linspace(1, 0, 200)[:, None]; bus["doux"] = np.zeros((N, 2)); bus["doux"][:L_] += bc2; bus["doux"][int(X["n1"] * SR):] += (lambda q: q + piece(q * .5, N, 1.6, 4.0) * .8)(berceuse(X["n1"] + .10, X["cette"] + 1.2, .85))[int(X["n1"] * SR):]
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "saut": u = T(.42); f = (300, 345, 390)[i % 3] * (1 + 1.1 * np.sin(np.pi * u / .42)); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + .3 * np.sin(2 * np.pi * 17 * u)), .02, .14), .075 * k, -.1, .4)      # un ressort, tout doux
    elif y == "sabot": pose(B, t, sabot_(i, k), .42, p, .2); pose(B, t, bruit(.05, 400, 2200) * np.exp(-T(.05) * 70), .10 * k, p, .1)
    elif y == "pied": pose(B, t, bois(120 + 10 * (i % 2), .14, 32), .48 * k, 0, .15); pose(B, t, bruit(.07, 300, 2600) * np.exp(-T(.07) * 48), .16 * k, 0, .1)
    elif y == "clochette": [pose(B, t + a, cloche(midi(n), .9, 7), .055 * k * g_, p, .4) for a, n, g_ in ((0, 95, 1), (.055, 92, .8), (.13, 95, .5))]
    elif y == "scratch": u = T(.30); x = filt(bruit(.30, 300, 7000) * (1 + .8 * np.sign(np.sin(2 * np.pi * 21 * u))), [500, 5200], "band"); pose(B, t - .22, bords(x[:len(T(.22))] * np.linspace(.2, 1, len(T(.22))), .01, .01), .55, 0, .05); pose(B, t - .10, bords(chute_(1900, 240, .13), .004, .02), .22, .1, .05); pose(B, t, explose(2.0), .72, 0, .28); pose(B, t, coup(0, 1.3), .60, 0, .2)      # la coupure
    elif y == "elan": pose(B, t - .04, air(.34, .45, 260, 3400), .26, 0, .1)
    elif y == "impact": pose(B, t, explose(2.0), .74 * k, 0, .28); pose(B, t, coup(0, 1.3), .62 * k, 0, .25)
    elif y == "flotte": pose(B, t, bords(filt(bruit(d, 200, 1600), 900), .1, .2), .11, 0, .3)
    elif y == "fouet": pose(B, t - .15, air(.44, .36, 300, 4800), .40 * k, p, .12)      # l'air déplacé par la caméra, au plus fort à l'instant de la coupure
    elif y == "vent": u = T(d); pose(B, t, bords(filt(bruit(d, 90, 1200), [140, 700], "band") * (.6 + .4 * np.sin(2 * np.pi * .37 * u + 1) * np.sin(2 * np.pi * .13 * u)), .3, .4), .38 * k, -.2, .4); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(520 + 90 * np.sin(2 * np.pi * .31 * u)) / SR) * (.4 + .6 * np.sin(2 * np.pi * .23 * u) ** 2), .5, .5), .010 * k, .3, .6)
    elif y == "siffle": u = T(d); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(np.geomspace(1500, 260, len(u))) / SR) * (1 + .15 * np.sin(2 * np.pi * 6 * u)), .04, .3) * np.linspace(1, .25, len(u)), .055, .2, .5)      # la chute
    elif y == "coup": pose(B, t, coup(i), (.60 + .05 * i) * k, 0, .22)
    elif y == "cavale":      # le troupeau : une pluie de sabots, et le sol qui gronde
        pose(B, t, bords(seme(np.random.default_rng(int(t * 7)), int(46 * d), d, lambda q: sabot_(int(q.integers(4))), 1.0, .15), .12, .25), .34 * k, 0, .15); u = T(d); pose(B, t, bords(filt(bruit(d, 40, 400), 130) * (.7 + .3 * np.sin(2 * np.pi * 8.5 * u)), .15, .3), .95 * k, 0, .1)
    elif y == "bele": l_ = (.62, .80, .70, .55, .66)[i % 5]; pose(B, t, bele_((305, 262, 340, 390, 285)[i % 5], l_, 40 + i), .13 * k, p, .35)
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "question": [pose(Q, t + .05 * j, cloche(midi(n_), 1.3, 4), .13, -.2 + .4 * j, .5) for j, n_ in enumerate((80, 87))]; pose(B, t, coup(1, 1.1), .46, 0, .25)
    elif y == "rire":      # quelqu'un se moque, sans mots
        g_ = np.random.default_rng(71); a = 0
        while a < d - .08: l_ = .10; pose(B, t + a, bords(voyelle(210 * (1 + .12 * np.sin(np.pi * T(l_) / l_)) * (1 - .12 * a / d), l_, 780, 1250) * np.sin(np.pi * T(l_) / l_) ** .7, .01, .03), .045, .15, .25); a += g_.uniform(.14, .18)
    elif y == "laine": pose(B, t, bords(chute_(240 + 40 * i, 620 + 60 * i, .10), .004, .03), .26 * k, 0, .15); pose(B, t + .02, bords(filt(bruit(.30, 200, 2400), 1500) * np.exp(-T(.30) * 11), .01, .1), .42 * k, 0, .25); pose(B, t, bois(140, .14, 30), .50 * k, 0, .15)      # pouf
    elif y == "pop": pose(B, t, bords(chute_(330 + 45 * (i % 7), 760 + 60 * (i % 7), .055), .002, .015), .20 * k, p, .15)
    elif y == "yeux": [pose(B, t + .014 * j, bois(900 + 130 * (j * 7 % 5), .035, 90), .16 * k, .9 * np.sin(j * 2.3), .3) for j in range(22)]; pose(B, t, coup(1, 1.2), .55 * k, 0, .25); u = T(1.5); pose(B, t, bords(filt(np.sign(np.sin(2 * np.pi * 41 * u)) + np.sign(np.sin(2 * np.pi * 43.6 * u)), 260), .05, .8), .14 * k, 0, .4)      # tous les yeux s'allument
    elif y == "glisse": pose(B, t, bords(bruit(d, 900, 3600) * np.sin(np.pi * T(d) / d), .04, .08), .18, -.2, .2); pose(B, t + d - .02, bois(760, .05, 70), .34, .2, .2)
    elif y == "juste": [pose(Q, t + .045 * j, cloche(midi(n_), 1.4, 5), .13 * k, -.2 + .2 * j, .4) for j, n_ in enumerate(((83, 87, 92), (80, 87))[i])]
    elif y == "non": u = T(.17); f = (147, 139, 131, 123)[i % 4]; pose(B, t, bords(filt(np.sign(np.sin(2 * np.pi * f * u)) + .7 * np.sign(np.sin(2 * np.pi * f * 1.5 * u)), 1500), .004, .05), .11 * k, p, .2); pose(B, t, bois(170, .10, 40), .40 * k, p, .1)      # la mauvaise réponse
    elif y == "tetes": [pose(B, t + .015 * j, air(.16, .5, 500, 3800), .12, -.6 + .3 * j, .15) for j in range(4)]
    elif y == "eteint": pose(B, t, bords(chute_(1250, 190, .55), .01, .2), .075, 0, .5); pose(B, t, grave(.8, 42, 5, 80), .45, 0, .3)
    elif y == "lui": pose(B, t, grave(1.8, 41, 2.8, 70), .60, 0, .4); [pose(Q, t + .02 * j, vibra(n_, 2.4), .095, .3 * (-1) ** j, .65) for j, n_ in enumerate((68, 71, 75, 80))]
    elif y == "chaise": pose(B, t, bords(filt(np.sign(np.sin(2 * np.pi * np.cumsum(np.geomspace(190, 320, len(T(.16)))) / SR)), [300, 2200], "band"), .02, .05), .07, -.2, .25); pose(B, t + .14, bois(180, .10, 40), .40, -.2, .2)
    elif y == "perce": pose(B, t, explose(2.0), .80 * k, 0, .25); pose(B, t - .05, air(.5, .25, 5200, 500), .36, 0, .15); [pose(Q, t + .03 * j, cloche(midi(n_), 1.2, 5), .10, -.5 + .2 * j, .4) for j, n_ in enumerate((80, 83, 87, 92, 95))]
    elif y == "brise": pose(B, t, bruit(.09, 1200, 9000) * np.exp(-T(.09) * 45), .55, -.4 + .3 * i, .3); [pose(B, t + .02 * j + .01, cloche(1700 + 430 * j + 90 * i, .22, 22) if False else bords(np.sin(2 * np.pi * (1700 + 430 * j + 90 * i) * T(.16)) * np.exp(-T(.16) * 34), .001, .02), .05, -.4 + .3 * i, .35) for j in range(4)]; pose(B, t, bois(150, .12, 34), .45, -.4 + .3 * i, .2)
    elif y == "freine": u = T(.55); pose(B, t, bords(filt(bruit(.55, 500, 5200), [700, 3600], "band") * (1 - u / .55) ** .7, .01, .15), .55, 0, .2); pose(B, t, bords(filt(np.sign(np.sin(2 * np.pi * np.cumsum(np.geomspace(880, 520, len(u))) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 47 * u)), [700, 3000], "band"), .02, .2), .060, .1, .25)
    elif y == "dechire": pose(B, t - .10, bords(bruit(.30, 900, 7000) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 31 * T(.30)))), .03, .06), .42, 0, .2); pose(B, t + .16, bords(filt(bruit(.30, 200, 2400), 1500) * np.exp(-T(.30) * 11), .01, .1), .45, 0, .3)
    elif y == "coeur": [pose(B, t + a, grave(.30, f_, 13, 70), g_, 0, .15) for a, f_, g_ in ((0, 52, .85), (.21, 46, .60))]
    elif y == "tic": pose(Q, t, cloche(midi((80, 83, 87)[i]), 1.6, 4), .15, -.3 + .3 * i, .6); pose(B, t, bois(620, .05, 70), .30, -.3 + .3 * i, .3)
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "couleur": [pose(Q, t + .04 * j, cloche(midi(n_ + (0, 0, 0)[i]), 1.3, 5), .11, -.4 + .25 * j, .5) for j, n_ in enumerate(((75, 83, 87), (76, 85, 88), (80, 87, 92))[i])]; pose(B, t, bords(filt(bruit(.30, 200, 2400), 1500) * np.exp(-T(.30) * 11), .01, .1), .16, 0, .3)
    elif y == "couleurs": pose(B, t - .30, air(.40, .85, 300, 6000), .36, 0, .15); pose(B, t, explose(2.2), .60, 0, .3); [pose(Q, t + .032 * j, cloche(midi(n_), 1.5, 4), .11, -.6 + .2 * j, .45) for j, n_ in enumerate((71, 75, 78, 83, 87, 90, 95))]
    elif y == "titre": pose(B, t, coup(0, 1.4), .58, 0, .35)
    else: raise SystemExit("bruitage inconnu : " + y)
# ---------- la musique de l'utilisateur, et une batterie sur son tempo ----------
TPS, BASSE = md.TPS, md.BASSE; joue = lambda *l: md.joue(pose, ZK, *l); retenue = np.ones(N); P_ = lambda x, a, b: min(1, max(0, (x - a) / (b - a)))
def bat(t0, a, b_, g=1.0):      # de a à b_, sur la grille qui part de t0
    pas = TPS / 2
    for j in range(int(np.ceil((a - t0) / pas - .02)), int((b_ - t0) / pas) + 1):
        t = t0 + j * pas; q = j % 8
        if t > b_ - .05: break
        if q in (0, 5) or q == 3: pose(MU, t, grave(.30, 50, 11, 130), .62 * g, 0, .05)
        if q in (2, 6): pose(MU, t, claque(), .42 * g, .05, .25); pose(MU, t, bruit(.16, 700, 5200) * np.exp(-T(.16) * 22), .22 * g, 0, .2)
        pose(MU, t, charley(.03 + .05 * (q % 2), 100), .10 * g, .35, .05)
def retient(a, b_, g): i0, i1 = int((a - .02) * SR), int((b_ - .01) * SR); retenue[i0:i1] = np.minimum(retenue[i0:i1], g)
# 1. les couleurs meurent : elle entre d'un coup, et sa basse tombe sur « c'est toi ! » ; elle se tait sur « pourquoi ? »
g0 = X["toi"]; joue(X["et"], X["pourquoi"] - .02, md.depuis(g0, X["et"]), .80, .01, .03); choc(X["et"], 1.0); choc(g0, 1.15); bat(g0, g0, X["hist"] - .05); retient(X["hist"], X["saute"], .60); choc(X["hist"], .7); choc(X["falaise"], .9); bat(g0, X["derr"], X["pourquoi"] - .05); choc(X["mille"], 1.0); choc(X["aussi"], 1.0)
# 2. elle revient quand tu rigoles, et sa basse tombe sur « tu suis ! » ; elle se coupe avant « beaucoup voyaient la vérité »
g0 = X["suis"]; t0 = X["rire"]; fin2 = X["beau"] - .04; joue(t0, fin2, md.depuis(g0, t0), .78, .05, .03); choc(X["mais"], .9); choc(g0, 1.1); bat(g0, g0, X["choix"] - .05); retient(X["choix"], X["autres"], .45); choc(X["autres"], 1.1); bat(g0, X["autres"], X["cherch"] - .05); retient(X["cherch"], X["repo"], .50); retient(X["repo"], X["evid"], .60); choc(X["evid"], .9); bat(g0, X["evid"], X["mais2"] - .05, .8)
retient(X["mais2"], X["faux"], .60); choc(X["faux"], 1.0); choc(X["expres"], 1.0); bat(g0, X["expres"], fin2); choc(X["quatre"], .9); choc(X["moins"], .9)
# 3. le silence, puis elle remonte avec le deuxième test ; sa basse tombe sur « une seule ! » ; elle se coupe net au bord du vide
g0 = X["seule"] + .06; t0 = max(X["refait"], g0 - BASSE + .02); fin3 = X["stop"] + .42; joue(t0, fin3, md.depuis(g0, t0), .80, .30, .04); retient(X["refait"], X["une"], .55); choc(X["une"], .9); choc(X["vrai"], .7); choc(g0, 1.2); bat(g0, g0, X["arrete"] - .02); choc(X["pers"], .9); a_, pas_ = X["arrete"], TPS / 2
while a_ < X["stop"] - .06: pose(MU, a_, grave(.24, 54, 13, 130), .62, 0, .05); pose(MU, a_, claque(), .16 + .26 * P_(a_, X["arrete"], X["stop"]), 0, .2); pas_ = max(TPS / 8, TPS / 2 * (1 - .80 * P_(a_, X["arrete"] + .3, X["stop"]))); a_ += pas_
choc(X["stop"], 1.2)
# 4. « retourne-toi » : elle revient avec la berceuse, et sa basse tombe sur « c'est toi ! » ; elle porte la fin et le titre
g0 = X["toi2"]; t0 = max(X["retourne"], g0 - BASSE + .02); joue(t0, DUR - .02, md.depuis(g0, t0), .82, .50, .12); retient(t0, X["cette"], .62); choc(X["cette"], .8); choc(g0, 1.2); bat(g0, g0, DUR - .9, .95); choc(X["titre"], .8)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; voix = voix_micro(v, N) * .95; v = voix.mean(1)      # la voix garde ses nuances : ni saturée ni nivelée
bus["reverb"] += voix * .035; 
for a, b_ in ((0, X["et"]), (X["beau"], X["refait"]), (X["peur"], X["cette"])): i0, i1 = int(a * SR), int(b_ * SR); bus["reverb"][i0:i1] += voix[i0:i1] * .05
rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .72 * np.clip(env / .055, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X[k_] + .02, X[k_] + .45, g_) for g_, l in ((.34, ("toi", "suis", "stop", "seule", "toi2")), (.42, ("autres", "faux", "expres", "quatre", "falaise", "mille", "aussi")), (.50, ("et", "mais", "evid", "moins", "une", "pers", "vrai", "lafait")), (.60, ("hist", "derr", "pourquoi", "b1", "b2", "b3", "cherch", "mais2", "trois", "arrete", "cette", "premier"))) for k_ in l): vide[int(a * SR):int(b_ * SR)] = np.minimum(vide[int(a * SR):int(b_ * SR)], g)      # la voix passe devant
lent = filt(np.clip(env / .05, 0, 1), 1.6, o=1)[:, None].clip(0, 1); zik = md.sous_la_voix(bus[ZK], lent) * filt(retenue, 14, o=1)[:, None].clip(0, 1.4)      # elle baisse en douceur sous la voix, sans pomper
fond = (bus[MU] * 1.10 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); dx = bus["doux"] * (1 - .30 * lent); fond = filt(fond, 26, "high") * .74 + dx * .80 + zik * .74 * filt(.5 + .5 * vide, 12, o=1)[:, None]; mix = fond + voix * 1.12
mix[-int(.03 * SR):] *= np.linspace(1, .0, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.06) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", zik), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .022; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
