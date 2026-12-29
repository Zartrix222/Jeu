"""Bande-son du film « Envoie ! ». Usage : python envoie_audio.py build/envoie.json build/envoie.wav
La musique de l'utilisateur (musique_defaut.py) démarre avec l'image : son début accompagne les trois secondes d'intro, sa basse tombe sur « Trois mois ». Une batterie suit son tempo. Quand le pouce bloque, elle se bloque aussi ; elle se retient sur les questions, revient sur les réponses ; le râteau la coupe net.
La photo : la nuit, puis elle revient toute seule, et sa basse tombe sur « salut » ; tout s'éteint, un long silence. « Alors » : elle repart. Le compte à rebours se fait sans elle, « Envoie ! » la relance. À la fin, sa basse tombe sur le titre, et on coupe avant la réponse."""
import json, os, sys
import soundfile as sf
import musique_defaut as md
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "envoie"); bus = ouvre(N); ZK = "zik"; bus[ZK] = np.zeros((N, 2)); bus.pop("faux")
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def voyelle(f, d, f1, f2): u = T(d); n = max(3, int(5200 / np.min(f))); ph = np.cumsum(np.broadcast_to(f, u.shape)) / SR; s_ = sum(np.sin(2 * np.pi * h * ph + h) / h ** .7 for h in range(1, n)); return filt(s_, [f1 * .75, f1 * 1.3], "band") + .7 * filt(s_, [f2 * .82, f2 * 1.2], "band")      # la petite voix du message
touche = lambda g=1.0: bruit(.030, 1800, 7000) * np.exp(-T(.030) * 130) * g + bois(520, .03, 110)[:len(T(.030))] * .6 * g      # une touche de téléphone
GAM = md.GAMME; rg = np.random.default_rng(20)
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "tape": [pose(B, t + .036 * j + .010 * rg.random(), touche(.7 + .5 * rg.random()), .26 * k, .25 * (-1) ** j, .08) for j in range(s["n"])]
    elif y == "nait": pose(B, t, glisse(330 + 70 * i, 840 + 120 * i, .10, 10), .26, 0, .2); u = T(.20); pose(B, t + .06, bords(voyelle(560 + 60 * i + 260 * np.sin(np.pi * u / .20), .20, 700, 1900) * np.sin(np.pi * u / .20) ** .6, .01, .04), .13, .1, .2)
    elif y == "efface": pose(B, t - .10, air(.12, .9, 500, 5200), .30, 0, .05); pose(B, t, bruit(.14, 500, 8000) * np.exp(-T(.14) * 36), .52, 0, .22); pose(B, t, glisse(900, 210, .13, 14), .30, 0, .25); pose(B, t, grave(.22, 84, 18, 110), .55)
    elif y == "touche": pose(B, t, bois(300 - 40 * i, .09, 40), .60, 0, .12); pose(B, t, bruit(.05, 900, 6000) * np.exp(-T(.05) * 70), .36, 0, .1)
    elif y == "fouet": pose(B, t - .15, air(.44, .36, 300, 4800), .40 * k, p, .12)      # l'air déplacé par la caméra, au plus fort à l'instant de la coupure
    elif y == "tombe": pose(B, t, bois(150 + 21 * (i * 5 % 7), .11, 34), .40 * k, -.6 + 1.2 * ((i * 3) % 7) / 6, .14); pose(B, t, grave(.14, 78 + 4 * (i % 4), 22, 90), .34 * k); pose(B, t, glisse(520 + 40 * (i * 5 % 7), 380, .06, 26), .10 * k, 0, .2)
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "vent": u = T(d); pose(B, t, bords(filt(rng.standard_normal(len(u)), [240, 1300], "band") * (.55 + .45 * np.sin(2 * np.pi * .8 * u - 1)), .3, .2), .17, -.2, .3); [pose(B, t + a, seme(np.random.default_rng(30 + j), 7, .10, lambda g: bruit(.02, 1500, 6000) * np.exp(-T(.02) * 150), 1, .05), .13, .5 - .9 * a / d, .15) for j, a in enumerate(np.arange(.12, d - .1, .33))]
    elif y == "carte": pose(B, t - .05, air(.16, .6, 700, 5200), .24, -.4 + .4 * i, .1); pose(B, t + .10, bois(220 + 40 * i, .12, 34), .58, -.4 + .4 * i, .15); pose(Q, t + .12, cloche(midi((75, 80, 83)[i]), .8, 7), .16, -.4 + .4 * i, .35)
    elif y == "tictac": [pose(B, t + a, bois(1800 if j % 2 else 1400, .05, 90), .15, .3, .25) for j, a in enumerate(np.arange(0, d, .235))]
    elif y == "descend": u = T(d); q = u / d; pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum((150 - 82 * q) * h) / SR + h) / h for h in (1, 2, 3, 4)), 900) * (.4 + .6 * q), .15, .02), .15, 0, .2); pose(B, t, bords(air(d, .85, 200, 1500), .1, .02), .26, 0, .1)
    elif y == "bloque": pose(B, t, coup(1, 1.0), .62, 0, .3); u = T(.7); pose(B, t, np.sin(2 * np.pi * np.cumsum(170 + 26 * np.sin(2 * np.pi * 24 * u) * np.exp(-u * 5)) / SR) * np.exp(-u * 7), .34, 0, .25); pose(B, t, tole(310, .6, 9), .12, .2, .4)
    elif y == "tremble": u = T(d); pose(B, t, bords(filt(rng.standard_normal(len(u)), [240, 2400], "band") * (np.sin(2 * np.pi * 21 * u) > .3) * (.7 + .3 * np.sin(2 * np.pi * 1.3 * u)), .10, .10), .055, 0, .12); pose(Q, t, bords(np.sin(2 * np.pi * midi(92) * u) * (.6 + .4 * np.sin(2 * np.pi * 9 * u)), .4, .1), .016, 0, .5)
    elif y == "regle": [pose(B, t + .035 * j, bois(900 + 90 * j, .04, 90), .22, -.3 + .1 * j, .15) for j in range(6)]; pose(Q, t + .22, cloche(midi(83), .7, 8), .14, 0, .4)
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "lettre": pose(B, t, explose(1.5), (.50, .56, .74)[i], -.4 + .4 * i, .3); pose(B, t, tole(82 - 8 * i, .9, 6), .20, -.4 + .4 * i, .4)
    elif y == "pas": pose(B, t, bois(120 + 26 * (i % 2), .10, 40), .30 * k, .2 * (-1) ** i, .15); pose(B, t, grave(.14, 70, 24, 90), .34 * k)
    elif y == "coup": pose(B, t, coup(i), .60 + .05 * i, 0, .22)
    elif y == "bulle": pose(B, t, glisse(360 + 60 * i, 820 + 90 * i, .11, 9), .22, -.3 + .6 * i, .3); pose(B, t + .09, glisse(520 + 60 * i, 1100 + 90 * i, .09, 10), .14, .2, .3)
    elif y == "hmm": u = T(.24); pose(B, t, bords(voyelle((150, 205, 128, 230, 175)[i] * (1 + .10 * np.sin(np.pi * u / .24)), .24, 330, 900) * np.sin(np.pi * u / .24) ** .5, .02, .06), .075, -.6 + .3 * i, .25)
    elif y == "empile": pose(B, t, bois(300 + 26 * i, .08, 44), .34, -.4, .15); pose(Q, t, cloche(midi((68, 71, 75, 80, 83, 87, 92, 95, 99)[i]), .6, 9), .15, -.4, .3); pose(B, t, glisse(420 + 40 * i, 700 + 60 * i, .06, 18), .13, -.4, .2)
    elif y == "empile2": pose(B, t, bois(170 + 20 * i, .12, 34), .50, .2, .15); pose(Q, t, cloche(midi((68, 71, 75)[i] - 12), .6, 8), .16, .2, .3)
    elif y == "rateau": pose(B, t - .10, air(.13, .9, 400, 4200), .40, .4, .05); pose(B, t, bois(230, .30, 16), 1.0, .3, .25); pose(B, t, tole(470, 1.0, 5), .32, .3, .45); pose(B, t, coup(1, 1.0), .70, .2, .25); u = T(.85); pose(B, t + .10, bords(np.sin(2 * np.pi * np.cumsum(620 + 260 * np.sin(2 * np.pi * 7 * u) * np.exp(-u * 1.5) - 180 * u) / SR) * np.exp(-u * 3.2), .02, .2), .10, .3, .4)
    elif y == "nuit": [pose(B, t + a, bords(np.sin(2 * np.pi * 4150 * T(.16)) * (np.sin(2 * np.pi * 31 * T(.16)) > 0), .02, .04), .016, .6 * np.sin(j * 2.1), .5) for j, a in enumerate(np.arange(0, d, .74))]
    elif y == "photo": pose(B, t, bruit(.05, 1200, 9000) * np.exp(-T(.05) * 60), .34, 0, .3); pose(B, t + .07, bruit(.04, 1200, 9000) * np.exp(-T(.04) * 80), .22, 0, .3); [pose(Q, t + .06 * j, vibra(n_, 2.0), .085, -.4 + .25 * j, .6) for j, n_ in enumerate((68, 75, 80, 83))]
    elif y == "autre": pose(B, t, grave(1.6, 41, 3.2, 70), .62, 0, .4); [pose(Q, t + .02 * j, vibra(n_ - 12, 2.2), .11, .3 * (-1) ** j, .6) for j, n_ in enumerate((68, 71, 76))]
    elif y == "petitmot": pose(B, t, glisse(400, 860, .10, 9), .22, .3, .45); pose(Q, t + .02, vibra(80, 1.6), .13, .3, .6)
    elif y == "eteint": pose(B, t, bois(230, .10, 40), .42, 0, .5); pose(B, t, air(1.1, .12, 2600, 160), .24, 0, .5); pose(Q, t + .02, bords(chute_(midi(80), midi(68), .8), .01, .4), .045, 0, .6)
    elif y == "allume": pose(B, t, bois(240, .10, 40), .70, 0, .2); pose(B, t, bruit(.05, 900, 8000) * np.exp(-T(.05) * 70), .60, 0, .15); pose(B, t, explose(1.6), .46, 0, .3); [pose(Q, t + .03 * j, cloche(midi(n_), 1.2, 5), .10, -.5 + .2 * j, .4) for j, n_ in enumerate((68, 75, 80, 83, 87))]
    elif y == "atterrit": pose(B, t, grave(.5, 56, 9, 110), .80 * k, 0, .2); pose(B, t, bruit(.25, 120, 1100) * np.exp(-T(.25) * 20), .45 * k, 0, .2)
    elif y == "brandit": pose(B, t - .08, air(.22, .7, 500, 5600), .34, -.2, .1); pose(B, t + .08, coup(0, 1.0), .56, 0, .25); [pose(Q, t + .08 + .04 * j, cloche(midi(n_), 1.0, 6), .11, -.4 + .2 * j, .4) for j, n_ in enumerate((80, 83, 87, 92))]
    elif y == "livre": pose(B, t, explose(1.4), .74, 0, .3); pose(B, t, bois(110, .26, 18), .85, 0, .2); pose(B, t + .02, bruit(.30, 200, 2600) * np.exp(-T(.30) * 14), .30, 0, .25)
    elif y == "kick": pose(B, t - .13, air(.16, .85, 300, 3600), .32, -.3, .05); pose(B, t, bois(150, .16, 28), .90, 0, .15); pose(B, t, grave(.24, 70, 14, 130), .80); pose(B, t + .02, bords(chute_(980 + 160 * i, 240, .34), .01, .15), .075, .5, .3); pose(B, t + .01, air(.40, .20, 3800, 400), .30, .6, .15)
    elif y == "deroule": a = np.linspace(0, d, 12); [pose(B, t + e, bruit(.030, 1400, 7600) * np.exp(-T(.030) * 90), .28 * (.6 + .4 * rng.random()), .2, .08) for e in a]; pose(B, t + d, bois(420, .10, 34), .46, 0, .2)
    elif y == "ligne": pose(B, t - .03, air(.20, .6, 900, 7000), .22, -.2 + .4 * i, .1); pose(Q, t + .02, cloche(midi((80, 87)[i]), 1.0, 6), .20, -.2 + .4 * i, .4); pose(B, t, bois(420 + 120 * i, .08, 46), .36, 0, .1)
    elif y == "souffleu": pose(B, t, air(.8, .35, 700, 200), .16, 0, .5); [pose(Q, t + .09 * j, vibra(n_, 1.8), .085, -.3 + .2 * j, .6) for j, n_ in enumerate((68, 75, 80))]
    elif y == "mot": pose(Q, t, vibra((68, 71, 75, 80, 83)[i], 1.6), .15, -.4 + .2 * i, .5); pose(B, t, glisse(420 + 50 * i, 720 + 60 * i, .07, 14), .10, -.4 + .2 * i, .25)
    elif y == "ding": [pose(Q, t + a, cloche(midi(n_), 1.1, 6), .17 * (.8 if i else 1), .2, .4) for a, n_ in (((0, 80), (.09, 87)) if not i else ((0, 87), (.10, 92)))]
    elif y == "perce": pose(B, t, explose(2.0), .80 * k, 0, .25); pose(B, t - .05, air(.5, .25, 5200, 500), .36, 0, .15); [pose(Q, t + .03 * j, cloche(midi(n_), 1.2, 5), .10, -.5 + .2 * j, .4) for j, n_ in enumerate((80, 83, 87, 92, 95))]
    elif y == "erreur": [pose(B, t + a, bords(filt(np.sign(np.sin(2 * np.pi * f * T(.15))), 1700), .004, .04), .12, -.2, .2) for a, f in ((0, 208), (.17, 156))]
    elif y == "salue": pose(B, t - .06, air(.30, .5, 500, 2600), .16, 0, .2); [pose(Q, t + .10 * j, vibra(n_, 1.4), .11, .2 * (-1) ** j, .5) for j, n_ in enumerate((75, 71))]
    elif y == "compte": pose(B, t, explose(1.5), (.66, .74, .84)[i], 0, .35); pose(B, t, coup(i, 1.2), .60, 0, .25); pose(Q, t, cloche(midi((68, 75, 80)[i]), .9, 6), .20, 0, .4)
    elif y == "monte": u = T(d); q = u / d; pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(104 * h * 2 ** (2.2 * q ** 1.3)) / SR + h) / h for h in range(1, 7)), 3200) * q ** 1.6, .05, .012), .11, 0, .2); pose(B, t, bords(np.stack([filt(rng.standard_normal(len(u)), [500, 7000], "band") * q ** 2.2 for _ in range(2)], 1), .03, .012), .17, 0, .1)
    elif y == "clic": pose(B, t, bois(190, .12, 34), .95, 0, .1); pose(B, t, bruit(.05, 1200, 8000) * np.exp(-T(.05) * 70), .60, 0, .1); pose(B, t + .01, explose(2.8), .96, 0, .25); [pose(Q, t + .035 * j, cloche(midi(n_), 1.4, 4), .12, -.6 + .2 * j, .4) for j, n_ in enumerate((80, 83, 87, 92, 95, 99, 104))]
    elif y == "fusee": pose(B, t, moteur(d, .9, .03, .35), .34, 0, .15); u = T(.9); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(380 * 2 ** (2.1 * (u / .9) ** .7)) / SR) * np.exp(-u * 2.0), .02, .3), .11, .2, .35)
    elif y == "arrive": pose(B, t - .12, air(.20, .75, 700, 6000), .30, .2, .1); pose(B, t + .04, bois(260, .10, 40), .56, .1, .2); pose(B, t + .04, glisse(520, 1180, .12, 9), .24, .1, .35)
    elif y == "point": pose(B, t, glisse(500 + 70 * i, 640 + 80 * i, .055, 22), .085, -.25, .35)
    elif y == "titre": pose(B, t, coup(0, 1.4), .58, 0, .35)
    else: raise SystemExit("bruitage inconnu : " + y)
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
# 1. l'intro : le début de la musique ; sa basse tombe sur « Trois mois » ; elle se bloque avec le pouce, se retient sur les questions, et le râteau la coupe
fin1 = X["dent"] + .20; joue(0, fin1, md.depuis(X["mois"], 0), .74, .01, .03); g0 = X["mois"]; choc(g0, 1.0); bat(g0, g0, X["bloque"] - .05); retient(X["bloque"], X["bouton"], .20); choc(X["bouton"], .8); bat(g0, X["bouton"], X["quoi"] - .05); retient(X["quoi"], X["mais"], .25)
choc(X["mais"], .9); bat(g0, X["mais"], X["gens"] - .05); choc(X["deja"], .8); retient(X["gens"], X["fois"], .55); choc(X["fois"], 1.0); bat(g0, X["fois"], X["dent"])
# 2. la photo : la nuit, puis elle entre toute seule ; la basse tombe sur « salut » ; tout s'éteint
t0 = max(X["jour"] + .5, X["salut2"] - BASSE + .02); joue(t0, X["salut2"] + 1.02, md.depuis(X["salut2"], t0), 1.05, .60, .06); choc(X["salut2"], .55)
# 3. « Alors » : elle repart ; plus bas quand il écrit, et sur le « non »
g0 = X["alors"]; choc(g0, 1.0); joue(g0, X["trois"] - .02, BASSE, .76, .004, .04); bat(g0, g0, X["ecris"] - .05); choc(X["deux"], .9); retient(X["ecris"], X["oui"], .45); choc(X["oui"], .8); bat(g0, X["oui"], X["non"] - .05); retient(X["non"], X["avance"], .30); choc(X["avance"], .9); bat(g0, X["avance"], X["trois"] - .05)
# 4. le compte à rebours, sans elle ; « Envoie ! »
g0 = X["envoie"] + .05; choc(g0, 1.1); joue(g0, X["regarde"] + .05, BASSE, .90, .004, .30); bat(g0, g0, X["regarde"] - .05, 1.05)
# 5. « Regarde » : elle redescend, sa basse tombe sur le titre, et on coupe avant la réponse
t0 = X["regarde"] + .12; joue(t0, DUR - .02, md.depuis(X["titre"], t0), .80, .40, .03)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; voix = voix_micro(v, N) * .95; v = voix.mean(1)      # la voix garde ses nuances : ni saturée ni nivelée
bus["reverb"] += voix * .035; i0, i1 = int(X["jour"] * SR), int(X["alors"] * SR); bus["reverb"][i0:i1] += voix[i0:i1] * .05; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .72 * np.clip(env / .055, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X["jour"] + .02, X["photo"] - .1, .75), *((X[k_] + .02, X[k_] + .45, g_) for g_, l in ((.45, ("cm", "deja", "cest", "fois", "deux", "fonce", "envoie")), (.50, ("mais", "alors", "roman", "poeme", "oui", "avance", "trois", "deuxi", "un")), (.55, ("non1", "non3", "non4", "non5", "mois", "bloque", "bouton", "donne", "occ", "autre", "nonq", "prends", "titre")), (.72, ("salut2",)), (.66, ("rien", "jam", "blague", "smiley", "heure", "quoi", "gens", "photo", "non", "resp", "regarde", "points"))) for k_ in l)): vide[int(a * SR):int(b_ * SR)] = np.minimum(vide[int(a * SR):int(b_ * SR)], g)      # la voix passe devant
lent = filt(np.clip(env / .05, 0, 1), 1.6, o=1)[:, None].clip(0, 1); zik = md.sous_la_voix(bus[ZK], lent) * filt(retenue, 14, o=1)[:, None].clip(0, 1.4)      # elle baisse en douceur sous la voix, sans pomper
fond = (bus[MU] * 1.10 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high") * .74 + zik * .74 * filt(.5 + .5 * vide, 12, o=1)[:, None]; mix = fond + voix * 1.12
mix[-int(.03 * SR):] *= np.linspace(1, .0, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.06) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", zik), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .022; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
