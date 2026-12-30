"""Bande-son du film « Casse la ficelle ! ». Usage : python ficelle_audio.py build/ficelle.json build/ficelle.wav
La musique de l'utilisateur (musique_defaut.py) démarre avec l'image ; sa basse tombe à la fin des trois secondes d'intro, une fois que la ficelle a arrêté l'éléphant. Une batterie suit son tempo.
Elle se coupe net sur « il a arrêté ». Elle revient sur « énorme », porte « et toi ? », se tait avec le bruit de l'expérience, revient seule sur « t'as arrêté de tirer ». Puis elle monte, et sa basse tombe quand la ficelle casse."""
import json, os, sys
import soundfile as sf
import musique_defaut as md
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ficelle"); bus = ouvre(N); ZK = "zik"; bus[ZK] = np.zeros((N, 2)); bus.pop("faux")
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def voyelle(f, d, f1, f2): u = T(d); n = max(3, int(5200 / np.min(f))); ph = np.cumsum(np.broadcast_to(f, u.shape)) / SR; s_ = sum(np.sin(2 * np.pi * h * ph + h) / h ** .7 for h in range(1, n)); return filt(s_, [f1 * .75, f1 * 1.3], "band") + .7 * filt(s_, [f2 * .82, f2 * 1.2], "band")      # une voix sans mots
touche = lambda g=1.0: bruit(.030, 1800, 7000) * np.exp(-T(.030) * 130) * g + bois(520, .03, 110)[:len(T(.030))] * .6 * g      # une touche de téléphone
def cuivre_(f, d, dur=2.8, g=0):      # la trompe d'un éléphant : un cuivre éraillé, qui tremble
    u = T(d); r_ = np.random.default_rng(g); tr = 1 + .035 * np.sin(2 * np.pi * 27 * u) + .02 * filt(r_.standard_normal(len(u)), 90, o=1) * 6; ph = np.cumsum(f * tr) / SR; s_ = sum(np.sin(2 * np.pi * h * ph) / h ** .55 for h in range(1, 13)) + .5 * np.sin(np.pi * ph); s_ = np.tanh(dur * s_ * (.75 + .25 * np.sin(2 * np.pi * 27 * u + 1))); return filt(s_ + .25 * r_.standard_normal(len(u)) * np.abs(s_), [420, 5200], "band")
def craque(n, d, f0, f1, g=0, w=70): return seme(np.random.default_rng(g), n, d, lambda q: bruit(.022, 700, 5200) * np.exp(-T(.022) * 190) * .7 + bois(q.uniform(f0, f1), .022, w)[:len(T(.022))] * .6, 1.0, .06)      # une corde qui travaille
GAM = md.GAMME; rg = np.random.default_rng(22)
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "patte": pose(B, t, bois(74 + 8 * (i % 2), .26, 17), .95 * k, .15 * (-1) ** i, .2); pose(B, t, grave(.40, 46, 9, 120), 1.0 * k, 0, .15); pose(B, t + .01, bruit(.20, 120, 1500) * np.exp(-T(.20) * 22), .34 * k, 0, .2)      # une patte de cinq tonnes
    elif y == "barrit": u = T(d); q_ = u / d; f = 330 * (1 + .75 * np.sin(np.pi * np.minimum(1, q_ * 1.15)) ** .8) * (1 - .22 * q_ ** 3); x = cuivre_(f, d, 2.8, int(t * 10)); pose(B, t, bords(x, .05, .16), .115 * k, .05, .4); pose(B, t, bords(cuivre_(f * .5, d, 3.2, 5), .05, .16), .060 * k, -.1, .3)
    elif y == "arret": pose(B, t, explose(2.0), .80, 0, .28); pose(B, t, coup(0, 1.2), .60, 0, .22); pose(B, t, bois(66, .40, 11), 1.0, 0, .2); pose(B, t, craque(16, .26, 300, 900, 3), .55, .2, .15); pose(B, t + .02, bords(air(.60, .15, 2600, 240), .01, .2), .30, 0, .2)
    elif y == "corde": u = T(.9); f = (98, 147, 165, 196)[i]; x = sum(np.sin(2 * np.pi * f * h * u * (1 + .0006 * h * h) + h) * np.exp(-u * (3.2 + 1.7 * h)) / h ** .8 for h in range(1, 12)); pose(B, t, bords(x, .002, .1), .26 * k, .2, .35); pose(B, t, bois(420, .04, 80), .34 * k, .2, .2)      # la ficelle vibre
    elif y == "soupir": pose(B, t, bords(filt(bruit(.70, 180, 1500), 1100) * np.sin(np.pi * T(.70) / .70) ** .7, .08, .25), .34 * k, 0, .35); pose(B, t + .05, bords(filt(np.sign(np.sin(2 * np.pi * np.cumsum(np.geomspace(74, 48, len(T(.55)))) / SR)), 340), .06, .2), .12 * k, 0, .3)
    elif y == "question": [pose(Q, t + .05 * j, cloche(midi(n_), 1.3, 4), .13, -.2 + .4 * j, .5) for j, n_ in enumerate((80, 87))]; pose(B, t, coup(1, 1.1), .46, 0, .25)
    elif y == "pouet": d_ = (.42, .30)[i]; u = T(d_); f = (760, 880)[i] * (1 + .28 * np.sin(np.pi * u / d_)); pose(B, t, bords(cuivre_(f, d_, 1.5, 9 + i), .03, .10), .055 * k, .1, .35)      # le petit
    elif y == "noeud": pose(B, t - .10, air(.14, .85, 600, 4200), .22, .1, .05); pose(B, t, craque(9, .12, 500, 1300, 4), .60, .1, .2); pose(B, t + .02, bois(260, .10, 40), .55, .1, .25)
    elif y == "gratte": pose(B, t, craque(int(14 * d), d, 180, 420, int(t * 7), 60), .30 * k, 0, .2); [pose(B, t + a, bords(bruit(.13, 260, 2200) * np.sin(np.pi * T(.13) / .13), .02, .05), .15 * k, .2 * (-1) ** j, .15) for j, a in enumerate(np.arange(0, max(.1, d - .1), .17))]
    elif y == "tend": u = T(d); f = (58, 66, 74)[i % 3] * (1 + .55 * (u / d) ** 1.4); pose(B, t, bords(filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.55 + .45 * np.sin(2 * np.pi * 19 * u)), [260, 2300], "band"), .04, .05), .075 * k, .1, .25); pose(B, t, craque(int(9 * d) + 3, d, 400, 1000, 30 + i), .30 * k, .1, .2)
    elif y == "retombe": pose(B, t, bois(150, .20, 24), .55 * k, 0, .2); pose(B, t, grave(.26, 60, 13, 100), .55 * k, 0, .15); pose(B, t + .01, bruit(.14, 200, 1800) * np.exp(-T(.14) * 26), .22 * k, 0, .2)
    elif y == "couche": pose(B, t, bois(110, .26, 18), .46, 0, .5); pose(B, t, grave(.45, 48, 8, 90), .50, 0, .35); pose(B, t + .03, bords(bruit(.34, 160, 1300) * np.exp(-T(.34) * 9), .02, .1), .20, 0, .4)
    elif y == "souffle": pose(B, t, bords(filt(bruit(.95, 140, 1100), 800) * np.sin(np.pi * T(.95) / .95) ** .8, .1, .3), .20, 0, .5)
    elif y == "grandit": pose(B, t - .16, air(.22, .85, 200, 3600), .36, 0, .1); pose(B, t + .04, explose(2.0), .56, 0, .28); pose(B, t + .06, bois(62, .40, 10), .70, 0, .2); [pose(Q, t + .035 * j, cloche(midi(n_), 1.2, 5), .10, -.5 + .2 * j, .4) for j, n_ in enumerate((68, 75, 80, 83, 87))]
    elif y == "gonfle": u = T(d); pose(B, t, bords(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(np.geomspace(34, 88, len(u))) / SR)) * (u / d) ** .8, .1, .08), .30, 0, .2); pose(B, t, craque(int(12 * d) + 2, d, 160, 380, 41, 40), .55, 0, .3)
    elif y == "impact": pose(B, t, explose(2.0), .74, 0, .28); pose(B, t, coup(0, 1.3), .62, 0, .25)
    elif y == "pousse": pose(B, t, bords(glisse(260, 620, .34, 5), .02, .1), .12, -.1, .35); pose(B, t, air(.36, .7, 400, 3600), .22, 0, .15)
    elif y == "bloc": pose(B, t - .15, air(.17, .85, 300, 3600), .32, .3, .05); pose(B, t, bois((104, 94)[i], .30, 16), 1.0, .2, .2); pose(B, t, explose(1.4), .60, 0, .28); pose(B, t + .04, craque(8, .12, 400, 1000, 50 + i), .40, 0, .2)
    elif y == "rires":      # des gens rigolent, sans mots
        for v_ in range(5):
            g_ = np.random.default_rng(70 + v_); f = g_.uniform(150, 330); a = .05 * v_; pan_ = g_.uniform(-.7, .7)
            while a < d: l_ = .10; pose(B, t + a, bords(voyelle(f * (1 + .10 * np.sin(np.pi * T(l_) / l_)), l_, 780, 1250) * np.sin(np.pi * T(l_) / l_) ** .7, .01, .03), .030, pan_, .3); a += g_.uniform(.15, .21) + (.25 if g_.random() < .14 else 0)
    elif y == "sirene": u = T(d); x = np.sign(np.sin(2 * np.pi * np.cumsum(930 + 210 * np.sign(np.sin(2 * np.pi * 5.3 * u))) / SR)) + .7 * np.sign(np.sin(2 * np.pi * np.cumsum(991 + 210 * np.sign(np.sin(2 * np.pi * 5.3 * u))) / SR)); [pose(B, t, bords(filt(x, [700, 3400], "band"), .03, .02), .075 * k, q, .12) for q in (-.6, .6)]; pose(B, t, bords(bruit(d, 1400, 5200), .03, .02), .075 * k, 0, .1)      # le bruit horrible
    elif y == "bouton": pose(B, t, bois(620, .04, 80), .42, .2, .1); pose(B, t + .06, bois(480, .03, 90), .26, .2, .1)
    elif y == "glisse": pose(B, t, bords(bruit(d, 900, 3600) * np.sin(np.pi * T(d) / d), .04, .08), .18, .3, .2); pose(B, t + d - .02, bois(760, .05, 70), .34, .3, .2); pose(Q, t + d, cloche(midi(87), 1.2, 5), .11, .3, .4)
    elif y == "etire": u = T(d); pose(B, t, bords(filt(np.sign(np.sin(2 * np.pi * np.cumsum(np.geomspace(70, 230, len(u))) / SR)) * (.55 + .45 * np.sin(2 * np.pi * 23 * u)), [300, 3200], "band") * (.5 + .5 * u / d), .02, .01), .13, 0, .2); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(np.geomspace(300, 1300, len(u))) / SR) * (u / d) ** 2, .05, .01), .06, 0, .3)
    elif y == "brin": pose(B, t, bruit(.03, 1400, 8000) * np.exp(-T(.03) * 140), .50, .3 * (-1) ** i, .25); pose(B, t, bois(700 + 60 * i, .04, 90), .40, .3 * (-1) ** i, .25)
    elif y == "casse": pose(B, t, bruit(.10, 700, 9000) * np.exp(-T(.10) * 40), 1.0, 0, .3); pose(B, t, explose(2.6), 1.0, 0, .3); pose(B, t, coup(0, 1.4), .70, 0, .25); pose(B, t + .01, bords(chute_(1500, 180, .45), .002, .2), .10, .2, .4); [pose(Q, t + .03 * j, cloche(midi(n_), 1.6, 4), .13, -.6 + .2 * j, .4) for j, n_ in enumerate((68, 75, 80, 83, 87, 92, 95))]
    elif y == "passe": pose(B, t, air(.85, .30, 220, 3000), .50, 0, .15); pose(B, t + .12, grave(.6, 40, 6, 90), .80, 0, .2)
    elif y == "fouet": pose(B, t - .15, air(.44, .36, 300, 4800), .40 * k, p, .12)      # l'air déplacé par la caméra, au plus fort à l'instant de la coupure
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "coup": pose(B, t, coup(i), .60 + .05 * i, 0, .22)
    elif y == "papier": pose(B, t - .18, air(.22, .8, 900, 6800), .26, .1, .1); pose(B, t, bois(250, .14, 30), .66, .1, .2); pose(B, t, bruit(.12, 900, 6000) * np.exp(-T(.12) * 34), .30, .1, .2); [pose(B, t + .16 + a, bords(filt(np.sign(np.sin(2 * np.pi * f_ * T(.13))), 1700), .004, .04), .085, 0, .2) for a, f_ in ((0, 196), (.15, 147))]
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "nuit": [pose(B, t + a, bords(np.sin(2 * np.pi * 4150 * T(.16)) * (np.sin(2 * np.pi * 31 * T(.16)) > 0), .02, .04), .016, .6 * np.sin(j * 2.1), .5) for j, a in enumerate(np.arange(0, d, .74))]
    elif y == "lui": pose(B, t, grave(1.8, 41, 2.8, 70), .60, 0, .4); [pose(Q, t + .02 * j, vibra(n_, 2.4), .095, .3 * (-1) ** j, .65) for j, n_ in enumerate((68, 71, 75, 80))]
    elif y == "coupe": pose(B, t, bois(170, .12, 34), .70, 0, .35); pose(B, t, air(.45, .10, 2400, 200), .30, 0, .3)
    elif y == "perce": pose(B, t, explose(2.0), .80 * k, 0, .25); pose(B, t - .05, air(.5, .25, 5200, 500), .36, 0, .15); [pose(Q, t + .03 * j, cloche(midi(n_), 1.2, 5), .10, -.5 + .2 * j, .4) for j, n_ in enumerate((80, 83, 87, 92, 95))]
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
# 1. l'intro : il charge ; la basse tombe quand on commence à se demander pourquoi ; tout se coupe sur « il a arrêté »
fin1 = X["arrete"] + .02; g0 = X["il"]; joue(0, fin1, md.depuis(g0, 0), .74, .01, .03); retient(X["arr"], X["il"], .45); choc(g0, .75); bat(g0, g0, X["mais"] - .05); retient(X["mais"], X["pourquoi"], .35); choc(X["pourquoi"], .8); retient(X["pourquoi"] + .1, X["quand"], .25); choc(X["attache"], .7); bat(g0, X["attache"], X["a1"] - .05, .9)
for c_ in ("t1", "t2", "t3"): choc(X[c_], .9)
bat(g0, X["a1"], X["trop"] - .05); retient(X["trop"], X["soir"], .55); retient(X["soir"], fin1, .40)
# 2. elle revient : sa basse tombe sur « énorme » ; la batterie sur « et toi ? » ; elle se tait avec le bruit de l'expérience
g0 = X["enorme"] + .04; t0 = X["auj"] - .05; fin2 = X["tes"] - .28; joue(t0, fin2, md.depuis(g0, t0), .76, .05, .03); choc(g0, .85); bat(g0, g0, X["dans"] - .05); retient(X["dans"], X["plus"], .55); choc(X["plus"], .9); choc(X["lui"], .9); retient(X["lui"] + .2, X["et"], .35); choc(X["et"], 1.1); bat(g0, X["et"], X["quoi"] - .05); retient(X["quoi"], X["ta"], .45); choc(X["ta"] + .05, .8); bat(g0, X["ta"], X["note"] - .05)
retient(X["note"], X["dep1"], .55); choc(X["nul"] + .02, 1.0); bat(g0, X["nul"], X["rigole"] - .05); retient(X["rigole"], X["rire"], .55); choc(X["parole"] + .02, 1.0); bat(g0, X["dep2"], X["cherch"] - .05); retient(X["cherch"], X["bruit"], .50); retient(X["bruit"], X["apres"], .40); retient(X["apres"], X["geste"], .45); bat(g0, X["geste"], X["beau"] - .05, .8); choc(X["meme"], .9); bat(g0, X["meme"], fin2)
# 3. « T'es pas nul » : le silence, puis elle revient seule, et sa basse tombe sur « arrêté de tirer »
t0 = max(X["tes"] + .1, X["arr2"] - md.BASSE + .02); joue(t0, X["fintirer"] + .62, md.depuis(X["arr2"], t0), 1.0, .50, .12); choc(X["arr2"], .5)
# 4. elle monte, la batterie accélère, et sa basse tombe quand la ficelle casse ; elle porte la fin et le titre
t0 = max(X["maisd"], X["crac"] - md.BASSE + .02); joue(t0, DUR - .02, md.depuis(X["crac"], t0), .82, .03, .12); choc(X["grandi"], 1.1); choc(X["tire"], .8); choc(X["fort"], 1.0); choc(X["crac"], 1.25)
a_, pas_ = X["tire"], TPS / 2
while a_ < X["crac"] - .06: pose(MU, a_, grave(.24, 54, 13, 130), .62, 0, .05); pose(MU, a_, claque(), .16 + .26 * P_(a_, X["tire"], X["crac"]), 0, .2); pas_ = max(TPS / 8, TPS / 2 * (1 - .80 * P_(a_, X["fort"] - .3, X["crac"]))); a_ += pas_
bat(X["crac"], X["crac"], X["la"] - .05, 1.1); retient(X["la"], X["toisi"], .60); choc(X["toisi"], .9); bat(X["crac"], X["toisi"], DUR - .9, .75)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; voix = voix_micro(v, N) * .95; v = voix.mean(1)      # la voix garde ses nuances : ni saturée ni nivelée
bus["reverb"] += voix * .035; 
for a, b_ in ((X["soir"], X["auj"]), (X["tes"], X["maisd"])): i0, i1 = int(a * SR), int(b_ * SR); bus["reverb"][i0:i1] += voix[i0:i1] * .05
rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .72 * np.clip(env / .055, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in (((X["soir"], X["arrete"], .75), *((X[k_] + .02, X[k_] + .45, g_) for g_, l in ((.32, ("enorme", "lui")), (.38, ("plus", "parole", "toisi", "il")), (.45, ("arr", "fic", "nul", "grandi", "fort", "encore", "crac", "et", "arr2")), (.50, ("coup", "t1", "t2", "t3", "ta", "bruit", "imp", "meme", "tire", "si")), (.55, ("pourquoi", "attache", "cette", "rire", "geste", "fois")), (.60, ("cinq",)), (.66, ("mais", "quand", "trop", "auj", "dans", "note", "dep1", "rigole", "dep2", "cherch", "apres", "beau", "la", "change"))) for k_ in l))): vide[int(a * SR):int(b_ * SR)] = np.minimum(vide[int(a * SR):int(b_ * SR)], g)      # la voix passe devant
lent = filt(np.clip(env / .05, 0, 1), 1.6, o=1)[:, None].clip(0, 1); zik = md.sous_la_voix(bus[ZK], lent) * filt(retenue, 14, o=1)[:, None].clip(0, 1.4)      # elle baisse en douceur sous la voix, sans pomper
fond = (bus[MU] * 1.10 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high") * .74 + zik * .74 * filt(.5 + .5 * vide, 12, o=1)[:, None]; mix = fond + voix * 1.12
mix[-int(.03 * SR):] *= np.linspace(1, .0, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.06) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", zik), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .022; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
