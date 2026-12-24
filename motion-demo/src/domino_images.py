"""Range les images de domino3d.py dans assets/domino/. Usage : python domino_images.py dossier"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
D = sys.argv[1]; A = os.path.join(os.path.dirname(__file__), "..", "assets", "domino"); os.makedirs(A + "/ampoule", exist_ok=True); lire = lambda n: Image.open(os.path.join(D, n)).convert("RGBA")
if os.path.exists(D + "/petit_010.png"):
    f = Image.new("RGBA", (7 * 640, 3 * 640)); [f.paste(lire(f"petit_{i:03d}.png"), (i % 7 * 640, i // 7 * 640)) for i in range(21)]; f.save(A + "/petit.webp", quality=90, method=6)
for i in range(8):
    if os.path.exists(f"{D}/face_{i}.png"): lire(f"face_{i}.png").save(f"{A}/face_{i}.webp", quality=90, method=6)
if os.path.exists(D + "/petit_010.png") and os.path.exists(D + "/face_7.png"):      # haut et bas de chaque domino dans son image, pour les poser au sol
    def cadre(n): z = np.where((np.asarray(lire(n))[..., 3] > 128).any(1))[0]; return [z[0] / 640, (z[-1] + 1) / 640]
    open(A + "/cadres.js", "w").write("window.CADRES = " + json.dumps({"petit": cadre("petit_010.png"), **{f"f{i}": cadre(f"face_{i}.png") for i in range(8)}}) + ";\n")
for i in range(80):
    if os.path.exists(f"{D}/ampoule_{i:03d}.png"): lire(f"ampoule_{i:03d}.png").save(f"{A}/ampoule/{i:03d}.webp", quality=88, method=4)
if os.path.exists(D + "/chaine_014.jpg"):                 # les 14 premières images sont identiques
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "60", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", A + "/chaine.mp4"], stdin=subprocess.PIPE)
    # l'orange du sol rejoint le dégradé de la scène (.vif dans domino.html) ; le blanc et le noir des dominos ne bougent pas
    y, x = np.mgrid[0:720, 0:1280] + .5; d = np.hypot((x - 640) / 1000, (y - 288) / (1100 / 1.5)); C = np.array([[0xff, 0x74, 0x36], [0xff, 0x5a, 0x1f], [0xea, 0x44, 0x08]], float); fond = np.stack([np.interp(d, [0, .52, 1], C[:, c]) for c in range(3)], 2)
    lire = lambda i: np.asarray(Image.open(f"{D}/chaine_{max(14, i):03d}.jpg").convert("RGB")).astype(float); sol = np.median(lire(290)[:200], (0, 1)); print("sol", sol)
    for i in range(300): a = lire(i); k = np.clip((a[..., :1] - a[..., 2:] - 30) / (sol[0] - sol[2] - 30), 0, 1); ff.stdin.write((a + k * (fond - sol)).clip(0, 255).round().astype(np.uint8).tobytes())
    ff.stdin.close(); assert ff.wait() == 0
print({n: os.path.getsize(os.path.join(A, n)) // 1024 for n in os.listdir(A)})
