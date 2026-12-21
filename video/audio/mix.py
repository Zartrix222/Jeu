"""Traitement voix + respirations + mixage final + mastering (-14 LUFS, crête -1 dBTP).
Entrées : voice/line_XX.wav, timeline.json, stems/music_only.wav, stems/sfx_only.wav
Sorties : out/mix.wav (48 kHz) et ../public/mix.wav"""
import json, os
import numpy as np, soundfile as sf, librosa, pyloudnorm as pyln
from scipy import signal
from pedalboard import (Pedalboard, HighpassFilter, LowShelfFilter, PeakFilter, HighShelfFilter, Compressor,
                        Distortion, Reverb, Delay, Gain, Limiter, LowpassFilter)

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TL = json.load(open(os.path.join(HERE, 'timeline.json')))
N = int(TL['total'] * SR) + SR
meter = pyln.Meter(SR)
rng = np.random.default_rng(11)


def voice_chain(y, inten):
    """Voix : chaleur de poitrine, présence, compression, grain rauque proportionnel à l'intensité."""
    y = y.astype(np.float32)[None, :]
    base = Pedalboard([
        HighpassFilter(75),
        LowShelfFilter(170, gain_db=2.5),
        PeakFilter(320, gain_db=-2.0, q=1.0),         # retire le côté « carton »
        PeakFilter(3200, gain_db=2.5, q=0.8),          # présence / intelligibilité
        HighShelfFilter(9000, gain_db=-1.5),
        Compressor(threshold_db=-24, ratio=3.5, attack_ms=6, release_ms=120),
    ])
    dry = base(y, SR)
    # grain rauque : bande médium saturée en parallèle
    grit_amt = {True: 0.0}.get(False, 0.08 + 0.05 * max(0, inten - 3))
    grit = Pedalboard([HighpassFilter(900), LowpassFilter(4500), Distortion(drive_db=18 + 2 * inten), LowpassFilter(6000)])(dry, SR)
    grit /= (np.max(np.abs(grit)) + 1e-9)
    out = dry / (np.max(np.abs(dry)) + 1e-9) + grit * grit_amt
    out = Pedalboard([Compressor(threshold_db=-16, ratio=2.5, attack_ms=3, release_ms=80)])(out.astype(np.float32), SR)
    return out[0]


def breath(dur=0.42, level=0.06):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    x = signal.lfilter(*signal.butter(2, [500 / (SR / 2), 3800 / (SR / 2)], 'band'), x)
    for f0, q in [(1100, 4), (2300, 5)]:
        b, a = signal.iirpeak(f0 / (SR / 2), q)
        x += signal.lfilter(b, a, x) * 0.8
    env = np.sin(np.pi * np.clip(t / (dur * 0.85), 0, 1) / 2) ** 2 * np.exp(-np.maximum(0, t - dur * 0.85) / 0.02)
    x = x * env
    return x / (np.max(np.abs(x)) + 1e-9) * level


# --------------------------------------------------------------- voix
voice = np.zeros(N, dtype=np.float32)
wet_send = np.zeros(N, dtype=np.float32)
targets = {}
for l in TL['lines']:
    p = os.path.join(HERE, 'voice', f"line_{l['id']:02d}.wav")
    y, sr = sf.read(p)
    if y.ndim > 1: y = y.mean(1)
    y = librosa.resample(y, orig_sr=sr, target_sr=SR, res_type='soxr_hq')
    y = voice_chain(y, l['int'])
    # niveau par intensité (LUFS de la réplique)
    tgt = -24.5 if l['int'] <= 3 else -20.5 if l['int'] <= 7 else -16.0
    if l['id'] == 0: tgt = -19.5
    if l['id'] == 23: tgt = -22.5
    lu = meter.integrated_loudness(np.pad(y, (0, max(0, SR // 2 - len(y)))))
    y = y * 10 ** ((tgt - lu) / 20)
    i0 = int(l['start'] * SR)
    voice[i0:i0 + len(y)] += y
    send = 0.10 if l['int'] <= 3 else 0.14 if l['int'] <= 7 else 0.22
    wet_send[i0:i0 + len(y)] += y * send
    # respiration avant certaines répliques (si le silence le permet)
    if l['id'] in (1, 4, 8, 12, 15, 19, 21, 23):
        gap = l['start'] - (TL['lines'][l['id'] - 1]['end'] if l['id'] > 0 else 0)
        if gap > 0.5:
            bd = 0.38 if l['int'] < 8 else 0.30
            lvl = 0.05 if l['int'] < 8 else 0.08
            b = breath(bd, lvl * np.max(np.abs(y)) / 0.5)
            j = int((l['start'] - 0.06) * SR) - len(b)
            voice[j:j + len(b)] += b.astype(np.float32)

vrev = Pedalboard([Reverb(room_size=0.55, damping=0.6, wet_level=1.0, dry_level=0.0, width=0.9), HighpassFilter(250)])(
    np.stack([wet_send, wet_send]), SR)
slap = Pedalboard([Delay(delay_seconds=0.11, feedback=0.15, mix=1.0), HighpassFilter(400), LowpassFilter(5000)])(
    np.stack([wet_send, wet_send]), SR)
voice_st = np.stack([voice, voice]) + vrev * 0.9 + slap * 0.25

# --------------------------------------------------------------- musique + ducking
music, _ = sf.read(os.path.join(HERE, 'stems', 'music_only.wav'), always_2d=True)
sfxb, _ = sf.read(os.path.join(HERE, 'stems', 'sfx_only.wav'), always_2d=True)
music = np.pad(music.T, ((0, 0), (0, max(0, N - len(music)))))[:, :N].astype(np.float32)
sfxb = np.pad(sfxb.T, ((0, 0), (0, max(0, N - len(sfxb)))))[:, :N].astype(np.float32)

env = np.abs(voice)
win = int(0.01 * SR)
env = np.convolve(env, np.ones(win) / win, mode='same')
env = env / (np.percentile(env[env > 1e-4], 95) + 1e-9)
env = np.clip(env, 0, 1)
# attaque 25 ms / relâchement 350 ms
a_c, r_c = np.exp(-1 / (0.025 * SR)), np.exp(-1 / (0.35 * SR))
sm = np.zeros_like(env)
v = 0.0
for i in range(len(env)):
    x = env[i]
    v = a_c * v + (1 - a_c) * x if x > v else r_c * v + (1 - r_c) * x
    sm[i] = v
duck_db_music = -7.5 * np.clip(sm * 1.6, 0, 1)
duck_db_sfx = -3.0 * np.clip(sm * 1.6, 0, 1)
music *= 10 ** (duck_db_music / 20)
sfxb *= 10 ** (duck_db_sfx / 20)

# équilibre : la musique laisse de la place aux médiums de la voix
music = Pedalboard([PeakFilter(2500, gain_db=-3.0, q=0.7)])(music, SR)

# niveau de la musique : compression douce pour que le piano de l'acte I reste audible
music = Pedalboard([Compressor(threshold_db=-26, ratio=2.2, attack_ms=30, release_ms=400)])(music, SR)
mlu = meter.integrated_loudness(music.T)
music *= 10 ** ((-23.5 - mlu) / 20)
slu = meter.integrated_loudness(sfxb.T)
sfxb *= 10 ** ((-25.5 - slu) / 20)

# équilibrage automatique réplique par réplique : rapport voix/fond cible
bgain_db = np.zeros(N, dtype=np.float32)
lines = TL['lines']
for l in lines:
    a, b = int((l['start'] + 0.0) * SR), int(l['end'] * SR)
    vr = 10 * np.log10(np.mean(voice_st[:, a:b] ** 2) + 1e-12)
    br = 10 * np.log10(np.mean((music + sfxb)[:, a:b] ** 2) + 1e-12)
    target = 12.0 if l['int'] <= 3 else 9.0
    if l['id'] in (0, 22, 23): target = 9.0
    d = np.clip((vr - br) - target, -12, 6)   # négatif : fond trop fort → on baisse ; positif : on remonte
    a2, b2 = int((l['start'] - 0.05) * SR), int((l['end'] + 0.05) * SR)
    bgain_db[a2:b2] = np.minimum(bgain_db[a2:b2], d) if d < 0 else d
# lissage (rampes ~120 ms)
k = int(0.12 * SR)
bgain_db = np.convolve(bgain_db, np.ones(k) / k, mode='same').astype(np.float32)
bg_lin = 10 ** (bgain_db / 20)
music *= bg_lin
sfxb *= bg_lin
mix = voice_st + music + sfxb
mix = Pedalboard([Compressor(threshold_db=-10, ratio=1.8, attack_ms=20, release_ms=200)])(mix.astype(np.float32), SR)
# limiteur à anticipation (crête vraie mesurée en suréchantillonnage x4)
def limiter(x, ceil_db=-1.0, look=0.005, rel=0.08, blk=48):
    ceil = 10 ** (ceil_db / 20)
    up = np.abs(signal.resample_poly(x, 4, 1, axis=1)).max(0)
    nb = x.shape[1] // blk + 1
    pk = np.zeros(nb)
    for i in range(nb):
        seg = up[i * blk * 4:(i + 1) * blk * 4]
        pk[i] = seg.max() if len(seg) else 0
    g = np.minimum(1, ceil / np.maximum(pk, 1e-9))
    la = max(1, int(look * SR / blk))
    from scipy.ndimage import minimum_filter1d
    g = minimum_filter1d(g, size=2 * la + 1)
    r = np.exp(-blk / (rel * SR))
    out = g.copy()
    for i in range(1, nb):
        out[i] = min(g[i], r * out[i - 1] + (1 - r) * g[i])
    gs = np.interp(np.arange(x.shape[1]), np.arange(nb) * blk + blk / 2, out)
    return x * gs

for _ in range(2):
    lu = meter.integrated_loudness(mix.T)
    mix = mix * 10 ** ((-14.0 - lu) / 20)
    mix = limiter(mix, -1.2)
# fondu final
f = int(1.2 * SR)
end = int(TL['total'] * SR)
mix = mix[:, :end]
mix[:, -f:] *= np.linspace(1, 0, f) ** 2
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out', 'mix.wav'), mix.T, SR, subtype='PCM_24')
sf.write(os.path.join(HERE, '..', 'public', 'mix.wav'), mix.T, SR, subtype='PCM_16')
sf.write(os.path.join(HERE, 'out', 'voice_only.wav'), voice_st.T[:end] / (np.max(np.abs(voice_st)) + 1e-9) * 0.9, SR, subtype='PCM_16')
tp = 20 * np.log10(np.abs(signal.resample_poly(mix, 4, 1, axis=1)).max())
print('crête vraie', round(tp, 2), 'dBTP')
print('LUFS', round(meter.integrated_loudness(mix.T), 2), 'crête', round(20 * np.log10(np.max(np.abs(mix))), 2), 'dBFS', 'durée', mix.shape[1] / SR)

# --------------------------------------------------------------- contrôle : rapport voix / fond par réplique
bg = music + sfxb
for l in TL['lines']:
    a, b = int(l['start'] * SR), int(l['end'] * SR)
    vr = 10 * np.log10(np.mean(voice_st[:, a:b] ** 2) + 1e-12)
    br = 10 * np.log10(np.mean(bg[:, a:b] ** 2) + 1e-12)
    print(f"{l['id']:2d} voix-fond {vr - br:+5.1f} dB  {l['text'][:40]}")
