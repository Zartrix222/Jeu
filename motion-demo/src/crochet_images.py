"""Range les images de crochet3d.py dans assets/crochet/. Usage : python crochet_images.py dossier"""
import os, sys
from PIL import Image
D = sys.argv[1]; A = os.path.join(os.path.dirname(__file__), "..", "assets", "crochet"); os.makedirs(A, exist_ok=True); L = sorted(f for f in os.listdir(D) if f.endswith(".png"))
for f in L: Image.open(f"{D}/{f}").convert("RGBA").save(f"{A}/{f[:-4]}.webp", quality=92, method=6)
print(len(L), "images,", sum(os.path.getsize(f"{A}/{f[:-4]}.webp") for f in L) // 1024, "Ko")
