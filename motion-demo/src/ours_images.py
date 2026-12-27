"""Range les images de ours3d.py dans assets/ours/. Usage : python ours_images.py dossier"""
import os, sys
from PIL import Image
D = sys.argv[1]; A = os.path.join(os.path.dirname(__file__), "..", "assets", "ours"); os.makedirs(A, exist_ok=True); n = 0
TAILLE = dict(loin=2400, pres=3600, gros=2000)                                  # largeur gardée quand le film ne montre jamais l'image en entier à sa taille
for f in sorted(os.listdir(D)):
    nom, ext = os.path.splitext(f)
    if ext not in (".png", ".jpg"): continue
    im = Image.open(f"{D}/{f}")
    if nom.startswith("passager"):                                             # l'ours monte à travers le plancher : sous le haut de la portière, on garde la voiture vide
        m = Image.linear_gradient("L").resize((im.width, 16)); masque = Image.new("L", im.size, 0); masque.paste(255, (0, 562, im.width, im.height)); masque.paste(m, (0, 546)); im = Image.composite(Image.open(f"{D}/voiture.png").convert("RGBA"), im.convert("RGBA"), masque)
    im = im.convert("RGB" if ext == ".jpg" else "RGBA"); w = TAILLE.get(nom, im.width)
    if w < im.width: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(f"{A}/{nom}.webp", quality=92 if ext == ".png" else 93, method=5); n += 1
print(n, "images,", sum(os.path.getsize(f"{A}/{x}") for x in os.listdir(A) if x.endswith(".webp")) // 1024, "ko")
