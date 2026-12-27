"""Bande-son du film « demain ». Usage : python demain_audio.py build/demain.json build/demain.wav
Une course poursuivie par une horloge : le tic-tac bat chaque seconde de la minute annoncée, la basse gronde dessous et monte d'un demi-ton à chaque excuse.
Tout s'arrête pour la phrase calme, puis repart, plus serré, jusqu'à « Trois ! »."""
import json, os, sys
import soundfile as sf
from synthe import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]; B, Q = "bruit", "motif"
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "demain"); bus = {k: np.zeros((N, 2)) for k in ("musique", "bruit", "motif", "reverb")}
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]; p = (np.clip(pan, -1, 1) + 1) * np.pi / 4; st = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.414 * g; bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
def bruit(d, f0, f1): return filt(rng.standard_normal(len(T(d))), [f0, f1], "band")
def cloche(f, d=.5, k=9): t = T(d); return sum(np.sin(2 * np.pi * f * r * t + r) * a * np.exp(-t * k * q) for r, a, q in ((1, 1, 1), (1.51, .6, 1.3), (2.42, .5, 1.6), (3.58, .3, 2.2))) * np.minimum(1, t / .001)
def sonne(d):                                                                  # deux timbres frappés dix-sept fois par seconde
    x = np.zeros(int((d + .6) * SR))
    for k in range(int(d * 34)): c = cloche(2150 if k % 2 else 1820, .35, 16) * (.8 + .2 * rng.random()); i = int(k / 34 * SR); x[i:i + len(c)] += c
    return x * np.minimum(1, np.arange(len(x)) / SR / .02)
def impact(i): t = T(1.1); return grave(1.1, 46 - 3 * i, 5, 130) * (.8 + .15 * i) + np.pad(claque(), (0, len(t) - len(claque()))) * .45 + bruit(1.1, 120, 1400) * np.exp(-t * 16) * .5
def fouet(d=.26, f0=500, f1=4200): return air(d, .72, f0, f1)
def froisse(d): t = T(d); return bruit(d, 900, 7000) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 13 * t + 3 * np.sin(9 * t))) ** 3) * np.sin(np.pi * t / d) ** .7
def eclats():                                                                  # du verre qui casse
    x = np.zeros(int(1.6 * SR)); t = T(.2); x[:len(t)] += bruit(.2, 2200, 12000) * np.exp(-t * 26) * 1.5
    for k in range(46): f = rng.uniform(2400, 9500); d = rng.uniform(.08, .35); c = np.sin(2 * np.pi * f * T(d)) * np.exp(-T(d) * rng.uniform(14, 40)) * rng.uniform(.05, .3); i = int(min(1.2, rng.exponential(.22)) * SR); x[i:i + len(c)] += c[: len(x) - i]
    return x
for s in I["sons"]:
    t, y, i = s["t"], s["type"], s.get("i", 0); d = s.get("d", 1); n = s.get("n", 1); p = (i % 3 - 1) * .4
    if y == "tic": u = s["i"]; fort = 1 + .9 * (u <= 10) + .5 * (u <= 5); [pose(B, t + dt, bois(f, .05, 90), g * fort, (-.35 if u % 2 else .35), .12) for dt, f, g in ((0, 1900 if u % 2 else 1500, .10),) + (((.5, 1700, .08),) if u <= 10 else ())]
    elif y == "doigt": pose(B, t, fouet(.18, 300, 2600), .30); pose(B, t + .10, impact(i), .62, 0, .15)
    elif y == "message": [pose(B, t + .09 * k, glisse(f, f * 1.05, .16, 16), .20, -.4, .3) for k, f in enumerate((880, 1320))]
    elif y == "impact": pose(B, t, impact(i), .62 + .06 * i, 0, .22)
    elif y == "sonnerie": pose(B, t, sonne(d), .040 if t > X["encore"] else .075, 0, .12)
    elif y == "minute": pose(B, t, bois(520, .2, 22), .40, 0, .3); [pose(Q, t + .02, cloche(f, 1.4, 3), .06, pn, .5) for f, pn in ((659, -.3), (988, .3))]
    elif y == "vole": pose(B, t, air(.5, .5, 400, 3800), .22, .4)
    elif y == "fouet": pose(B, t, fouet(), .30, -.4, .1)
    elif y == "volet": pose(B, t - .04, air(.36, .5, 300, 5200), .34, -.4 * i, .1); pose(B, t + .20, grave(.35, 62, 14, 70), .40)
    elif y == "ronfle": u = T(d); pose(B, t, filt(np.sign(np.sin(2 * np.pi * 62 * u)) * (.5 + .5 * np.sin(2 * np.pi * 24 * u)), [90, 700], "band") * np.sin(np.pi * u / d), .16, -.5, .2)
    elif y == "couette": pose(B, t, froisse(.6), .30, .2, .15); pose(B, t, air(.55, .4, 200, 3200), .42, .4)
    elif y == "neon": u = T(.9); pose(B, t, filt(np.sign(np.sin(2 * np.pi * 100 * u)), [300, 2600], "band") * np.exp(-u * 4) * (np.sin(2 * np.pi * 21 * u) > -.6), .07, -.3, .3); [pose(Q, t + .02, verre(n_, 1.6), .055, -.3, .5) for n_ in (74, 80)]
    elif y == "glisse": pose(B, t, air(.45, .6, 200, 2400), .30, .4); pose(B, t + .34, bois(240, .2, 22), .34, .4, .2)
    elif y == "compteur": [pose(B, t + d * (k / 26) ** 1.7, clic(1300 + 40 * k, .03, 160), .15, .4) for k in range(26)]
    elif y == "barre": pose(B, t, glisse(300, 620 + 90 * i, .32, 5), .10, .4, .15)
    elif y == "erreur": [pose(B, t + .15 * k, filt(np.sign(np.sin(2 * np.pi * 146 * T(.13))), 1500) * np.minimum(1, (.13 - T(.13)) / .02), .17, .4, .15) for k in range(2)]
    elif y == "page": pose(B, t, froisse(.18), .30, -.2); pose(B, t + .06, bois(420, .12, 34), .34, -.2, .2)
    elif y == "pages": [pose(B, t + d * k / n, clic(900 + 14 * k, .03, 150), .17, -.8 + 1.6 * (k % 13) / 12, .1) for k in range(n)]
    elif y == "croix": [pose(B, t + d * k / n, filt(rng.standard_normal(int(.05 * SR)), [1400, 5200], "band") * np.exp(-T(.05) * 60), .24, -.8 + 1.6 * (k % 13) / 12) for k in range(n)]
    elif y == "vent": u = T(d); pose(B, t, bruit(d, 240, 900) * (.6 + .4 * np.sin(2 * np.pi * .7 * u)) * np.sin(np.pi * u / d), .10, 0, .4)
    elif y == "panne": u = T(.5); pose(B, t, filt(np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, .5], [330, 90])) / SR)), 1800) * np.exp(-u * 4), .15, .6, .3)
    elif y == "depart": pose(B, t, air(.5, .4, 200, 3600), .34); pose(B, t + .05, glisse(220, 760, .3, 4), .16, 0, .2)
    elif y == "pas": pose(B, t, grave(.16, 90, 24, 80), .42, .3 * (-1) ** i); pose(B, t, bois(330 if i % 2 else 280, .07, 60), .22, .3 * (-1) ** i)
    elif y == "bus": u = T(1.7); f = np.interp(u, [0, .7, 1.7], [70, 118, 104]); pose(B, t, filt(sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in (1, 2, 3, 5)), 900) * np.minimum(1, u / .4) * np.minimum(1, (1.7 - u) / .5), .20, -.5, .1)
    elif y == "klaxon": [pose(B, t + dt, filt(sum(np.sign(np.sin(2 * np.pi * f * T(du))) for f in (370, 466)), [300, 2600], "band") * np.minimum(1, T(du) / .01) * np.minimum(1, (du - T(du)) / .03), .10, -.5, .25) for dt, du in ((0, .12), (.18, .30))]
    elif y == "roulement": [pose(B, t + d * k / int(d * 19), claque(), (.035 + .085 * (k / (d * 19)) ** 1.6) * rng.uniform(.8, 1.1), .15 * (-1) ** k, .15) for k in range(int(d * 19))]
    elif y == "rideau": pose(B, t, froisse(.6) + .8 * air(.6, .5, 300, 2600), .38, 0, .25); pose(B, t, cloche(520, 1.4, 4), .20, 0, .5); pose(B, t, claque(), .30, 0, .3)
    elif y == "tada": [pose(Q, t + .13 * k, filt(sum(np.sign(np.sin(2 * np.pi * midi(n_) * T(du))) for n_ in ac), 2200) * np.exp(-T(du) * 3) * np.minimum(1, T(du) / .01) * np.minimum(1, (du - T(du)) / .05), .050, 0, .4) for k, (ac, du) in enumerate((((60, 64, 67), .11), ((61, 64, 68, 73), .8)))]      # la fanfare tombe sur une fausse note
    elif y == "arrache": pose(B, t, froisse(.32), .50, .3); pose(B, t + .1, glisse(700, 160, .8, 2.4), .11, .3, .4)
    elif y == "calme": pose(B, t - .05, air(.8, .15, 3000, 160), .26, 0, .5)
    elif y == "capable": [pose(Q, t + .07 * k, verre(n_, 2.6), .075, -.4 + .27 * k, .8) for k, n_ in enumerate((69, 73, 76, 81))]
    elif y == "reprise": pose(B, t, impact(1), .62, 0, .2)
    elif y == "chrono": pose(B, t, clic(1800, .05, 80), .34, -.4, .2); [pose(B, t + .10 + .05 * k, clic(1100 + 70 * k, .03, 150), .13, -.4) for k in range(9)]
    elif y == "pile": [pose(B, t + .035 * k + .004 * k * k, cloche(1250 + 130 * ((k * 7) % 9), .22, 26), .15 / (1 + .1 * k), -.4, .2) for k in range(12)]; pose(B, t, grave(.4, 70, 12, 90), .40, -.4)
    elif y == "raye": pose(B, t, bruit(.12, 900, 5200) * np.sin(np.pi * T(.12) / .12), .42, -.4)
    elif y == "assiette": [pose(B, t + dt, cloche(1480, .6, 9), g, -.4, .3) for dt, g in ((0, .26), (.16, .11), (.27, .06), (.34, .035))]
    elif y == "fonte": pose(B, t, grave(.8, 40, 6, 150), .66, -.4, .2); pose(B, t, cloche(310, .7, 8), .24, -.4, .3); pose(B, t + .17, cloche(330, .4, 12), .10, -.4, .2)
    elif y == "baskets": pose(B, t, bois(210, .16, 28), .44, -.4, .15); pose(B, t + .08, bois(250, .14, 32), .30, -.3, .15); [pose(Q, t + .10 + .07 * k, vibra(n_, .8), .085, -.2, .4) for k, n_ in enumerate((69, 74, 78))]
    elif y == "elan": pose(B, t, air(.16, .9, 200, 2600), .50)
    elif y == "vitre": pose(B, t, impact(2), .72, 0, .2); pose(B, t, eclats(), .26, 0, .35)
    elif y == "chute": pose(B, t, air(.58, .7, 2400, 160), .34); pose(B, t, glisse(900, 120, .5, 1.5), .08, 0, .2)
    elif y == "noir": pose(B, t, grave(1.2, 42, 4.5, 90), .85, 0, .45); pose(B, t, bois(150, .3, 14), .50, 0, .4); pose(B, t + .13, bois(170, .2, 22), .20, 0, .4)
    elif y == "fin1": [pose(B, t + dt, bois(1500, .05, 90), .13, -.3, .4) for dt in (0,)]
    elif y == "fin2": pose(Q, t, piano(45, 2.4), .22, 0, .5); [pose(Q, t + .02, piano(n_, 2.4), .13, 0, .6) for n_ in (57, 61, 64, 69)]
# ---------- musique : basse grondante, batterie, cordes piquées ----------
def basse(n, d): t = T(d); f = midi(n); x = sum(np.sin(2 * np.pi * f * h * t) / h ** .9 for h in range(1, 12)); return filt(np.tanh(1.8 * x), 620) * np.exp(-t * 5) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .02)
def pique(n, d=.16): t = T(d); f = midi(n); x = sum(np.sin(2 * np.pi * f * (1 + de) * h * t + h) / h for h in range(1, 10) for de in (-.003, .003)); return filt(x, 3400) * np.exp(-t * 15) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03)
def caisse(): t = T(.22); return bruit(.22, 1000, 7500) * np.exp(-t * 20) + np.sin(2 * np.pi * 195 * t) * np.exp(-t * 26) * .8
MOTIF = (0, 0, 12, 0, 3, 0, 7, 6); ACC = (12, 15, 12, 18, 12, 15, 19, 18)
def poursuite(t0, t1, ton, niv, bpm=142, g=1.0):
    """niv 0 : basse seule ; 1 : + caisse claire ; 2 : + cordes piquées ; 3 : tout, en doubles croches"""
    if t1 - t0 < .5: return
    n = max(4, round((t1 - t0) * bpm / 60)); b = (t1 - t0) / n
    for k in range(n * 2):
        t = t0 + b * k / 2; q = k % 8; pose("musique", t, basse(ton + MOTIF[q], b * .46), (.17 if q in (0, 3, 6) else .125) * g)
        if q % 2 == 0: pose("musique", t, grave(.22, 52, 17, 110), (.52 if q % 4 == 0 else .20) * g)
        if niv >= 1 and q % 4 == 2: pose("musique", t, caisse(), .19 * g, 0, .15)
        if niv >= 1: pose("musique", t, charley(.04, 110), (.05 if q % 2 else .03) * g, .3)
        if niv >= 2: pose("musique", t, pique(ton + 24 + ACC[q]), .040 * g, -.35, .25); pose("musique", t, pique(ton + 12 + ACC[q]), .034 * g, .35, .2)
        if niv >= 3: pose("musique", t + b / 4, pique(ton + 24 + ACC[(q + 3) % 8]), .028 * g, .1, .2); pose("musique", t + b / 4, charley(.03, 140), .03 * g, -.3)
def nappe(t0, t1, notes, g, coupe, att=.6, rel=.5):
    d = t1 - t0; t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose("musique", t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.5 for h in range(1, 7)) * env, coupe) * g, .045, pn, .45)
poursuite(.45, X["demain"] - .08, 33, 0, 126, .9); poursuite(X["demain"], X["minute"] + .1, 33, 2, 142); poursuite(X["vire"], X["lit"], 33, 2, 142)
poursuite(X["lit"], X["tire"], 33, 0, 118, .7); poursuite(X["tire"], X["tel"], 33, 1, 142); poursuite(X["tel"], X["lundi"], 34, 2, 142); poursuite(X["lundi"], X["bus"], 35, 2, 146)
nappe(X["bus"] + .1, X["court"], [36, 43, 48, 51], .85, 500, .5, .2); poursuite(X["jamais"], X["court"], 36, 0, 132, .8); poursuite(X["court"], X["rideau"], 36, 3, 152); nappe(X["rideau"], X["ouvre"], [37, 44, 49, 52], .8, 420, .4, .1); poursuite(X["ouvre"] + .9, X["calme"] - .05, 37, 1, 140, .8)
nappe(X["calme"] + .2, X["ecoute"] - .05, [45, 52, 57, 61, 64], .95, 620, .8, .15)
for k, t in enumerate(np.arange(X["calme"] + .5, X["ecoute"] - .4, .72)): pose("musique", t, piano((69, 73, 76, 73, 81, 76, 73, 69)[k % 8], 2.4, .7), .10, .2 * np.sin(k), .7)
for t in np.arange(X["calme"] + .5, X["ecoute"] - .5, 1.0): [pose("musique", t + dt, grave(.3, 48, 14, 40), g) for dt, g in ((0, .34), (.20, .22))]      # un cœur qui bat
poursuite(X["ecoute"], X["compte"], 38, 2, 142); poursuite(X["compte"], X["un"], 39, 0, 146, .9)
for a, b, n in ((X["un"], X["deuxc"], 39), (X["deuxc"], X["encore"], 40)): u = b - a; nappe(a + .25, b - .02, [n, n + 6, n + 12, n + 13], .9, 900, u * .8, .05); [pose("musique", a + .3 + (u - .35) * (k / 14) ** .8, caisse(), .05 + .010 * k, 0, .1) for k in range(14)]
poursuite(X["encore"], X["trois"] - .16, 41, 3, 160, 1.05); poursuite(X["trois"] + .12, X["dehors"] + .42, 33, 1, 150, .55)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; calme = np.zeros(N); a, b = int((X["calme"] + .2) * SR), int((X["ecoute"] - .1) * SR); calme[a:b] = 1; calme = np.clip(filt(calme, 6, o=1), 0, 1); v = traite_voix(filt(v, 95, "high", o=4), N); crie = np.tanh(2.1 * (v + .35 * filt(v, [2200, 5200], "band"))) * .60; v = v * calme * .92 + crie * (1 - calme)      # quand il crie : voix plus dense et plus tranchante
voix = np.stack([v, v], 1); bus["reverb"] += voix * .05; rev = piece(bus["reverb"], N, 1.4, 4.6); env = filt(np.abs(v), 5, o=1); duck = (1 - .55 * np.clip(env / .08, 0, 1))[:, None]
fond = bus["musique"] * .80 * duck + (bus["bruit"] * .72 + bus["motif"] * .85) * (.45 + .55 * duck) + rev * .40 * (.35 + .65 * duck); mix = fond + voix * 1.08
mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]; mix = np.tanh(mix * 1.10) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
