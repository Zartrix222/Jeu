"""Voix du film « scroll » : découpe la prise en phrases, date chaque mot, place les phrases dans le temps.
Usage : python scroll_voix.py prise.wav [accroche.wav]  (écrit assets/scroll/voix.wav, voix.json, voix.js)
        python scroll_voix.py --noter a.wav b.wav  (compare des prises)
La prise vient de Qwen3-TTS VoiceDesign (Apache 2.0) : voix décrite par un texte, pas une personne réelle."""
import difflib, json, os, re, sys, unicodedata
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
SCRIPT = ["Pourquoi tu scrolles encore ?", "Tu voulais juste regarder l'heure.", "Et puis, une notification.", "Une vidéo. Puis une autre. Et encore une autre.",
          "Ton pouce bouge tout seul.", "C'est un peu comme une machine à sous : tu ne sais jamais ce qui vient après.", "Alors tu restes. Au cas où.",
          "Pendant ce temps, dehors, le soleil s'est couché.", "Ce n'est pas de ta faute. C'est fait pour ça.", "Mais là, tout de suite, tu peux t'arrêter.", "Pose-le.", "Respire.", "Juste une minute."]
# silence avant chaque phrase (s) : nerveux au début, de plus en plus d'espace ensuite
AVANT = [.5, .75, .55, .62, .55, .5, .5, 1.05, .8, .95, 1.05, 1.7, 4.9]
INDICE = "Pourquoi tu scrolles encore ? Pose-le. Respire."; CHIFFRES = {"1": "un", "2": "deux", "3": "trois", "4": "quatre", "5": "cinq", "6": "six", "7": "sept", "7e": "septieme", "7ème": "septieme", "8": "huit", "10": "dix", "30": "trente", "40": "quarante", "50": "cinquante", "29e": "vingtneuvieme", "29ème": "vingtneuvieme", "mm": "millimetres"}
nu = lambda s: CHIFFRES.get(re.sub(r"\W", "", s)) or re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", s.lower().replace("œ", "oe")))
def lire(p):
    a, sr = sf.read(p); a = a.mean(1) if a.ndim > 1 else a; return a, sr
def mots_dits(m, a, sr):
    s, _ = m.transcribe(resample_poly(a, 16000, sr).astype("float32"), language="fr", word_timestamps=True, beam_size=5, condition_on_previous_text=False, initial_prompt=INDICE)
    out = []                                             # recolle « l », « 'heure » en « l'heure »
    for w in (w for x in s for w in x.words):
        t = w.word
        if out and not t.startswith(" ") : out[-1][0] += t; out[-1][2] = w.end
        else: out.append([t.strip(), w.start, w.end])
    return [o for o in out if nu(o[0])]
def aligner(dits):
    voulu = [(i, w) for i, l in enumerate(SCRIPT) for w in l.split() if nu(w)]
    A, B = [nu(w) for _, w in voulu], [nu(d[0]) for d in dits]; t = [None] * len(A)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == "equal" or op == "replace":
            for k in range(a0, a1): j = b0 + min(b1 - b0 - 1, (k - a0) * (b1 - b0) // (a1 - a0)); t[k] = [dits[j][1], dits[j][2]]
    return voulu, t, difflib.SequenceMatcher(None, A, B, autojunk=False).ratio()
def modele(): from faster_whisper import WhisperModel; return WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
def noter(prises):
        global INDICE; INDICE = None; m = modele(); import librosa; from speechmos import dnsmos
        for p in prises:
            a, sr = lire(p); d = mots_dits(m, a, sr); v, t, r = aligner(d); x = resample_poly(a, 16000, sr); x = x / np.abs(x).max() * .8
            f0, _, _ = librosa.pyin(x, fmin=65, fmax=420, sr=16000, frame_length=1024); f0 = f0[~np.isnan(f0)]; dem = 12 * np.log2(f0 / np.median(f0))
            q = dnsmos.run(x.astype(np.float32), 16000)
            print(f"{os.path.basename(p)}: {len(a)/sr:.1f} s | mots justes {r*100:.0f} % | hauteur {np.median(f0):.0f} Hz, variation {np.std(dem):.1f} demi-tons | MOS voix {q['sig_mos']:.2f}, global {q['ovrl_mos']:.2f}, p808 {q['p808_mos']:.2f}")
            print("   ", " ".join(x[0] for x in d))
def caler(prise, accroche=None, dossier="scroll"):
    m = modele(); a, sr = lire(prise); d = mots_dits(m, a, sr); voulu, t, r = aligner(d); assert None not in t, [w for w, x in zip(voulu, t) if x is None]
    env = np.sqrt(np.convolve(a ** 2, np.ones(int(.02 * sr)) / int(.02 * sr), "same")); seuil = .035 * np.percentile(env, 98)
    SR = 48000; piste, lignes, temps = [], [], 0.0; exact = prise[:-4] + ".json"; exact = json.load(open(exact)) if os.path.exists(exact) else None      # limites écrites par montage_voix.py
    for i in range(len(SCRIPT)):
        ks = [k for k, (l, _) in enumerate(voulu) if l == i]; d0, d1 = t[ks[0]][0], t[ks[-1]][1]
        p0 = t[ks[0] - 1][1] if ks[0] else 0; n1 = t[ks[-1] + 1][0] if ks[-1] + 1 < len(t) else len(a) / sr
        milieu = lambda u, v: (int(u * sr) + int(np.argmin(env[int(u * sr): max(int(u * sr) + 1, int(v * sr))]))) / sr     # coupe au plus calme
        c0 = milieu(max(0, p0 - .05), d0 + .06) if i else 0; c1 = milieu(d1 - .06, n1 + .05) if i < len(SCRIPT) - 1 else len(a) / sr
        if exact: c0, c1 = exact[i]; t.__setitem__(slice(ks[0], ks[-1] + 1), [[min(max(x, c0), c1 - .1), min(max(y, c0 + .1), c1)] for x, y in t[ks[0]: ks[-1] + 1]])
        seg = a[int(c0 * sr): int(c1 * sr)]; e = env[int(c0 * sr): int(c1 * sr)]; fort = np.where(e > seuil)[0]; fort[-1] = np.where(e > seuil * (.4 if exact else 1))[0][-1]      # limites connues : on garde les fins de mots les plus douces
        s0 = max(0, fort[0] - int(.05 * sr)); s1 = min(len(seg), fort[-1] + int(.16 * sr)); seg = seg[s0:s1].copy(); n = int(.03 * sr); seg[:n] *= np.linspace(0, 1, n); seg[-2 * n:] *= np.linspace(1, 0, 2 * n)
        temps += AVANT[i]; base = c0 + s0 / sr
        lignes.append(dict(texte=SCRIPT[i], t=round(temps + .05, 3), dur=round(len(seg) / sr - .19, 3), mots=[[voulu[k][1], round(max(temps + .05, temps + t[k][0] - base), 3), round(temps + t[k][1] - base, 3)] for k in ks]))
        piste.append((temps, resample_poly(seg, SR, sr))); temps += len(seg) / sr - .16
    if accroche:                                # première phrase réenregistrée : les autres ne bougent pas
        b, sb = lire(accroche); db = mots_dits(m, b, sb)[: len(lignes[0]["mots"])]; eb = np.sqrt(np.convolve(b ** 2, np.ones(int(.02 * sb)) / int(.02 * sb), "same")); fin = int((db[-1][2] + .1) * sb)
        fin = int(db[-1][2] * sb) - int(.1 * sb) + int(np.argmin(eb[int(db[-1][2] * sb) - int(.1 * sb): int((db[-1][2] + .25) * sb)])); fort = np.where(eb[:fin] > .035 * np.percentile(eb, 98))[0]
        s0 = max(0, fort[0] - int(.05 * sb)); seg = b[s0: min(len(b), fort[-1] + int(.12 * sb))].copy(); n = int(.03 * sb); seg[:n] *= np.linspace(0, 1, n); seg[-2 * n:] *= np.linspace(1, 0, 2 * n)
        force = lambda x: np.sqrt(np.mean(x[np.abs(x) > .02 * np.abs(x).max()] ** 2)); seg = resample_poly(seg, SR, sb); seg *= force(piste[0][1]) / force(seg)
        t0 = min(.5, lignes[1]["t"] - .55 - len(seg) / SR); piste[0] = (t0, seg)
        lignes[0].update(t=round(t0 + .05, 3), dur=round(len(seg) / SR - .17, 3), mots=[[w[0], round(max(t0 + .05, t0 + d[1] - s0 / sb), 3), round(t0 + d[2] - s0 / sb, 3)] for w, d in zip(lignes[0]["mots"], db)])
    tout = np.zeros(int((temps + 1) * SR))
    for t0, s in piste: j = int(t0 * SR); tout[j:j + len(s)] += s[: len(tout) - j]
    o = os.path.join(os.path.dirname(__file__), "..", "assets", dossier); sf.write(f"{o}/voix.wav", tout / np.abs(tout).max() * .9, SR)
    json.dump(lignes, open(f"{o}/voix.json", "w"), ensure_ascii=False, indent=1); open(f"{o}/voix.js", "w").write("window.VOIX = " + json.dumps(lignes, ensure_ascii=False) + ";\n")
    for l in lignes: print(f"{l['t']:6.2f} {l['dur']:5.2f}  " + " ".join(f"{w}@{x:.2f}" for w, x, _ in l["mots"]))
if __name__ == "__main__": noter(sys.argv[2:]) if sys.argv[1] == "--noter" else caler(*sys.argv[1:3])
