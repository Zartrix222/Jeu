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
# ---------- musique : synthé en doubles croches qui ne s'arrête jamais, basse tenue, presque pas de batterie ----------
def scie(n, d, c, det=.06, h=14): t = T(d); return filt(sum(np.sin(2 * np.pi * midi(n + e) * k * t + 1.7 * k * e) / k for k in range(1, h) for e in (-det, det)), c)
def cuivre(n, d): t = T(d); e = np.minimum(1, t / .03) * np.minimum(1, (d - t) / .10) * (.65 + .35 * np.exp(-t * 5)); return np.tanh(1.3 * scie(n, d, 1500, .09, 12)) * e
MEMO = {}
def note(n, d, c):
    k = (n, round(d, 3), round(c, -2))
    if k not in MEMO: t = T(k[1] * 1.3); MEMO[k] = (scie(n, k[1] * 1.3, min(16000, k[2] * 3.4), .07, 30) + .9 * filt(scie(n + 12, k[1] * 1.3, min(16000, k[2] * 3.6), .05, 22), 900, "high")) * (.35 + .65 * np.exp(-t * 9)) * np.minimum(1, t / .003) * np.minimum(1, (k[1] * 1.3 - t) / .035)
    return MEMO[k]
def tenue(n, d, rel=.12):                                # basse grave et continue, un peu saturée pour s'entendre aussi sur un téléphone
    t = T(d + rel); f = midi(n); x = np.tanh(1.7 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t + .4))) + .30 * filt(sum(np.sin(2 * np.pi * f * h * t * (1 + .0015 * (h % 2)) + h) / h for h in range(2, 12)), 620); return x * np.minimum(1, t / .02) * np.minimum(1, (d + rel - t) / rel)
MIN = ((38, 38, 45, 50, 53, 57, 62, 64), (34, 38, 46, 50, 53, 58, 62, 65), (31, 38, 43, 50, 55, 58, 62, 67), (33, 40, 45, 49, 52, 57, 61, 64))      # ré mineur, si bémol, sol mineur, la : (basse, puis les notes du synthé)
MAJ = ((38, 45, 50, 54, 57, 62, 66, 69), (33, 45, 49, 52, 57, 61, 64, 69), (35, 47, 50, 54, 59, 62, 66, 71), (31, 43, 50, 55, 59, 62, 67, 71))      # ré, la, si mineur, sol
VAGUE = (1, 2, 3, 4, 5, 6, 2, 3, 4, 5, 6, 7, 5, 4, 6, 3)      # deux montées de six notes, puis quatre qui redescendent
def synthe(t0, t1, prog, g=1.0, c0=2600, c1=None, basse=1.0, oct_=0, pas=.1185, depart=0, mesures=2):
    """de t0 à t1 ; c0 -> c1 : le filtre s'ouvre ; basse : son niveau ; oct_ : demi-tons en plus ; depart : secondes pour passer d'un rythme lent au rythme normal"""
    c1 = c1 or c0; t, k, n = t0, 0, max(1, round((t1 - t0) / pas)); pas = (t1 - t0) / n if not depart else pas
    while t < t1 - .02:
        q = (t - t0) / (t1 - t0); d = pas * (1 + 1.4 * max(0, 1 - (t - t0) / depart) ** 1.5) if depart else pas; ac = prog[(k // (16 * mesures)) % len(prog)]; m = ac[VAGUE[k % 16]] + 12 + oct_; c = c0 * (c1 / c0) ** q; fort = 1.25 if k % 16 in (0, 6, 12) else .92; d_ = min(d, t1 - t)
        x = note(m, d_, c); pose(MU, t, x, .075 * g * fort, -.35, .16); pose(MU, t + 1.5 * d, note(m, d_, c * .6), .030 * g * fort, .65, .22) if t + 1.5 * d + d_ < t1 else None
        if k % 16 in (0, 6, 12): pose(MU, t, note(m - 12, d_, c * .7), .030 * g, .2, .1)
        if basse and k % (16 * mesures) == 0: dd = min(16 * mesures * pas, t1 - t); u = T(dd + .12); y = tenue(ac[0], dd); pose(MU, t, y * (.86 + .14 * np.cos(2 * np.pi * u / (4 * pas)))[:len(y)], .165 * basse)
        t += d; k += 1
def nappe(t0, t1, notes, g, coupe, att=.6, rel=.5):
    d = t1 - t0; t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose(MU, t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.4 for h in range(1, 9)) * env, coupe) * g, .045, pn, .45)
def choc(t, g=.8): pose(MU, t, grave(1.6, 38, 2.6, 120), g, 0, .3); pose(MU, t, bruit(1.0, 60, 700) * np.exp(-T(1.0) * 6), .5 * g, 0, .5)
# au début la voix est presque seule ; tout démarre sur « décoller » ; la basse entre au premier compte à rebours
choc(X["decoller"], .9); synthe(X["decoller"], X["c1"], MIN, .95, 3000, 4000, basse=0)
choc(X["c1"], .6); synthe(X["c1"], X["autres"], MIN, 1.0, 3400, 4200); choc(X["autres"], .8); synthe(X["autres"], X["vingt"], MIN, 1.08, 3800, 4800, basse=1.08); choc(X["tout"], .7)
synthe(X["vingt"], X["heures"], MIN[2:], .9, 1900, 4600, basse=.8); choc(X["heures"], .8); synthe(X["heures"], X["calme"] - .30, MAJ, 1.05, 4600, 5200, oct_=0)
# plus rien ; il parle doucement ; le synthé repart lentement et reprend sa vitesse
synthe(X["bord"], X["recompte"], MIN, .62, 1100, 2300, basse=0, depart=3.2); nappe(X["bord"], X["recompte"] - .05, [38, 45, 50, 53], .8, 520, 1.2, .1)
choc(X["recompte"], .7); synthe(X["recompte"], X["t3"], MIN[1:], 1.0, 2400, 3800); synthe(X["t3"], X["go"], (MIN[3],), 1.0, 3000, 6500, basse=.9, oct_=0)
synthe(X["go"] + .02, DUR - .02, MAJ, 1.15, 5600, 7000, basse=1.1, mesures=1)
b = 16 * .1185
for k in range(int((DUR - X["go"]) / b) + 1):
    t = X["go"] + .04 + b * k; ac = MAJ[k % 4]
    if t < DUR - .3: nappe(t, min(DUR - .1, t + b), ac[1:6], 1.25, 3200, .04, .08); [pose(MU, t, cuivre(n_, min(b, DUR - t)), .055, pn, .4) for n_, pn in ((ac[1], 0), (ac[2], -.4), (ac[3], .4), (ac[5], 0))]

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; calme = np.zeros(N); a, b = int((X["calme"] + .2) * SR), int((X["recompte"] - .1) * SR); calme[a:b] = 1; calme = np.clip(filt(calme, 6, o=1), 0, 1); v = traite_voix(filt(v, 95, "high", o=4), N); crie = np.tanh(2.1 * (v + .35 * filt(v, [2200, 5200], "band"))) * .60; v = v * calme * .92 + crie * (1 - calme)      # quand il crie : voix plus dense et plus tranchante
voix = np.stack([v, v], 1); bus["reverb"] += voix * .05; rev = piece(bus["reverb"], N, 1.6, 4.0); env = filt(np.abs(v), 5, o=1); duck = (1 - .62 * np.clip(env / .08, 0, 1))[:, None]; vide = np.ones(N); vide[int((X["calme"] + .02) * SR):int((X["bord"] - .1) * SR)] = .55; vide[int((X["t2"] + .05) * SR):int((X["t1"] + .45) * SR)] = .8; vide[int((X["go"] + .03) * SR):int((X["go"] + .72) * SR)] = .60      # la voix passe devant
bus[MU] += .35 * filt(bus[MU], 2600, "high", 1)
fond = (bus[MU] * 1.30 * (1 - .55 * (1 - duck)) + (bus[B] * .72 + bus[Q] * .9) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck)) * filt(vide, 20, o=1)[:, None].clip(0, 1); f0 = filt(fond, 26, "high"); fond = f0; mix = fond + voix * 1.08
mix[-int(.03 * SR):] *= np.linspace(1, .3, int(.03 * SR))[:, None]; mix = np.tanh(mix * 1.10) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
if os.environ.get("PISTES"): [sf.write(f"{os.environ['PISTES']}_{k}.wav", x, SR) for k, x in (("musique", bus[MU] * .5), ("voix", voix * 1.08), ("fond", fond))]      # pistes séparées, pour les mesurer
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
if os.environ.get("NIVEAUX"):
    R = sorted(X.items(), key=lambda q: q[1]) + [("", DUR)]
    for (a, t0), (_, t1) in zip(R, R[1:]):
        if t1 - t0 > .3: z = slice(int(t0 * SR), int(t1 * SR)); h = ~m[z]; print(f"{t0:6.2f} {a:9s} ensemble {db(mix[z]):6.1f} dB, voix {db(voix[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond pendant la voix {db(fond[z][m[z]]) if m[z].sum() > 2000 else 0:6.1f}, fond hors voix {db(fond[z][h]) if h.sum() > 2000 else 0:6.1f} dB")
