"""Bande-son du film « Appelle-la ! ». Usage : python appelle_audio.py build/appelle.json build/appelle.wav
D'abord un jeu télé (petit orchestre, sonnettes, mauvaise réponse), que trois disjoncteurs coupent net. Puis la musique de l'utilisateur (assets/appelle/musique.mp3), et elle seule, pendant tout le moment sérieux :
sa basse entre pile sur « ta mère », elle s'arrête avec la dernière lampe, et revient avec une batterie calée sur son tempo quand il faut appeler. À la fin, le début de la musique, tout bas, puis la sonnerie."""
import json, os, subprocess, sys
import soundfile as sf
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "appelle"); bus = ouvre(N); bus["zik"] = np.zeros((N, 2)); ZK = "zik"
def tinte(f, d=.45): t = T(d); return sum(np.sin(2 * np.pi * f * r * t + r) * a * np.exp(-t * k) for r, a, k in ((1, 1, 13), (1.47, .7, 17), (2.09, .55, 22), (2.56, .4, 28), (3.9, .25, 40))) * np.minimum(1, t / .0008)
def seme(g, n, d, son_, pw=1.0, r=.5):      # n petits sons répartis sur d secondes, à gauche et à droite
    nn = len(T(d + r)); st = np.zeros((nn, 2))
    for _ in range(n): j = int(d * g.random() ** pw * SR); x = son_(g) * g.uniform(.15, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1)
    return st
def chute_(f0, f1, d, g=1.0): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(u))) / SR) * g
def verre(f, d=.22, k=26): t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.71 * t + 1) + .3 * np.sin(2 * np.pi * f * 4.1 * t)) * np.exp(-t * k) * np.minimum(1, t / .0008)      # une ampoule qui tinte
def grille(f): return pose(B, f, bruit(.05, 1200, 8000) * np.exp(-T(.05) * 90), .3)
GAMME = (68, 71, 75, 76, 80, 83, 87, 88)      # sol dièse mineur, comme la musique
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "plateau":      # l'orchestre du jeu : cuivres, basse qui marche, claquements
        b = .115
        for j in range(int(d / b)):
            ac = ((60, 64, 67, 72), (65, 69, 72, 77), (62, 65, 69, 74), (67, 71, 74, 79))[(j // 8) % 4]; q = j % 8
            if q in (0, 3, 6): [pose("faux", t + j * b, cuivre(n_ + 12, .12), .060, pn, .3) for n_, pn in zip(ac, (-.6, -.2, .2, .6))]
            if q % 2 == 0: pose("faux", t + j * b, contre(ac[(0, 2, 3, 2)[q // 2]] - 24, .24), .34, 0, .05); pose("faux", t + j * b, pince(ac[(j // 2) % 4] + 24, .4, 4200), .075, .5 * (-1) ** (j // 2), .3)
            if q in (0, 4): pose("faux", t + j * b, grave(.26, 54, 13, 90), .46)
            if q in (2, 6): pose("faux", t + j * b, claque(), .34, .1, .2)
            pose("faux", t + j * b, charley(.03 + .04 * (q % 4 == 2), 110), .10, .3 * (-1) ** j, .05)
    elif y == "canons": [pose("faux", t, bruit(.30, 300, 6500) * np.exp(-T(.30) * 16), .42, pn, .2) for pn in (-.8, .8)]; pose("faux", t, grave(.3, 80, 14, 90), .42); pose("faux", t + .1, seme(np.random.default_rng(3), 40, 1.2, lambda g: bruit(.02, 3000, 9000) * np.exp(-T(.02) * 160)), .10, 0, .2)
    elif y == "ampoules": [pose("faux", t + d * j / 24, verre(1400 * 2 ** (j / 24), .12, 40), .10, -.8 + 1.6 * j / 24, .25) for j in range(24)]
    elif y == "buzz": pose("faux", t, bip(988, .07), .16, -.3, .2); pose("faux", t + .08, bip(1319, .16), .18, -.3, .25); pose("faux", t - .02, bois(150, .08, 40), .5, -.3, .1)
    elif y == "pancarte": pose("faux", t, air(.20, .6, 400, 4200), .28, .3, .1); pose("faux", t + .16, bois(260, .12, 34), .34, .3, .15)
    elif y == "faux":      # mauvaise réponse
        for a, dd in ((0, .16), (.20, .34)): u = T(dd); pose("faux", t + a, bords(np.tanh(1.6 * sum(np.sin(2 * np.pi * f * h * u) / h for f in (104, 110.4) for h in range(1, 12))), .004, .02), .17, 0, .15)
        pose("faux", t, coup(1), .42, 0, .15); [pose("faux", t + .06 + .16 * j, glisse(420 - 50 * j, 300 - 40 * j, .15, 3), .07, .4 * (-1) ** j, .3) for j in range(3)]
    elif y == "disjonct":      # trois rangées de projecteurs qui claquent, le ronflement qui meurt
        for j, a in enumerate((0, .20, .40)): pose(B, t + a, tole(150 - 26 * j, .8, 8), .30, .6 * (j - 1), .6); pose(B, t + a, bruit(.05, 700, 7000) * np.exp(-T(.05) * 80), .60, .6 * (j - 1), .3); pose(B, t + a, grave(.5, 52 - 5 * j, 9, 110), .60, 0, .4)
        u = T(.9); pose(B, t, bords(sum(np.sin(2 * np.pi * np.cumsum(100 * h * (1 - .75 * (u / .9) ** 1.6)) / SR) / h for h in range(1, 7)) * (1 - u / .9) ** 1.5, .01, .1), .10, 0, .4)
    elif y == "filament": u = T(1.6); pose(B, t, bords(np.sin(2 * np.pi * 100 * u) * .5 + np.sin(2 * np.pi * 200 * u) * .3 + .1 * filt(rng.standard_normal(len(u)), [3000, 7000], "band"), .5, .7), .035, 0, .3)
    elif y == "chute112":
        g = np.random.default_rng(112)
        for j in range(56): a = d * (j / 56) ** .8 + .30; n_ = GAMME[j % 8] + 12 * (j % 3 == 0); pose(B, t + a, verre(midi(n_), .5, 9), .050 * (1 - .5 * j / 56), .8 * np.sin(j * 1.9), .55)
        pose(B, t, air(d, .7, 300, 2600), .16, 0, .3)
    elif y == "interrupteur": pose(B, t, bruit(.03, 900, 7000) * np.exp(-T(.03) * 130), .8, -.2, .3); pose(B, t, bois(420, .06, 60), .5, -.2, .3)
    elif y == "souffle": pose(B, t - .3, air(d + .3, .5, 200, 1400), .14, 0, .4)
    elif y == "feu": [pose(B, t + a, bruit(.05, 400, 3000) * np.exp(-T(.05) * 60), .05 + .05 * (j % 3 == 0), .4 * np.sin(j * 2.2), .2) for j, a in enumerate(np.arange(.1, d - .1, .19))]
    elif y == "case": pose(B, t, bois(300 + 50 * i, .10, 36), .40, -.3 + .2 * i, .25); pose(B, t, verre(midi(GAMME[i]), .7, 7), .12, -.3 + .2 * i, .5)
    elif y == "rangees": [pose(B, t + d * (j / 28), verre(midi(GAMME[j % 8] - 12 * (j < 8) + 12 * (j > 19)), .4, 12), .060, .6 * np.sin(j * 1.3), .5) for j in range(28)]
    elif y == "assiette": pose(B, t, tinte(1750 - 120 * i, .4), .10, -.4 + .27 * i, .35); pose(B, t, bois(330, .08, 46), .32, -.4 + .27 * i, .2)
    elif y == "porte": pose(B, t - .5, bords(filt(sum(np.sin(2 * np.pi * np.cumsum((190 - 40 * T(.5) / .5 + 9 * np.sin(2 * np.pi * 19 * T(.5))) * h) / SR) / h for h in range(1, 12)), [400, 2400], "band"), .1, .1), .045, .2, .5); pose(B, t, bois(130, .3, 16), .85, .2, .5); pose(B, t, grave(.5, 58, 9, 110), .7, 0, .5); pose(B, t + .07, bruit(.03, 1500, 7000) * np.exp(-T(.03) * 120), .35, .2, .3)
    elif y == "boite": [pose(B, t + a, verre(midi(GAMME[(0, 2, 4, 2, 3, 5, 4, 2)[j % 8]] + 12), 1.0, 5), .035, .4 * (-1) ** j, .6) for j, a in enumerate(np.arange(.1, d - .2, .4697))]
    elif y == "passe": pose(B, t - .22, air(.45, .5, 500, 5200), .30, .3 + .3 * i, .3); [pose(B, t + .05 * j, verre(midi(GAMME[j + 2 * i] + 12), .7, 7), .07, .4, .5) for j in range(3)]
    elif y == "message": pose(B, t, cloche(midi(83 + 5 * (i % 2)), .5, 9), .15, .1, .35); pose(B, t + .10, cloche(midi(88 + 5 * (i % 2)), .7, 8), .15, .1, .4)
    elif y == "vu": pose(B, t, bois(210, .07, 50), .45, .3, .15); pose(B, t, bip(330, .05), .06, .3, .1)
    elif y == "defile": [pose(B, t + a, air(.10, .5, 700, 5200), .20, .4 * (-1) ** j, .1) or pose(B, t + a + .05, bruit(.02, 1800, 8000) * np.exp(-T(.02) * 150), .30, .4 * (-1) ** j, .1) for j, a in enumerate(np.arange(0, d - .1, .155))]
    elif y == "horloge": [pose(B, t + a, bois((900, 720)[j % 2], .05, 90), .34, .35, .4) for j, a in enumerate(np.arange(.05, d, .4697))]
    elif y == "claque_lampe": pose(B, t, bruit(.05, 1800, 9000) * np.exp(-T(.05) * 95), .75, -.3, .45); pose(B, t, verre(2300 - 300 * i, .25, 20), .16, -.3, .4); pose(B, t, grave(.7, 46, 6, 100), .80, 0, .5)
    elif y == "extinction": [pose(B, t + d * (j / 48) ** .62, bruit(.03, 1500, 8000) * np.exp(-T(.03) * 130) + .5 * np.pad(verre(1900 - 14 * j, .02, 60), (0, max(0, len(T(.03)) - len(T(.02))))), .34 * (1 - .75 * j / 48), .7 * np.sin(j * 2.1), .5) for j in range(48)]
    elif y == "nuit_": pose(B, t, bruit(.04, 900, 7000) * np.exp(-T(.04) * 100), .85, 0, .6); pose(B, t, tole(92, 1.6, 4), .20, 0, .8); pose(B, t, grave(1.3, 40, 4, 80), .85, 0, .6)
    elif y == "plein": pose(B, t, explose(2.0), .60, 0, .3)
    elif y == "chuteair": pose(B, t, bords(chute_(1500, 260, .30), .02, .04), .10 * k, 0, .2); pose(B, t, air(.30, .75, 260, 2400), .34 * k, 0, .1)
    elif y == "atterrit": pose(B, t, grave(.5, 56, 9, 110), .80 * k, 0, .2); pose(B, t, bruit(.25, 120, 1100) * np.exp(-T(.25) * 20), .45 * k, 0, .2)
    elif y == "vert": pose(B, t, bip(941, .09) + bip(1336, .09), .16, 0, .2); [pose(Q, t + .05 * j, cloche(midi(n_), 1.4, 5), .10, -.5 + .25 * j, .4) for j, n_ in enumerate((76, 80, 83, 87, 92))]
    elif y == "spot": pose(B, t - .02, bruit(.04, 900, 8000) * np.exp(-T(.04) * 90), .60, -.5 + .33 * i, .35); pose(B, t, tole(190 + 24 * i, .5, 11), .16, -.5 + .33 * i, .4)
    elif y == "bulle": pose(B, t, glisse(360, 820, .11, 9), .20, .2, .3); pose(B, t + .09, glisse(520, 1100, .09, 10), .13, .2, .3)
    elif y == "claque_": pose(B, t, claque(), .80, 0, .25); pose(B, t, bois(300, .12, 30), .5, .2, .2); pose(B, t + .02, seme(np.random.default_rng(8), 22, .5, lambda g: verre(g.uniform(1500, 3800), .15, 30)), .10, .3, .3)
    elif y == "fil": [pose(B, t + d * j / 30, verre(midi(GAMME[j % 8] + 12 * (j // 12)), .5, 9), .045 + .03 * j / 30, -.6 + 1.2 * j / 30, .5) for j in range(30)]; u = T(d); pose(B, t, bords(np.stack([filt(rng.standard_normal(len(u)), [1200, 6000], "band") * (u / d) ** 1.5 for _ in range(2)], 1), .1, .05), .07, 0, .3)
    elif y == "accord": [pose(Q, t + .04 * j, cloche(midi(n_), 1.6, 4), .09, -.6 + .24 * j, .5) for j, n_ in enumerate((76, 80, 83, 87, 88, 92))]
    elif y == "nuit": [pose(B, t + a, bords(np.sin(2 * np.pi * 4150 * T(.16)) * (np.sin(2 * np.pi * 31 * T(.16)) > 0), .02, .04), .016, .6 * np.sin(j * 2.1), .5) for j, a in enumerate(np.arange(.2, d, .74))]
    elif y == "sonnerie":      # le téléphone vibre sur la table et sonne : deux notes qui alternent
        u = T(d); pose(B, t, bords(np.tanh(2.2 * np.sin(2 * np.pi * 152 * u) + .8 * np.sin(2 * np.pi * 304 * u)) * (.7 + .3 * np.sin(2 * np.pi * 23 * u)), .01, .03), .13, .1, .25); pose(B, t, bords(bruit(d, 500, 2600) * (np.sin(2 * np.pi * 76 * u) > .3), .01, .03), .10, .1, .2)
        for j in range(int(d / .105)): n_ = (88, 92, 95, 92)[j % 4]; pose(B, t + .105 * j, cloche(midi(n_), .28, 14), .17, .1, .35)
    elif y == "decroche": pose(B, t, bois(300, .07, 48), .45, 0, .2); pose(B, t + .10, bip(1200, .05), .05, 0, .1)
    elif y == "allo":
        if os.path.exists(f"{A}/allo.wav"): v, sr = sf.read(f"{A}/allo.wav"); assert sr == SR; pose(B, t, v, 1.0, 0, .10)      # la voix de la mère, inventée elle aussi
    elif y == "titre": pose(B, t, coup(1), .75, 0, .4); [pose(Q, t + .05 * j, cloche(midi(n_), 2.2, 3), .10, -.6 + .24 * j, .5) for j, n_ in enumerate((64, 71, 76, 80, 83, 88))]
    elif y == "fouet": pose(B, t - .06, air(.34, .55, 300, 4600), .36, p, .12)
    elif y == "coup": pose("faux" if t < X["noir"] else B, t, coup(i), (.46 if X["noir"] < t < X["ton"] else .64) + .05 * i, 0, .22)
    elif y == "pas": pose(B, t, bois(120 + 26 * (i % 2), .10, 40), .30 * k, .2 * (-1) ** i, .25); pose(B, t, grave(.14, 70, 24, 90), .34 * k)
    elif y == "petitpas": pose(B, t, bois(330 + 60 * i, .07, 52), .20 * k, .15 * (-1) ** i, .15); pose(B, t, grave(.09, 120, 34, 70), .20 * k)
    else: raise SystemExit("bruitage inconnu : " + y)
f = bus.pop("faux"); i1 = int((X["noir"] + .02) * SR); n = int(.03 * SR); f[i1 - n:i1] *= np.linspace(1, 0, n)[:, None]; f[i1:] = 0; bus["reverb"][i1:] *= 1; bus[MU] += f * .80      # les projecteurs sautent : l'orchestre est coupé net
# ---------- la musique de l'utilisateur ----------
TPS, BASSE, TOUR, SAUT = .46971, 5.07, 15.031, 21.55      # un temps ; entrée de la basse ; huit mesures ; où l'on peut revenir huit mesures en arrière sans que ça s'entende
assert os.path.exists(f"{A}/musique.mp3"), "il manque assets/appelle/musique.mp3 : la musique de l'utilisateur n'est pas dans le dépôt, qui est public"
z = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{A}/musique.mp3", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
def prolonge(a, dd):      # dd secondes de musique à partir de la seconde a, en rejouant huit mesures s'il en manque
    m = z[int(a * SR):]
    while len(m) - int(1.2 * SR) < dd * SR and a < SAUT: j = int((SAUT - a) * SR); w = int(.05 * SR); q = z[int((SAUT - TOUR) * SR) - w:]; u = np.linspace(0, np.pi / 2, w)[:, None]; m = np.concatenate([m[:j - w], m[j - w:j] * np.cos(u) + q[:w] * np.sin(u), q[w:]]); break
    assert len(m) >= dd * SR - 1, "musique trop courte"; return m[:int(dd * SR)].copy()
def joue(t0, t1, a, g, att=.25, rel=.05): m = bords(prolonge(a, t1 - t0), att, rel); pose(ZK, t0, m, g)
t0 = X["c112"] - .25; joue(t0, X["nuit"], BASSE - (X["mere"] - t0), .74, .35, .02)      # la basse tombe sur « ta mère » ; tout s'arrête avec la dernière lampe
joue(X["ton"], X["ici"] + .5, BASSE, .72, .004, 1.3)      # elle repart, avec la batterie
j = 0
while X["ton"] + j * TPS / 2 < X["ici"] - .55:
    t = X["ton"] + j * TPS / 2; q = j % 8; doux = t > X["dis"]; g = .45 if doux else 1.0
    if q in (0, 5) or q == 3 and t > X["tamere"]: pose(MU, t, grave(.30, 50, 11, 130), .62 * g, 0, .05)
    if q in (2, 6) and not doux: pose(MU, t, claque(), .42, .05, .25); pose(MU, t, bruit(.16, 700, 5200) * np.exp(-T(.16) * 22), .22, 0, .2)
    pose(MU, t, charley(.03 + .05 * (q % 2), 100), .10 * g, .35, .05); j += 1
joue(X["ici"] + .15, X["sonne"] - .05, .42, .42, .8, .06)      # le début, seul, tout bas, pendant qu'elle attend
joue(X["titre"] - .60, DUR - .02, BASSE - .60, .66, .45, .6)      # elle a décroché : la basse revient sur le titre

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; voix = voix_micro(v, N) * .95; v = voix.mean(1)      # la voix garde ses nuances : ni saturée ni nivelée
bus["reverb"] += voix * .035; i0, i1, i2 = int(X["noir"] * SR), int(X["ton"] * SR), int(X["dis"] * SR); bus["reverb"][i0:i1] += voix[i0:i1] * .035; bus["reverb"][i2:] += voix[i2:] * .035; rev = piece(bus["reverb"], N, 1.8, 3.4); env = filt(np.abs(v), 5, o=1); duck = (1 - .72 * np.clip(env / .055, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in (*((X[k] + .02, X[k] + .45, g_) for g_, l in ((.50, ("rep", "appelle", "fout")), (.60, ("videos", "deux", "alors", "tamere", "tonpere", "frere", "pote", "sais", "mais", "temps"))) for k in l),): vide[int(a * SR):int(b_ * SR)] = g      # la voix passe devant
lent = filt(np.clip(env / .05, 0, 1), 1.6, o=1)[:, None].clip(0, 1)      # la musique baisse en douceur sous la voix, sans pomper
zik = bus[ZK]; zik = zik - .55 * lent * filt(zik, [700, 4200], "band", 1); zik *= 1 - .52 * lent
fond = (bus[MU] * 1.10 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high") * .74 + zik * .74 * filt(.5 + .5 * vide, 12, o=1)[:, None]; mix = fond + voix * 1.12
mix[-int(.03 * SR):] *= np.linspace(1, .0, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.06) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", zik), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .022; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix | musique {(X['nuit'] - t0):.1f} s au moment sérieux")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z_ = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z_]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z_]):6.1f} dB, voix {db(voix[z_][m[z_]]) if m[z_].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z_][m[z_]]) if m[z_].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z_][h]) if h.sum() > 2000 else 0:6.1f} dB")
