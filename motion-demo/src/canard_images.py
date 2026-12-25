"""Range les images de canard3d.py dans assets/canard/. Usage : python canard_images.py dossier"""
import json, os, sys
from PIL import Image
D = sys.argv[1]; A = os.path.join(os.path.dirname(__file__), "..", "assets", "canard"); os.makedirs(A, exist_ok=True)
for n in ("avant_bleu", "avant_vert", "apres_bleu", "apres_vert"): Image.open(f"{D}/decor_{n}.jpg").convert("RGB").save(f"{A}/decor_{n}.jpg", quality=92, subsampling=0)
for n in ["gobelet_rouge", "gobelet_violet", "balle", "gorille"] + [f"canard_{i:02d}" for i in range(13)]: Image.open(f"{D}/{n}.png").convert("RGBA").save(f"{A}/{n}.webp", quality=92, method=6)
d, o = json.load(open(D + "/repere_avant.json")), json.load(open(D + "/repere_objets.json")); assert d == json.load(open(D + "/repere_apres.json"))
open(A + "/repere.js", "w").write("// positions mesurées dans Blender : voir canard3d.py\nwindow.REPERE = " + json.dumps(dict(zones=d["zones"], sol=d["sol"][:3], unite=d["unite"][:3], pied=o["pied"], uniteObjet=o["unite"])) + ";\n")
print({n: os.path.getsize(os.path.join(A, n)) // 1024 for n in sorted(os.listdir(A))})
