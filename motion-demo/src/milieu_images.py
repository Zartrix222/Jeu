"""Range les images de milieu3d.py dans assets/milieu/. Usage : python milieu_images.py dossier [dossier de secours, pour les images pas encore rendues]"""
import os, sys
from PIL import Image
A = os.path.join(os.path.dirname(__file__), "..", "assets", "milieu"); os.makedirs(A, exist_ok=True); vus = set()
for D in sys.argv[1:]:
    for f in sorted(os.listdir(D)):
        nom, ext = os.path.splitext(f)
        if ext != ".png" or nom in vus: continue
        Image.open(f"{D}/{f}").convert("RGBA").save(f"{A}/{nom}.webp", quality=91, method=4); vus.add(nom)
print(len(vus), "images,", sum(os.path.getsize(f"{A}/{x}") for x in os.listdir(A) if x.endswith(".webp")) // 1024, "ko")
