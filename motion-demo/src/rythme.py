"""Rythme de la voix, partagé par les vidéos explicatives : silences resserrés ou allongés, mots recalés sur le son réel."""
import json, subprocess, tempfile
import numpy as np, soundfile as sf
def ouvre(d): return json.load(open(f"{d}/voix.json")), *sf.read(f"{d}/voix.wav")
def resserre(L, a, sr, dedans={}, vides={}):
    """Une phrase = (son, mots datés depuis son début). dedans : silence interne le plus long admis par ligne (.45 s sinon) ; vides : (ligne, mot) -> silence exact avant ce mot."""
    h = sr // 100; env = np.array([np.sqrt((a[k:k + h] ** 2).mean()) for k in range(0, len(a) - h, h)]); fort = env > np.percentile(env, 95) * 10 ** (-32 / 20); morceaux = []
    for i, l in enumerate(L):
        g, dr = l["t"] - .05, l["t"] + l["dur"] + .14; v = fort[int(g * 100): int(dr * 100)]; ks = np.where(v)[0]; sil = [[g + (x + 1) / 100, g + y / 100] for x, y in zip(ks, ks[1:]) if y - x > 16]
        if len(ks) and ks[0] > 20: g += ks[0] / 100 - .05                             # silence ou souffle faible pris avec le début de la phrase
        if sil and sil[0][0] - l["t"] < .12: g = sil[0][1] - .05; sil = sil[1:]          # souffle isolé avant la phrase
        maxi = dedans.get(i, .45); voulu, debut = {}, {}
        for (li, k), d in vides.items():
            if li == i:
                x = l["mots"][k][1]; s = min(sil, key=lambda z: min(abs(z[0] - x), abs(z[1] - x)), default=None); assert s and s[0] - .35 < x < s[1] + .35, f"pas de silence avant le mot {k} de la ligne {i}"; voulu[tuple(s)] = d; debut[k] = s[1]
        coupes = [((x + y - (y - x - m)) / 2, (x + y + (y - x - m)) / 2) for x, y in sil for m in [voulu.get((x, y), maxi)] if y - x > m]; ajouts = [((x + y) / 2, d - (y - x)) for (x, y), d in voulu.items() if d > y - x]
        n = int(.02 * sr); seg = np.zeros(0); bords = [(g, 0)] + sorted([(c, 0) for c, _ in ajouts] + [(e, 1) for _, e in coupes]); fins = sorted([c for c, _ in coupes] + [c for c, _ in ajouts]) + [dr]; plus = dict(ajouts)
        for (x, _), y in zip(bords, fins):
            q = a[int(x * sr): int(y * sr)].copy(); q[:n] *= np.linspace(0, 1, n); q[-n:] *= np.linspace(1, 0, n); seg = np.concatenate([seg, np.zeros(int(plus.get(x, 0) * sr)), q])
        nouveau = lambda x: x - g - sum(min(max(x - c, 0), e - c) for c, e in coupes) + sum(d for c, d in ajouts if x > c); mots, avant = [], -1
        for k, (w, x, y) in enumerate(l["mots"]):
            x = debut.get(k) or next((e for c, e in sil if c - .15 < x < e), max(x, g + .05)); x = nouveau(x); x = avant + .16 if x <= avant + .02 else x; avant = x; mots.append([w, x, max(nouveau(y), x + .08)])
        morceaux.append((seg, mots))
    return morceaux
def etire(x, k, sr):
    with tempfile.TemporaryDirectory() as d: sf.write(d + "/a.wav", x, sr, subtype="FLOAT"); subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", d + "/a.wav", "-af", f"atempo={k}", "-c:a", "pcm_f32le", d + "/b.wav"], check=True); return sf.read(d + "/b.wav")[0]
def force(x): x = np.abs(x); return np.sqrt(np.mean(x[x > .08 * np.percentile(x, 99.5)] ** 2))
def ralentis(m, lenteur, sr):
    """Phrases dites trop vite : débit réduit. Un souffle long avant le premier mot est coupé."""
    m = [(etire(x, lenteur[i], sr), [[w, u / lenteur[i], v / lenteur[i]] for w, u, v in mots]) if i in lenteur else (x, mots) for i, (x, mots) in enumerate(m)]
    for i, (x, mots) in enumerate(m):
        if mots[0][1] > .25: c = mots[0][1] - .06; x = x[int(c * sr):].copy(); n = int(.03 * sr); x[:n] *= np.linspace(0, 1, n); m[i] = (x, [[w, u - c, v - c] for w, u, v in mots])
    return m
def suspend(ligne, k, vide, sr):
    """Phrase laissée en suspens : coupe au creux le plus faible juste avant le mot k (idéalement un p, un t, un k) et y met un silence."""
    x, mots = ligne; c = mots[k][1]; h = sr // 200; a, b = int((c - .09) * sr), int((c + .06) * sr); j = min(range(a, b - h, h // 2), key=lambda q: np.sqrt((x[q:q + h] ** 2).mean())) + h // 2; n = int(.012 * sr)
    g, d = x[:j].copy(), x[j:].copy(); g[-n:] *= np.linspace(1, 0, n); d[:n // 3] *= np.linspace(0, 1, n // 3); t = j / sr; return np.concatenate([g, np.zeros(int(vide * sr)), d]), [[w, u, min(v, t)] if i < k else [w, max(u, t) + vide, v + vide] for i, (w, u, v) in enumerate(mots)]
def egalise(m): ref = np.median([force(x) for x, _ in m]); return [(x * (ref / force(x)) ** .85, mots) for x, mots in m]      # une prise baisse peu à peu : même force partout
def place(L, morceaux, silences, sr):
    """Pose chaque phrase après son silence ; renvoie les lignes datées, la piste et l'instant de fin."""
    t, lignes, piste = 0.0, [], []
    for i, (seg, mots) in enumerate(morceaux):
        t += silences[i]; piste.append((t, seg)); lignes.append(dict(texte=L[i]["texte"], t=round(t + .05, 3), dur=round(len(seg) / sr - .19, 3), mots=[[w, round(t + x, 3), round(t + y, 3)] for w, x, y in mots])); t += len(seg) / sr - .16
    return lignes, piste, t
def ecrit(d, lignes, piste, fin, sr):
    tout = np.zeros(int((fin + 1) * sr))
    for t0, seg in piste: j = int(t0 * sr); tout[j:j + len(seg)] += seg
    sf.write(f"{d}/voix.wav", tout / np.abs(tout).max() * .9, sr); json.dump(lignes, open(f"{d}/voix.json", "w"), ensure_ascii=False, indent=1); open(f"{d}/voix.js", "w").write("window.VOIX = " + json.dumps(lignes, ensure_ascii=False) + ";\n")
    for l in lignes: print(f"{l['t']:6.2f} {l['dur']:5.2f}  " + " ".join(f"{w}@{x:.2f}" for w, x, _ in l["mots"]))
