"""Bouche du réveil : 100 valeurs par seconde, tirées du son et des lettres prononcées.
Usage : python demain_bouche.py <dossier wav2vec2 français>   (lit assets/demain/voix.wav et voix.json, écrit bouche.js)"""
import json, os, sys
import numpy as np, soundfile as sf
from alignement import Aligneur
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "demain"); al = Aligneur(sys.argv[1])
a, sr = sf.read(A + "/voix.wav"); L = json.load(open(A + "/voix.json")); n = int(len(a) / sr * 100) + 200; h = sr // 100; e = np.array([np.sqrt((a[max(0, k * h - h // 2): k * h + h] ** 2).mean() + 1e-12) if k * h < len(a) else 0 for k in range(n)]); e = np.clip(e / np.percentile(e[e > .01], 92), 0, 1.15) ** .6
FORME = dict(a=(1, .70), à=(1, .70), â=(1, .70), e=(.50, .45), é=(.60, .90), è=(.70, .85), ê=(.75, .85), i=(.40, 1), î=(.40, 1), y=(.40, 1), o=(.72, .30), ô=(.72, .22), u=(.34, .12), û=(.34, .12), n=(.30, .55), m=(0, .45), b=(0, .45), p=(0, .45), f=(.10, .60), v=(.10, .60))      # ouverture, largeur
ouv, lar = np.zeros(n), np.full(n, .5)
for l in L:
    t0 = max(0, l["t"] - .1); S = [(t0 + u, t0 + v, k) for _, k, u, v, _ in al.lettres(a[int(t0 * sr): int((l["t"] + l["dur"] + .2) * sr)], sr, [w[0] for w in l["mots"]])]
    for i, (x, y1, k) in enumerate(S):
        suiv = S[i + 1][0] if i + 1 < len(S) else l["t"] + l["dur"]; k2 = S[i + 1][2] if i + 1 < len(S) else ""; av = S[i - 1][2] if i else ""; o, w = FORME.get(k, (.32, .55))
        if k == "o" and k2 == "u" or k == "u" and av == "o": o, w = .32, .06
        elif k == "e" and k2 == "u" or k == "u" and av == "e": o, w = .50, .28
        elif k in "|'-": o, w = .20, .5
        g, dr = int((x - .015) * 100), int(max(y1, suiv) * 100); ouv[g:dr] = o; lar[g:dr] = w
lisse = lambda x, r: np.convolve(np.pad(x, r, mode="edge"), np.hanning(2 * r + 1) / np.hanning(2 * r + 1).sum(), "valid"); o = lisse(ouv, 4) * np.clip(e * 1.7, 0, 1.55); o[e < .16] *= .25; o = lisse(o, 2); w = lisse(lar, 6)
f = lambda x: "[" + ",".join(str(int(round(v * 100))) for v in x) + "]"; open(A + "/bouche.js", "w").write(f"window.BOUCHE = {{ o: {f(np.clip(o, 0, 1.1))}, l: {f(w)}, e: {f(lisse(e, 3))} }};\n"); print(n, "valeurs, ouverture moyenne pendant la parole", round(float(o[e > .2].mean()), 2))
