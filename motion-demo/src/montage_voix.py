"""Monte une prise à partir de plusieurs, phrase par phrase, comme en studio.
Usage : python montage_voix.py <film> sortie.wav prise1.wav prise2.wav ...   (ACCENT=<dossier wav2vec2 français> pour juger la prononciation ; SANS=15:6 écarte la phrase 15 de la prise 6)
Une phrase est notée sur sa prononciation, sa mélodie, son débit et sa hauteur par rapport aux autres prises ; changer de prise au milieu d'une idée coûte des points."""
import importlib, json, os, pickle, re, sys
import numpy as np, soundfile as sf, librosa
from scipy.signal import resample_poly
film = importlib.import_module(sys.argv[1] + "_voix"); import scroll_voix as sv
def phrases(p, w):
    """découpe une prise : une phrase = (son, début, fin) ; None si des mots manquent"""
    a, sr = sv.lire(p); d = sv.mots_dits(w, a, sr); voulu, t, r = sv.aligner(d); env = np.sqrt(np.convolve(a ** 2, np.ones(int(.02 * sr)) / int(.02 * sr), "same")); L = []
    bornes, t0 = {}, 0                                   # chaque idée est un fichier à part (prise_vox.py) : ses limites sont connues, rien à deviner
    for g0, g1, _ in getattr(film, "GROUPES", []):
        f = p.replace("prise_", "idee_")[:-4] + f"_{g0:02d}.wav"
        if os.path.exists(f): k = len(np.trim_zeros(sf.read(f)[0])); bornes[g0] = (t0, None); bornes[g1] = (bornes.get(g1, (None,))[0], t0 + k); t0 += k + int(.6 * sr)
    for i in range(len(sv.SCRIPT)):
        ks = [k for k, (l, _) in enumerate(voulu) if l == i]
        if any(t[k] is None for k in ks): L.append(None); continue
        d0, d1 = t[ks[0]][0], t[ks[-1]][1]; p0 = next((t[k][1] for k in range(ks[0] - 1, -1, -1) if t[k]), 0); n1 = next((t[k][0] for k in range(ks[-1] + 1, len(t)) if t[k]), len(a) / sr)
        calme = lambda u, v: int(u * sr) + int(np.argmin(env[int(u * sr): max(int(u * sr) + 1, int(v * sr))]))
        L.append((calme(max(0, p0 - .05), d0 + .06) if i else 0, calme(d1 - .06, n1 + .05) if i < len(sv.SCRIPT) - 1 else len(a), [sv.nu(x[0]) for x in d if d0 - .01 <= x[1] < d1 - .02]))
        g, h = bornes.get(i, (None, None)); L[-1] = (L[-1][0] if g is None else g, L[-1][1] if h is None else h, L[-1][2])
    return a, sr, L, r
def mesure(x, sr):
    y = resample_poly(x, 16000, sr); y = y / (np.abs(y).max() + 1e-9) * .7; f, _, _ = librosa.pyin(y, fmin=80, fmax=480, sr=16000, frame_length=1024, hop_length=160); v = f[~np.isnan(f)]
    e = librosa.feature.rms(y=y, frame_length=400, hop_length=160)[0]; fort = np.where(e > e.max() * .03)[0]; duree = (fort[-1] - fort[0]) / 100 if len(fort) > 1 else .1
    if len(v) < 8: return dict(haut=np.nan, etendue=0, duree=duree)
    s = 12 * np.log2(v / 200); return dict(haut=float(np.median(s)), etendue=float(np.percentile(s, 92) - np.percentile(s, 8)), duree=duree)
def accent():
    d = os.environ.get("ACCENT")
    if not d: return lambda x, sr, t: (0.0, 0.0, "")
    import torch, torchaudio.functional as AF; from transformers import Wav2Vec2ForCTC
    m = Wav2Vec2ForCTC.from_pretrained(d).eval(); V = json.load(open(d + "/vocab.json")); B = m.config.pad_token_id
    def f(x, sr, t):
        c = [V[k] for k in re.sub(r"\s+", "|", re.sub(r"[^a-zàâçéèêëîïôûùüœæ' -]", " ", t.lower().replace("’", "'")).strip()) if k in V]; y = torch.from_numpy(resample_poly(np.pad(x, int(.15 * sr)), 16000, sr).astype("float32")); y = (y - y.mean()) / (y.std() + 1e-7)
        with torch.inference_mode(): L = m(y[None]).logits.log_softmax(-1)
        a, s = AF.forced_align(L, torch.tensor([c]), blank=B); z = AF.merge_tokens(a[0], s[0], blank=B); K = {v: k for k, v in V.items()}; mot = "".join(K[q.token] for q in z); muet = lambda i: mot[i] in "|'-ç" or (mot[i] in "sxtzdpe" and (i + 1 == len(mot) or mot[i + 1] == "|"))      # apostrophes et finales muettes : rien à entendre
        v = np.array([0 if muet(i) else min(q.score, -1e-6) for i, q in enumerate(z)]); k = int(v.argmin()); return float(v[v < 0].mean()), float(v.min()), "".join(K[q.token] for q in z[max(0, k - 5):k]) + "[" + K[z[k].token] + "]" + "".join(K[q.token] for q in z[k + 1:k + 4])
    return f
if __name__ == "__main__":
    P = sys.argv[3:]; n = len(sv.SCRIPT); R, M, w = [], [], None
    for p in P:                                          # mesures gardées à côté de chaque prise : refaire un montage est immédiat
        memo = p[:-4] + ".mesures"
        if not os.path.exists(memo):
            w = w or (sv.modele(), accent()); a, sr, L, r = phrases(p, w[0]); m = [None] * n
            for i, l in enumerate(L):
                if l: x = a[l[0]:l[1]]; m[i] = mesure(x, sr) | dict(zip(("son", "pire", "ou"), w[1](x, sr, sv.SCRIPT[i]))) | dict(mots=l[2] == [sv.nu(q) for q in sv.SCRIPT[i].split() if sv.nu(q)], dit=" ".join(l[2]))
            pickle.dump((L, r, m), open(memo, "wb"))
        L, r, m = pickle.load(open(memo, "rb")); a, sr = sv.lire(p); R.append((a, sr, L, r)); c = int(.012 * sr); niveau = lambda x: float(np.sqrt(np.mean(x ** 2) + 1e-12))
        for i, l in enumerate(L):                        # coupe : niveau du son là où la phrase est coupée (dB sous sa force) ; près de 0, on coupe en pleine voix
            if l: x = a[l[0]:l[1]]; m[i]["coupe"] = 20 * np.log10(max(niveau(x[:c]), niveau(x[-c:])) / niveau(x))
        M.append(m); print(f"{os.path.basename(p)} : {len(a) / sr:.1f} s, mots justes {100 * r:.0f} %", flush=True)
    son = lambda q: re.sub(r"\b[cs]a\b", "sa", q); memes = lambda dit, t: son(dit) == son(" ".join(sv.nu(q) for q in t.split() if sv.nu(q)))      # « ça » et « sa » : même son
    base = np.nanmedian([m["haut"] for l in M for m in l if m]); N = np.full((len(P), n), -99.0)
    for i in range(n):
        d = np.median([l[i]["duree"] for l in M if l[i]]); car = len(sv.SCRIPT[i])
        for j in range(len(P)):
            m = M[j][i]
            if not m: continue
            debit = car / max(m["duree"], .2); N[j, i] = .16 * min(m["etendue"], 13) + 4 * max(m["son"], -.6) + .25 * max(m["pire"], -6) - 2.2 * abs(np.log(m["duree"] / d)) - .24 * max(0, debit - 17) - .34 * max(0, abs((m["haut"] if m["haut"] == m["haut"] else base) - base) - 2.5) - (0 if memes(m["dit"], sv.SCRIPT[i]) else 1.2) - .12 * max(0, m["coupe"] + 24) - 99 * (f"{i}:{os.path.basename(P[j])[6:-4]}" in os.environ.get("SANS", "").split(","))
    if os.environ.get("DETAIL"):
        for i in map(int, os.environ["DETAIL"].split(",")):
            print(f"\n{i} {sv.SCRIPT[i]}")
            for j in range(len(P)): m = M[j][i]; print(f"   {os.path.basename(P[j])[6:-4]:>3s}", "absente" if not m else f"note {N[j, i]:5.2f}  {m['duree']:.1f} s  son {m['son']:6.3f}  pire {m['pire']:6.2f} {m['ou']:14s} étendue {m['etendue']:4.1f}  hauteur {m['haut'] - base:+.1f}  coupe {m['coupe']:.0f} dB  entendu : {m['dit']}")
    lien = getattr(film, "IDEES", [i for i in range(n) if len(sv.SCRIPT[i]) < 18]); cout = [0 if i in lien else .55 for i in range(n)]       # changer de prise est gratuit au début d'une idée
    S, D = N[:, 0].copy(), []
    for i in range(1, n): g = S[:, None] - cout[i] * (1 - np.eye(len(P))); D.append(g.argmax(0)); S = g.max(0) + N[:, i]
    ch = [int(S.argmax())]
    for d in D[::-1]: ch.append(int(d[ch[-1]]))
    ch = ch[::-1]; sr = R[0][1]; out = []; force = lambda x: np.sqrt(np.mean(x[np.abs(x) > .08 * np.percentile(np.abs(x), 99.5)] ** 2)); ref = np.median([force(R[j][0][R[j][2][i][0]:R[j][2][i][1]]) for i, j in enumerate(ch)])
    for i, j in enumerate(ch):
        a, _, L, _ = R[j]; x = a[L[i][0]:L[i][1]].copy(); x *= (ref / force(x)) ** .7; k = int(.015 * sr); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); out += [x, np.zeros(int(.45 * sr))]; m = M[j][i]
        print(f"{i:2d} prise {os.path.basename(P[j])[6:-4]:>3s}  {m['duree']:4.1f} s {len(sv.SCRIPT[i]) / m['duree']:4.1f} car/s  étendue {m['etendue']:4.1f}  hauteur {m['haut'] - base:+4.1f}  coupe {m['coupe']:4.0f}  son {m['son']:6.3f} pire {m['pire']:5.2f}{'' if memes(m['dit'], sv.SCRIPT[i]) else '  (mots à vérifier)'}  {sv.SCRIPT[i][:44]}")
    k = np.cumsum([0] + [len(q) for q in out]) / sr; json.dump([[k[2 * i], k[2 * i + 1]] for i in range(n)], open(sys.argv[2][:-4] + ".json", "w"))      # limites exactes de chaque phrase, relues par scroll_voix.caler
    x = np.concatenate(out); sf.write(sys.argv[2], x / np.abs(x).max() * .9, sr); print(f"{sys.argv[2]} : {len(x) / sr:.1f} s, prises utilisées {sorted(set(os.path.basename(P[j]) for j in ch))}")
