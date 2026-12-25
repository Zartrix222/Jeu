"""Range les images de lapin3d.py dans assets/lapin/. Usage : python lapin_images.py dossier"""
import json, os, sys
from PIL import Image
D = sys.argv[1]; A = os.path.join(os.path.dirname(__file__), "..", "assets", "lapin"); os.makedirs(A, exist_ok=True)
if os.path.exists(D + "/decor.jpg"): Image.open(D + "/decor.jpg").convert("RGB").save(A + "/decor.jpg", quality=92, subsampling=0)
for n in ["devant", "bond"] + [f"lapin_{i:02d}" for i in range(13)]: Image.open(f"{D}/{n}.png").convert("RGBA").save(f"{A}/{n}.webp", quality=92, method=6)
d, o = json.load(open(D + "/repere_decor.json")), json.load(open(D + "/repere_lapin.json"))
open(A + "/repere.js", "w").write("// positions mesurées dans Blender : voir lapin3d.py\nwindow.REPERE = " + json.dumps(dict(d, pied=o["pied"], uniteObjet=o["unite"])) + ";\n")
print({n: os.path.getsize(os.path.join(A, n)) // 1024 for n in sorted(os.listdir(A))})
