"""Range les images de canard3d.py dans assets/canard/. Usage : python canard_images.py dossier"""
import json, os, sys
import numpy as np
from PIL import Image
D = sys.argv[1]; A = os.path.join(os.path.dirname(__file__), "..", "assets", "canard"); os.makedirs(A, exist_ok=True)
for n in ["gobelet_rouge", "gobelet_violet", "balle", "gorille"] + [f"canard_{i:02d}" for i in range(13)]: Image.open(f"{D}/{n}.png").convert("RGBA").save(f"{A}/{n}.webp", quality=92, method=6)
d, o = json.load(open(D + "/repere_avant.json")), json.load(open(D + "/repere_objets.json")); assert d == json.load(open(D + "/repere_apres.json"))
# Le mur d'« après » reçoit plus de lumière de la nappe à carreaux. Chaque objet est ramené à la teinte du mur d'« avant », puis fondu vers le bord de sa zone : aucun rectangle ne trahit le changement.
Z = d["zones"]; c = Z["cactus"]; c[0] -= .035; c[1] += .065                                      # l'ombre du grand cactus déborde à droite
for mur in ("bleu", "vert"):
    a, b = (np.asarray(Image.open(f"{D}/decor_{e}_{mur}.jpg").convert("RGB")).astype(float) for e in ("avant", "apres")); H, L = a.shape[:2]; f = a.copy(); y = int(Z["nappe"][2] * H) - 1; f[y:] = b[y:]
    for n in ("tableau", "horloge", "cactus"):
        x0, x1, y0, y1 = (int(round(v * k)) for v, k in zip(Z[n], (L, L, H, H))); p, q = a[y0:y1, x0:x1], b[y0:y1, x0:x1]; h, l = p.shape[:2]; yy, xx = np.mgrid[0:h, 0:l]; bord = np.minimum(np.minimum(xx, l - 1 - xx), np.minimum(yy, h - 1 - yy))
        mur_seul = (np.abs(p - q).max(2) < 16) & (bord < 60) & (np.abs(p - np.median(p[bord < 6], 0)).max(2) < 40); gain = np.stack([np.polyval(np.polyfit(yy[mur_seul], (p / np.maximum(q, 1))[..., k][mur_seul], 1), yy) for k in range(3)], 2)          # correction qui suit le dégradé du mur
        m = np.clip(bord / 26, 0, 1)[..., None]; m = m * m * (3 - 2 * m); f[y0:y1, x0:x1] = p + m * (q * gain - p)
    for e, im in (("avant", a), ("apres", f)): Image.fromarray(im.clip(0, 255).round().astype(np.uint8)).save(f"{A}/decor_{e}_{mur}.jpg", quality=93, subsampling=0)
open(A + "/repere.js", "w").write("// positions mesurées dans Blender : voir canard3d.py\nwindow.REPERE = " + json.dumps(dict(zones=d["zones"], sol=d["sol"][:3], unite=d["unite"][:3], pied=o["pied"], uniteObjet=o["unite"])) + ";\n")
print({n: os.path.getsize(os.path.join(A, n)) // 1024 for n in sorted(os.listdir(A))})
