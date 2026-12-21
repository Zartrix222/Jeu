"""Génération voix off : Chatterbox Multilingual (Resemble AI, licence MIT), français.
Usage : python tts_gen.py <out_dir> <id[,id..]|all> [n_takes]
Direction d'acteur : chaque réplique utilise une référence de timbre adaptée à son intensité
(calme / voix élevée / voix criée, même locuteur) et des réglages d'exagération émotionnelle."""
import sys, os, json, time, torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(4)
HERE = os.path.dirname(os.path.abspath(__file__))
out, ids = sys.argv[1], sys.argv[2]
takes = int(sys.argv[3]) if len(sys.argv) > 3 else 1
tag = ''
V = os.path.join(HERE, 'voice')
os.makedirs(out, exist_ok=True)
script = {l['id']: l for l in json.load(open(os.path.join(HERE, 'script.json')))}
sel = list(script) if ids == 'all' else [int(i) for i in ids.split(',')]
# intensité 1–10 → (référence, exagération, guidage cfg, température)
def params(l):
    i = l['int']
    if l['id'] == 0: return 'gilles-low.wav', dict(exaggeration=0.8, cfg_weight=0.45, temperature=0.75)
    if l['id'] == 23: return 'gilles-low.wav', dict(exaggeration=0.4, cfg_weight=0.6, temperature=0.7)
    if i >= 8 and os.environ.get('SHOUT2'): return 'shout2.wav', dict(exaggeration=1.3, cfg_weight=0.3, temperature=0.85)
    if i >= 8: return 'shout.wav', dict(exaggeration=1.3, cfg_weight=0.3, temperature=0.85)
    if i >= 5: return 'gilles_up4.wav', dict(exaggeration=0.95, cfg_weight=0.4, temperature=0.8)
    return 'gilles-low.wav', dict(exaggeration=0.5, cfg_weight=0.5, temperature=0.75)
m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
for i in sel:
    l = script[i]
    for k in range(takes):
        torch.manual_seed(1000 * i + k + 17 + int(os.environ.get('SEED_OFF', 0)))
        ref, p = params(l)
        ref = os.path.join(V, ref)
        t0 = time.time()
        wav = m.generate(l['tts'], language_id='fr', audio_prompt_path=ref, **p)
        fn = os.path.join(out, f'l{i:02d}_t{k}{tag}.wav')
        ta.save(fn, wav, m.sr)
        print(f'{fn} {wav.shape[1]/m.sr:.2f}s en {time.time()-t0:.1f}s', flush=True)
