"""Bande-son du film « ours ». Usage : python ours_audio.py build/ours.json build/ours.wav
L'ours a sa signature, deux notes (sol do) qu'on entend à chacune de ses apparitions, même quand il est bien caché ; elle disparaît dès que la voiture arrive, avec sa propre musique.
La dernière note est le sol : le do qui manque est la première note du film, qui recommence."""
import json, os, sys
import soundfile as sf
from synthe import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]; B = "bruit"
A = os.path.join(os.path.dirname(__file__), "..", "assets", "ours"); bus = {k: np.zeros((N, 2)) for k in ("musique", "bruit", "motif", "reverb")}
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]; p = (np.clip(pan, -1, 1) + 1) * np.pi / 4; st = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.414 * g; bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
def tuba(n, d=.22):                                                            # petite voix ronde et maladroite : l'ours
    t = T(d); f = midi(n) * (1 - .10 * np.exp(-t * 45)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .55 * np.sin(2 * ph) + .32 * np.sin(3 * ph) + .14 * np.sin(4 * ph); return np.tanh(1.3 * x) * np.minimum(1, t / .012) * np.minimum(1, (d - t) / .06)
def signature(t, g=.2, pan=0, h=0): pose("motif", t, tuba(43 + h, .13), g, pan, .3); pose("motif", t + .13, tuba(48 + h, .24), g * 1.1, pan, .4); pose("motif", t + .13, vibra(72 + h, .8), g * .42, pan, .6); pose(B, t, bois(420, .10, 50), g * .9, pan, .2)
def neige(d, f=2400): t = T(d); return filt(rng.standard_normal(len(t)), [f * .5, f * 2], "band") * np.exp(-t * 7 / d) * (.7 + .3 * np.sign(np.sin(2 * np.pi * 38 * t)))
def cloche(n, d=1.6): t = T(d); f = midi(n); return sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * k) for r, a, k in ((1, 1, 3), (2.0, .5, 5), (3.01, .35, 8), (4.17, .2, 12))) * np.minimum(1, t / .001)
def moteur(d, acc):
    """ralenti, puis deux accélérations : dents de scie filtrées, un battement par explosion"""
    t = T(d); r = np.interp(t, [0, .35, .37, .8, acc, acc + .9, acc + 1.3, acc + 2.2, d], [18, 18, 34, 30, 44, 78, 58, 66, 62]); ph = np.cumsum(r) / SR; x = sum(np.sin(2 * np.pi * ph * h + h) / h ** .9 for h in range(1, 12)) * (.7 + .3 * np.sin(2 * np.pi * ph / 2)); x = filt(x, 620) + .12 * filt(rng.standard_normal(len(t)), [200, 1800], "band")
    e = np.interp(t, [0, .05, .37, .5, acc, acc + .9, acc + 2.2, d - .5, d], [0, .35, .35, 1, .8, 1.1, .42, .30, 0]); return np.tanh(x * .5) * e
SOL = (60, 64, 67, 72, 76, 79, 84, 88)
for s in I["sons"]:
    t, y, i = s["t"], s["type"], s.get("i", 0); p = (i % 3 - 1) * .5
    if y == "recule": pose(B, t - .06, air(1.0, .45, 200, 2600), .26, 0, .3); pose("motif", t + .1, glisse(180, 520, .8, 2), .05, 0, .5)
    elif y == "rate": pose(B, t + .08, grave(.6, 58, 8, 90), .62, 0, .2); pose(B, t + .08, claque(), .18, 0, .3)
    elif y == "coucou": signature(t + .12, .22); [pose(B, t + .5 + .32 * k, neige(.12, 1800), .07, .3 * (-1) ** k) for k in range(2)]
    elif y == "balaye": pose(B, t, air(.55, .55, 260, 4800), .26, -.2, .15)
    elif y == "pop": pose(B, t, glisse(380, 760, .10, 16), .20, 0, .3); pose(B, t + .05, clic(1500, .04, 110), .14)
    elif y == "depart": pose(B, t, cloche(76, 1.2), .10, 0, .5); pose(B, t, clic(1700, .05, 90), .26, 0, .2)
    elif y == "range": pose(B, t, air(.5, .5, 300, 3800), .16, .1, .1)
    elif y == "tic": f = s.get("fin"); pose(B, t, bois((1180 if i % 2 else 940) * (1.12 if f else 1), .06, 70), .115 if f else .062, .25 if i % 2 else -.25, .15); f and pose("motif", t, verre(72 + (i - 24), .8), .035, 0, .5)
    elif y == "ours": signature(t, .11 if X["chasse"] < t < X["pareil"] else .17, .55 * np.sin(i * 2.1), 0); pose(B, t + .02, cloche(88, .5), .045, .3, .4)
    elif y == "fenetre": pose(B, t, air(.62, .55, 180, 3000), .22, 0, .2); pose(B, t + .44, grave(.4, 52, 12, 60), .22, 0, .1)
    elif y == "volet": pose(B, t, air(.46, .6, 260, 4000), .22, 0, .1); pose(B, t + .40, grave(.3, 60, 14, 60), .22)
    elif y == "sable": pose(B, t, neige(.5, 3000), .22, 0, .1)
    elif y == "cotillon": pose(B, t, claque(), .22, 0, .3); pose(B, t, glisse(900, 2100, .16, 9), .08, .2, .4); pose(B, t + .04, neige(.4, 5000), .10, .2)
    elif y == "appel": [pose("motif", t + .11 * k, verre(n, .7), .09, .3, .4) for k, n in enumerate((79, 86))]
    elif y == "nuit": pose(B, t, air(1.4, .35, 160, 1300), .16, 0, .6); pose(B, t + .42, clic(700, .05, 80), .30, 0, .3)
    elif y == "lampe": pose(B, t, air(.34, .5, 500, 2200), .07, .5 * np.sin(t * 5), .3)
    elif y == "etoile": pose("motif", t, verre((79, 81, 84, 86, 88, 91, 93)[i], 1.8), .055, -.5 + .16 * i, 1.0)
    elif y == "trouve": pose(B, t, grave(.9, 46, 6, 90), .60, 0, .3); [pose("motif", t, pince(n, .5, 3800), .14, 0, .4) for n in (60, 66)]
    elif y == "chasse": pose(B, t - .1, air(.42, .4, 500, 5200), .30, -.3, .1); pose(B, t, claque(), .16, -.2, .2)
    elif y == "glisse": pose(B, t, air(.85, .5, 380, 3400), .085, 0, .1); pose(B, t + .05, neige(.7, 2600), .06, .6 * s["s"], .1); pose("motif", t, glisse(300 + 40 * i, 620 + 40 * i, .5, 4), .035, 0, .3)
    elif y == "carte": pose(B, t, air(.3, .5, 600, 4200), .13, .5 - .5 * i); pose(B, t + .16, clic(900 + 120 * i, .04, 100), .16, 0, .2)
    elif y == "stop": pose(B, t, grave(1.0, 46, 6, 110), .85, 0, .3); pose(B, t, claque(), .26, 0, .3); [pose("motif", t, cloche(n, 1.4), .07, 0, .6) for n in (67, 72)]
    elif y == "compte": pose(B, t, bois(700 + 45 * i, .06, 70), .15, -.4, .1)
    elif y == "cloche": pose("motif", t, cloche(84, 1.5), .10, -.5 + 1.0 * (i % 2), .7); pose(B, t, clic(2600, .03, 130), .10)
    elif y == "rouge": pose(B, t, air(.8, .55, 160, 4200), .32, 0, .3); [pose("motif", t + .05 * k, vibra(n, 1.6), .11, -.5 + .25 * k, .7) for k, n in enumerate((65, 69, 72, 76, 79))]
    elif y == "recule2": pose(B, t - .06, air(1.0, .45, 200, 2200), .20, 0, .3)
    elif y == "moteur": pose(B, t, moteur(s["d"], s["acc"]), .15, 0, .06)
    elif y == "vent": pose(B, t, air(3.2, .35, 300, 1500), .20, .4, .2); pose(B, t + .4, air(2.6, .4, 500, 2400), .10, -.6, .2)
    elif y == "mer": [pose(B, t + dt, air(2.6, .45, 260, 1900), g, pn, .3) for dt, g, pn in ((-.2, .16, -.4), (1.5, .11, .5))]; [pose(B, t + .9 + .28 * k + .1 * (k == 2), glisse(1500, 2100, .16, 6), .022, .6 - .3 * k, .8) for k in range(3)]
    elif y == "surprise": signature(t, .25, -.1)
    elif y == "arrive": pose(B, t, moteur(1.0, .2), .16, -.5); pose(B, t, air(.6, .7, 300, 3000), .16, -.5)
    elif y == "freine": u = T(.30); pose(B, t, np.sin(2 * np.pi * np.cumsum(1150 - 500 * u + 25 * np.sin(2 * np.pi * 38 * u)) / SR) * np.minimum(1, u / .03) * np.minimum(1, (.30 - u) / .06), .035, .1, .3)
    elif y == "garee": pose(B, t, grave(.4, 58, 11, 70), .46, 0, .2); [pose(B, t + .16 + .16 * k, tuba(n, .12) * .5 + .4 * pince(n + 12, .12, 3000), .13, 0, .3) for k, n in enumerate((65, 65))]
    elif y == "envoi": pose(B, t, glisse(420, 1300, .20, 7), .13, .2, .4); pose(B, t + .16, clic(1900, .04, 110), .14, .2)
    elif y == "ecrit": [pose(B, t + .10 * k, clic(1300 + 200 * (k % 2), .02, 170), .07, -.3, .1) for k in range(4)]
    elif y == "reponse": [pose("motif", t + .09 * k, verre(n, .9), .11, -.3, .5) for k, n in enumerate((76, 72))]
    elif y == "suspens": pose("motif", t, verre(71, 2.4), .06, .3, 1.0)
    elif y == "plonge": d = s["d"]; u = T(d); pose(B, t, filt(rng.standard_normal(len(u)), [300, 2600], "band") * (u / d) ** 1.8, .11, 0, .3); pose("motif", DUR - .34, tuba(43, .22), .20, 0, .2)            # sol… le do est au début du film
pose("motif", .02, tuba(48, .30), .22, 0, .4); pose("motif", .02, vibra(72, 1.4), .10, 0, .7); pose("motif", .02, vibra(76, 1.4), .06, .3, .7)

# ---------- musique ----------
def nappe(t0, t1, notes, g, coupe, att=.6, rel=.5):
    d = t1 - t0
    if d < .3: return
    t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose("musique", t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.5 for h in range(1, 7)) * env, coupe) * g, .045, pn, .45)
def mesure(t0, t1, bpm): k = max(4, round((t1 - t0) * bpm / 60)); return k, (t1 - t0) / k                      # nombre entier de temps : les raccords tombent juste
RUSE = ((45, 57, 60, 64), (45, 57, 60, 64), (41, 57, 60, 65), (40, 56, 59, 64))
def ruse(t0, t1, niveau=1, bpm=120, dep=0):
    """à pas de loup : contrebasse, pizzicatos, claquements de doigts"""
    n, b = mesure(t0, t1, bpm)
    for k in range(n * 2):
        t = t0 + b * k / 2 + (b * .10 if k % 2 else 0); q = k % 8; ac = RUSE[(dep + k // 8) % 4]
        if q in (0, 3, 4, 6): pose("musique", t, contre(ac[0] + (0, 0, 0, 7, 12, 0, 10, 0)[q], min(.42, b * .8)), .25)
        if q in (1, 2, 5, 7): pose("musique", t, pince(ac[1 + (k * 2 + k // 8) % 3] + 12 * (q in (2, 7)), .26, 3000), .115, .5 * np.sin(k * 1.9), .3)
        if q % 4 == 2: pose("musique", t, doigts(), .14, .25, .3)
        if niveau >= 2 and q % 2: pose("musique", t, charley(.04, 110), .055, -.3)
        if niveau >= 2 and q % 4 == 0: pose("musique", t, grave(.26, 50, 15, 80), .34)
        if niveau >= 2 and q in (0, 3, 6): pose("musique", t, vibra(ac[1 + q // 3] + 12, .5), .060, .3, .4)
ETE = ((41, 57, 60, 64, 67), (38, 57, 60, 65, 69), (43, 58, 62, 65, 69), (36, 58, 60, 64, 67))                      # fa7M, ré m7, sol m7, do7
def ete(t0, t1, niveau=1, bpm=126, dep=0):
    """la route : petite bossa ensoleillée"""
    n, b = mesure(t0, t1, bpm)
    for k in range(n * 2):
        t = t0 + b * k / 2; q = k % 8; ac = ETE[(dep + k // 8) % 4]
        if q in (0, 3, 4, 7): pose("musique", t, contre(ac[0] + (7 if q in (3, 4) else 0), .40), .22)
        if q in (0, 3, 5): [pose("musique", t + .006 * j, pince(m, .5, 2600), .075, -.3 + .15 * j, .3) for j, m in enumerate(ac[1:])]
        if niveau >= 1: pose("musique", t, charley(.045, 100), .045 if q % 2 else .028, .35)
        if q in (0, 3, 6) or q == 2 and k % 16 > 8: pose("musique", t, bois(1700, .05, 90), .05, -.4, .2)
        if niveau >= 2 and q % 4 == 0: pose("musique", t, grave(.28, 50, 14, 80), .34)
        if niveau >= 2: q in (0, 2, 5, 6) and pose("musique", t, vibra((76, 77, 72, 0, 0, 74, 69, 0)[q] + (0, 0, -2, 3)[(k // 8) % 4], .9), .085, .15, .5)
nappe(0, X["rate"], [48, 55, 60, 64], .60, 700, .10, .30)
ruse(X["rate"] + .95 if X["regle"] - X["rate"] > 1.5 else X["regle"], X["depart"], 1, 108)
ruse(X["depart"], X["nuit"], 1, 120)
nappe(X["reve"], X["normal"], [60, 64, 69], .34, 900, .5, .4)
nappe(X["nuit"], X["trouve"], [33, 45, 52, 57, 60], .85, 520, .5, .15); [pose("musique", t, grave(.22, 50, 20, 50), .34) for t in np.arange(X["nuit"] + .8, X["trouve"] - .2, .92)]
ruse(X["trouve"] + .15, X["chasse"], 1, 120); ruse(X["chasse"], X["pareil"], 2, 138, 2); ruse(X["pareil"], X["stop"], 2, 126)
u = T(max(.5, X["stop"] - X["pareil"] - 1)); pose("musique", X["pareil"] + 1, filt(rng.standard_normal(len(u)), [900, 5200], "band") * (u / u[-1]) ** 2.6, .075, 0, .2)        # la tension monte jusqu'à « Stop »
nappe(X["combien"] + .3, X["test"], [45, 52, 57, 64], .55, 520, .4, .4); [pose("musique", t, bois(760, .06, 60), .09, .2, .4) for t in np.arange(X["combien"] + .5, X["test"] - .2, .5)]
n, b = mesure(X["test"], X["remplace"], 104)
for k in range(n * 2): pose("musique", X["test"] + b * k / 2, vibra((69, 76, 72, 76, 67, 74, 71, 74)[k % 8], .8), .085, .4 * np.sin(k), .5); k % 4 == 0 and pose("musique", X["test"] + b * k / 2, contre((45, 40, 41, 43)[(k // 4) % 4], .6), .20)
nappe(X["remplace"], X["rouge"], [40, 47, 52, 59], .75, 560, .4, .3); nappe(X["rouge"], X["demarre"], [41, 53, 60, 64, 67], .80, 1100, .3, .5)
ete(X["voiture"] + .5, X["demarre"], 0, 100); ete(X["demarre"], X["accelere"], 1, 126); ete(X["accelere"], X["ours"], 2, 126, 1); nappe(X["accelere"], X["ours"], [60, 64, 69], .30, 1500, 1.0, .1); nappe(X["mer"], X["ours"], [53, 57, 64, 72], .55, 1700, 1.2, .15)
ruse(X["ours"] + .2, X["place"], 1, 116); ete(X["place"], X["envoi"], 1, 120); ete(X["envoi"], X["lit"], 2, 120, 1)
nappe(X["lit"], DUR - .30, [36, 48, 55, 59, 64], .72, 620, .3, .25); [pose("musique", t, verre((76, 79, 84, 83, 79, 76, 74, 71)[k % 8], 1.6), .050, .4 * np.sin(k * 2), .8) for k, t in enumerate(np.arange(X["lit"] + .3, X["plonge"] + .2, .42))]

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; v = traite_voix(filt(v, 85, "high", o=4), N); voix = np.stack([v, v], 1); bus["reverb"] += voix * .03
rev = piece(bus["reverb"], N, 1.7, 3.9); env = filt(np.abs(v), 5, o=1); duck = (1 - .55 * np.clip(env / .07, 0, 1))[:, None]
fond = bus["musique"] * .84 * duck + (bus["bruit"] * .74 + bus["motif"] * .85) * (.42 + .58 * duck) + rev * .43 * (.35 + .65 * duck); mix = fond + voix
mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]; mix = np.tanh(mix * 1.12) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
