"""Bande-son du film « domino ». Usage : python domino_audio.py build/domino.json build/domino.wav
Chaque case cochée joue la note suivante de la gamme de fa : à la fin il manque la dernière, comme la dernière case. Le rythme démarre avec la manivelle."""
import json, os, sys
import soundfile as sf
from synthe import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]
A = os.path.join(os.path.dirname(__file__), "..", "assets", "domino")
bus = {k: np.zeros((N, 2)) for k in ("musique", "bruit", "motif", "reverb")}
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]; p = (np.clip(pan, -1, 1) + 1) * np.pi / 4; st = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.414 * g
    bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
def bois(f, d=.12, k=38): t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t * 60)) * np.exp(-t * k) + filt(rng.standard_normal(len(t)), [1200, 5200], "band") * np.exp(-t * 260) * .5      # domino qui claque
def glisse(f0, f1, d, k=7): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, d], [f0, f1])) / SR) * np.exp(-u * k) * np.minimum(1, u / .004) * np.minimum(1, (d - u) / .02)
GAMME = (77, 79, 81, 82, 84, 86, 88); B = "bruit"                                            # fa sol la si♭ do ré mi ... et le fa qui manque
for s in I["sons"]:
    t, y, i = s["t"], s["type"], s.get("i", 0); p = (i % 3 - 1) * .4
    if y == "case": n = GAMME[i - 2]; pose("motif", t, verre(n, 1.9), .20, .45, .7); pose("motif", t, verre(n - 12, 1.6), .09, .45, .4); pose(B, t - .02, clic(1500, .03), .16, .45)
    elif y == "defile": pose(B, t, clic(780 + 90 * (i % 4), .025), .11, p, .15)
    elif y == "verrou": pose(B, t, clic(2100, .05, 90), .28, .2, .3); pose(B, t + .05, grave(.25, 90, 20, 50), .34, .1, .2)
    elif y == "fenetre": pose(B, t, air(.62, .55, 180, 3000), .24, 0, .2); pose(B, t + .44, grave(.4, 52, 12, 60), .22, 0, .1)
    elif y == "charge": pose(B, t + .55, glisse(290, 340, .2, 12), .11, .4, .3); pose(B, t + .95, glisse(300, 215, .24, 10), .10, .4, .3)
    elif y == "vide": pose(B, t, glisse(300, 92, .75, 3.2), .15, .4, .4)
    elif y == "manivelle":                                                                    # cliquet qui suit la vitesse réelle de la manivelle
        d = np.arange(0, s["d"], .002); tr = 1.5 * (d - .4 * (1 - np.exp(-d / .4))); c = np.floor(tr * 6); [pose(B, t + d[j], clic(1150 + 160 * (int(c[j]) % 2), .03, 160), .12 * (1 - .55 * min(1, d[j] / 5)), .35, .1) for j in np.where(np.diff(c) > 0)[0]]
    elif y == "allume": pose(B, t, filt(np.sign(np.sin(2 * np.pi * 100 * T(.45))), 900) * np.exp(-T(.45) * 5) * (np.sin(2 * np.pi * 7.3 * T(.45)) > -.3), .05, .3, .2); [pose("motif", t + .05 * k, verre(n, 2.2), .11, .1 + .12 * k, .9) for k, n in enumerate((65, 69, 72, 77))]
    elif y == "eclat": [pose("motif", t + .055 * k, verre(n, 2.4), .10, -.3 + .2 * k, 1.0) for k, n in enumerate((72, 77, 81, 84))]
    elif y == "saut": pose(B, t, glisse(300 + 40 * i, 560 + 60 * i, .16, 12), .13, -.3 if i < 3 else .4, .3); pose(B, t + .3, bois(620, .08, 60), .12, -.2 if i < 3 else .4, .3)
    elif y == "pose": pose(B, t, bois(430 + 90 * i, .16, 30), .34, (i - 1) * .5, .3); pose(B, t, grave(.25, 75, 18, 60), .30, (i - 1) * .4)
    elif y == "chapitre": n = s["n"]; pose(B, t, grave(.6, 50, 9, 80), .5, 0, .2); pose("motif", t, pince(65 + (0, 4, 7)[n], .9, 3600), .2, 0, .7); pose("motif", t + .09, pince(77 + (0, 4, 7)[n], .9, 4200), .16, 0, .7)
    elif y == "elan": pose(B, t, glisse(420, 640, .32, 4), .07, -.3, .4)
    elif y == "domino": q = i / 8; pose(B, t, bois(980 * .80 ** i, .10 + .16 * q, 42 - 26 * q), .30 + .10 * q, -.4 + .1 * i, .2 + .3 * q); pose(B, t, grave(.3 + .6 * q, 95 - 6 * i, 20 - 1.6 * i, 60), .16 + .62 * q ** 1.5, -.2 + .05 * i, .1 + .3 * q)
    elif y == "cran": pose(B, t, clic(420 * 2 ** (i / 9), .03, 170), .15, -.4 + .03 * i, .15); pose(B, t, bois(240 * 2 ** (i / 11), .06, 70), .10, .4 - .03 * i)
    elif y == "sommet": pose(B, t, grave(1.2, 42, 4.5, 90), .75, 0, .5); [pose("motif", t + .04 * k, verre(n, 2.6), .12, -.4 + .2 * k, 1.0) for k, n in enumerate((65, 72, 77, 81, 84))]
    elif y == "raye": pose(B, t, filt(rng.standard_normal(int(.32 * SR)), [1500, 4600], "band") * np.hanning(int(.32 * SR)), .10, -.3, .1)
    elif y == "gigogne": pose(B, t, bois(330 + 120 * i, .14, 32), .28, 0, .25); pose("motif", t, pince((0, 65, 69, 72)[i], .6, 3200), .12, 0, .4)
    elif y == "carte": pose(B, t, air(.26, .4, 700, 4200), .17, i - .5); pose(B, t + .16, clic(1000 + 160 * i), .16, i - .5)
    elif y == "tampon": pose(B, t, grave(.22, 110, 22, 60), .46, .45, .15); pose(B, t, bois(700 + 90 * i, .07, 70), .22, .4 + .1 * i, .2)
    elif y == "pastilles": [pose(B, t + .1 * k, glisse(380 + 80 * k, 620 + 80 * k, .12, 16), .13, k - .5, .3) for k in (0, 1)]
    elif y == "compte": d = s["d"]; [pose(B, t + d * (1 - (1 - k / 17) ** (1 / 3)), clic(820 + 45 * k, .025), .13, .3, .1) for k in range(17)]; pose("motif", t + d * .8, verre(84, 1.8), .14, .4, .7)
    elif y == "fleche": pose(B, t, glisse(360, 1050, .55, 1.2), .05, .3, .5); pose(B, t, air(.55, .8, 500, 4200), .14, .4)
    elif y == "alerte": pose(B, t, clic(1750, .04, 100), .22, .6, .5); pose(B, t + .09, clic(2100, .04, 100), .18, .6, .5)
    elif y == "passe": pose(B, t, air(.6, .45, 300, 4200), .24, 0, .2); pose(B, t + .42, grave(.35, 56, 13, 60), .28)
    elif y == "jour": pose(B, t, bois(560 + 40 * i, .07, 60), .22, -.6 + .18 * i, .2)
    elif y == "chute": pose(B, t, glisse(560, 170, s["d"], 1.6), .09, .7, .4)
    elif y == "clac": pose(B, t, bois(520, .14, 34), .40, 0, .3); pose(B, t, grave(.4, 62, 12, 80), .52, 0, .2); pose("motif", t, verre(77, 1.8), .13, -.2, .7); pose("motif", t, verre(84, 1.8), .10, .2, .7)
    elif y == "curseur": pose(B, t, clic(1250, .03, 160), .13, -.2, .4)
    elif y == "zoomfin": pose(B, t, air(.8, .8, 200, 3600), .26, 0, .3); pose(B, t + .7, grave(.8, 46, 7, 80), .55, 0, .3)
    elif y == "suspens": [pose("motif", t + .135 * k, verre(n, 1.5), .15, -.4 + .12 * k, .9) for k, n in enumerate(GAMME)]      # la gamme s'arrête une note trop tôt

# ---------- musique : fa majeur ----------
def nappe(t0, d, notes, g, coupe, att=.8, rel=1.2):
    if d < .3: return
    t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose("musique", t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.6 for h in range(1, 6)) * env, coupe) * g, .045, pn, .45)
D0, D1 = X["tourne"], X["revele"]; mes = max(1, round((D1 - D0) * 118 / 240)); b = (D1 - D0) / mes / 4        # une mesure entière entre la manivelle et la révélation
ACC = ([41, 57, 60, 65, 69], [38, 57, 60, 65, 69], [34, 58, 62, 65, 70], [36, 55, 60, 64, 70]); CREUX = [(X["regles"], X["petit"]), (X["chaine"] - .1, X["chaine"] + 4.4), (X["eiffel"], X["tiroir"] - .1)]
nappe(0, X["pile"] - .4, [41, 53, 60, 65, 69], .75, 900, .9, .6); nappe(X["pile"], X["dynamo"] - X["pile"] - .2, [38, 53, 57, 62], .7, 520, .5, .5); nappe(X["dynamo"], D0 - X["dynamo"] - .1, [36, 55, 60, 64], .6, 700, .3, .3)
for k in range(int((X["pile"] - .4) / b)): pose("musique", .2 + k * b, clic(1900 if k % 4 else 2500, .02), .045, .5 * (-1) ** k, .3)
for k in range(int((X["dynamo"] - X["pile"] - .3) / (2 * b))): pose("musique", X["pile"] + .3 + 2 * b * k, grave(.5, 42, 9, 50), .26)     # batterie : pouls lent
def groove(t0, t1, k0=0, leger=False):
    k = 0
    while t0 + k * b < t1 - .05:
        t = t0 + k * b; m = (k // 4 + k0) % 4; ac = ACC[m]; creux = leger or any(a <= t < z for a, z in CREUX); u = .8 if t < X["regles"] else 1
        if k % 4 == 0: nappe(t, 4 * b - .1, ac[1:], .45 * u, 1300, .2, .5)
        if not creux:
            pose("musique", t, grave(.34, 48, 13, 85), .42 * u)
            if k % 2: pose("musique", t, claque(), .06, 0, .3)
            pose("musique", t + b * .5, charley(.07, 60), .06, .3); [pose("musique", t + b * q, charley(.04, 130), .02, -.35) for q in (.27, .77)]
            for q, g in ((0, 1), (.5, .55), (.77, .8)) if k % 2 == 0 else ((.5, .9), (.77, .6)): v = T(b * .42); pose("musique", t + q * b, np.tanh(1.7 * np.sin(2 * np.pi * midi(ac[0] + (12 if q == .77 else 0)) * v)) * np.exp(-v * 5) * np.minimum(1, v * 250) * np.minimum(1, (b * .42 - v) / .03), .19 * g * u)
            if k % 4 in (0, 1, 3): [pose("musique", t + b * (.5 if k % 4 else 0), pince(n + 12, .32, 2400), .045 * u, -.4 + .27 * j, .5) for j, n in enumerate(ac[2:])]        # accords piqués à contretemps
        else: [pose("musique", t + b * q / 2, pince(ac[1 + (k * 2 + q) % 4] + 12, .4, 1700), .026, .5 * np.sin(k * 1.3 + q), .5) for q in range(2)]
        k += 1
groove(D0, D1); nappe(D1, X["retour"] - D1 - .2, [36, 48, 55], .55, 480, .3, .4); nappe(X["retour"], X["heure"] - X["retour"] - .2, [34, 53, 58, 62, 65, 69], .8, 1500, .3, .6)
mh = max(1, round((X["chose"] - X["heure"]) / b / 4)); groove(X["heure"], X["heure"] + 4 * b * mh - .1 if X["heure"] + 4 * b * mh < X["chose"] + b else X["chose"])
nappe(X["chose"], X["reste"] - X["chose"] - .1, [38, 53, 57, 60, 65], .65, 900, .3, .6); nappe(X["reste"], X["avous"] - X["reste"] - .2, [34, 53, 58, 62, 65], .75, 1300, .4, .7); nappe(X["avous"], DUR - X["avous"] - .9, [36, 55, 58, 60, 64], .8, 1500, .3, .8)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; v = traite_voix(v, N); voix = np.stack([v, v], 1); bus["reverb"] += voix * .03
rev = piece(bus["reverb"], N, 1.6, 4.2); env = filt(np.abs(v), 5, o=1); duck = (1 - .58 * np.clip(env / .07, 0, 1))[:, None]
fond = bus["musique"] * .92 * duck + (bus["bruit"] * .72 + bus["motif"] * .85) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck); mix = fond + voix
mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None] ** 1.2; mix = np.tanh(mix * 1.12) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.0f} s à {60 / b:.1f} bpm | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
