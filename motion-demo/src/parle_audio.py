"""Bande-son du film « Parle-toi bien ! ». Usage : python parle_audio.py build/parle.json build/parle.wav
La musique de l'utilisateur (musique_defaut.py) démarre avec l'image ; sa basse tombe sur « Qui t'a dit ça ? », à la fin des trois secondes d'intro. Une batterie suit son tempo ; elle se retient sur les questions et revient sur les réponses.
La photo coupe tout : la nuit, puis elle revient seule, et sa basse tombe sur « lui ». Tout s'éteint, un long silence. « Alors change de voix ! » : elle remonte, et sa basse tombe quand le levier claque. À la fin, elle porte « de ton côté »."""
import json, os, sys
import soundfile as sf
import musique_defaut as md
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "parle"); bus = ouvre(N); ZK = "zik"; bus[ZK] = np.zeros((N, 2)); bus.pop("faux")
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g      # une note qui descend ou qui monte
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def voyelle(f, d, f1, f2): u = T(d); n = max(3, int(5200 / np.min(f))); ph = np.cumsum(np.broadcast_to(f, u.shape)) / SR; s_ = sum(np.sin(2 * np.pi * h * ph + h) / h ** .7 for h in range(1, n)); return filt(s_, [f1 * .75, f1 * 1.3], "band") + .7 * filt(s_, [f2 * .82, f2 * 1.2], "band")      # une voix sans mots
touche = lambda g=1.0: bruit(.030, 1800, 7000) * np.exp(-T(.030) * 130) * g + bois(520, .03, 110)[:len(T(.030))] * .6 * g      # une touche de téléphone
GAM = md.GAMME; rg = np.random.default_rng(21)
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "larsen": u = T(d); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(2350 + 260 * u / d + 30 * np.sin(2 * np.pi * 19 * u)) / SR) + .35 * np.sin(2 * np.pi * np.cumsum(4720 + 500 * u / d) / SR), .03, .06), .060 * k, .1, .3)      # le porte-voix siffle avant de crier
    elif y == "gueule":      # quelqu'un crie dans un porte-voix, sans mots
        z_ = np.zeros(len(T(d))); g_ = np.random.default_rng(int(t * 100)); a = 0.0
        while a < d - .06:
            l_ = min(d - a, g_.uniform(.09, .19)); w = T(l_); f = g_.uniform(165, 245) * (1 + .16 * np.sin(np.pi * w / l_)); x = voyelle(f, l_, g_.uniform(480, 820), g_.uniform(1100, 2100)) * np.sin(np.pi * w / l_) ** .5; j = int(a * SR); x = x[: len(z_) - j]; z_[j:j + len(x)] += x; a += l_ + g_.uniform(.0, .05)
        pose(B, t, bords(filt(np.tanh(2.6 * z_), [650, 3300], "band"), .02, .05), .085 * k, p, .22)
    elif y == "hurle": u = T(.42); f = (150, 118, 175)[i] * (1 + .22 * np.exp(-u * 14)); pose(B, t, filt(np.tanh(3 * voyelle(f, .42, 700, 1300)), [420, 3600], "band") * np.exp(-u * 6), .15 * k, .15, .3); pose(B, t, explose(1.5), (.52, .66, .48)[i] * k, 0, .28); pose(B, t, coup(i % 2, 1.1), .46 * k, 0, .22)
    elif y == "brique": pose(B, t - .13, air(.15, .85, 300, 3600), .30, .4 - .6 * i, .05); pose(B, t, bois(104 - 10 * i, .30, 16), .90, .4 - .4 * i, .22); pose(B, t, explose(1.3), .54, 0, .28); pose(B, t + .05, seme(np.random.default_rng(60 + i), 14, .22, lambda g: bois(g.uniform(500, 1500), .03, 90), 1.4, .1), .16, 0, .2)
    elif y == "projo": pose(B, t, bois((230, 260, 190)[i], .10, 40), .62, (-.5, .5, 0)[i], .3); pose(B, t, bruit(.05, 900, 7000) * np.exp(-T(.05) * 70), .40, (-.5, .5, 0)[i], .25); pose(B, t, grave(.35, 62, 12, 90), .50, 0, .25)
    elif y == "coupe": pose(B, t, bois(170, .12, 34), .70, 0, .35); pose(B, t, air(.45, .10, 2400, 200), .30, 0, .3)
    elif y == "kick": pose(B, t - .13, air(.16, .85, 300, 3600), .36, -.3, .05); pose(B, t, bois(150, .16, 28), 1.0, 0, .15); pose(B, t, grave(.24, 70, 14, 130), .90); pose(B, t, coup(1, 1.0), .60, 0, .25)
    elif y == "vol": pose(B, t, bords(chute_(560, 1750, .55), .02, .25), .085, .4, .35); pose(B, t, air(.55, .25, 3800, 500), .28, .5, .2)
    elif y == "verre": pose(B, t, bruit(.09, 2600, 12000) * np.exp(-T(.09) * 40), .62, .1, .25); [pose(B, t + a, np.sin(2 * np.pi * f_ * T(.5)) * np.exp(-T(.5) * w_), .070, p_, .35) for a, f_, w_, p_ in ((0, 3130, 11, .1), (.008, 4410, 13, -.2), (.018, 5230, 15, .3), (.034, 3790, 12, -.1), (.060, 6120, 18, .2))]; pose(B, t + .04, seme(np.random.default_rng(77), 26, .40, lambda g: np.sin(2 * np.pi * g.uniform(3000, 7600) * T(.09)) * np.exp(-T(.09) * 46), 1.6, .12), .20, .1, .3); pose(B, t, bois(330, .08, 46), .40, 0, .15)
    elif y == "papier": pose(B, t - .18, air(.22, .8, 900, 6800), .26, .1, .1); pose(B, t, bois(250, .14, 30), .66, .1, .2); pose(B, t, bruit(.12, 900, 6000) * np.exp(-T(.12) * 34), .30, .1, .2); [pose(B, t + .16 + a, bords(filt(np.sign(np.sin(2 * np.pi * f_ * T(.13))), 1700), .004, .04), .085, 0, .2) for a, f_ in ((0, 196), (.15, 147))]
    elif y == "saute": pose(B, t, glisse(330, 760, .22, 6), .17, -.1, .45); pose(B, t, air(.40, .45, 600, 3800), .15, 0, .3)
    elif y == "pose": pose(B, t, bois(190, .10, 40), .34, 0, .35); pose(B, t, grave(.20, 74, 20, 100), .36, 0, .2)
    elif y == "leve": pose(B, t, bords(air(.42, .5, 380, 1900), .08, .16), .13, -.2, .3); pose(B, t + .22, bois((620, 420)[i], .05, 80), .12, -.2, .4)
    elif y == "lui": pose(B, t, grave(1.8, 41, 2.8, 70), .60, 0, .4); [pose(Q, t + .02 * j, vibra(n_, 2.4), .095, .3 * (-1) ** j, .65) for j, n_ in enumerate((68, 71, 75, 80))]
    elif y == "petitebrique": pose(B, t, bois(128 - 12 * i, .24, 20), .44, (-.4, .4, 0)[i], .5); pose(B, t, grave(.35, 58 - 4 * i, 10, 90), .42, 0, .35); pose(Q, t, vibra((63, 61, 56)[i], 1.8), .075, 0, .6)
    elif y == "grince": u = T(d); pose(B, t, bords(filt(np.sign(np.sin(2 * np.pi * np.cumsum(62 + 80 * (u / d) ** 2) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 17 * u)), [300, 2600], "band"), .03, .02), .085, -.1, .25); [pose(B, t + a, bois(420, .04, 90), .20, 0, .2) for a in np.linspace(.04, max(.05, d - .05), 5)]
    elif y == "levier": pose(B, t, bois(120, .30, 14), 1.0, 0, .2); pose(B, t, tole(240, .8, 7), .22, .1, .35); pose(B, t, explose(2.2), .84, 0, .28); [pose(Q, t + .035 * j, cloche(midi(n_), 1.4, 4), .12, -.6 + .2 * j, .4) for j, n_ in enumerate((68, 75, 80, 83, 87, 92, 95))]
    elif y == "baisse": pose(B, t, bords(chute_(880, 300, .55), .02, .2), .085, .3, .35); pose(B, t, air(.55, .3, 2600, 300), .18, .3, .2)
    elif y == "etoile": pose(Q, t, cloche(midi((80, 83, 87, 92, 95)[i]), 1.0, 6), .16, -.1 + .12 * i, .4); pose(B, t, bois(700 + 90 * i, .04, 80), .20, .2, .15)
    elif y == "nait": pose(B, t, glisse(380, 820, .10, 10), .22, 0, .2); pose(B, t, air(.20, .5, 800, 5200), .18, 0, .1)
    elif y == "claque": pose(B, t - .09, air(.12, .9, 500, 5200), .30, 0, .05); pose(B, t, bruit(.09, 500, 7600) * np.exp(-T(.09) * 46), .72, 0, .16); pose(B, t, bois(210, .10, 40), .60, 0, .12); pose(B, t, grave(.20, 78, 18, 110), .60)
    elif y == "sifflet": u = T(d); pose(B, t, bords((np.sin(2 * np.pi * np.cumsum(2480 + 190 * np.sign(np.sin(2 * np.pi * 34 * u))) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(2790 + 190 * np.sin(2 * np.pi * 34 * u)) / SR)) * (.7 + .3 * np.sin(2 * np.pi * 34 * u)), .012, .05), .070, .2, .3); pose(B, t, bords(air(d, .5, 2200, 5200), .01, .04), .10, .2, .2); pose(B, t, coup(0, 1.0), .46, 0, .22)      # le sifflet du coach
    elif y == "chute": pose(B, t, bois(360, .10, 34), .56, -.2, .15); pose(B, t, tole(520, .5, 10), .12, -.2, .3); pose(B, t + .16, bois(96, .30, 15), .95, .1, .2); pose(B, t + .16, grave(.45, 58, 9, 110), .85, 0, .2)
    elif y == "haie": pose(B, t, bois(330, .14, 30), .80, 0, .15); pose(B, t, tole(480, .7, 8), .18, .1, .35); pose(B, t + .18, bois(210, .12, 34), .44, .2, .2)
    elif y == "saut": pose(B, t, air(.52, .45, 400, 4600), .30, -.1, .1); pose(B, t, glisse(300, 900, .26, 6), .10, 0, .3)
    elif y == "age": [pose(Q, t + .05 * j, vibra(n_, 1.8), .11, -.5 + .5 * i, .5) for j, n_ in enumerate(((80, 87), (75, 83), (68, 80))[i])]; pose(B, t, bois((330, 250, 180)[i], .08, 46), .30, -.5 + .5 * i, .3)
    elif y == "fouet": pose(B, t - .15, air(.44, .36, 300, 4800), .40 * k, p, .12)      # l'air déplacé par la caméra, au plus fort à l'instant de la coupure
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "tictac": [pose(B, t + a, bois(1800 if j % 2 else 1400, .05, 90), .15, .3, .25) for j, a in enumerate(np.arange(0, d, .235))]
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "pas": pose(B, t, bois(120 + 26 * (i % 2), .10, 40), .30 * k, .2 * (-1) ** i, .15); pose(B, t, grave(.14, 70, 24, 90), .34 * k)
    elif y == "coup": pose(B, t, coup(i), .60 + .05 * i, 0, .22)
    elif y == "bulle": pose(B, t, glisse(360 + 60 * i, 820 + 90 * i, .11, 9), .22, -.3 + .6 * i, .3); pose(B, t + .09, glisse(520 + 60 * i, 1100 + 90 * i, .09, 10), .14, .2, .3)
    elif y == "nuit": [pose(B, t + a, bords(np.sin(2 * np.pi * 4150 * T(.16)) * (np.sin(2 * np.pi * 31 * T(.16)) > 0), .02, .04), .016, .6 * np.sin(j * 2.1), .5) for j, a in enumerate(np.arange(0, d, .74))]
    elif y == "photo": pose(B, t, bruit(.05, 1200, 9000) * np.exp(-T(.05) * 60), .34, 0, .3); pose(B, t + .07, bruit(.04, 1200, 9000) * np.exp(-T(.04) * 80), .22, 0, .3); [pose(Q, t + .06 * j, vibra(n_, 2.0), .085, -.4 + .25 * j, .6) for j, n_ in enumerate((68, 75, 80, 83))]
    elif y == "eteint": pose(B, t, bois(230, .10, 40), .42, 0, .5); pose(B, t, air(1.1, .12, 2600, 160), .24, 0, .5); pose(Q, t + .02, bords(chute_(midi(80), midi(68), .8), .01, .4), .045, 0, .6)
    elif y == "allume": pose(B, t, bois(240, .10, 40), .70, 0, .2); pose(B, t, bruit(.05, 900, 8000) * np.exp(-T(.05) * 70), .60, 0, .15); pose(B, t, explose(1.6), .46, 0, .3); [pose(Q, t + .03 * j, cloche(midi(n_), 1.2, 5), .10, -.5 + .2 * j, .4) for j, n_ in enumerate((68, 75, 80, 83, 87))]
    elif y == "perce": pose(B, t, explose(2.0), .80 * k, 0, .25); pose(B, t - .05, air(.5, .25, 5200, 500), .36, 0, .15); [pose(Q, t + .03 * j, cloche(midi(n_), 1.2, 5), .10, -.5 + .2 * j, .4) for j, n_ in enumerate((80, 83, 87, 92, 95))]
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
# 1. l'intro : on lui hurle dessus ; la basse tombe sur « Qui t'a dit ça ? » ; elle se retient sur la question du pote, et tout se coupe sur la photo
fin1 = X["maint"] - .02; joue(0, fin1, md.depuis(X["qui"], 0), .74, .01, .03); g0 = X["qui"]; choc(g0, 1.0); bat(g0, g0, X["nonT"] - .05); retient(X["nonT"], X["toi"], .20); choc(X["toi"], .6); bat(g0, X["toi"], X["imagine"] - .05); retient(X["imagine"], X["crie"], .55); choc(X["crie"], .8); bat(g0, X["crie"], X["combien"] - .05); retient(X["combien"], X["cinq"], .25)
choc(X["cinq"] + .16, 1.0); bat(g0, X["cinq"] + .16, X["verre"] - .05); retient(X["verre"], X["casse"], .5); retient(X["casse"], X["quel"], .25); choc(X["idiot"], .9); bat(g0, X["idiot"], X["rate"] - .05); retient(X["rate"], X["hab"], .30); choc(X["hab"], .9); bat(g0, X["hab"], fin1)
# 2. la photo : la nuit, puis elle entre toute seule ; la basse tombe sur « lui » ; tout s'éteint, un long silence
t0 = max(X["photo"] + .1, X["lui"] - BASSE + .02); joue(t0, X["jours"] + .66, md.depuis(X["lui"], t0), 1.05, .60, .10); choc(X["lui"], .55)
# 3. « Alors change de voix ! » : elle revient, sa basse tombe quand le levier claque ; plus bas pendant l'étude
g0 = X["voix"] + .04; t0 = X["alors"]; joue(t0, X["autant"], md.depuis(g0, t0), .78, .02, .30); choc(t0, .8); choc(g0, 1.15); bat(g0, g0, X["cherch"] - .05); retient(X["cherch"], X["res"], .50); choc(X["res"], .8); bat(g0, X["res"], X["donc"] - .05); retient(X["donc"], X["pre2"], .6); choc(X["pre2"] + .10, .9); bat(g0, X["pre2"] + .10, X["tombe"] - .05)
choc(X["tombe"], .4); bat(g0, X["tombe"], X["tombe2"] + .05); retient(X["tombe2"] + .10, X["debout"], .22); choc(X["debout"], 1.0); bat(g0, X["debout"], X["rate2"] - .02, 1.05); retient(X["rate2"], X["recom"], .22); choc(X["recom"], 1.0); bat(g0, X["recom"], X["cette"] - .05, 1.05); choc(X["allez"], 1.1); retient(X["cette"], X["autant"], .60)
# 4. la fin : elle redescend, sa basse tombe sur « de ton côté », et on la laisse porter le titre
t0 = X["autant"] - .05; joue(t0, DUR - .02, md.depuis(X["cote"], t0), .84, .30, .12); choc(X["cote"], .7)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; voix = voix_micro(v, N) * .95; v = voix.mean(1)      # la voix garde ses nuances : ni saturée ni nivelée
bus["reverb"] += voix * .035; i0, i1 = int(X["maint"] * SR), int(X["alors"] * SR); bus["reverb"][i0:i1] += voix[i0:i1] * .05; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .72 * np.clip(env / .055, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X["maint"] + .02, X["photo"] - .1, .75), *((X[k_] + .02, X[k_] + .45, g_) for g_, l in ((.34, ("toi", "crie", "cote", "hab")), (.45, ("nul", "moche", "cinq", "idiot", "debout", "recom", "allez")), (.50, ("jamais", "ennemi", "jaloux", "toute", "alors", "voix", "pre2", "tombe", "coach", "tombe2", "rate2", "stress", "meil")), (.55, ("arr", "nonT", "verre", "quel", "examen", "rate", "change", "res", "moins")), (.58, ("lui",)), (.66, ("qui", "matin", "imagine", "combien", "voixla", "photo", "six", "dis", "cherch", "appel", "donc", "cette", "vie", "autant"))) for k_ in l)): vide[int(a * SR):int(b_ * SR)] = np.minimum(vide[int(a * SR):int(b_ * SR)], g)      # la voix passe devant
lent = filt(np.clip(env / .05, 0, 1), 1.6, o=1)[:, None].clip(0, 1); zik = md.sous_la_voix(bus[ZK], lent) * filt(retenue, 14, o=1)[:, None].clip(0, 1.4)      # elle baisse en douceur sous la voix, sans pomper
fond = (bus[MU] * 1.10 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high") * .74 + zik * .74 * filt(.5 + .5 * vide, 12, o=1)[:, None]; mix = fond + voix * 1.12
mix[-int(.03 * SR):] *= np.linspace(1, .0, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.06) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", zik), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .022; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
