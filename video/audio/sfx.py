"""Synthèse de sound design original (impacts, montées, whooshes...). 48 kHz stéréo, numpy."""
import numpy as np
from scipy import signal

SR = 48000
rng = np.random.default_rng(7)


def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def stereo(x, width=0.0):
    if x.ndim == 2:
        return x
    if width <= 0:
        return np.stack([x, x])
    d = int(0.012 * SR * width)
    l = x
    r = np.concatenate([np.zeros(d), x[:-d]]) if d > 0 else x
    return np.stack([l, r])


def lp(x, f, order=2):
    b, a = signal.butter(order, min(f, SR / 2 - 100) / (SR / 2), "low")
    return signal.lfilter(b, a, x)


def hp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), "high")
    return signal.lfilter(b, a, x)


def bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], "band")
    return signal.lfilter(b, a, x)


def sweep_filter(x, f0, f1, q=2.0, curve="exp"):
    """Filtre passe-bande à fréquence centrale variable (state-variable filter)."""
    n = len(x)
    if curve == "exp":
        fc = f0 * (f1 / f0) ** (np.arange(n) / n)
    else:
        fc = np.linspace(f0, f1, n)
    out = np.zeros(n)
    low = band = 0.0
    damp = 1.0 / q
    fs = 2 * np.sin(np.pi * np.minimum(fc, SR / 6) / SR)
    for i in range(n):
        high = x[i] - low - damp * band
        band += fs[i] * high
        low += fs[i] * band
        out[i] = band
    return out


def sat(x, drive=2.0):
    return np.tanh(x * drive) / np.tanh(drive)


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak


def boom(dur=3.0, f_hi=110, f_lo=36, drop=0.35, body_decay=1.4, noise_amt=0.5, click=0.6):
    """Impact cinématographique grave : sous-basse à glissement de hauteur + corps bruité + attaque."""
    t = t_axis(dur)
    f = f_lo + (f_hi - f_lo) * np.exp(-t / (drop / 3))
    ph = 2 * np.pi * np.cumsum(f) / SR
    sub = np.sin(ph) * np.exp(-t / body_decay)
    sub = sat(sub, 1.8)
    nz = rng.standard_normal(len(t))
    body = lp(nz, 900, 2) * np.exp(-t / 0.18) * noise_amt
    crack = hp(nz, 2500) * np.exp(-t / 0.025) * click
    x = sub + body + crack
    x[: int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    return norm(stereo(x, 0.4), 0.95)


def taiko(dur=1.2, f0=95, decay=0.32, amt=1.0):
    t = t_axis(dur)
    f = f0 * (0.62 + 0.38 * np.exp(-t / 0.05))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / decay)
    x += 0.4 * np.sin(ph * 1.58) * np.exp(-t / (decay * 0.5))
    nz = rng.standard_normal(len(t))
    x += lp(nz, 1800) * np.exp(-t / 0.04) * 0.6
    return norm(stereo(sat(x, 1.5)), 0.9 * amt)


def riser(dur=4.0, f0=180, f1=9000, tone=True):
    t = t_axis(dur)
    nz = rng.standard_normal(len(t))
    x = sweep_filter(nz, f0, f1, q=3.0) * 0.6
    env = (t / dur) ** 2.2
    if tone:
        fr = 55 * (8 ** (t / dur))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        x += 0.35 * (signal.sawtooth(ph) + signal.sawtooth(ph * 1.005)) * 0.5
        x = lp(x, 7000)
    x = x * env
    l = x
    r = np.roll(x, int(0.009 * SR))
    return norm(np.stack([l, r]), 0.8)


def whoosh(dur=0.9, peak_at=0.45, f0=300, f1=5000):
    t = t_axis(dur)
    nz = rng.standard_normal(len(t))
    a = int(peak_at * SR)
    up = sweep_filter(nz[:a], f0, f1, q=1.6)
    down = sweep_filter(nz[a:], f1, f0 * 0.7, q=1.6)
    x = np.concatenate([up, down])
    env = np.where(t < peak_at, (t / peak_at) ** 2, np.exp(-(t - peak_at) / 0.15))
    x = x * env
    pan = np.clip(t / dur, 0, 1)
    return norm(np.stack([x * (1 - pan * 0.7), x * (0.3 + pan * 0.7)]), 0.7)


def subdrop(dur=2.5, f0=70, f1=28):
    t = t_axis(dur)
    f = f1 + (f0 - f1) * np.exp(-t / 0.5)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 1.0)
    x[: 200] *= np.linspace(0, 1, 200)
    return norm(stereo(sat(x, 1.3)), 0.9)


def heartbeat(dur=1.0):
    t = t_axis(dur)
    def thump(t0, a):
        tt = np.clip(t - t0, 0, None)
        f = 40 + 45 * np.exp(-tt / 0.03)
        return a * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.11) * (t >= t0)
    x = thump(0, 1.0) + thump(0.24, 0.7)
    return norm(stereo(x), 0.9)


def braam(dur=4.0, root=36.71):
    """Cuivre grave saturé façon bande-annonce (synthèse)."""
    t = t_axis(dur)
    x = np.zeros(len(t))
    for k, (mul, det) in enumerate([(1, 0), (1, 0.4), (2, -0.3), (3, 0.25), (1.5, 0.1)]):
        x += signal.sawtooth(2 * np.pi * (root * mul + det) * t) * (1.0 if k < 2 else 0.5)
    env_cut = 250 + 2200 * np.exp(-t / 0.5)
    # filtre passe-bas variable approximé par blocs
    out = np.zeros_like(x)
    blk = 1024
    zi = None
    for i in range(0, len(x), blk):
        b, a = signal.butter(2, env_cut[i] / (SR / 2), "low")
        if zi is None:
            zi = signal.lfilter_zi(b, a) * 0
        out[i:i + blk], zi = signal.lfilter(b, a, x[i:i + blk], zi=zi)
    amp = np.minimum(1, t / 0.04) * np.exp(-t / 2.2)
    out = sat(out * amp, 2.5)
    return norm(stereo(out, 0.6), 0.85)


def glitch(dur=0.25):
    t = t_axis(dur)
    nz = rng.standard_normal(len(t))
    gate = (np.sin(2 * np.pi * 38 * t) > 0).astype(float)
    x = bp(nz, 1500, 9000) * gate * np.exp(-t / 0.08)
    return norm(stereo(x, 0.8), 0.5)


def shimmer(dur=3.0, freqs=(1174.7, 1760, 2349.3, 2637)):
    t = t_axis(dur)
    x = np.zeros(len(t))
    for i, f in enumerate(freqs):
        x += np.sin(2 * np.pi * f * t + i) * np.exp(-t / (0.8 + 0.4 * i)) * (0.5 + 0.5 * np.sin(2 * np.pi * (3 + i) * t))
    x *= np.minimum(1, t / 0.01)
    return norm(stereo(x, 1.0), 0.4)


def shatter(dur=1.6):
    """Verre brisé synthétique : grappes de transitoires aigus résonants."""
    t = t_axis(dur)
    x = np.zeros(len(t))
    for _ in range(70):
        t0 = abs(rng.normal(0, 0.18)) + rng.uniform(0, 0.05)
        i0 = int(t0 * SR)
        if i0 >= len(t) - 10:
            continue
        f = rng.uniform(2500, 11000)
        dd = rng.uniform(0.02, 0.25)
        tt = t[: len(t) - i0]
        x[i0:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / dd) * rng.uniform(0.2, 1.0) * np.exp(-t0 * 2)
    nz = rng.standard_normal(len(t))
    x += hp(nz, 3000) * np.exp(-t / 0.05) * 1.5
    l = x
    r = np.roll(x, 300)
    return norm(np.stack([l, r]), 0.6)
