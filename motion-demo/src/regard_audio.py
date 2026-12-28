"""Bande-son du film « Personne te regarde ! ». Usage : python regard_audio.py build/regard.json build/regard.wav
D'abord une fausse musique de film d'horreur (cordes qui montent, cœur qui bat), arrêtée net comme une bande ; puis le synthé, en ré mineur, avec un autre dessin que les films précédents ;
presque rien pour la phrase calme ; et tout revient quand il prend le micro."""
import json, os, sys
import soundfile as sf
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "regard"); bus = ouvre(N)
def pop(i, k=1.0): t = T(.14); f = 300 * 2 ** ((i % 9) / 9); return (bruit(.14, 700, 7000) * np.exp(-t * 75) * 1.3 + np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t * 60))) / SR) * np.exp(-t * 34)) * k      # un ballon qui éclate
def canard(f0, d=.20):      # un canard en plastique : une anche nasillarde
    t = T(d); f = f0 * (1 + .35 * np.sin(np.pi * np.minimum(1, t / d)) - .25 * t / d); x = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR + h) / h ** .6 for h in range(1, 18)); return bords(np.tanh(filt(x, [850, 1500], "band") * 1.6 + filt(x, [2300, 3100], "band") * 1.1), .008, .05)
def cordes(n, d, monte=0.0, vit=9.0):      # violons serrés qui tremblent
    t = T(d); f = midi(n) * 2 ** (monte * t / d / 12) * (1 + .004 * np.sin(2 * np.pi * 5.8 * t + n)); return filt(sum(np.sin(2 * np.pi * np.cumsum(f * h * (1 + e)) / SR + h * n) / h for h in range(1, 14) for e in (-.0016, .0019)), 5200) * (.62 + .38 * np.sin(2 * np.pi * vit * t + n)) * .5
def cri(g, d):      # une voix dans la foule : « ouh ! », trois harmoniques larges, hauteur au hasard
    t = T(d); f = g.uniform(190, 430) * (1 + .22 * np.sin(np.pi * np.minimum(1, t / d * 1.2))) * (1 + .012 * np.sin(2 * np.pi * g.uniform(4, 7) * t)); x = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR + h) / h for h in range(1, 12)); return bords(filt(x, [420, 1500], "band"), d * .3, d * .45)
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "angoisse":
        u = T(d + .5); q = np.minimum(1, u / d)
        for n_, pn, m in ((74, -.6, 2.0), (75, .6, 3.0), (81, -.2, 2.5), (87, .3, 4.0)): pose("faux", t, cordes(n_, d + .5, m, 8 + .7 * (n_ % 4)) * (.10 + .62 * q ** 1.5), .115, pn, .5)
        for n_ in (26, 38, 39): pose("faux", t, filt(sum(np.sin(2 * np.pi * midi(n_) * h * u + h) / h ** 1.2 for h in range(1, 12)), 380) * (.5 + .5 * q) * (.8 + .2 * np.sin(2 * np.pi * .9 * u)), .30, 0, .3)
    elif y == "coeur": pose("faux", t, grave(.30, 52, 13, 60), .85); pose("faux", t + .17, grave(.24, 44, 15, 40), .58)
    elif y == "saccade": pose(B, t, tole(1500 + 170 * (i % 5), .16, 34), .075 * k, .7 * (-1) ** i, .3); pose(B, t, clic(2400, .03, 200), .10 * k, .5 * (-1) ** i, .1)
    elif y == "fixe":      # tous les yeux d'un coup : un archet qui griffe, puis le grave
        for j, n_ in enumerate((86, 87, 92, 93)): pose(B, t + .012 * j, cordes(n_, .55, -1.0, 23) * np.exp(-T(.55) * 5.5), .24 * k, -.6 + .4 * j, .5)
        pose(B, t, bruit(.4, 1500, 7000) * np.exp(-T(.4) * 14), .16 * k, 0, .4)
    elif y == "cligne": pose(B, t - .03, air(.16, .5, 500, 2600), .24, -.3 + .3 * (i % 3), .15); pose(B, t + .02, bois(230 + 40 * (i % 3), .06, 60), .20, .2, .2)
    elif y == "grince": u = T(.6); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum((190 + 90 * u / .6 + 14 * np.sin(2 * np.pi * 27 * u)) * h) / SR) / h for h in range(1, 14)), [500, 3200], "band") * (.6 + .4 * np.sin(2 * np.pi * 27 * u)), .08, .15), .17, .2, .4)
    elif y == "fouet": pose(B, t - .06, air(.34, .55, 300, 4600), .36, p, .12)
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "scratch":
        for a, l, f0, f1 in ((0, .11, 700, 2600), (.11, max(.12, d - .11), 2400, 90)): u = T(l); f = np.geomspace(f0, f1, len(u)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .6 * np.sign(np.sin(2 * np.pi * np.cumsum(f * .5) / SR)) + filt(rng.standard_normal(len(u)), [400, 5000], "band") * 1.2; pose(B, t + a, bords(x, .006, .02), .15)
    elif y == "coup": pose(B, t, coup(i), .64 + .05 * i, 0, .22)
    elif y == "pop": pose(B, t, pop(i), .34, .7 * np.sin(i * 2.4), .2)
    elif y == "spot": pose(B, t, tole(330, .5, 14), .26 * k, 0, .4); pose(B, t, grave(.35, 62, 12, 120), .60 * k, 0, .3); u = T(.45); pose(B, t + .02, filt(np.sign(np.sin(2 * np.pi * 100 * u)), [300, 2600], "band") * np.exp(-u * 8), .07 * k, .2, .2)      # le contacteur d'un projecteur
    elif y == "descend": u = T(d); pose(B, t, bords(filt(np.sin(2 * np.pi * np.cumsum(np.geomspace(1250, 120, len(u))) / SR) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 19 * u))), 3000), .02, .03), .085, 0, .15)
    elif y == "eteint": u = T(.5); pose(B, t, filt(np.sign(np.sin(2 * np.pi * 100 * u)), [300, 2600], "band") * np.exp(-u * 9) * (np.sin(2 * np.pi * 23 * u) > -.4), .09, .2, .2); pose(B, t, glisse(620, 70, .45, 5), .12, 0, .2)
    elif y == "planche": u = T(.75); f = 118 * (1 + .9 * u / .75); pose(B, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 5) * (.55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(17 + 22 * u) / SR))), .34, .1, .15); pose(B, t, bois(190, .12, 30), .36, 0, .15)      # la planche du plongeoir qui vibre
    elif y == "tombe_": pose(B, t - .15, glisse(1500, 260, .30, 3), .10, 0, .2); pose(B, t - .08, air(.30, .7, 260, 2400), .34, 0, .1)
    elif y == "canard": pose(Q, t, canard(330), .30, -.1, .15); pose(Q, t + .24, canard(300, .24), .30, .1, .15)
    elif y == "porte": pose(B, t, bois(95, .4, 12), .55, .2, .4); pose(B, t, tole(260, .5, 14), .12, .3, .4); pose(B, t + .10, air(.5, .3, 200, 1500), .24, 0, .2)
    elif y == "compte": [pose(Q, t + d * j / n_, vibra(62 + (0, 3, 7, 10)[j % 4] + 12 * (j * 2 // n_), .22), .075, .8 * np.sin(j * 1.9), .15) for n_ in (s["n"],) for j in range(n_)]
    elif y == "decompte": [pose(B, t + d * j / n_, bois(1500 * .955 ** j, .07, 50), .20, .8 * np.sin(j * 1.9), .15) for n_ in (s["n"],) for j in range(n_)]; pose(B, t, glisse(900, 110, d + .1, 2), .10, 0, .2)
    elif y == "rangee": pose(B, t, tole(300 + 38 * i, .34, 18), .13, .5 * (-1) ** i, .35); pose(B, t, grave(.18, 70 + 4 * i, 18, 90), .30); pose(Q, t, vibra((50, 53, 57, 60, 62, 65, 69, 72, 74)[i], .8), .08, .3 * (-1) ** i, .4)
    elif y == "bulle": pose(B, t, glisse(360 + 60 * i, 820 + 90 * i, .11, 9), .20, -.2 + .2 * i, .3); pose(B, t + .09, glisse(520 + 60 * i, 1100 + 90 * i, .09, 10), .13, .2, .3)
    elif y == "nuee": g = np.random.default_rng(12); [pose(B, t + d * g.random(), glisse(g.uniform(380, 900), g.uniform(1000, 1900), .08, 12), .040, g.uniform(-.9, .9), .25) for _ in range(s["n"])]
    elif y == "frisson": g = np.random.default_rng(13); [pose(B, t + d * g.random() ** 1.4, bois(g.uniform(300, 1500), .05, 60), .085 * g.uniform(.4, 1), g.uniform(-.9, .9), .2) for _ in range(70)]; pose(B, t, air(.5, .2, 500, 3800), .30, 0, .2)
    elif y == "barreau": pose(B, t, tole(150 + 9 * (i % 5), .5, 11), .16, .8 * np.sin(i * .8), .3); pose(B, t, clic(1100 + 90 * i, .04, 110), .16, .8 * np.sin(i * .8), .1)
    elif y == "tole": pose(B, t, tole(190 + 26 * (i % 3), .8, 8), .34 * k, .25, .25); pose(B, t, grave(.4, 56, 10, 110), .55 * k)
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "chute": pose(B, t, grave(.6, 58, 9, 130), .85 * k, 0, .25); pose(B, t, bois(120, .25, 18), .60 * k, 0, .2); pose(B, t + .13, bois(150, .18, 24), .32 * k, .3, .2); pose(B, t + .22, tole(900, .4, 16), .10 * k, -.3, .4)
    elif y == "poussiere": [pose(Q, t + .13 * j, verre(n_, 2.0), .026, -.6 + .3 * j, .9) for j, n_ in enumerate((93, 89, 86, 81, 77))]; pose(B, t, air(1.3, .3, 2200, 7000), .07, 0, .5)
    elif y == "eteints": g = np.random.default_rng(14); [pose(B, t + d * j / 16, bois(420 - 15 * j, .06, 60), .075, g.uniform(-.8, .8), .5) for j in range(16)]
    elif y == "larsen": u = T(.75); pose(B, t, bords((np.sin(2 * np.pi * 1180 * u) + .5 * np.sin(2 * np.pi * 2362 * u + 1) + .25 * np.sin(2 * np.pi * 3547 * u)) * np.minimum(1, (u / .22) ** 2) * np.exp(-np.maximum(0, u - .22) * 7), .01, .1), .10, 0, .5); pose(B, t, grave(.25, 90, 20, 200), .5)      # le micro siffle quand on le prend
    elif y == "onde": pose(B, t, glisse(180 + 30 * i, 60, .45, 5), .30, 0, .4); pose(B, t, air(.5, .18, 3200, 240), .20, 0, .3)
    elif y == "publie": [pose(Q, t + a, cloche(f, 1.1, 5), .12, q_, .3) for a, f, q_ in ((0, 1175, -.2), (.08, 1760, .2), (.16, 2349, 0))]
    elif y == "montee":
        u = T(d); q = u / d; x = np.stack([filt(rng.standard_normal(len(u)), [500, 7000], "band") * q ** 2.2 for _ in range(2)], 1); pose(B, t, bords(x, .05, .02), .20); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(73.4 * h * 2 ** (1.8 * q)) / SR) / h for h in (1, 2, 3, 4)), 2600) * q ** 1.4, .05, .02), .10, 0, .2)
        j = 0; a = 0
        while a < d - .05: pose(MU, t + a, claque(), .05 + .20 * (a / d) ** 1.5, .15 * (-1) ** j, .1); a += .24 * (1 - .62 * a / d); j += 1
    elif y == "perce": pose(B, t, explose(3.0), .92, 0, .2); [pose(B, t + .02 * j, tole(500 + 170 * j, .5, 12), .08, -.5 + .25 * j, .2) for j in range(5)]
    elif y == "acclame":      # la salle explose : cris et applaudissements
        g = np.random.default_rng(21); nn = len(T(d)); st = np.zeros((nn, 2))
        for _ in range(int(34 * d)): a = d * g.random() ** 1.25; x = cri(g, g.uniform(.5, 1.3)); j = int(a * SR); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1) * g.uniform(.3, 1)
        for _ in range(int(150 * d)): j = int(d * g.random() * SR); x = clic(g.uniform(900, 2300), .04, 130) * g.uniform(.2, 1); x = x[: nn - j]; w = g.uniform(0, 1); st[j:j + len(x)] += np.stack([x * (1 - w), x * w], 1) * 1.1
        pose(B, t, bords(st, .25, .3), .085, 0, .3)
    elif y == "air": pose(B, t, air(max(.5, d if d < 1 else .6), .6, 240, 4200), .42, 0, .2)
    else: raise SystemExit("bruitage inconnu : " + y)
f = bus.pop("faux"); i0, i1 = int(X["coupe"] * SR), int((X["cine"] - .01) * SR); n = i1 - i0; u = np.arange(n) / n; ph = i0 + np.cumsum((1 - u) ** 1.4); f[i0:i1] = np.stack([np.interp(ph, np.arange(N), f[:, c].copy()) for c in range(2)], 1) * (1 - u[:, None] ** 3); f[i1:] = 0; bus[MU] += f * .64      # la bande ralentit et s'arrête
# ---------- la vraie musique : ré mineur, un dessin en zigzag ----------
MIN = ((38, 45, 50, 53, 57, 62, 65, 69), (34, 41, 46, 50, 53, 58, 62, 65), (31, 38, 43, 50, 55, 58, 62, 67), (33, 40, 45, 49, 52, 57, 61, 64))      # ré mineur, si bémol, sol mineur, la
MAJ = ((34, 41, 46, 50, 53, 58, 62, 65), (36, 43, 48, 52, 55, 60, 64, 67), (38, 45, 50, 53, 57, 62, 65, 69), (41, 48, 53, 57, 60, 65, 69, 72))      # si bémol, do, ré mineur, fa : ça monte
ZIG = (1, 4, 2, 5, 3, 6, 4, 7, 5, 3, 6, 4, 7, 5, 6, 2); PAS = .120
def tourne(t0, t1, prog, g=1.0, c0=2600, c1=None, **o): synthe(t0, t1, prog, g, c0, c1, pas=PAS, vague=ZIG, **o)
choc(X["cine"], .8); nappe(X["cine"], X["pers"] - .05, [38, 45], .8, 460, .05, .12); choc(X["pers"], .9); tourne(X["pers"], X["cause"], MIN, .95, 2600, 4000); choc(X["cause"], .5)
for j, (a, b_) in enumerate((("cause", "parles"), ("parles", "postes"), ("postes", "lances"), ("lances", "cherch"))): tourne(X[a], X[b_] - (.10 if j else .02), MIN[j:], .95, 2600 + 300 * j, 3000 + 300 * j); choc(X[b_], .5)      # trois fois il renonce : le synthé se coupe juste avant
tourne(X["cherch"], X["shirt"] - .14, MIN, .85, 1800, 3000, basse=.7); choc(X["shirt"], .7); tourne(X["shirt"] + .5, X["envoie"], MIN[1:], .85, 2400, 3000, basse=.7); tourne(X["envoie"], X["moitie"], MIN[2:], .95, 2600, 3800); tourne(X["moitie"], X["vrai"], MIN[3:], .95, 3800, 5200)
nappe(X["vrai"], X["quart"] - .06, [33, 40, 45], 1.0, 520, .04, .06); choc(X["quart"], .9); tourne(X["quart"] + .36, X["rallume"], MIN, .95, 2000, 3000); nappe(X["rallume"], X["lum"] - .03, [38, 45], .9, 420, .04, .05); choc(X["lum"], .9)
tourne(X["lum"], X["pensent"], MIN[1:], 1.0, 2200, 6200); tourne(X["pensent"], X["eux"], MIN[2:], 1.0, 3400, 4600); tourne(X["eux"], X["moi"], MIN[3:], 1.0, 2400, 5200); choc(X["moi"], .7); tourne(X["moi"], X["pire"], MIN, 1.0, 4600, 5200)
nappe(X["pire"], X["peur"] - .04, [34, 41, 46], 1.0, 520, .05, .08); choc(X["peur"], .8); tourne(X["peur"], X["toi"], MIN[1:], 1.0, 3000, 4600); choc(X["toi"], .6); nappe(X["toi"], X["regardes"] - .03, [33, 40, 45, 49], .9, 800, .03, .05); choc(X["regardes"], .9); tourne(X["regardes"], X["gache"], MIN[3:], 1.0, 4200, 5200)
choc(X["gache"], .5); tourne(X["gache"], X["public"], MIN[2:], .95, 2600, 2000); tourne(X["public"], X["meme"], MIN[3:], .95, 2000, 4600); choc(X["meme"], .9); tourne(X["meme"], X["calme"] - .03, MIN[3:], 1.0, 4600, 1200)
# presque rien : il parle doucement ; une nappe qui respire, puis le synthé revient de loin
nappe(X["derniere"], X["qui"] - .1, [38, 45, 53], .55, 420, 1.0, .5); nappe(X["souviens"], X["prends"] - .15, [34, 41, 50, 53], .70, 520, 1.0, .10); tourne(X["eux2"] + .4, X["prends"] - .05, MIN[1:], .50, 900, 2300, basse=0, depart=2.2)
choc(X["prends"], .7); nappe(X["prends"], X["micro"] - .05, [33, 40, 45, 49], 1.0, 900, .04, .05); choc(X["micro"], .9); tourne(X["micro"] + .05, X["parle"], MIN, 1.0, 2600, 5200)
for j, (a, b_) in enumerate((("parle", "poste"), ("poste", "lance"), ("lance", "plante"), ("plante", "recom"))): choc(X[a], .6); tourne(X[a], X[b_] - .02, MAJ[j:], 1.05, 3600 + 500 * j, 4200 + 500 * j) if j < 3 else nappe(X[a] + .15, X[b_] - .05, [41, 48], .7, 420, .03, .08)
tourne(X["recom"], X["devant"], MAJ[2:], 1.0, 2400, 5600); choc(X["devant"], .8); tourne(X["devant"], X["jour"], MAJ[3:], 1.05, 5600, 6400); tourne(X["jour"], X["cest"], MAJ, .95, 1500, 4600, mesures=1); tourne(X["cest"], X["reussi"] - .03, MAJ[3:], 1.05, 4600, 6800)
tourne(X["reussi"] + .02, DUR - .02, MAJ, 1.15, 5600, 7000, basse=1.1, mesures=1); b = 16 * PAS
for k in range(int((DUR - X["reussi"]) / b) + 1):
    t = X["reussi"] + .04 + b * k; ac = MAJ[k % 4]
    if t < DUR - .3: nappe(t, min(DUR - .1, t + b), ac[1:6], 1.25, 3200, .04, .08); [pose(MU, t, cuivre(n_, min(b, DUR - t)), .055, pn, .4) for n_, pn in ((ac[1], 0), (ac[2], -.4), (ac[3], .4), (ac[5], 0))]

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; calme = np.zeros(N); calme[int((X["calme"] + .2) * SR):int((X["prends"] - .1) * SR)] = 1; calme = np.clip(filt(calme, 6, o=1), 0, 1); calme[:int(X["cine"] * SR)] = 1; v = traite_voix(filt(v, 95, "high", o=4), N); crie = np.tanh(2.1 * (v + .35 * filt(v, [2200, 5200], "band"))) * .60; v = v * calme * (.92 + .16 * (np.arange(N) < X["cine"] * SR)) + crie * (1 - calme)      # quand il crie : voix plus dense et plus tranchante
voix = np.stack([v, v], 1); bus["reverb"] += voix * .05; bus["reverb"][:int(X["cine"] * SR)] += voix[:int(X["cine"] * SR)] * .10; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .62 * np.clip(env / .08, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X["calme"] + .02, X["derniere"] - .1, .55), (X["reussi"] + .03, X["reussi"] + .55, .62), (X["jugent"], X["jugent"] + .6, .66), (X["pers"], X["pers"] + .6, .74), (X["lum"], X["lum"] + .55, .56), (X["moi"], X["moi"] + .5, .58), (X["peur"], X["peur"] + .5, .58), (X["regardes"], X["regardes"] + .5, .76), (X["micro"], X["micro"] + .45, .74), (X["toi"], X["toi"] + .4, .8), (X["poste"], X["poste"] + .45, .66), (X["parle"] + .02, X["parle"] + .3, .80), (X["lance"], X["lance"] + .4, .82)): vide[int(a * SR):int(b_ * SR)] = g      # la voix passe devant
bus[MU] += .35 * filt(bus[MU], 2600, "high", 1)
fond = (bus[MU] * 1.14 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high"); mix = fond + voix * 1.08
mix[-int(.03 * SR):] *= np.linspace(1, .3, int(.03 * SR))[:, None]; mix = np.tanh(mix * .88) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", bus[MU] * .5), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
