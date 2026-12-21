"""Insère les silences dramatiques aux « … » (coupe au minimum d'énergie entre deux mots).
Modifie voice/line_XX.wav et voice/words.json en place (idempotent grâce à voice/pauses_done.json)."""
import json, os
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
V = os.path.join(HERE, 'voice')
script = {l['id']: l for l in json.load(open(os.path.join(HERE, 'script.json')))}
words = json.load(open(os.path.join(V, 'words.json')))
PAUSE = {1: 0.45, 2: 0.4, 3: 0.5, 14: 0.55, 18: 0.3, 19: 0.3, 23: 0.65}
for i, pz in PAUSE.items():
    show = [w.lstrip('*') for w in script[i]['show'].replace('||', ' ').replace('|', ' ').split()]
    W = words[str(i)]
    y, sr = sf.read(os.path.join(V, f'line_{i:02d}.wav'))
    shift = 0
    for k, w in enumerate(show[:-1]):
        if not w.endswith('…'):
            continue
        a, b = W[k]['e'], W[k + 1]['s']
        lo, hi = int((a - 0.04) * sr), int((max(b, a + 0.02) + 0.04) * sr)
        lo, hi = max(0, lo), min(len(y) - 1, max(hi, lo + 10))
        fr = 256
        en = [np.sum(y[j:j + fr] ** 2) for j in range(lo, hi - fr, 64)] or [0]
        cut = lo + int(np.argmin(en)) * 64 + fr // 2
        f = int(0.012 * sr)
        left, right = y[:cut].copy(), y[cut:].copy()
        left[-f:] *= np.linspace(1, 0, f)
        right[:f] *= np.linspace(0, 1, f)
        y = np.concatenate([left, np.zeros(int(pz * sr)), right])
        tc = cut / sr
        for w2 in W[k + 1:]:
            w2['s'] = round(w2['s'] + pz, 3)
            w2['e'] = round(w2['e'] + pz, 3)
        print(f'réplique {i}: pause {pz}s après « {w} » à {tc:.2f}s')
    sf.write(os.path.join(V, f'line_{i:02d}.wav'), y, sr)
json.dump(words, open(os.path.join(V, 'words.json'), 'w'), indent=1)
