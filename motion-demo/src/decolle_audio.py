"""Bande-son du film « Décolle ! ». Usage : python decolle_audio.py build/decolle.json build/decolle.wav
Un moteur de fusée qui gronde, des bips de compte à rebours, et une musique qui pousse. À chaque excuse le moteur tousse et la musique retombe ;
silence pour la phrase calme ; puis trois coups, une montée, et tout part sur « Décolle ! »."""
import json, os, sys
import soundfile as sf
from synthe import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]; B, Q, MU = "bruit", "motif", "musique"
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "decolle"); bus = {k: np.zeros((N, 2)) for k in (MU, B, Q, "reverb")}
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR)
    if i >= N: return
    if i < 0: x = x[-i:]; i = 0
    x = x[: N - i]; st = x * g if x.ndim == 2 else np.stack([x * np.cos((np.clip(pan, -1, 1) + 1) * np.pi / 4), x * np.sin((np.clip(pan, -1, 1) + 1) * np.pi / 4)], 1) * 1.414 * g; bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
def bruit(d, f0, f1, o=2): return filt(rng.standard_normal(len(T(d))), [f0, f1], "band", o)
def bords(x, a=.02, r=.05): t = np.arange(len(x)) / SR; e = np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (len(x) / SR - t) / r)); return x * (e[:, None] if x.ndim == 2 else e)
def cloche(f, d=.5, k=9): t = T(d); return sum(np.sin(2 * np.pi * f * r * t + r) * a * np.exp(-t * k * q) for r, a, q in ((1, 1, 1), (1.51, .6, 1.3), (2.42, .5, 1.6), (3.58, .3, 2.2))) * np.minimum(1, t / .001)
def tole(f, d=.9, k=6): t = T(d); return sum(np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * k * (1 + .4 * j)) / (1 + .5 * j) for j, r in enumerate((1, 1.34, 1.78, 2.63, 3.71, 5.12))) * np.minimum(1, t / .001) + np.pad(claque(), (0, len(t) - len(T(.16)))) * .8
def moteur(d, k=1.0, att=.12, rel=.25, ferme=2600):
    """grondement de fusée, large : graves profonds, souffle, crépitement"""
    n = len(T(d)); t = T(d); g, dr = (sum(a * filt(rng.standard_normal(n), f, "band") for a, f in ((2.6, [24, 78]), (1.3, [70, 230]), (.42, [220, 900]), (.16, [900, ferme]))) for _ in range(2)); c = np.zeros(n)
    for _ in range(int(d * 46)): i = rng.integers(0, n); l = min(n - i, int(.03 * SR)); c[i:i + l] += rng.standard_normal(l) * np.exp(-np.arange(l) / SR * 190) * rng.uniform(.3, 1.4)
    c = filt(c, [500, 5200], "band"); trem = 1 + .16 * np.sin(2 * np.pi * 7.3 * t) + .10 * np.sin(2 * np.pi * 11.9 * t + 1); return bords(np.tanh(np.stack([g + .5 * c, dr + .5 * np.roll(c, 240)], 1) * 1.5 * trem[:, None]) * k, att, rel)
def coup(i=0, d=1.3): t = T(d); return grave(d, 44 - 3 * i, 4.6, 140) * (.85 + .1 * i) + np.pad(claque(), (0, len(t) - len(claque()))) * .5 + bruit(d, 90, 1200) * np.exp(-t * 13) * .55
def explose(d=2.6): t = T(d); return np.tanh((grave(d, 34, 1.9, 170) * 1.3 + bruit(d, 40, 420) * np.exp(-t * 2.2) * 2.0 + bruit(d, 400, 5200) * np.exp(-t * 7) * .8) * 1.3)
def bip(f, d=.16): t = T(d); return (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 2 * t)) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .012)
for s in I["sons"]:
    t, y, i, d, p = s["t"], s["nom"], s.get("i", 0), s.get("d", 1), s.get("p", 0)
    if y == "allumage": pose(B, t, explose(2.0), .52, 0, .1); pose(B, t, moteur(d + .1, 1, .03, .12), .40)
    elif y == "fouet": pose(B, t - .06, air(.34, .55, 300, 4600), .36, p, .12)
    elif y == "recul": pose(B, t - .03, air(.75, .22, 3600, 180), .42, p, .2)
    elif y == "vidange": u = T(d); f = np.interp(u, [0, d], [880, 175]); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (.55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, d], [9, 24])) / SR))); pose(B, t, bords(filt(x, 2600), .05, .04), .085, .35, .15)
    elif y == "alerte": [pose(B, t + .13 * k, bip(988, .08), .11, .35, .2) for k in range(3)]
    elif y == "separe": pose(B, t, tole(148, 1.0, 5), .30, 0, .35); pose(B, t, coup(0), .55, 0, .2); pose(B, t + .10, moteur(max(.3, X["vol"] - t - .05), .6, .10, .35, 4200), .26)
    elif y == "espace": pose(B, t, bords(bruit(d, 180, 700), .15, .05), .045, 0, .5); [pose(Q, t + dt, bip(1240, .07), .05, -.5, .8) for dt in (.35, 1.25)]
    elif y == "coup": pose(B, t, coup(i), .64 + .05 * i, 0, .22)
    elif y == "neon": u = T(.8); pose(B, t, filt(np.sign(np.sin(2 * np.pi * 100 * u)), [300, 2600], "band") * np.exp(-u * 4) * (np.sin(2 * np.pi * 21 * u) > -.6), .08, -.3, .3)
    elif y == "bip": pose(B, t, bip((740, 740, 740)[i] * 2 ** (s["j"] / 12), .15), .17, 0, .3); pose(B, t, grave(.35, 58, 10, 90), .42)
    elif y == "tousse": [pose(B, t + a, bords(moteur(.13, 1, .01, .08), .01, .08), g) for a, g in ((0, .55), (.17, .38), (.31, .24), (.47, .12))]; pose(B, t + .1, glisse(210, 46, .75, 3), .20, 0, .2)
    elif y == "tombe": pose(B, t - .20, glisse(900, 260, .20, 1), .06); pose(B, t, tole((168, 141, 196)[i], .8, 7), .34, .3, .25); pose(B, t, grave(.5, 52, 8, 130), .72, .1, .1); pose(B, t + .16, tole((172, 146, 201)[i], .3, 16), .10, .3, .2)
    elif y == "annee": pose(B, t - .10, air(.24, .5, 260, 2400), .26, .4 * (-1) ** i, .1); pose(B, t, grave(.4, 62 - 2 * i, 9, 80), .46, 0, .15); pose(B, t, bois(1500 if i % 2 else 1900, .05, 90), .14, 0, .3)
    elif y == "fusee": x = moteur(1.7, 1, .08, 1.1, 5200) * np.exp(-T(1.7) * 1.1)[:, None]; g = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * 1.4; pose(B, t, x * g, .15); pose(B, t + .05, glisse(180, 620, .9, 2), .035, p, .3)
    elif y == "plop": pose(B, t, glisse(420, 900, .10, 9), .20, 0, .3); [pose(Q, t, verre(n_, 1.0), .05, 0, .3) for n_ in (74, 81)]
    elif y == "bouton": pose(B, t, bois(190, .18, 24), .75, .2, .1); pose(B, t + .012, clic(2100, .05, 90), .40, .2); pose(B, t, grave(.5, 50, 7, 110), .70)
    elif y == "gronde": pose(B, t, moteur(d, 1, min(.5, d / 2), .18), .24 * s.get("k", 1))
    elif y == "reacteur": pose(B, t, moteur(d, 1, .25, .15, 6500), .20)
    elif y == "pas": pose(B, t, grave(.14, 90, 26, 80), .34 * s.get("k", 1), 0, .5 * s.get("r", 0)); pose(B, t, bois(300, .06, 70), .16 * s.get("k", 1), 0, .5 * s.get("r", 0))
    elif y == "dalle": pose(B, t - .14, air(.18, .8, 300, 2800), .20, -.4); pose(B, t, bois((330, 392, 440)[i], .22, 16), .52, 0, .25); pose(B, t, grave(.25, 80, 14, 60), .44); pose(Q, t, vibra((69, 72, 76)[i], .8), .10, .2, .4)
    elif y == "jours":
        n = 74
        for k in range(n): q = k / n; pose(B, t + d * q ** (1 / 1.55), clic(700 + 1500 * q, .025, 170), .10 + .07 * q, -.5 + (k % 7) / 6, .08)
        u = T(d); pose(B, t, bords(filt(np.sin(2 * np.pi * np.cumsum(170 * 2 ** (2.4 * (u / d) ** 1.4)) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(171.5 * 2 ** (2.4 * (u / d) ** 1.4)) / SR), 3000) * (u / d) ** 1.2, .05, .02), .11, 0, .3)
    elif y == "victoire": [pose(Q, t + .02 * k, vibra(n_, 1.6), .10, -.5 + .33 * k, .6) for k, n_ in enumerate((69, 73, 76, 81))]
    elif y == "lune": pose(B, t, air(1.0, .3, 260, 2200), .24, 0, .4); [pose(Q, t + .15 * k, verre(n_, 2.2), .060, -.6 + .3 * k, .9) for k, n_ in enumerate((81, 85, 88, 93, 97))]
    elif y == "calme": pose(B, t - .04, air(.9, .12, 3000, 130), .34, 0, .5); pose(B, t, grave(1.4, 40, 3.6, 70), .60, 0, .4)
    elif y == "plein": u = T(d); pose(B, t, bords(filt(np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, d], [150, 330])) / SR) + .4 * np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, d], [301, 661])) / SR), 1500), .3, .1), .045, 0, .6); [pose(Q, t + d, verre(n_, 2.0), .07, .2, .7) for n_ in (76, 81)]
    elif y == "lampe": pose(B, t, clic(1500, .05, 80), .30, 0, .5); pose(B, t, grave(.6, 60, 8, 60), .34, 0, .4); u = T(1.2); pose(B, t, filt(np.sign(np.sin(2 * np.pi * 100 * u)), [300, 1800], "band") * np.exp(-u * 3), .035, 0, .4)
    elif y == "reprise": pose(B, t, coup(1), .62, 0, .2)
    elif y == "balaie": pose(B, t, air(.30, .4, 250, 3800), .60, .2, .1); pose(B, t + .07, coup(2), .70, .1, .1); [pose(B, t + a, tole(f, .6, 8), .24, .6, .3) for a, f in ((.08, 168), (.14, 141), (.19, 210), (.62, 128), (.80, 180))]
    elif y == "compte": pose(B, t, coup(2, 1.0), .86, 0, .3); pose(B, t, bip((740, 740, 880)[i], .22), .20, 0, .4); pose(B, t, tole(110, .8, 6), .12, 0, .4)
    elif y == "montee":
        u = T(d); q = u / d; x = np.stack([filt(rng.standard_normal(len(u)), [500, 7000], "band") * q ** 2.2 for _ in range(2)], 1); pose(B, t, bords(x, .05, .02), .22); pose(B, t, bords(filt(sum(np.sin(2 * np.pi * np.cumsum(110 * h * 2 ** (1.6 * q)) / SR) / h for h in (1, 2, 3, 4)), 2600) * q ** 1.4, .05, .02), .10, 0, .2); pose(B, t, moteur(d, 1, d * .8, .03) * (.3 + .7 * q[:, None]), .30)
        k = 0; a = 0
        while a < d - .05: pose(MU, t + a, claque(), .05 + .20 * (a / d) ** 1.5, .15 * (-1) ** k, .1); a += .235 * (1 - .62 * a / d); k += 1
    elif y == "depart": pose(B, t, explose(3.0), .92, 0, .2); pose(B, t, moteur(d, 1, .05, .06, 5200), .42)
    elif y == "passage": x = moteur(.62, 1, .5, .02, 7000); pose(B, t, x * np.linspace(.1, 1, len(x))[:, None] ** 1.6, .62); pose(B, t, air(.62, .85, 240, 5200), .55)
# ---------- musique : 126 à la noire, basse qui pompe, arpège, cuivres ----------
def scie(n, d, c, det=.06, h=14): t = T(d); return filt(sum(np.sin(2 * np.pi * midi(n + e) * k * t + 1.7 * k * e) / k for k in range(1, h) for e in (-det, det)), c)
def basse(n, d): t = T(d); f = midi(n); return filt(np.tanh(1.6 * sum(np.sin(2 * np.pi * f * h * t) / h ** .85 for h in range(1, 14))), 700) * np.exp(-t * 6) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .015)
def corde(n, d=.15, c=3800): t = T(d); return scie(n, d, c, .05, 10) * np.exp(-t * 17) * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .03)
def caisse(): t = T(.24); return bruit(.24, 1100, 8000) * np.exp(-t * 18) + np.sin(2 * np.pi * 188 * t) * np.exp(-t * 24) * .8
def cuivre(n, d): t = T(d); e = np.minimum(1, t / .03) * np.minimum(1, (d - t) / .10) * (.65 + .35 * np.exp(-t * 5)); return np.tanh(1.3 * scie(n, d, 1500, .09, 12)) * e
ARP = (0, 7, 12, 15, 12, 7, 19, 15); RUPT = (0, 0, 0, 0, 0, 0, 3, 5)
def pousse(t0, t1, ton, niv, bpm=126, g=1.0, majeur=False):
    """niv 0 : grosse caisse et basse ; 1 : + caisse claire ; 2 : + arpège ; 3 : + cuivres et doubles croches"""
    if t1 - t0 < .4: return
    n = max(1, round((t1 - t0) * bpm / 60)); b = (t1 - t0) / n
    for k in range(n * 4):
        t = t0 + b * k / 4; q = k % 32; pas = ton + (RUPT[(k // 4) % 8] if niv >= 1 else 0)
        if k % 4: pose(MU, t, basse(pas + (12 if k % 4 == 2 else 0), b * .23), (.13, .15, .13)[k % 4 - 1] * g)
        else: pose(MU, t, grave(.26, 48, 13, 135), .62 * g); pose(MU, t, basse(pas, b * .2), .10 * g)
        if niv >= 1 and k % 8 == 4: pose(MU, t, caisse(), .22 * g, 0, .18)
        if niv >= 1: pose(MU, t, charley(.035, 130 if k % 4 != 2 else 60), (.05 if k % 4 == 2 else .025) * g, .3 * (-1) ** k)
        if niv >= 2: a = ARP[k % 8] + (1 if majeur and ARP[k % 8] == 15 else 0); pose(MU, t, corde(pas + 24 + a), .042 * g, -.4, .25); pose(MU, t + b / 8, corde(pas + 24 + a, .12, 2600), .020 * g, .5, .25)
        if niv >= 3 and k % 16 in (0, 6, 12): [pose(MU, t, cuivre(pas + n_, b * (.9 if k % 16 != 6 else 1.2)), .050 * g, pn, .3) for n_, pn in ((12, -.3), (19, .3), (24, 0))]
def nappe(t0, t1, notes, g, coupe, att=.6, rel=.5):
    d = t1 - t0; t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose(MU, t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.4 for h in range(1, 9)) * env, coupe) * g, .045, pn, .45)
nappe(.2, X["depart"], [38, 45, 50, 53], .8, 700, 1.2, .1); pousse(X["brule"] - .12, X["depart"], 26, 0, 126, .8); nappe(X["vol"], X["noir"] - .02, [57, 62, 65, 69], .75, 1500, .3, .05)
pousse(X["toi"], X["c1"], 26, 2)
for j, (a, l) in enumerate(((X["c1"], 4), (X["c2"], 5), (X["c3"], 6))): e = next(s["t"] for s in I["sons"] if s["nom"] == "tousse" and s["t"] > a); nappe(a, e, [38 + j, 45 + j, 50 + j, 51 + j], .9, 1100, max(.2, e - a - .1), .04)      # tension, puis plus rien
u = X["autres"] - X["annees"]; nappe(X["annees"], X["autres"] - .03, [36, 43, 48, 51], .95, 900, u * .7, .05); pousse(X["annees"], X["autres"], 24, 0, 120, .7)
pousse(X["autres"], X["meilleurs"], 26, 3, 130); pousse(X["meilleurs"], X["appuie"], 26, 1, 130, .8); pousse(X["bouton"] + .1, X["peur"], 26, 3, 132, .9)
nappe(X["peur"], X["alors"], [38, 44, 50, 51], .9, 800, .1, .04); pousse(X["tremble"], X["jours"], 27, 1, 132, .85); pousse(X["jours"], X["tout"], 28, 2, 134); pousse(X["tout"], X["vingt"], 28, 3, 134)
nappe(X["vingt"], X["an"], [45, 52, 57, 61], .8, 1300, .2, .1); pousse(X["an"], X["heures"], 33, 2, 138, .85, True); pousse(X["heures"], X["lune"], 33, 3, 138, .95, True); nappe(X["lune"], X["calme"] - .04, [45, 52, 57, 61, 64, 69], 1.0, 1900, .15, .08); pousse(X["lune"], X["calme"] - .05, 33, 1, 138, .6, True)
nappe(X["bord"] - .1, X["recompte"] - .05, [38, 45, 50, 54, 57], .85, 620, 1.0, .12)
for k, t in enumerate(np.arange(X["bord"], X["recompte"] - .5, .74)): pose(MU, t, piano((66, 69, 74, 69, 78, 74, 69, 66)[k % 8], 2.4, .7), .10, .2 * np.sin(k), .7)
for t in np.arange(X["calme"] + .55, X["recompte"] - .5, 1.05): [pose(MU, t + dt, grave(.3, 48, 14, 40), g) for dt, g in ((0, .36), (.21, .23))]      # un cœur qui bat
pousse(X["recompte"], X["t3"], 26, 1, 132, .8)
b = 60 / 138; AC = ((38, 45, 50, 54, 57), (45, 52, 57, 61, 64), (47, 54, 59, 62, 66), (43, 50, 55, 59, 62))      # ré, la, si mineur, sol : la fusée part
for k in range(int((DUR - X["go"]) / b / 2) + 1):
    t = X["go"] + .04 + 2 * b * k; ac = AC[k % 4]
    if t < DUR - .3: nappe(t, min(DUR - .1, t + 2 * b), ac, 1.35, 3200, .04, .08); [pose(MU, t, cuivre(n_, min(2 * b, DUR - t)), .060, pn, .4) for n_, pn in ((ac[0], 0), (ac[1], -.4), (ac[2], .4), (ac[4], 0))]; pousse(t, min(DUR - .05, t + 2 * b), ac[0] - 12, 2, 138, .9, True)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; calme = np.zeros(N); a, b = int((X["calme"] + .2) * SR), int((X["recompte"] - .1) * SR); calme[a:b] = 1; calme = np.clip(filt(calme, 6, o=1), 0, 1); v = traite_voix(filt(v, 95, "high", o=4), N); crie = np.tanh(2.1 * (v + .35 * filt(v, [2200, 5200], "band"))) * .60; v = v * calme * .92 + crie * (1 - calme)      # quand il crie : voix plus dense et plus tranchante
voix = np.stack([v, v], 1); bus["reverb"] += voix * .05; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .62 * np.clip(env / .08, 0, 1))[:, None]; vide = np.ones(N); vide[int((X["calme"] + .02) * SR):int((X["bord"] - .1) * SR)] = .55; vide[int((X["t2"] + .05) * SR):int((X["t1"] + .45) * SR)] = .8; vide[int((X["go"] + .03) * SR):int((X["go"] + .72) * SR)] = .60      # la voix passe devant
fond = (bus[MU] * .80 * duck + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); f0 = filt(fond, 26, "high"); fond = f0; mix = fond + voix * 1.08
mix[-int(.03 * SR):] *= np.linspace(1, .3, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.10) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
