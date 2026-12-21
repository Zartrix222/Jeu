"""Évaluation objective des prises : intelligibilité (Whisper → taux d'erreur), hauteur, expressivité, énergie.
Usage : python tts_eval.py <wav...>   → JSON sur stdout + tableau"""
import sys, json, re, os, unicodedata
import numpy as np, librosa
from faster_whisper import WhisperModel
HERE = os.path.dirname(os.path.abspath(__file__))
script = {l['id']: l for l in json.load(open(os.path.join(HERE, 'script.json')))}
wm = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=4)

def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z' ]", ' ', s.replace('-', ' ').replace('’', "'"))
    return s.replace("'", "' ").split()

def wer(ref, hyp):
    d = np.zeros((len(ref) + 1, len(hyp) + 1), int)
    d[:, 0] = range(len(ref) + 1); d[0, :] = range(len(hyp) + 1)
    for i in range(1, len(ref) + 1):
        for j in range(1, len(hyp) + 1):
            d[i, j] = min(d[i-1, j] + 1, d[i, j-1] + 1, d[i-1, j-1] + (ref[i-1] != hyp[j-1]))
    return d[-1, -1] / max(1, len(ref))

out = []
for f in sys.argv[1:]:
    i = int(re.search(r'l(\d\d)_', os.path.basename(f)).group(1))
    y, sr = librosa.load(f, sr=16000)
    segs, _ = wm.transcribe(y, language='fr', beam_size=5, word_timestamps=True, vad_filter=False)
    segs = list(segs)
    hyp = ' '.join(s.text for s in segs)
    words = [dict(w=w.word.strip(), s=w.start, e=w.end, p=w.probability) for s in segs for w in s.words]
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=500, sr=sr)
    f0 = f0[~np.isnan(f0)]
    rms = librosa.feature.rms(y=y)[0]
    voiced_end = words[-1]['e'] if words else len(y) / sr
    r = dict(file=f, id=i, wer=round(wer(norm(script[i]['tts']), norm(hyp)), 3), hyp=hyp.strip(),
             f0=round(float(np.median(f0)), 1) if len(f0) else 0,
             f0_p90=round(float(np.percentile(f0, 90)), 1) if len(f0) else 0,
             var=round(float(np.std(12 * np.log2(f0 / np.median(f0)))), 2) if len(f0) else 0,
             dur=round(len(y) / sr, 2), tail=round(len(y) / sr - voiced_end, 2),
             minp=round(min([w['p'] for w in words] or [0]), 2), words=words)
    out.append(r)
    print(f"{os.path.basename(os.path.dirname(f)):12s} {os.path.basename(f):14s} WER={r['wer']:.2f} F0={r['f0']:5.0f} p90={r['f0_p90']:5.0f} var={r['var']:.2f} dur={r['dur']:.2f} tail={r['tail']:.2f} minp={r['minp']:.2f} | {r['hyp']}", file=sys.stderr, flush=True)
json.dump(out, open(os.environ.get('EVAL_OUT', '/dev/null'), 'w'), ensure_ascii=False, indent=1)
