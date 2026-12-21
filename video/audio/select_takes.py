"""Sélection automatique de la meilleure prise par réplique + découpe + alignement mot à mot.
Entrée : EVAL json (tts_eval.py). Sortie : voice/line_XX.wav (24 kHz brut, découpé) et voice/words.json.
Usage : python select_takes.py eval.json"""
import json, os, re, sys, unicodedata
import numpy as np, soundfile as sf, librosa
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
V = os.path.join(HERE, 'voice')
script = {l['id']: l for l in json.load(open(os.path.join(HERE, 'script.json')))}
ev = json.load(open(sys.argv[1]))
forced = json.load(open(os.path.join(V, 'forced_takes.json'))) if os.path.exists(os.path.join(V, 'forced_takes.json')) else {}


def nw(s):
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", '', s)


def target(l):
    i = l['int']
    if l['id'] in (0, 23): return 100, 125
    if i >= 8: return 175, 300
    if i >= 5: return 135, 185
    return 105, 135


def score(r):
    l = script[r['id']]
    f0t, p90t = target(l)
    s = 0.0
    # comparaison par lettres : tolère les homophones (« ta peur » / « t'as peur », « essaie » / « essaye »)
    ref = ''.join(nw(w) for w in l['tts'].split())
    hyp = ''.join(nw(w) for w in r['hyp'].split())
    cer = 1 - SequenceMatcher(None, ref, hyp, autojunk=False).ratio()
    r['cer'] = cer
    s -= min(r['wer'], cer * 2.5) * 40
    s -= abs(r['f0'] - f0t) / 10 * (1.5 if l['int'] >= 8 else 1.0)
    if l['int'] >= 8:
        s += min(r['f0_p90'], 380) / 40          # récompense l'énergie dans les cris
    s += r['minp'] * 4
    nwords = len(l['tts'].split())
    sp = r['words'][-1]['e'] - r['words'][0]['s'] if r['words'] else 1
    rate = nwords / max(sp, 0.3)
    s -= max(0, rate - 4.2) * 4 + max(0, 1.6 - rate) * 4  # débit plausible
    return s


best = {}
for r in ev:
    sc = score(r)
    r['score'] = sc
    if str(r['id']) in forced:
        if os.path.basename(r['file']) == forced[str(r['id'])]:
            best[r['id']] = r
        continue
    if r['id'] not in best or sc > best[r['id']]['score']:
        best[r['id']] = r

words_out = {}
for i in sorted(best):
    r = best[i]
    l = script[i]
    y, sr = sf.read(r['file'])
    if y.ndim > 1: y = y.mean(1)
    # alignement mots attendus ↔ mots reconnus (suppression des ajouts hallucinés)
    show = [w.lstrip('*') for w in l['show'].replace('||', ' ').replace('|', ' ').split()]
    hyp = r['words']
    A = [nw(w) for w in show]
    B = [nw(w['w']) for w in hyp]
    # concatène pour gérer les différences de découpe (« d'échouer » vs « d' échouer »)
    sm = SequenceMatcher(None, ''.join(A), ''.join(B), autojunk=False)
    # position de caractère → mot reconnu
    bmap = []
    for k, b in enumerate(B): bmap += [k] * len(b)
    amap = []
    for k, a in enumerate(A): amap += [k] * len(a)
    span = {}
    for blk in sm.get_matching_blocks():
        for j in range(blk.size):
            ka, kb = amap[blk.a + j], bmap[blk.b + j]
            span.setdefault(ka, []).append(kb)
    times = []
    for k in range(len(A)):
        if k in span:
            ks = span[k]
            times.append([hyp[min(ks)]['s'], hyp[max(ks)]['e']])
        else:
            times.append(None)
    # interpolation des mots non retrouvés
    for k in range(len(times)):
        if times[k] is None:
            prev = next((times[j][1] for j in range(k - 1, -1, -1) if times[j]), 0.0)
            nxt = next((times[j][0] for j in range(k + 1, len(times)) if times[j]), prev + 0.3)
            times[k] = [prev, max(prev + 0.05, nxt)]
    last_end = times[-1][1]
    # fin : énergie réelle après le dernier mot attendu (Whisper coupe souvent tôt)
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=240)[0]
    thr = np.max(rms) * 0.04
    hop_t = 240 / sr
    k_end = int(last_end / hop_t)
    nxt_word = next((w['s'] for w in hyp[max(max(v) for v in span.values()) + 1:]), None) if span else None
    limit = int(((nxt_word - 0.03) if nxt_word else len(y) / sr) / hop_t)
    while k_end < min(limit, len(rms) - 1) and rms[k_end] > thr:
        k_end += 1
    end = min(len(y), int((k_end * hop_t + 0.12) * sr))
    # début : première énergie
    k0 = int(np.argmax(rms > thr))
    start = max(0, int((k0 * hop_t - 0.06) * sr))
    seg = y[start:end].copy()
    f = int(0.03 * sr)
    seg[-f:] *= np.linspace(1, 0, f)
    seg[:int(0.005 * sr)] *= np.linspace(0, 1, int(0.005 * sr))
    sf.write(os.path.join(V, f'line_{i:02d}.wav'), seg, sr)
    off = start / sr
    dur = len(seg) / sr
    words_out[str(i)] = [dict(s=round(max(0, a - off), 3), e=round(min(dur, b - off), 3)) for a, b in times]
    print(f"{i:2d} {os.path.basename(r['file']):12s} score={r['score']:6.1f} WER={r['wer']:.2f} F0={r['f0']:.0f}/{r['f0_p90']:.0f} dur={dur:.2f} | {r['hyp'][:60]}")
json.dump(words_out, open(os.path.join(V, 'words.json'), 'w'), indent=1)
json.dump({str(i): os.path.basename(best[i]['file']) for i in best}, open(os.path.join(V, 'selected_takes.json'), 'w'), indent=1)
