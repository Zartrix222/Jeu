"""Bande-son du film « Lâche rien ! ». Usage : python creuse_audio.py build/creuse.json build/creuse.wav
D'abord une fausse musique de vidéo « argent facile », joyeuse, coupée net comme une bande qu'on arrête ; puis le synthé qui pousse, qui tombe à chaque « t'arrêtes » ;
silence pour la phrase calme ; et tout revient quand il reprend la pelle, jusqu'à l'or."""
import json, os, sys
import soundfile as sf
from sons_neon import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "creuse"); bus = ouvre(N)
def pelle(i=0, k=1.0):      # la lame entre dans la terre : un raclement sec, un choc mat, un peu de métal
    t = T(.34); x = bruit(.34, 700, 3400) * np.exp(-t * 30) * 1.2 + bruit(.34, 140, 700) * np.exp(-t * 19) * 1.5 + grave(.34, 74 - 5 * (i % 3), 13, 90) * .9; m = tole((1220, 1130, 1310)[i % 3], .34, 26); return (x + .16 * m) * k
def terre(i=0, k=1.0):      # la pelletée retombe : petits grains
    n = len(T(.5)); x = np.zeros(n); g = np.random.default_rng(900 + i)
    for _ in range(26): a = int(g.uniform(.10, .42) * SR); l = min(n - a, int(.03 * SR)); x[a:a + l] += g.standard_normal(l) * np.exp(-np.arange(l) / SR * g.uniform(110, 260)) * g.uniform(.2, 1)
    return (filt(x, [260, 2600], "band") * 1.3 + air(.5, .35, 300, 1600) * .22) * k
def piece_(i, k=1.0): t = T(.34); f = 2350 * 2 ** ((i % 7) / 12); return sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * q) for r, a, q in ((1, 1, 13), (1.52, .6, 17), (2.31, .35, 24))) * np.minimum(1, t / .001) * k
for s in I["sons"]:
    t, y, i, d, p, k = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0), s.get("k", 1)
    if y == "pluie": u = T(d); pose(B, t, bords(bruit(d, 1800, 6500) * (.55 + .45 * np.sin(2 * np.pi * 8.5 * u) * np.sin(2 * np.pi * 1.7 * u)), .05, .02), .030)
    elif y == "piece": pose(B, t, piece_(i), .050, -.6 + .3 * s["j"], .15)
    elif y == "monte": u = T(d); pose(B, t, bords(np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, d], [330, 1320])) / SR) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 21 * u))), .03, .03), .05, 0, .2)
    elif y == "caisse": [pose(Q, t + a, cloche(f, 1.1, 5), .13, q_, .3) for a, f, q_ in ((0, 2093, -.2), (.09, 2637, .2))]; pose(B, t - .05, clic(1300, .05, 90), .30); pose(B, t, tole(620, .3, 20), .16)
    elif y == "fouet": pose(B, t - .06, air(.34, .55, 300, 4600), .36, p, .12)
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "plop": pose(B, t, glisse(420, 900, .10, 9), .22, 0, .3)
    elif y == "scratch":      # la bande qu'on arrête à la main : le son plonge en deux coups
        for a, l, f0, f1 in ((0, .11, 700, 2600), (.11, max(.12, d - .11), 2400, 90)): u = T(l); f = np.geomspace(f0, f1, len(u)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .6 * np.sign(np.sin(2 * np.pi * np.cumsum(f * .5) / SR)) + filt(rng.standard_normal(len(u)), [400, 5000], "band") * 1.2; pose(B, t + a, bords(x, .006, .02), .15)
    elif y == "coup": pose(B, t, coup(i), .64 + .05 * i, 0, .22)
    elif y == "ecroule":
        g = np.random.default_rng(31); pose(B, t, grave(.9, 46, 5, 120), .55)
        for j in range(90): a = .05 + 1.0 * g.random() ** 1.3; pose(B, t + a, tole(g.uniform(900, 2600), .22, 26), .055 * g.uniform(.4, 1), g.uniform(-.8, .8), .12)
        pose(B, t, bords(bruit(1.2, 160, 1300) * np.exp(-T(1.2) * 2.6), .03, .1), .26)
    elif y == "descend": u = T(d); pose(B, t, bords(filt(np.sin(2 * np.pi * np.cumsum(np.geomspace(1250, 120, len(u))) / SR) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 19 * u))), 3000), .02, .03), .085, 0, .15)
    elif y == "tole": pose(B, t, tole(190 + 26 * (i % 3), .8, 8), .34 * k, .25, .25); pose(B, t, grave(.4, 56, 10, 110), .55 * k)
    elif y == "brille": [pose(Q, t + .045 * j, verre(n_, 1.8), .065, -.6 + .3 * j, .7) for j, n_ in enumerate((83, 88, 90, 95, 100))]
    elif y == "pelle": pose(B, t, pelle(i, k), .50, .1 * (-1) ** i, .12)
    elif y == "terre": pose(B, t, terre(i, k), .30, -.4, .10)
    elif y == "vide": pose(B, t, grave(.9, 47 - 3 * i, 5, 60), .62, 0, .5); pose(Q, t, vibra(52 - 2 * i, 1.0), .09, 0, .6)
    elif y == "jette": pose(B, t - .08, air(.42, .4, 260, 3000), .40, -.3, .1); pose(B, t + .52, tole((168, 141, 196)[i], .8, 8), .26, -.7, .3)
    elif y == "eteint": u = T(.5); pose(B, t, filt(np.sign(np.sin(2 * np.pi * 100 * u)), [300, 2600], "band") * np.exp(-u * 9) * (np.sin(2 * np.pi * 23 * u) > -.4), .09, .2, .2); pose(B, t, glisse(620, 70, .45, 5), .12, 0, .2)
    elif y == "tic": pose(B, t, bois(900 + 130 * i, .06, 70), .22, .7 - .15 * i, .15)
    elif y == "plonge": pose(B, t, air(d + .15, .8, 200, 3400), .46, 0, .15); pose(B, t, glisse(520, 60, d + .1, 1.2), .10, 0, .2)
    elif y == "bloc": pose(B, t, bois(170 * 2 ** (min(i, 8) * 1.5 / 12), .20, 20), .44 * k, .1 * (-1) ** i, .2); pose(B, t, grave(.24, 66, 15, 70), .42 * k); pose(Q, t, vibra((52, 55, 59, 60, 64, 67, 71, 72, 76)[min(i, 8)], .7), .11 * k, .2, .4)
    elif y == "neon": u = T(.8); pose(B, t, filt(np.sign(np.sin(2 * np.pi * 100 * u)), [300, 2600], "band") * np.exp(-u * 4) * (np.sin(2 * np.pi * 21 * u) > -.6), .10, 0, .3)
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "lueur": [pose(Q, t + .10 * j, verre(n_, 2.4), .035, -.4 + .4 * j, .9) for j, n_ in enumerate((76, 83, 88))]
    elif y == "air": pose(B, t, air(max(.5, d if d < 1 else .6), .6, 240, 4200), .42, 0, .2)
    elif y == "ferme": [pose(B, t + .03 * j, bois(260 - 14 * j, .12, 34), .20, -.8 + .18 * j, .15) for j in range(9)]; pose(B, t, grave(.6, 50, 7, 110), .60)
    elif y == "fissure":
        g = np.random.default_rng(60 + i)
        for _ in range(16 + 8 * i): pose(B, t + .02 + .30 * g.random() ** 1.6, clic(g.uniform(900, 3600), .03, 180), .20 * g.uniform(.4, 1), g.uniform(-.6, .6), .1)
        pose(Q, t, verre(76 + 4 * i, 1.4), .05, 0, .6)
    elif y == "montee":
        u = T(d); q = u / d; x = np.stack([filt(rng.standard_normal(len(u)), [500, 7000], "band") * q ** 2.2 for _ in range(2)], 1); pose(B, t, bords(x, .05, .02), .20); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(82.4 * h * 2 ** (1.8 * q)) / SR) / h for h in (1, 2, 3, 4)), 2600) * q ** 1.4, .05, .02), .10, 0, .2)
        j = 0; a = 0
        while a < d - .05: pose(MU, t + a, claque(), .05 + .20 * (a / d) ** 1.5, .15 * (-1) ** j, .1); a += .25 * (1 - .62 * a / d); j += 1
    elif y == "perce": pose(B, t, explose(3.0), .92, 0, .2); pose(B, t, moteur(min(d, 1.8), 1, .04, 1.2, 5200), .22); [pose(B, t + .02 * j, tole(500 + 170 * j, .5, 12), .08, -.5 + .25 * j, .2) for j in range(5)]
    elif y == "or":
        g = np.random.default_rng(77)
        for j in range(int(d * 15)): a = d * j / int(d * 15); pose(B, t + a, piece_(int(g.integers(0, 7))), .030 * g.uniform(.4, 1), g.uniform(-.8, .8), .25)
# ---------- fausse musique « argent facile » : cordes pincées, claquements, basse qui sautille ; do majeur ----------
b = .25; k = 0; fin = X["coupe"]
while b * k < fin + .5:
    t = b * k; ac = ((48, 60, 64, 67, 72), (43, 59, 62, 67, 71), (45, 60, 64, 69, 72), (41, 60, 65, 69, 72))[(k // 4) % 4]
    for j in range(2): pose("faux", t + b / 2 * j, pince(ac[1 + (2 * k + 3 * j) % 4] + 12, .34, 5200), .30, -.35 + .7 * j, .15)
    if k % 2 == 0: [pose("faux", t, pince(n_, .42, 3400), .15, q_, .12) for n_, q_ in zip(ac[1:], (-.4, .4, -.2, .2))]; pose("faux", t, contre(ac[0] - 12, .30), .42); pose("faux", t, grave(.22, 56, 16, 120), .50)
    else: pose("faux", t, claque(), .36, .1, .15)
    pose("faux", t + b / 2, charley(), .09, .3)
    if k % 4 == 3: pose("faux", t + b / 2, vibra(ac[4] + 12, .6), .13, .3, .3)
    k += 1
f = bus.pop("faux"); i0, i1 = int(fin * SR), int((X["cru"] - .06) * SR); n = i1 - i0; u = np.arange(n) / n; ph = i0 + np.cumsum((1 - u) ** 1.4); f[i0:i1] = np.stack([np.interp(ph, np.arange(N), f[:, c].copy()) for c in range(2)], 1) * (1 - u[:, None] ** 3); f[i1:] = 0; bus[MU] += f * .46      # la bande ralentit et s'arrête
# ---------- la vraie musique : mi mineur, même synthé qui tourne, qui retombe à chaque abandon ----------
MIN = ((40, 40, 47, 52, 55, 59, 64, 66), (36, 43, 48, 52, 55, 60, 64, 67), (33, 40, 45, 52, 57, 60, 64, 69), (35, 42, 47, 51, 54, 59, 63, 66))      # mi mineur, do, la mineur, si
MAJ = ((36, 43, 48, 52, 55, 60, 64, 67), (38, 45, 50, 54, 57, 62, 66, 69), (40, 47, 52, 55, 59, 64, 67, 71), (43, 50, 55, 59, 62, 67, 71, 74))      # do, ré, mi mineur, sol : ça monte
RONDE = (1, 3, 5, 2, 4, 6, 3, 5, 7, 4, 6, 3, 5, 2, 4, 6); PAS = .125
def tourne(t0, t1, prog, g=1.0, c0=2600, c1=None, **o): synthe(t0, t1, prog, g, c0, c1, pas=PAS, vague=RONDE, **o)
nappe(X["cru"], X["gagner"] - .05, [40, 47], .7, 420, .05, .15); choc(X["gagner"], .9); tourne(X["gagner"], X["or"], MIN, .95, 2600, 3800, basse=0); choc(X["or"], .7); tourne(X["or"], X["t1"], MIN[1:], 1.0, 3200, 4200)
for j in range(3): t = X[f"t{j + 1}"]; choc(t, .6); tourne(t, X[f"a{j + 1}"] - .02, MIN[j:], 1.0, 3400, 4400)      # il recommence, il arrête : la musique tombe avec lui
nappe(X["a3"] + .15, X["zero"] - .05, [40, 47, 52, 55], .9, 700, .2, .2); tourne(X["dix"], X["zero"] - .02, MIN[3:], .9, 2200, 3200); choc(X["zero"], .9)
nappe(X["ou"], X["dixm"] + .5, [35, 42, 47], 1.0, 480, .5, .1); choc(X["dixm"] + .55, .8); tourne(X["dixm"] + .55, X["fois"], MAJ, 1.0, 3400, 4400); choc(X["fois"], .6); tourne(X["fois"], X["travail"], MAJ[1:3], 1.0, 2400, 6000, mesures=1); choc(X["travail"], .6); tourne(X["travail"], X["jamais"], MAJ[3:], 1.0, 6000, 6400)
nappe(X["jamais"], X["nulle"], [35, 42, 47, 51], 1.0, 600, .1, .2); choc(X["nulle"], .6); tourne(X["nulle"], X["tot"], MIN[1:], .95, 2600, 3600, basse=.8); tourne(X["tot"], X["mois"], MIN[3:], 1.0, 3600, 2600)
for j, (a, b_) in enumerate((("mois", "r1"), ("m2", "r2"), ("m3", "r3"))): choc(X[a], .5 + .1 * j); tourne(X[a], X[b_] - .02, MIN[(0, 1, 3)[j]:], 1.0, 3000 - 700 * j, 2600 - 700 * j)      # chaque mois un peu plus sourd
choc(X["monde"], .6); tourne(X["monde"], X["abandonne"], MIN[3:], .95, 1500, 4200); choc(X["abandonne"], .9)
# plus rien : il parle doucement ; puis le synthé revient de loin
tourne(X["reste"] + .6, X["voila"] - .05, MIN, .55, 1000, 2100, basse=0, depart=3.0); nappe(X["reste"] + .6, X["voila"] - .10, [40, 47, 52, 55], .8, 520, 1.2, .1)
choc(X["voila"], .9); tourne(X["voila"], X["e2"], MIN, 1.0, 3000, 4200); choc(X["e2"], .7); tourne(X["e2"], X["go"], MIN[2:], 1.05, 3200, 6800, mesures=1)
tourne(X["go"] + .02, DUR - .02, MAJ, 1.15, 5600, 7000, basse=1.1, mesures=1); b = 16 * PAS
for k in range(int((DUR - X["go"]) / b) + 1):
    t = X["go"] + .04 + b * k; ac = MAJ[k % 4]
    if t < DUR - .3: nappe(t, min(DUR - .1, t + b), ac[1:6], 1.25, 3200, .04, .08); [pose(MU, t, cuivre(n_, min(b, DUR - t)), .055, pn, .4) for n_, pn in ((ac[1], 0), (ac[2], -.4), (ac[3], .4), (ac[5], 0))]

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; calme = np.zeros(N); calme[:int((X["coupe"] + .05) * SR)] = 1; calme[int((X["calme"] + .2) * SR):int((X["voila"] - .1) * SR)] = 1; calme = np.clip(filt(calme, 6, o=1), 0, 1); calme[:int(X["coupe"] * SR)] = 1; v = traite_voix(filt(v, 95, "high", o=4), N); crie = np.tanh(2.1 * (v + .35 * filt(v, [2200, 5200], "band"))) * .60; v = v * calme * (.92 + .22 * (np.arange(N) < X["coupe"] * SR)) + crie * (1 - calme)      # quand il crie : voix plus dense et plus tranchante
voix = np.stack([v, v], 1); bus["reverb"] += voix * .05; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .62 * np.clip(env / .08, 0, 1))[:, None]; vide = np.ones(N)
for a, b_, g in ((X["cru"] - .06, X["cru"] - .01, 0), (X["calme"] + .02, X["reste"] - .1, .55), (X["travail"] - .12, X["travail"] + .42, .68), (X["lache"] - .10, X["go"] - .02, .66), (X["go"] + .03, X["go"] + .72, .56)): vide[int(a * SR):int(b_ * SR)] = g      # la voix passe devant
bus[MU] += .35 * filt(bus[MU], 2600, "high", 1)
fond = (bus[MU] * 1.14 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); fond = filt(fond, 26, "high"); mix = fond + voix * 1.08
mix[-int(.03 * SR):] *= np.linspace(1, .3, int(.03 * SR))[:, None]; mix = np.tanh(mix * .88) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", bus[MU] * .5), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
