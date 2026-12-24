"""Voix off : une prise par phrase + horodatage de chaque mot (assets/voice.json)."""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel

LINES = [
    "Tu m'as demandé si j'en étais capable.",
    "La réponse est oui.",
    "Pas de caméra.",
    "Pas de logiciel de montage.",
    "Rien que du code.",
    "Le mouvement accélère, puis freine.",
    "Le flou suit la vitesse.",
    "Chaque plan sort du précédent.",
    "Et le son tombe pile sur l'image.",
    "Maintenant, dis-moi ce qu'on raconte.",
]
models = sys.argv[1]
here = os.path.join(os.path.dirname(__file__), "..", "assets")
k = Kokoro(f"{models}/kokoro-v1.0.onnx", f"{models}/voices-v1.0.bin")
w = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
out = []
for i, t in enumerate(LINES):
    a, sr = k.create(t, voice="ff_siwis", speed=1.0, lang="fr-fr")
    idx = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, idx[0] - 240): idx[-1] + 1400]
    sf.write(f"{here}/voice_{i}.wav", a, sr)
    segs, _ = w.transcribe(resample_poly(np.pad(a, (0, 9600)), 2, 3).astype("float32"), language="fr", word_timestamps=True)
    words = [[x.word.strip(), round(float(x.start), 2), round(float(x.end), 2)] for s in segs for x in s.words]
    out.append(dict(text=t, dur=round(len(a) / sr, 2), words=words))
    print(i, out[-1]["dur"], " ".join(f"{q[0]}@{q[1]}" for q in words))
json.dump(out, open(f"{here}/voice.json", "w"), ensure_ascii=False, indent=1)
