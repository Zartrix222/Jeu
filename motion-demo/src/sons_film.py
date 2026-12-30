"""Bande-son commune aux films « amis », « ex », « argent » et « lampe » : bruitages, petite musique douce du faux début, musique de l'utilisateur, batterie, mixage.
    f = Film("amis", graine) ; f.bruitages({"nom": fonction}) ; f.douce(...) ; f.musique(...) ; f.mixe(...)
Un bruitage est une fonction (t, i, d, p, k) : instant, variante, durée, gauche-droite, force."""
import json, os, sys
import soundfile as sf
import musique_defaut as md
from sons_neon import *
import sons_neon as sn
TPS, ICI = md.TPS, os.path.dirname(os.path.abspath(__file__))
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def voyelle(f, d, f1, f2): u = T(d); n = max(3, int(5200 / np.min(f))); ph = np.cumsum(np.broadcast_to(f, u.shape)) / SR; s_ = sum(np.sin(2 * np.pi * h * ph + h) / h ** .7 for h in range(1, n)); return filt(s_, [f1 * .75, f1 * 1.3], "band") + .7 * filt(s_, [f2 * .82, f2 * 1.2], "band")      # une voix sans mots
def touche(g=1.0): return bruit(.030, 1800, 7000) * np.exp(-T(.030) * 130) * g + bois(520, .03, 110)[:len(T(.030))] * .6 * g
def bulle_(g, f0=(260, 720), l=(.05, .11)): d_ = g.uniform(*l); f = g.uniform(*f0); return bords(chute_(f, f * g.uniform(1.5, 2.2), d_), .006, .02)
def piece_(g): f = g.uniform(3400, 6200); u = T(.22); return sum(np.sin(2 * np.pi * f * r * u + r) * a for r, a in ((1, 1), (1.47, .6), (2.09, .35))) * np.exp(-u * g.uniform(18, 34)) * np.minimum(1, u / .001)      # une pièce qui tinte
def main_(g): d = .05; return filt(bruit(d, 500, 5200), g.uniform(1300, 2600)) * np.exp(-T(d) * g.uniform(70, 110)) * 1.6      # une main qui applaudit
# ---------- instruments de la petite musique ----------
def marimba(n, d=1.1): u = T(d); f = midi(n); return (np.sin(2 * np.pi * f * u) * np.exp(-u * 5.5) + .30 * np.sin(2 * np.pi * f * 3.93 * u) * np.exp(-u * 16) + .08 * np.sin(2 * np.pi * f * 9.2 * u) * np.exp(-u * 38)) * np.minimum(1, u / .002)
def corde(n, d=1.4): u = T(d); f = midi(n); return sum(np.sin(2 * np.pi * f * h * u * (1 + .0002 * h * h) + h) / h ** 1.25 * np.exp(-u * (2.6 + 1.5 * h)) for h in range(1, 10)) * np.minimum(1, u / .003) * .8      # petite guitare pincée
def boite(n, d=1.8): u = T(d); f = midi(n); return (np.sin(2 * np.pi * f * u) * np.exp(-u * 3.2) + .45 * np.sin(2 * np.pi * f * 2.76 * u) * np.exp(-u * 9) + .22 * np.sin(2 * np.pi * f * 5.4 * u) * np.exp(-u * 20)) * np.minimum(1, u / .001) * .8      # boîte à musique
def vibra(n, d=1.9): u = T(d); f = midi(n); return (np.sin(2 * np.pi * f * u) * np.exp(-u * 2.0) * (1 + .28 * np.sin(2 * np.pi * 5.2 * u)) + .22 * np.sin(2 * np.pi * f * 4 * u) * np.exp(-u * 8)) * np.minimum(1, u / .004) * .8      # vibraphone de magasin
def piano(n, d=1.8): u = T(d); f = midi(n); return filt(sum(np.sin(2 * np.pi * f * h * u * (1 + .00035 * h * h) + .7 * h) / h ** 1.15 * np.exp(-u * (1.5 + .9 * h)) for h in range(1, 12)), 2600) * np.minimum(1, u / .004) * .9


class Film:
    def __init__(s, nom, graine):
        s.nom, s.I = nom, json.load(open(sys.argv[1])); s.DUR = float(s.I["duree"]); s.N = int(SR * s.DUR); s.X = s.I["reperes"]; s.b = ouvre(s.N); s.b["zik"] = np.zeros((s.N, 2)); s.b["doux"] = np.zeros((s.N, 2)); s.b.pop("faux", None); s.g = np.random.default_rng(graine); s.ret = np.ones(s.N); s.vide = np.ones(s.N); s.salle = []; s.fins = []

    # ---------- bruitages ----------
    def bruitages(s, perso=None):
        B_, Q_, rg = B, Q, s.g; G_ = lambda t: np.random.default_rng(int(t * 97) + 3)
        def fouet(t, i, d, p, k): pose(B_, t - .15, air(.44, .36, 300, 4800), .40 * k, p, .12)      # l'air déplacé par la caméra, au plus fort à l'instant de la coupure
        def impact(t, i, d, p, k): pose(B_, t, explose(2.0), .74 * k, 0, .28); pose(B_, t, coup(0, 1.3), .62 * k, 0, .25)
        def scratch(t, i, d, p, k): u = T(.30); x = filt(bruit(.30, 300, 7000) * (1 + .8 * np.sign(np.sin(2 * np.pi * 21 * u))), [500, 5200], "band"); pose(B_, t - .22, bords(x[:len(T(.22))] * np.linspace(.2, 1, len(T(.22))), .01, .01), .55, 0, .05); pose(B_, t - .10, bords(chute_(1900, 240, .13), .004, .02), .22, .1, .05); pose(B_, t, explose(2.0), .72, 0, .28); pose(B_, t, coup(0, 1.3), .60, 0, .2)
        def bravos(t, i, d, p, k): pose(B_, t, bords(seme(G_(t), int((60 + 50 * i) * d), d, main_, 1, .1), .10, .18), .34 * k, 0, .30)
        def feu(t, i, d, p, k): u = T(d); pose(B_, t, bords(filt(bruit(d, 60, 1500), [90, 620], "band") * (.72 + .28 * np.sin(2 * np.pi * 9.3 * u + 2 * np.sin(2 * np.pi * 1.7 * u))), .12, .2), .20 * k, p, .08); pose(B_, t, bords(seme(G_(t), int(16 * d), d, lambda q: bruit(.010, 1500, 7000) * np.exp(-T(.010) * 300), 1, .05), .02, .1), .22 * k, p, .15)
        def allume(t, i, d, p, k): u = T(.70); pose(B_, t, bords(filt(bruit(.70, 80, 2600), 1100) * np.exp(-u * 5.5), .02, .15), .85 * k, p, .2); pose(B_, t, grave(.6, 52, 8, 90), .55 * k, 0, .1)
        def souffle(t, i, d, p, k): u = T(d); pose(B_, t, bords(filt(bruit(d, 300, 6000), [420, 3200], "band") * np.sin(np.pi * u / d) ** .8, .03, .08), .36 * k, p, .2)
        def pschit(t, i, d, p, k): pose(B_, t, bords(bruit(.5, 2200, 9000) * np.exp(-T(.5) * 9), .004, .1), .22 * k, p, .25); pose(B_, t, bords(chute_(900, 160, .35), .01, .15), .09 * k, p, .3)
        def rires(t, i, d, p, k):
            for v_, (f_, p_) in enumerate(((205, -.5), (150, 0), (255, .5))):
                g_ = np.random.default_rng(71 + v_ + i); a = .05 * v_
                while a < d - .10: l_ = .10; pose(B_, t + a, bords(voyelle(f_ * (1 + .12 * np.sin(np.pi * T(l_) / l_)) * (1 - .12 * a / d), l_, 780, 1250) * np.sin(np.pi * T(l_) / l_) ** .7, .01, .03), .036 * k, p_, .3); a += g_.uniform(.14, .19)
        def oh(t, i, d, p, k):      # une foule qui s'exclame : i = 0 surprise, 1 déception, 2 joie
            for v_ in range(7): f_ = (118, 146, 173, 196, 220, 262, 294)[v_]; u = T(d); c_ = (1 + .10 * u / d, 1 - .22 * u / d, 1 + .22 * np.sin(np.pi * u / d))[i]; pose(B_, t + .03 * v_, bords(voyelle(f_ * c_ * (1 + .012 * np.sin(2 * np.pi * 5.3 * u + v_)), d, (560, 480, 820)[i], (980, 900, 1350)[i]) * np.sin(np.pi * np.minimum(1, u / d)) ** .6, .05, .15), .030 * k, -.6 + .2 * v_, .45)
        def tic(t, i, d, p, k): pose(B_, t, bois((1500, 1180)[i % 2], .03, 150), .30 * k, p, .15); pose(B_, t, bruit(.012, 2500, 8000) * np.exp(-T(.012) * 250), .20 * k, p, .1)
        def clavier(t, i, d, p, k): pose(B_, t, seme(G_(t), int(11 * d), d, lambda q: touche(), 1.0, .05), .40 * k, p, .15)
        def notif(t, i, d, p, k): [pose(Q_, t + .09 * j, cloche(midi(n_), .7, 8), .12 * k, p, .3) for j, n_ in enumerate(((83, 88), (88, 83), (80, 87))[i])]
        def bip_(t, i, d, p, k): pose(B_, t, bip((1980, 2640, 990)[i], (.13, .10, .30)[i]), .17 * k, p, .18)
        def coeur(t, i, d, p, k): pose(B_, t, grave(.30, 46, 12, 90), .75 * k, 0, .15); pose(B_, t + .17, grave(.30, 42, 13, 80), .55 * k, 0, .15)
        def pieces(t, i, d, p, k): pose(B_, t, bords(seme(G_(t), int((16 + 24 * i) * d), d, piece_, 1.0, .3), .02, .15), .20 * k, p, .2)
        def piece1(t, i, d, p, k): [pose(Q_, t + a, piece_(np.random.default_rng(5 + j + i)), .20 * k * g_, p, .35) for j, (a, g_) in enumerate(((0, 1), (.09, .6), (.15, .4), (.19, .25)))]
        def eau(t, i, d, p, k): pose(B_, t, bords(seme(G_(t), int(26 * d), d, lambda q: bulle_(q, (300, 1300), (.03, .08)), 1.0, .1), .06, .12), .13 * k, p, .15); pose(B_, t, bords(filt(bruit(d, 300, 5000), 2200), .08, .12), .07 * k, p, .15)
        def grince(t, i, d, p, k): u = T(d); f_ = (520, 380, 640)[i % 3] * (1 + .25 * u / d + .03 * np.sin(2 * np.pi * 7 * u)); pose(B_, t, bords(filt(np.sign(np.sin(2 * np.pi * np.cumsum(f_) / SR)) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 19 * u))), [500, 3600], "band"), .02, .06), .055 * k, p, .25)
        def ferme(t, i, d, p, k): pose(B_, t, tole((210, 180, 240, 165)[i % 4], .8, 8), .16 * k, p, .3); pose(B_, t, bois(150, .16, 30), .62 * k, p, .2)
        def moustique(t, i, d, p, k): u = T(d); f_ = 620 * (1 + .10 * np.sin(2 * np.pi * .9 * u + i) + .02 * np.sin(2 * np.pi * 11 * u)); w = .5 + .5 * np.sin(2 * np.pi * .7 * u + i); x = bords(sum(np.sin(2 * np.pi * h * np.cumsum(f_) / SR) / h for h in range(1, 6)), .1, .1) * (.35 + .65 * np.sin(2 * np.pi * .55 * u + i) ** 2); pose(B_, t, np.stack([x * (1 - w), x * w], 1), .030 * k, 0, .15)
        def clac(t, i, d, p, k): pose(B_, t, claque(), .75 * k, p, .25); pose(B_, t, grave(.18, 90, 18, 160), .4 * k, p, .1)
        def coupe(t, i, d, p, k): pose(B_, t - .05, air(.16, .8, 1800, 8000), .30 * k, p, .1); pose(B_, t, tole(880, .5, 12), .10 * k, p, .3); pose(B_, t, claque(), .60 * k, p, .2)
        def verre_(t, i, d, p, k): pose(B_, t, bords(seme(G_(t), 46, .55, lambda q: piece_(q), 2.2, .3), .002, .2), .36 * k, p, .35); pose(B_, t, bruit(.35, 1800, 9000) * np.exp(-T(.35) * 14), .30 * k, p, .3)
        def elec(t, i, d, p, k): u = T(d); pose(B_, t, bords(np.tanh(3 * np.sin(2 * np.pi * 50 * u) + 2 * np.sin(2 * np.pi * 100 * u + 1)) * (.7 + .3 * np.sign(np.sin(2 * np.pi * 13 * u) + .6)), .02, .08), .035 * k, p, .1)
        def inter(t, i, d, p, k): pose(B_, t, bois(1250, .025, 170), .55 * k, p, .15); pose(B_, t + .035, bois(620, .05, 90), .50 * k, p, .15)
        def cran(t, i, d, p, k): pose(B_, t, bois(900 + 70 * i, .020, 200), .32 * k, p, .1)
        def gratte(t, i, d, p, k): u = T(d); pose(B_, t, bords(filt(bruit(d, 900, 7000), [1300, 4600], "band") * (.25 + .75 * np.abs(np.sin(2 * np.pi * (4.2 + i) * u)) ** 2), .03, .06), .16 * k, p, .12)      # un feutre, un ongle
        def dechire(t, i, d, p, k): u = T(d); pose(B_, t, bords(filt(bruit(d, 700, 9000), [1000, 6500], "band") * (.4 + .6 * (np.random.default_rng(3).random(len(u)) > .5)) * np.linspace(.4, 1, len(u)), .01, .05), .30 * k, p, .15)
        def gresille(t, i, d, p, k): pose(B_, t, bords(seme(rg, int(60 * d), d, lambda q: bruit(.012, 2500, 9000) * np.exp(-T(.012) * 260), 1.0, .05), .02, .1), .34 * k, p, .15); pose(B_, t, bords(bruit(d, 3000, 8000) * np.exp(-T(d) * 2.5), .01, .1), .10 * k, p, .2)
        def coup_(t, i, d, p, k): pose(B_, t, coup(i), (.60 + .05 * i) * k, 0, .22)
        def projo(t, i, d, p, k): pose(B_, t, bois(310, .09, 50), .55 * k, .2, .4); pose(B_, t, bords(filt(bruit(.5, 100, 900), 500) * np.exp(-T(.5) * 7), .005, .1), .40 * k, .2, .4)
        def calme(t, i, d, p, k): pose(B_, t - .04, air(.9, .12, 3000, 130), .34 * k, 0, .5); pose(B_, t, grave(1.4, 40, 3.6, 70), .60 * k, 0, .4)
        def juste(t, i, d, p, k): [pose(Q_, t + .045 * j, cloche(midi(n_), 1.4, 5), .13 * k, -.2 + .2 * j, .4) for j, n_ in enumerate(((83, 87, 92), (80, 87), (87, 92, 95, 99))[i])]
        def faux(t, i, d, p, k): pose(B_, t, bords(filt(np.sign(np.sin(2 * np.pi * 98 * T(.34))) + np.sign(np.sin(2 * np.pi * 104 * T(.34))), 1500), .005, .05), .10 * k, p, .15)
        def eteint(t, i, d, p, k): pose(B_, t, bords(chute_(1250, 190, .55), .01, .2), .075 * k, 0, .5); pose(B_, t, grave(.8, 42, 5, 80), .45 * k, 0, .3)
        def recul(t, i, d, p, k): pose(B_, t - .03, air(.75, .22, 3600, 180), .42 * k, p, .2)
        def silence(t, i, d, p, k): u = T(d); pose(B_, t, bords(np.sin(2 * np.pi * 46.25 * u) * .7 + np.sin(2 * np.pi * 69.3 * u + 1) * .3, .6, .4), .15 * k, 0, .4); pose(B_, t, bords(filt(bruit(d, 60, 500), 240), .4, .4), .22 * k, 0, .3)
        def elan(t, i, d, p, k): pose(B_, t - .04, air(.34, .45, 260, 3400), .26 * k, p, .1)
        def monte(t, i, d, p, k): u = T(d); pose(B_, t, bords(sum(np.sin(2 * np.pi * np.cumsum(np.geomspace(f_, f_ * 1.5, len(u))) / SR) for f_ in (123.5, 185, 247.3)) / 3 * np.linspace(.1, 1, len(u)) ** 1.6, .1, .04), .11 * k, 0, .4)
        def descend(t, i, d, p, k): u = T(d); pose(B_, t, bords(sum(np.sin(2 * np.pi * np.cumsum(np.geomspace(f_, f_ * .55, len(u))) / SR) for f_ in (415, 494, 622)) / 3, .03, .1), .075 * k, 0, .4)
        def pied(t, i, d, p, k): pose(B_, t, bois(120 + 10 * (i % 2), .14, 32), .52 * k, p, .15); pose(B_, t, bruit(.07, 300, 2600) * np.exp(-T(.07) * 48), .18 * k, p, .1)
        def plop(t, i, d, p, k): pose(B_, t, bords(chute_(420 + 60 * i, 1050 + 90 * i, .06), .002, .015), .38 * k, p, .3); pose(B_, t, bois(330 + 40 * i, .10, 40), .45 * k, p, .3)
        def note_(t, i, d, p, k): pose(Q_, t, cloche(midi((75, 78, 80, 83, 87, 90, 92, 95)[i % 8]), .9, 7), .12 * k, p, .3)
        def page(t, i, d, p, k): pose(B_, t, bords(filt(bruit(.28, 600, 7000), [900, 5200], "band") * np.sin(np.pi * T(.28) / .28), .01, .05), .26 * k, p, .15)
        def rideau(t, i, d, p, k): pose(B_, t, bords(filt(bruit(d, 200, 3500), [260, 1800], "band") * np.sin(np.pi * T(d) / d) ** .7, .03, .1), .28 * k, p, .25)
        def scan(t, i, d, p, k): u = T(d); pose(B_, t, bords(np.sign(np.sin(2 * np.pi * 142 * u)) * (np.sin(2 * np.pi * 6.4 * u) > -.2), .04, .06), .028 * k, p, .25); pose(B_, t, bords(np.sin(2 * np.pi * 71 * u) * (.7 + .3 * np.sin(2 * np.pi * 6.4 * u)), .05, .1), .11 * k, p, .2)
        def vent(t, i, d, p, k): u = T(d); pose(B_, t, bords(filt(bruit(d, 90, 1200), [140, 700], "band") * (.6 + .4 * np.sin(2 * np.pi * .37 * u + 1) * np.sin(2 * np.pi * .13 * u)), .3, .4), .34 * k, p, .4)
        def oiseaux(t, i, d, p, k): pose(B_, t, seme(G_(t), int(4 * d) + 2, d, lambda q: (lambda f_, l_: bords(np.sin(2 * np.pi * np.cumsum(f_ * (1 + .12 * np.sin(2 * np.pi * q.uniform(14, 26) * T(l_)))) / SR), .01, .03))(q.uniform(2600, 4200), q.uniform(.07, .16)), 1, .2), .055 * k, p, .35)
        def perce(t, i, d, p, k): pose(B_, t, explose(2.0), .80 * k, 0, .25); pose(B_, t - .05, air(.5, .25, 5200, 500), .36 * k, 0, .15); [pose(Q_, t + .03 * j, cloche(midi(n_), 1.2, 5), .10 * k, -.5 + .2 * j, .4) for j, n_ in enumerate((80, 83, 87, 92, 95))]
        def couleurs(t, i, d, p, k): pose(B_, t - .30, air(.40, .85, 300, 6000), .36 * k, 0, .15); pose(B_, t, explose(2.2), .60 * k, 0, .3); [pose(Q_, t + .032 * j, cloche(midi(n_), 1.5, 4), .11 * k, -.6 + .2 * j, .45) for j, n_ in enumerate((71, 75, 78, 83, 87, 90, 95))]
        def titre(t, i, d, p, k): pose(B_, t, coup(0, 1.4), .58 * k, 0, .35)
        def canon(t, i, d, p, k): pose(B_, t, bords(chute_(300, 90, .12), .002, .03), .5 * k, p, .2); pose(B_, t, bruit(.25, 400, 6000) * np.exp(-T(.25) * 18), .40 * k, p, .3); pose(B_, t + .05, seme(G_(t), 30, .9, lambda q: bruit(.02, 3000, 9000) * np.exp(-T(.02) * 180), 1.4, .1), .10 * k, p, .3)
        tout = {k_: v_ for k_, v_ in locals().items() if callable(v_) and k_ not in ("G_", "rg", "s", "perso")}; tout |= {"bip": bip_, "coup": coup_, "note": note_, "verre": verre_} | (perso or {})
        for q in s.I["sons"]:
            if q["nom"] not in tout: raise SystemExit("bruitage inconnu : " + q["nom"])
            tout[q["nom"]](q["t"], q.get("i", 0), q.get("d", 1), q.get("p", 0), q.get("k", 1))

    # ---------- la petite musique douce : à nous, dans la tonalité de celle de l'utilisateur, une note tous les demi-temps ----------
    def douce(s, instr, air_, main, t0, fin, g=1.0, coupe=False, accords=((0, (59, 66, 71)), (4, (64, 68, 71)), (8, (66, 70, 73)), (12, (59, 66, 71))), balance=.12, bas=None):
        N, b_ = s.N, np.zeros((s.N, 2)); bas = bas or instr
        for l, a, f_ in ((air_, .20, instr), (main, .17, bas)):
            for q, n in l:
                t = t0 + (q + (balance if q % 2 else 0)) * TPS / 2
                if t < fin: x = f_(n) * a * g; j = int(t * SR); x = x[:N - j]; w = .5 + .20 * np.sin(q * 1.7); b_[j:j + len(x), 0] += x * (1 - w); b_[j:j + len(x), 1] += x * w
        nappe_ = lambda l, d: sum(np.sin(2 * np.pi * midi(n) * r * T(d) + r) * a for n in l for r, a in ((1, 1), (1.004, .8), (2.001, .18))) / len(l)
        for q, l in accords:
            t = t0 + q * TPS / 2
            if t < fin - .1: x = bords(nappe_(l, 4.4 * TPS), .25, .5) * .040 * g; j = int(t * SR); x = x[:N - j]; b_[j:j + len(x)] += x[:, None]
        b_ = b_ + piece(b_ * .5, N, 1.3, 5.0) * .45
        if coupe:      # elle ralentit d'un coup, comme un disque qu'on retient
            L_ = int((fin + .02) * SR); nz = int(.26 * SR); u = np.linspace(0, 1, nz); idx = L_ - nz + np.cumsum(1 - .97 * u ** 1.3); c = b_[:L_].copy()
            for k in (0, 1): c[L_ - nz:L_, k] = np.interp(idx, np.arange(N), b_[:, k])
            c[-200:] *= np.linspace(1, 0, 200)[:, None]; b_[:] = 0; b_[:L_] = c
        s.b["doux"] += b_

    # ---------- la musique de l'utilisateur ----------
    def musique(s, t0, t1, mot, g=.80, att=.05, rel=.10): md.joue(pose, "zik", t0, t1, md.depuis(s.X[mot] if isinstance(mot, str) else mot, t0), g, att, rel); s.fins.append(t1)      # sa basse tombe sur « mot »
    def bat(s, t0, a, b_, g=1.0):      # batterie de a à b_, sur la grille qui part de t0
        pas = TPS / 2
        for j in range(int(np.ceil((a - t0) / pas - .02)), int((b_ - t0) / pas) + 1):
            t = t0 + j * pas; q = j % 8
            if t > b_ - .05: break
            if q in (0, 5) or q == 3: pose(MU, t, grave(.30, 50, 11, 130), .62 * g, 0, .05)
            if q in (2, 6): pose(MU, t, claque(), .42 * g, .05, .25); pose(MU, t, bruit(.16, 700, 5200) * np.exp(-T(.16) * 22), .22 * g, 0, .2)
            pose(MU, t, charley(.03 + .05 * (q % 2), 100), .10 * g, .35, .05)
    def roule(s, a, b_):      # un roulement qui accélère de a à b_
        t, pas = a, TPS / 2
        while t < b_ - .06: q = min(1, (t - a) / (b_ - a)); pose(MU, t, grave(.24, 54, 13, 130), .50, 0, .05); pose(MU, t, claque(), .10 + .26 * q, 0, .2); pas = max(TPS / 8, TPS / 2 * (1 - .78 * q)); t += pas
    def retient(s, a, b_, g): i0, i1 = int((a - .02) * SR), int((b_ - .01) * SR); s.ret[i0:i1] = np.minimum(s.ret[i0:i1], g)
    def devant(s, g, *mots):      # tout baisse un instant quand ces mots commencent : la voix passe devant
        for a in mots: i0, i1 = int((s.X[a] + .02) * SR), int((s.X[a] + .45) * SR); s.vide[i0:i1] = np.minimum(s.vide[i0:i1], g)
    def salle_(s, *l): s.salle += [(s.X.get(a, a) if isinstance(a, str) else a, s.X.get(b_, b_) if isinstance(b_, str) else b_) for a, b_ in l]

    def mixe(s):
        N, X, b_ = s.N, s.X, s.b; v, sr = sf.read(os.path.join(ICI, "..", "assets", s.nom, "voix.wav")); assert sr == SR; voix = voix_micro(v, N) * .95; v = voix.mean(1); b_["reverb"] += voix * .035      # la voix garde ses nuances : ni saturée ni nivelée
        for a, z in s.salle: i0, i1 = int(a * SR), int(z * SR); b_["reverb"][i0:i1] += voix[i0:i1] * .05
        rev = piece(b_["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .72 * np.clip(env / .055, 0, 1))[:, None]; lent = filt(np.clip(env / .05, 0, 1), 1.6, o=1)[:, None].clip(0, 1); zik = md.sous_la_voix(b_["zik"], lent) * filt(s.ret, 14, o=1)[:, None].clip(0, 1.4)
        fond = (b_[MU] * 1.10 * (1 - .55 * (1 - duck)) + (b_[B] * .72 + b_[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(s.vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high") * .74 + b_["doux"] * (1 - .30 * lent) * .80 + zik * .74 * filt(.5 + .5 * s.vide, 12, o=1)[:, None]; mix = fond + voix * 1.12
        mix[-int(.03 * SR):] *= np.linspace(1, .0, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.06) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
        if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", zik), ("voix", voix * 1.08), ("fond", fond))]
        m = env > .022; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{s.DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
