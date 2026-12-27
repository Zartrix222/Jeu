"""Alignement précis : à quel instant chaque lettre est prononcée (wav2vec2 français, alignement forcé)."""
import json, re, warnings; warnings.filterwarnings("ignore")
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
