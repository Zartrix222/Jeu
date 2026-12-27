"""Range les images de demain3d.py dans assets/demain/. Usage : python demain_images.py dossier
Les ombres au sol s'éteignent avant le bord de l'image, pour qu'aucune coupure ne se voie."""
import os, shutil, sys
import numpy as np
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "demain"); D = sys.argv[1]; os.makedirs(A, exist_ok=True); n = 0
for f in sorted(os.listdir(D)):
    nom, ext = os.path.splitext(f)
    if ext != ".png": continue
    im = np.asarray(Image.open(f"{D}/{f}").convert("RGBA")).astype(float); h, w = im.shape[:2]
    if nom in ("lit_plein", "lit_vide", "abribus", "bus", "pile", "assiette", "haltere"):
        m = .10 * w; x = np.minimum(np.arange(w), np.arange(w)[::-1]) / m; y = np.arange(h)[::-1] / (.10 * h); bord = np.clip(np.minimum(x[None, :], y[:, None]), 0, 1); bord = bord * bord * (3 - 2 * bord)
        sombre = im[..., :3].max(2) < 12; a = im[..., 3]; ombre = sombre & (a < 235); im[..., 3] = np.where(ombre, a * bord, a)
    Image.fromarray(im.clip(0, 255).astype("uint8")).save(f"{A}/{nom}.webp", quality=90, method=4); n += 1
shutil.copy(os.path.join(A, "..", "milieu", "baskets.webp"), A)
print(n, "images,", sum(os.path.getsize(f"{A}/{x}") for x in os.listdir(A) if x.endswith(".webp")) // 1024, "ko")
