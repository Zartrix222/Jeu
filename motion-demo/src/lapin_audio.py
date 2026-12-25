"""Bande-son du film « lapin ». Usage : python lapin_audio.py build/lapin.json build/lapin.wav
Valse de magicien en mi mineur : contrebasse, cordes pincées, célesta. Aucun bruit ne signale le départ du lapin."""
import json, os, sys
import soundfile as sf
from synthe import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]; B = "bruit"
A = os.path.join(os.path.dirname(__file__), "..", "assets", "lapin"); bus = {k: np.zeros((N, 2)) for k in ("musique", "bruit", "motif", "reverb")}
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]; p = (np.clip(pan, -1, 1) + 1) * np.pi / 4; st = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.414 * g; bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
def carte(f=2600): t = T(.09); return filt(rng.standard_normal(len(t)), [f * .6, f * 1.9], "band") * (np.exp(-t * 55) * .5 + np.exp(-np.abs(t - .030) * 520) * 1.2) + .3 * clic(520, .09, 90)            # carte qu'on retourne : souffle puis claquement
def celesta(n, d=1.5): t = T(d); f = midi(n); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.4) + .30 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 11) + .12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 34)) * np.minimum(1, t / .002) * np.minimum(1, (d - t) / .1)
def tremolo(n, d, f0=.3, f1=1.0): t = T(d); f = midi(n); x = sum(np.sin(2 * np.pi * f * h * t * (1 + .0015 * k) + h + k) / h ** 1.3 for h in range(1, 8) for k in (-1, 1)); return filt(x, 2600) * (.62 + .38 * np.sin(2 * np.pi * 13 * t)) * np.linspace(f0, f1, len(t)) * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .06)
def roulement(d): t = T(d); x = np.zeros(len(t)); h = np.arange(0, d - .05, 1 / 26); [x.__setitem__(slice(int(a * SR), min(len(x), int(a * SR) + int(.09 * SR))), x[int(a * SR): int(a * SR) + int(.09 * SR)] + (filt(rng.standard_normal(int(.09 * SR)), [260, 5200], "band") * np.exp(-T(.09) * 44))[: len(x[int(a * SR): int(a * SR) + int(.09 * SR)])] * (.25 + .75 * a / d)) for a in h]; return x
def coeur(g=1.0): x = np.zeros(int(.42 * SR)); a = grave(.2, 52, 22, 55); x[:len(a)] += a; b = grave(.2, 46, 24, 40) * .7; i = int(.17 * SR); x[i:i + len(b)] += b; return x * g
def pouf(d=.7): t = T(d); return filt(rng.standard_normal(len(t)), [180, 2400], "band") * np.exp(-t * 8) * np.minimum(1, t / .006) + .8 * grave(d, 58, 9, 70)
def pluie(t0, notes, pas, g, rev=.9, inst=celesta): [pose("motif", t0 + pas * k, inst(n), g * (1 - .02 * k), -.6 + 1.2 * k / max(1, len(notes) - 1), rev) for k, n in enumerate(notes)]
GAMME = (76, 79, 81, 83, 86, 88)                                                               # mi sol la si ré mi
for s in I["sons"]:
    t, y, i = s["t"], s["type"], s.get("i", 0); p = (i % 3 - 1) * .5
    if y == "debut": pluie(t, (64, 71, 76, 79, 83), .05, .10)
    elif y == "boule": pluie(t, (83, 86, 90, 95, 98), .085, .055, 1.2, lambda n: verre(n, 2.0)); pose(B, t, air(1.2, .5, 600, 5200), .05, .5, .5)
    elif y == "tic": pose(B, t, clic(1400 + 250 * (i == 2), .05, 90), .26, 0, .3); [pose(B, t + dt, coeur(), .40) for dt in (.02, .45)]
    elif y == "carte": pose(B, t, carte(2300 + 160 * i), .30, p, .15)
    elif y == "range": pose(B, t, carte(1900 + 120 * i), .17, p, .12)
    elif y == "melange": d = s["d"]; [pose(B, t + d * q, air(d * .36, .55, 260, 2900), .17, pn, .15) for q, pn in ((.02, -.5), (.30, .5), (.62, -.3))]; [pose(B, t + d * k / 24, carte(2000 + 60 * k), .07 + .05 * k / 24, .7 * np.sin(k * 1.9), .1) for k in range(24)]
    elif y == "sort": pose(B, t, air(.5, .6, 300, 3800), .22, 0, .2); pose("motif", t + .1, verre(83, 1.4), .10, 0, .8)
    elif y == "pouf": g = .55 if s.get("petit") else 1; pose(B, t, pouf(), .46 * g, 0, .35); pluie(t + .03, (95, 91, 88, 86, 83, 79, 76), .045, .085 * g)
    elif y == "roulement": pose(B, t, roulement(s["d"]), .30, 0, .2)
    elif y == "revele": pose(B, t, carte(2500 + 120 * i), .32, p, .15); pose("motif", t, celesta(GAMME[i]), .15, p, .7)
    elif y == "disparu": pose(B, t, grave(1.0, 44, 5, 80), .55, 0, .3); [pose("motif", t, vibra(n, 1.8), .07, .3 * (k - 1), .9) for k, n in enumerate((64, 67, 71, 78))]
    elif y == "fenetre": pose(B, t, air(.62, .55, 180, 3000), .22, 0, .2); pose(B, t + .44, grave(.4, 52, 12, 60), .22, 0, .1)
    elif y == "different": pose("motif", t, pince(GAMME[i] - 12, .6, 3200), .19, p, .4); pose(B, t, bois(420 + 60 * i, .09, 50), .22, p, .2)
    elif y == "focus": pose(B, t, air(.6, .7, 220, 1800), .20, 0, .3); pose(B, t + .3, grave(.6, 46, 8, 60), .36, 0, .2)
    elif y == "avis": pose(B, t, glisse(300 + 80 * i, 420 + 80 * i, .14, 12), .17, -.5 + .5 * i, .3); pose(B, t, bois(520, .07, 60), .14, -.5 + .5 * i)
    elif y == "annee": pose(B, t, grave(.4, 60, 12, 80), .42, 0, .2); pose(B, t, bois(330 + 120 * s.get("haut", 0), .14, 32), .28, 0, .3); [pose("motif", t, pince(n + 5 * s.get("haut", 0), .9, 3000), .10, 0, .6) for n in (64, 71, 76)]
    elif y == "zoom": pose(B, t, air(.75, .75, 200, 3200), .22, 0, .3); pose(B, t + .6, grave(.7, 44, 7, 80), .40, 0, .3)
    elif y == "spectre": pose("motif", t, tremolo(76, 1.0, .2, .8), .05, -.3, 1.0); pose("motif", t, verre(88, 2.0), .10, -.3, 1.0)
    elif y == "parti": pluie(t, (91, 88, 84, 79, 76), .07, .075)
    elif y == "cran": pose(B, t, clic(900 + 80 * i, .03, 150), .16, -.4 + .1 * i, .15)
    elif y == "retour": pose(B, t, air(.95, .7, 250, 4600), .22, 0, .3); pluie(t + .05, (64, 67, 71, 76, 79, 83, 88), .10, .08)
    elif y == "pop": pose(B, t, glisse(240, 760, .13, 9), .30, -.5, .35); pose(B, t + .02, bois(700, .07, 60), .20, -.5, .3)

# ---------- musique ----------
ACC = [(40, (59, 64, 67)), (45, (60, 64, 69)), (47, (59, 63, 69)), (40, (59, 64, 67)), (36, (60, 64, 67)), (45, (60, 64, 69)), (42, (60, 64, 69)), (47, (57, 63, 66))]; CHANT = [(76, 79, 83), (81, 79, 76), (75, 78, 81), (79, 76, 71), (72, 76, 79), (84, 81, 76), (78, 81, 84), (83, 81, 75)]
def valse(t0, t1, bpm0, bpm1=None, niveau=lambda t: 1.0, m0=0):
    """niveau 0 : basse et cordes pincées ; 1 : célesta ; 2 : grosse caisse et balais"""
    t, k = t0, 0; bpm1 = bpm1 or bpm0
    while t < t1 - .08:
        b = 60 / (bpm0 + (bpm1 - bpm0) * (t - t0) / max(.1, t1 - t0)); v = niveau(t); m = (m0 + k // 3) % 8; q = k % 3; basse, acc = ACC[m]
        if q == 0: pose("musique", t, contre(basse, min(b * 1.6, t1 - t + .05)), .22, 0, .1)
        else: [pose("musique", t, pince(n, .32, 2100), .060, -.35 + .35 * j, .35) for j, n in enumerate(acc)]
        if v >= 1 and (q == 0 or (m % 2 == 0) or q == 2): pose("musique", t, celesta(CHANT[m][q] + (12 if m == 5 else 0), .9), .075, .3, .6)
        if v >= 2: pose("musique", t, grave(.24, 50, 17, 75), .30) if q == 0 else pose("musique", t, charley(.09, 42), .045, -.3)
        t += b; k += 1
    return (m0 + (k + 2) // 3) % 8
def nappe(t0, d, notes, g, coupe, att=.8, rel=.8):
    if d < .3: return
    t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose("musique", t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.6 for h in range(1, 6)) * env, coupe) * g, .045, pn, .45)
m = valse(0, X["retient"], 138, 138, lambda t: 0 if t < X["choix"] else 1); nappe(X["retient"], X["melange"] - X["retient"] - .3, [40, 47, 52, 59], .55, 420, .5, .4)
valse(X["melange"], X["retire"], 168, 236, lambda t: 1 if t < X["melange"] + .9 else 2, m); nappe(X["retire"], X["pouf"] - X["retire"], [47, 54, 57, 63], .6, 900, .15, .1)
pose("musique", X["melange"] + 1.2, tremolo(71, X["retire"] - X["melange"] - 1.2), .030, .5, .5); nappe(X["pouf"] + .5, X["revele"] - X["pouf"] - .9, [40, 47], .5, 300, .2, .2)
valse(X["revele"] + .1, X["disparu"] - .25, 126, 126, lambda t: 0, 4); nappe(X["disparu"], X["secret"] - X["disparu"] - .1, [40, 52, 59, 66], .6, 700, .2, .5); nappe(X["secret"], X["compare"] - X["secret"] - .1, [47, 54, 57, 63], .6, 700, .2, .3)
m = valse(X["compare"], X["cerveau"] - .15, 144, 144, lambda t: 1 if t < X["change"] else 2); nappe(X["cerveau"], X["affiche"] - X["cerveau"] - .1, [36, 52, 55, 59, 64], .75, 850, .3, .4); valse(X["affiche"] + .1, X["second"] - .15, 160, 160, lambda t: 2, 0)
nappe(X["second"], X["lapin"] - X["second"] - .1, [40, 47, 54, 58], .75, 480, .3, .3); nappe(X["lapin"], X["parti"] - X["lapin"], [45, 52, 60, 64], .7, 800, .4, .4); nappe(X["parti"], X["retour"] - X["parti"] - .1, [47, 54, 57, 63, 69], .75, 900, .3, .3); valse(X["retour"] + .05, DUR - .15, 138, 138, lambda t: 1, 6)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; v = traite_voix(v, N); voix = np.stack([v, v], 1); bus["reverb"] += voix * .035
rev = piece(bus["reverb"], N, 1.7, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .55 * np.clip(env / .07, 0, 1))[:, None]
fond = bus["musique"] * 1.0 * duck + (bus["bruit"] * .74 + bus["motif"] * .85) * (.42 + .58 * duck) + rev * .45 * (.35 + .65 * duck); mix = fond + voix
mix[-int(.06 * SR):] *= np.linspace(1, 0, int(.06 * SR))[:, None]; mix = np.tanh(mix * 1.12) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
