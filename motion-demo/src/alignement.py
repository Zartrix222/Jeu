"""Alignement précis : à quel instant chaque lettre est prononcée (wav2vec2 français, alignement forcé)."""
import json, os, re, warnings; warnings.filterwarnings("ignore")
import torch, torchaudio.functional as AF
from scipy.signal import resample_poly
class Aligneur:
    def __init__(s, d): from transformers import Wav2Vec2ForCTC; torch.set_num_threads(2); s.m = Wav2Vec2ForCTC.from_pretrained(d).eval(); s.V = json.load(open(d + "/vocab.json")); s.B = s.m.config.pad_token_id; s.K = {v: k for k, v in s.V.items()}
    def lettres(s, x, sr, mots):
        """[(mot, lettre, début, fin, score)] en secondes depuis le début de x"""
        c, qui = [], []
        for i, w in enumerate(mots):
            if i: c.append(s.V["|"]); qui.append(-1)
            for k in re.sub(r"[^a-zàâçéèêëîïôûùüœæ'-]", "", w.lower().replace("’", "'")).replace("-", "|"):
                if k in s.V: c.append(s.V[k]); qui.append(i if k != "|" else -1)
        y = torch.from_numpy(resample_poly(x, 16000, sr).astype("float32")); y = (y - y.mean()) / (y.std() + 1e-7)
        with torch.inference_mode(): P = s.m(y[None]).logits.log_softmax(-1)
        a, p = AF.forced_align(P, torch.tensor([c]), blank=s.B); z = AF.merge_tokens(a[0], p[0], blank=s.B); pas = len(y) / 16000 / P.shape[1]
        return [(i, s.K[q.token], q.start * pas, q.end * pas, float(q.score)) for i, q in zip(qui, z)]
    def mots(s, x, sr, mots):
        L = s.lettres(x, sr, mots); r = []
        for i in range(len(mots)): z = [q for q in L if q[0] == i]; r.append((max(0, z[0][2] - .02), z[-1][3] + .03))
        return r
def monte(prises, sortie, groupes, choix, doux={}, autres={}):
    """voix criées : découpe les prises choisies au plus calme entre deux phrases, à force égale (doux : phrases moins fortes ; autres : phrase venue d'une autre prise)"""
    import numpy as np, soundfile as sf, rythme as ry, scroll_voix as sv; al = Aligneur(os.environ["ACCENT"]); tout, bornes, t = [], [], 0
    def coupe(prise, g0, g1):
        x, sr = sf.read(f"{prises}/idee_{prise}_{g0:02d}.wav"); M = [(i, m) for i in range(g0, g1 + 1) for m in sv.SCRIPT[i].split() if sv.nu(m)]; r = al.mots(x, sr, [m for _, m in M]); h = int(.02 * sr); env = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, "same")); c = [0]
        for i in range(g0, g1): u = max(q[1] for q, (j, _) in zip(r, M) if j == i) - .02; v = min(q[0] for q, (j, _) in zip(r, M) if j == i + 1) + .03; a, b = int(u * sr), max(int(v * sr), int(u * sr) + h); c.append(a + int(np.argmin(env[a:b])))
        c.append(len(x)); return [x[a:b] for a, b in zip(c, c[1:])], sr
    for g0, g1, _ in groupes:
        morceaux, sr = coupe(choix[g0], g0, g1)
        for i, n in autres.items():
            if g0 <= i <= g1: morceaux[i - g0] = coupe(n, g0, g1)[0][i - g0]
        for y in morceaux: tout.append(y); bornes.append((t, t + len(y) / sr)); t += len(y) / sr + .3
    f = [ry.force(y) for y in tout]; ref = np.median(f); tout = [np.concatenate([y * (ref / k) ** .85 * doux.get(i, 1), np.zeros(int(.3 * sr))]) for i, (y, k) in enumerate(zip(tout, f))]; y = np.concatenate(tout); sf.write(sortie, y / np.abs(y).max() * .9, sr); json.dump(bornes, open(sortie[:-4] + ".json", "w"))
def precise(L, a, sr):                                     # une voix qui crie va vite : les instants des mots sont repris lettre par lettre
    al = Aligneur(os.environ["ACCENT"])
    for l in L:
        g = max(0, l["t"] - .05); x = a[int(g * sr): int((l["t"] + l["dur"] + .14) * sr)]; r = al.mots(x, sr, [w[0] for w in l["mots"]]); l["mots"] = [[w[0], g + t0, g + t1] for w, (t0, t1) in zip(l["mots"], r)]
