"""Instruments communs aux bandes-son « néon » (decolle, creuse) : coups, tôles, moteur de fusée, synthé en doubles croches, basse tenue, cuivres.
Usage : from sons_neon import *, puis bus = ouvre(nombre d'échantillons) ; pose(piste, instant, son, volume, gauche-droite, écho) range chaque son dans sa piste."""
from synthe import *
B, Q, MU = "bruit", "motif", "musique"; bus = {}; N = 0
def ouvre(n):
    global N
    N = n; bus.update({k: np.zeros((n, 2)) for k in (MU, B, Q, "reverb", "faux")}); return bus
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
VAGUE = (1, 2, 3, 4, 5, 6, 2, 3, 4, 5, 6, 7, 5, 4, 6, 3)      # deux montées de six notes, puis quatre qui redescendent
def synthe(t0, t1, prog, g=1.0, c0=2600, c1=None, basse=1.0, oct_=0, pas=.1185, depart=0, mesures=2, vague=VAGUE):
    """de t0 à t1 ; c0 -> c1 : le filtre s'ouvre ; basse : son niveau ; oct_ : demi-tons en plus ; depart : secondes pour passer d'un rythme lent au rythme normal"""
    c1 = c1 or c0; t, k, n = t0, 0, max(1, round((t1 - t0) / pas)); pas = (t1 - t0) / n if not depart else pas
    while t < t1 - .02:
        q = (t - t0) / (t1 - t0); d = pas * (1 + 1.4 * max(0, 1 - (t - t0) / depart) ** 1.5) if depart else pas; ac = prog[(k // (16 * mesures)) % len(prog)]; m = ac[vague[k % 16]] + 12 + oct_; c = c0 * (c1 / c0) ** q; fort = 1.25 if k % 16 in (0, 6, 12) else .92; d_ = min(d, t1 - t)
        x = note(m, d_, c); pose(MU, t, x, .075 * g * fort, -.35, .16); pose(MU, t + 1.5 * d, note(m, d_, c * .6), .030 * g * fort, .65, .22) if t + 1.5 * d + d_ < t1 else None
        if k % 16 in (0, 6, 12): pose(MU, t, note(m - 12, d_, c * .7), .030 * g, .2, .1)
        if basse and k % (16 * mesures) == 0: dd = min(16 * mesures * pas, t1 - t); u = T(dd + .12); y = tenue(ac[0], dd); pose(MU, t, y * (.86 + .14 * np.cos(2 * np.pi * u / (4 * pas)))[:len(y)], .165 * basse)
        t += d; k += 1
def nappe(t0, t1, notes, g, coupe, att=.6, rel=.5):
    d = t1 - t0; t = T(d + rel); env = np.minimum(1, t / att) * np.minimum(1, (d + rel - t) / rel)
    for n in notes:
        for det, pn in ((-.06, -.7), (.05, .7)): pose(MU, t0, filt(sum(np.sin(2 * np.pi * midi(n + det) * h * t + rng.uniform(0, 6)) / h ** 1.4 for h in range(1, 9)) * env, coupe) * g, .045, pn, .45)
def choc(t, g=.8): pose(MU, t, grave(1.6, 38, 2.6, 120), g, 0, .3); pose(MU, t, bruit(1.0, 60, 700) * np.exp(-T(1.0) * 6), .5 * g, 0, .5)
