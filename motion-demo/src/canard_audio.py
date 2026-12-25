"""Bande-son du film « canard ». Usage : python canard_audio.py build/canard.json build/canard.wav
Une contrebasse en swing qui presse le pas avec les gobelets. Aucun bruit ne signale le passage du canard : le piège doit rester loyal, mais discret."""
import json, os, sys
import soundfile as sf
from synthe import *
I = json.load(open(sys.argv[1])); DUR = float(I["duree"]); N = int(SR * DUR); X = I["reperes"]; B = "bruit"
A = os.path.join(os.path.dirname(__file__), "..", "assets", "canard"); bus = {k: np.zeros((N, 2)) for k in ("musique", "bruit", "motif", "reverb")}
def pose(b, t, x, g=1.0, pan=0.0, rev=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]; p = (np.clip(pan, -1, 1) + 1) * np.pi / 4; st = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.414 * g; bus[b][i:i + len(x)] += st
    if rev: bus["reverb"][i:i + len(x)] += st * rev
def bois(f, d=.12, k=38): t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t * 60)) * np.exp(-t * k) + filt(rng.standard_normal(len(t)), [1200, 5200], "band") * np.exp(-t * 260) * .5
def glisse(f0, f1, d, k=7): u = T(d); return np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, d], [f0, f1])) / SR) * np.exp(-u * k) * np.minimum(1, u / .004) * np.minimum(1, (d - u) / .02)
def frotte(d, f): t = T(d); n = rng.standard_normal(len(t)); return filt(n, [f, f * 3.2], "band") * np.sin(np.pi * t / d) ** 1.4 * (1 + .25 * np.sin(2 * np.pi * 31 * t))          # gobelet qui glisse sur la nappe
def coin(f=310, d=.24):                                                                       # le canard : anche nasillarde passée dans deux résonances
    t = T(d); u = t / d; h = f * (1.05 - .30 * u + .10 * np.exp(-u * 18)); ph = 2 * np.pi * np.cumsum(h) / SR; x = 2 * ((ph / (2 * np.pi)) % 1) - 1; x = x * (.72 + .28 * np.sign(np.sin(ph / 2))) + .10 * rng.standard_normal(len(t))
    y = 1.0 * filt(x, [950, 1450], "band") + .7 * filt(x, [2300, 3100], "band") + .25 * filt(x, [420, 700], "band"); return np.tanh(y * 3) * np.minimum(1, t / .008) * np.clip((1 - u) / .35, 0, 1) ** 1.2 * .5
def bande(d, sens=1):                                                                         # bande magnétique rembobinée
    t = T(d); u = t / d; v = np.sin(np.pi * np.clip(u, 0, 1)) ** .6; f = 260 + 1500 * v; ph = np.cumsum(f) / SR; x = np.sin(2 * np.pi * ph) * .35 + np.sin(2 * np.pi * ph * 1.51 + 2 * np.sin(2 * np.pi * 23 * t)) * .3; hache = .55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(9 + 16 * v) / SR)); hache = filt(hache, 160, o=1)
    return (filt(x, [300, 3800], "band") * hache + .22 * filt(rng.standard_normal(len(t)), [1200, 5200], "band") * hache) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .05)
def coeur(g=1.0): x = np.zeros(int(.42 * SR)); a = grave(.2, 52, 22, 55); x[:len(a)] += a; b = grave(.2, 46, 24, 40) * .7; i = int(.17 * SR); x[i:i + len(b)] += b; return x * g
MINEUR = (72, 75, 77, 79, 82, 84, 87)                                                          # do mi♭ fa sol si♭ do ... : six pièges, la septième note manque
for s in I["sons"]:
    t, y, i = s["t"], s["type"], s.get("i", 0)
    if y == "debut": pose(B, t, bois(620, .1, 50), .22, 0, .3)
    elif y == "pose": pose(B, t, bois(300, .16, 30), .42, 0, .25); pose(B, t, grave(.25, 70, 20, 60), .36)
    elif y == "glisse": d = s["d"]; q = min(1, i / 16); p = (s["a"] + s["b"] - 2) * .4; pose(B, t, frotte(d * .96, 420 + 420 * q), .13 + .07 * q, p, .1); pose(B, t + d * .93, bois(260 + 18 * (i % 5), .07, 60), .13 + .05 * q, p, .12)
    elif y == "stop": pose(B, t, bois(240, .2, 24), .50, 0, .4); pose(B, t, grave(.5, 48, 10, 80), .62, 0, .2); pose(B, t, claque(), .16, 0, .5)
    elif y == "choix": pose("motif", t, pince(67 + 3 * i, .5, 3000), .20, (i - 1) * .6, .5); pose(B, t, clic(1100 + 130 * i), .16, (i - 1) * .6)
    elif y == "tic": pose(B, t, clic(1500 + 250 * (i == 2), .05, 90), .28, 0, .3); [pose(B, t + dt, coeur(), .42) for dt in (.02, .52)]
    elif y == "revele": pose(B, t, glisse(300, 720, .16, 9), .20, -.4, .3); [pose("motif", t + .05 * k, verre(n, 2.0), .13, -.4 + .15 * k, .8) for k, n in enumerate((67, 72, 76, 79, 84))]
    elif y == "coupe": pose(B, t, glisse(330, 55, .7, 3.0), .26, 0, .4); pose(B, t + .05, grave(1.1, 40, 4.5, 70), .60, 0, .3)
    elif y == "coin": g = s["g"]; pose(B, t, coin(), .34 * g, 0, .35); pose(B, t + .27, coin(285, .30), .30 * g, 0, .35)
    elif y == "rembobine": pose(B, t, bande(s["d"]), .17 if s.get("long") else .20, 0, .25); pose(B, t + s["d"] - .03, bois(300, .16, 30), .34, 0, .2)
    elif y == "pas": pose(B, t, glisse(620 + 60 * (i % 2), 900 + 60 * (i % 2), .07, 22), .10, -.5 + .2 * i, .4)
    elif y == "piege": n = MINEUR[i]; pose("motif", t, verre(n, 1.9), .20, .3, .7); pose("motif", t, pince(n - 12, .6, 3200), .14, .3, .4); pose(B, t, clic(1700, .03), .16, .2)
    elif y == "septieme": [pose("motif", t + .13 * k, verre(n, 1.6), .14, -.3 + .1 * k, .9) for k, n in enumerate(MINEUR[:6])]
    elif y == "fenetre": pose(B, t, air(.62, .55, 180, 3000), .24, 0, .2); pose(B, t + .44, grave(.4, 52, 12, 60), .22, 0, .1)
    elif y == "panneau": pose(B, t, air(.5, .5, 300, 2600), .15, .2 * (-1) ** i, .15)
    elif y == "accelere": d = s["d"]; pose(B, t, bande(d), .075, 0, .3); [pose(B, t + d * k / 22, bois(300 + 14 * k, .05, 80), .08, .6 * np.sin(k * 2.1), .1) for k in range(22)]
    elif y == "zoom": pose(B, t, air(.7, .75, 200, 3600), .24, 0, .3); pose(B, t + .55, grave(.6, 46, 8, 80), .42, 0, .3)
    elif y == "choisit": pose(B, t, clic(900, .06, 80), .30, 0, .5); pose(B, t, grave(.8, 42, 6, 80), .55, 0, .3); pose("motif", t + .05, verre(75, 2.2), .12, 0, .9)
    elif y == "gorille": pose(B, t, grave(.35, 58, 13, 60), .50, -.7 + .2 * i, .15)
    elif y == "tuile": pose(B, t, bois(380 + 45 * i, .09, 50), .24, (i % 3 - 1) * .5, .2)
    elif y == "coche": pose("motif", t, pince(MINEUR[i], .5, 3400), .15, (i % 3 - 1) * .4, .5); pose(B, t, clic(1500 + 90 * i, .03), .14)

# ---------- musique : contrebasse, claquements de doigts, vibraphone ; do mineur, croches ternaires ----------
def contre(n, d=.5): t = T(d); f = midi(n) * (1 + .012 * np.exp(-t * 40)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .45 * np.sin(2 * ph) * np.exp(-t * 6) + .20 * np.sin(3 * ph) * np.exp(-t * 11) + .10 * np.sin(5 * ph) * np.exp(-t * 20); return np.tanh(1.5 * x * np.exp(-t * 3.6)) * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .04) + filt(rng.standard_normal(len(t)), [700, 2600], "band") * np.exp(-t * 170) * .10
def doigts(): t = T(.14); return filt(rng.standard_normal(len(t)), [1500, 3600], "band") * (np.exp(-t * 62) + .5 * np.exp(-np.abs(t - .009) * 420)) * 1.3
def vibra(n, d=1.1): t = T(d); f = midi(n); return (np.sin(2 * np.pi * f * t) + .28 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 18)) * np.exp(-t * 3.2) * (1 + .22 * np.sin(2 * np.pi * 5.2 * t)) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .1)
LIGNE = [36, 39, 41, 42, 43, 46, 43, 39, 36, 34, 32, 34, 31, 35, 38, 41]; ACC = ([60, 63, 67, 70], [60, 63, 67, 70], [56, 60, 63, 67], [59, 62, 65, 68])
def swing(t0, t1, bpm0, bpm1=None, niveau=lambda t: 1.0, k0=0, melodie=True):
    """niveau : 0 = basse seule, 1 = doigts et balais, 2 = grosse caisse et accords"""
    t, k = t0, k0; bpm1 = bpm1 or bpm0
    while t < t1 - .08:
        b = 60 / (bpm0 + (bpm1 - bpm0) * (t - t0) / max(.1, t1 - t0)); v = niveau(t); n = LIGNE[k % 16]; pose("musique", t, contre(n + 12, min(b * 1.05, t1 - t + .05)), .20, 0, .10)
        if k % 4 == 3 and t + b * .67 < t1: pose("musique", t + b * .67, contre(LIGNE[(k + 1) % 16] + 11, b * .34), .13, 0, .1)
        if k % 2: pose("musique", t, doigts(), .13, .25, .5)
        if v >= 1:
            for q, g in ((0, .05), (.67, .035)) if k % 2 else ((0, .05),): t + q * b < t1 and pose("musique", t + q * b, charley(.10, 38), g, -.35)
        if v >= 2:
            pose("musique", t, grave(.26, 50, 16, 80), .34 if k % 2 == 0 else .20)
            if k % 4 in (1, 2) and t + b * .67 < t1: [pose("musique", t + b * .67, vibra(m, .5) * np.exp(-T(.5) * 5), .038, -.4 + .25 * j, .5) for j, m in enumerate(ACC[k // 4 % 4])]
        elif melodie and k % 8 in (4, 5): pose("musique", t + b * .67, vibra(ACC[k // 4 % 4][(k * 3) % 4] + 12, .9), .045, .35, .7)
        t += b; k += 1
    return k
def nappe(t0, d, notes, g, coupe, att=.8, rel=1.0):
    if d < .3: return
    t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose("musique", t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.6 for h in range(1, 6)) * env, coupe) * g, .045, pn, .45)
k = swing(.0, X["jeu"], 104, 104, lambda t: 0); k = swing(X["jeu"], X["vite"], 112, 126, lambda t: 1 if t < X["vite"] - 5 else 2, k); swing(X["vite"], X["stop"] - .05, 140, 176, lambda t: 2, k)
t = X["vite"]                                                                                  # le cœur accélère sous le mélange rapide
while t < X["stop"] - .1: q = (t - X["vite"]) / (X["stop"] - X["vite"]); pose("musique", t, coeur(), .30 + .25 * q); t += .80 - .38 * q
nappe(X["vite"], X["stop"] - X["vite"] - .3, [36, 48, 55], .5, 420, 2.5, .25); nappe(X["stop"] + .1, X["revele"] - X["stop"] - .4, [36, 43], .5, 260, .4, .3)
swing(X["revele"] + .10, X["coupe"], 120, 120, lambda t: 2); nappe(X["coupe"] + .3, X["question"] - X["coupe"] - .5, [36, 48, 51, 55], .6, 420, .8, .4)
nappe(X["question"], X["ralenti"] - X["question"] - .2, [36, 48, 54], .45, 500, .4, .3); swing(X["ralenti"] + .5, X["ecrans"], 78, 78, lambda t: 0, 0, False)
swing(X["ecrans"], X["cerveau"] - .25, 112, 112, lambda t: 2 if t < X["tout"] - .1 else 1); nappe(X["cerveau"], X["gorille"] - X["cerveau"] - .1, [32, 51, 56, 60, 63], .75, 900, .4, .6)
swing(X["gorille"], X["bilan"] - .1, 100, 100, lambda t: 1, 0, False); swing(X["bilan"], X["septieme"] - .15, 112, 112, lambda t: 2); nappe(X["septieme"], X["rembobine"] - X["septieme"] - .1, [31, 53, 59, 62, 65, 68], .85, 1200, .3, .4)

# ---------- mixage ----------
v, sr = sf.read(f"{A}/voix.wav"); assert sr == SR; v = traite_voix(v, N); voix = np.stack([v, v], 1); bus["reverb"] += voix * .03
rev = piece(bus["reverb"], N, 1.5, 4.6); env = filt(np.abs(v), 5, o=1); duck = (1 - .55 * np.clip(env / .07, 0, 1))[:, None]
fond = bus["musique"] * .95 * duck + (bus["bruit"] * .74 + bus["motif"] * .85) * (.42 + .58 * duck) + rev * .42 * (.35 + .65 * duck); mix = fond + voix
mix[-int(.06 * SR):] *= np.linspace(1, 0, int(.06 * SR))[:, None]; mix = np.tanh(mix * 1.12) * .9; sf.write(sys.argv[2], mix, SR, subtype="PCM_24")
m = env > .035; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f"{DUR:.2f} s | crête {np.abs(mix).max():.2f} | voix {db(voix[m]):.1f} dB, fond {db(fond[m]):.1f} dB pendant la voix")
