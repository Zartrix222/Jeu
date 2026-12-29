"""Montage d'une voix qui sonne vraie : on garde les prises continues, avec leurs respirations, leurs silences et leurs écarts de force.
Rien n'est recollé mot à mot ni nivelé. On ajoute seulement : une pause là où l'image en a besoin (remplie du bruit de la pièce, jamais de silence absolu), et une reprise de souffle entre deux idées.
Texte à dire : « *mot » = mot dit mais absent des sous-titres ; « _mot » = mot des sous-titres que la voix avale (« Il y a » dit « y a »)."""
import json, os, re
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly
from alignement import Aligneur
def dit(l): s = " ".join(m.lstrip("*") for m in l.split() if m[0] != "_"); return re.sub(r"([.!?] )([a-zà-ÿ])", lambda z: z[1] + z[2].upper(), s)
def fond(a, b, n):                                        # raccord en fondu croisé de n échantillons
    if len(a) < n or len(b) < n: return np.concatenate([a, b])
    k = np.linspace(0, np.pi / 2, n); return np.concatenate([a[:-n], a[-n:] * np.cos(k) + b[:n] * np.sin(k), b[n:]])
def niveau(x, sr, ms=10): h = int(sr * ms / 1000); n = len(x) // h; return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9), h
def retouche(x, mots, plan, sr):
    """plan : (instant, secondes ajoutées, secondes retirées, mot) ; on coupe au plus calme et on raccorde en fondu"""
    f = int(.012 * sr); mots = [list(m) for m in mots]
    for c, plus, moins, p in sorted(plan, reverse=True):
        j = int(c * sr); d = plus - moins; g, q = (x[:j], x[j:]) if plus else (x[:int((c - moins / 2) * sr)], x[int((c + moins / 2) * sr):]); g = fond(g, np.zeros(int(plus * sr) + f), f) if plus else g; x = fond(g, q, f)
        for m in mots[p:]: m[0] += d - f / sr; m[1] += d - f / sr
    return x, mots
def bords_(x, sr, u, v):
    """du vrai début au vrai bout du son : l'alignement tombe souvent un peu trop tard sur une attaque, un peu trop tôt sur une fin, et rognerait le mot"""
    d, h = niveau(x, sr, 5); ref = np.percentile(d, 95); i, j = int(u * sr / h) + 4, min(len(d) - 1, int(v * sr / h) - 4); a, b = i, j
    while a > 0 and i - a < 90 and d[max(0, a - 6):a + 1].max() > ref - 44: a -= 1
    while b < len(d) - 1 and b - j < 160 and d[b:b + 9].max() > ref - 46: b += 1
    return max(0, a * h / sr - .02), min(len(x) / sr, b * h / sr + .05)
def calme(d, h, sr, a, b, seuil):
    """le plus long silence entre a et b : (milieu, durée), en secondes"""
    k = d[int(a * sr / h):int(b * sr / h)] < seuil; m = np.where(np.diff(np.r_[0, k.astype(int), 0]))[0].reshape(-1, 2)
    if not len(m): return 0, 0
    i, j = max(m, key=lambda q: q[1] - q[0]); return a + (i + j) / 2 * h / sr, (j - i) * h / sr
def souffles(x, sr, mots):
    """les respirations de la prise : du bruit d'air, plus faible que la voix, entre deux mots"""
    d, h = niveau(x, sr); ref = np.percentile(d, 95); r = []
    for u, v in [(0, mots[0][0])] + [(p[1], q[0]) for p, q in zip(mots, mots[1:])]:
        a, b = int(u * sr / h) + 2, int(v * sr / h) - 2; k = [i for i in range(a, b) if ref - 48 < d[i] < ref - 17]
        if len(k) < 14: continue
        s = max(np.split(np.array(k), np.where(np.diff(k) > 2)[0] + 1), key=len)
        if len(s) < 14: continue
        y = x[s[0] * h:(s[-1] + 1) * h]; S = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2; f = np.fft.rfftfreq(len(y), 1 / sr); air = S[f > 700].sum() / S.sum()
        if air > .45: r.append((s[0] * h / sr, (s[-1] + 1) * h / sr, float(d[s].max() - ref), float(air)))
    return r
def ponctue(script, M, p):
    """ce qui suit le mot n° p : « p » fin de phrase, « v » virgule ou deux-points, sinon rien (le ! et le ? sont écrits après une espace)"""
    i = M[p][0]; k = p - next(j for j, q in enumerate(M) if q[0] == i); r = script[i].split(); n = -1
    for j, m in enumerate(r):
        n += m[0] != "_" and any(c.isalnum() for c in m)
        if n == k: s = m[-1] if not m[-1].isalnum() else r[j + 1] if j + 1 < len(r) and not any(c.isalnum() for c in r[j + 1]) else ""; return "p" if s and s in ".!?" else "v" if s and s in ",:" else "p" if j + 1 == len(r) else ""
def assemble(prises, script, groupes, choix, ecarts, pauses={}, serre={}, gains={}, sortie=None, maxi=.75, respire=(0, 0), forces=None, coupe=0, air=None, net=True):
    """prises/idee_<graine>_<gg>.wav : une prise continue par groupe. ecarts : silence avant chaque groupe ; pauses : (ligne, mot) -> secondes ajoutées avant ce mot ; serre : (ligne, mot) -> silence le plus long admis avant ce mot ; respire : silence minimum après une phrase, après une virgule (ou un dictionnaire : une paire par ligne, la clé None pour les autres) ; forces : volume voulu de chaque groupe, en dB (sinon celui des prises, multiplié par gains) ; net : ne coupe et n'allonge que dans un vrai silence, jamais dans un son (sinon la pause est ignorée, et c'est écrit) ; coupe : retire tout ce qui est plus grave (ronflement du modèle), en Hz ; air : fichier de reprises de souffle séparées par du silence, posées avant les phrases qui en ont besoin"""
    al = Aligneur(os.environ["ACCENT"]); lignes, piste, t, reserve = [], [], 0., []; lus, departs = [], []
    for g0, g1, *_ in groupes:
        x, sr = sf.read(f"{prises}/idee_{choix[g0]}_{g0:02d}.wav"); x = x if x.ndim == 1 else x.mean(1); x = sosfiltfilt(butter(4, coupe, "high", fs=sr, output="sos"), x) if coupe else x; M = [(i, m) for i in range(g0, g1 + 1) for m in script[i].split() if m[0] != "_" and any(c.isalnum() for c in m)]
        r = al.mots(x, sr, [m.lstrip("*") for _, m in M]); s = souffles(x, sr, r); x = x * (.10 * 10 ** (forces.get(g0, 0) / 20) / np.sqrt((x[np.abs(x) > .12 * np.percentile(np.abs(x), 99)] ** 2).mean())) if forces is not None else x; lus.append((x, sr, M, r, s)); reserve += [(x[int(a * sr):int(b * sr)], b - a, n) for a, b, n, _ in s if .16 < b - a < .55 and n > -40]
    reserve.sort(key=lambda q: -q[2]); print(len(reserve), "respirations dans les prises :", " ".join(f"{q[1]:.2f}s/{q[2]:.0f}dB" for q in reserve[:12]))
    for n, ((g0, g1, *_), (x, sr, M, r, s)) in enumerate(zip(groupes, lus)):
        deb = next((a for a, b, *_ in s if b < r[0][0] + .02), None); c0 = max(0, (deb if deb is not None else r[0][0]) - .06); c1 = min(len(x) / sr, r[-1][1] + .30); c0, c1 = bords_(x, sr, r[0][0] if deb is None else deb, r[-1][1]) if net else (c0, c1); y = x[int(c0 * sr):int(c1 * sr)].copy(); w = [[a - c0, b - c0] for a, b in r]
        k = int(.02 * sr); y[:k] *= np.linspace(0, 1, k); k = min(len(y), int(.16 * sr)); y[-k:] *= np.linspace(1, 0, k) ** 1.5; d, h = niveau(y, sr, 5); creux = np.percentile(d, 95) - 34; rang = {}
        for q, (i, m) in enumerate(M): rang.setdefault(i, []).append(q)
        plan = []                                          # retouches de durée, de la fin vers le début
        for i, qs in rang.items():
            rp = respire.get(i, respire[None]) if isinstance(respire, dict) else respire; vus = [q for q in qs if M[q][1][0] != "*"]; noms = script[i].split(); idx = [j for j, m in enumerate([m for m in noms if m[0] != "*" and any(c.isalnum() for c in m)]) if m[0] != "_"]
            for j, q in zip(idx, vus):
                p = q - 1 if q and M[q - 1][1][0] == "*" and M[q - 1][0] == i else q; dp = pauses.get((i, j), 0); lim = serre.get((i, j), maxi)
                if p == 0: continue
                u, v = w[p - 1][1], w[p][0]; vide = v - u; mini = dict(p=rp[0], v=rp[1]).get(ponctue(script, M, p - 1)); dp = dp if mini is None else max(dp, mini - vide); v = min([v] + [a_ - c0 + .02 for a_, *_ in s if u - .05 < a_ - c0 < v])      # on coupe avant la reprise de souffle, qui reste collée au mot suivant
                if net and (dp > 0 or vide > lim):
                    c, long = calme(d, h, sr, max(0, u - .12), v + .06, creux)
                    if long >= .06: plan.append((c, dp if dp > 0 else 0, max(0, min(vide - lim, long - .05)) if dp <= 0 else 0, p))
                    elif dp > .02: print(f"pause ignorée, aucun silence avant « {M[p][1]} » (ligne {i}) : choisir une autre prise")
                elif dp > 0 or vide > lim: a, b = int((u - .04) * sr / h), max(int((v + .02) * sr / h), int((u - .04) * sr / h) + 1); c = (a + int(np.argmin(np.convolve(d, np.ones(3) / 3, "same")[a:b]))) * h / sr; plan.append((c, dp if dp > 0 else 0, max(0, vide - lim) if dp <= 0 else 0, p))
        y, w = retouche(x[int(c0 * sr):int(c1 * sr)].copy(), [[a - c0, b - c0] for a, b in r], plan, sr); k = int(.02 * sr); y[:k] *= np.linspace(0, 1, k); k = min(len(y), int((.04 if net else .16) * sr)); y[-k:] *= np.linspace(1, 0, k) ** 1.5; y *= gains.get(g0, 1)
        t += ecarts[g0]; t = max(0, t - w[0][0] + .06) if net else t
        if deb is None and n and reserve and ecarts[g0] > .38: z, dz, _ = reserve[(n * 3) % min(6, len(reserve))]; k = int(.03 * sr); z = z.copy() * gains.get(g0, 1) * .85; z[:k] *= np.linspace(0, 1, k); z[-k:] *= np.linspace(1, 0, k); piste.append((max(0, t - dz - .02), z))
        piste.append((t, y)); fp = [p for p in range(len(M)) if ponctue(script, M, p) == "p"]; departs += [(t + w[p][0], (w[p][0] - w[p - 1][1]) if p else ecarts[g0] + (.06 if net else w[0][0]), w[next(q for q in fp if q >= p)][1] - w[p][0], (forces or {}).get(g0, 0)) for p in range(len(M)) if p == 0 or ponctue(script, M, p - 1) == "p"]
        for i, qs in rang.items():
            vus = [q for q in qs if M[q][1][0] != "*"]; noms = [m for m in script[i].split() if m[0] != "*" and any(c.isalnum() for c in m)]; mots, it = [], iter(vus); parle = [next(it) if m[0] != "_" else None for m in noms]
            for j, m in enumerate(noms):
                q = parle[j]
                if q is None: s_ = next(z for z in parle[j:] if z is not None); a, b = w[s_][0] - .04, w[s_][0]
                else: a, b = w[q]
                mots.append([m.lstrip("_"), round(t + a, 3), round(t + max(b, a + .06), 3)])
            lignes.append(dict(texte=" ".join(m.lstrip("_") for m in script[i].split() if m[0] != "*"), t=mots[0][1], dur=round(mots[-1][2] - mots[0][1], 3), mots=mots))
        t += w[-1][1] if net else len(y) / sr - .30
    tout = np.zeros(int((t + 1.2) * sr))
    for u, y in piste: j = int(u * sr); tout[j:j + len(y)] += y[:len(tout) - j]
    if air:                                                # une reprise de souffle avant chaque phrase assez longue, si le silence le permet
        z, _ = sf.read(air); q = np.where(np.diff(np.r_[0, (np.convolve(np.abs(z), np.ones(480), "same") > 1e-4).astype(int), 0]))[0].reshape(-1, 2); q = [z[a:b] for a, b in q if b - a > .1 * sr]; n = 0
        for u, trou, duree, force in departs:
            c = next((q[(n + k) % len(q)] for k in range(len(q)) if len(q[(n + k) % len(q)]) / sr < trou - .14), None)
            if c is None or duree < 1.0: continue
            j = int((u - .035) * sr) - len(c); n += 1
            if j > 0: tout[j:j + len(c)] += c / np.sqrt((c ** 2).mean()) * .10 * 10 ** ((force * .6 - 25 - 2 * (n % 3 == 0)) / 20); print(f"souffle avant {u:.2f} s ({len(c) / sr:.2f} s)")
    # bruit de la pièce : même couleur que le fond des prises, très bas, sans trou
    rng = np.random.default_rng(3); b = rng.standard_normal(len(tout)); b = sosfiltfilt(butter(1, [90, 2600], "band", fs=sr, output="sos"), b); ref = np.sqrt((tout[np.abs(tout) > .05 * np.abs(tout).max()] ** 2).mean()); tout += b / b.std() * ref * 10 ** (-50 / 20)
    return lignes, tout / np.abs(tout).max() * .9, sr
