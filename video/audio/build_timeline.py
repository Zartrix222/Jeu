"""Construit la timeline (début/fin de chaque réplique et de chaque mot) à partir des prises voix retenues.
Sans prise disponible, la durée est estimée. Avec voice/words.json (alignement), les mots sont calés
précisément. Sortie : timeline.json (lu par la musique) et ../src/timeline.json (lu par Remotion)."""
import json, os
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
script = json.load(open(os.path.join(HERE, "script.json")))
words_path = os.path.join(HERE, "voice", "words.json")
aligned = json.load(open(words_path)) if os.path.exists(words_path) else {}
LEAD = 0.45


def layout(show):
    out = []
    for ci, chunk in enumerate(show.split("||")):
        for ri, row in enumerate(chunk.split("|")):
            for w in row.split():
                key = w.startswith("*")
                out.append(dict(w=w.lstrip("*"), chunk=ci, row=ri, key=key))
    return out


def estimate(words, dur):
    weights = [len(w["w"]) + 2 + (6 if w["w"].endswith("…") else 0) for w in words]
    tot = sum(weights)
    t, res = 0.05 * dur, []
    span = dur * 0.92
    for w, k in zip(words, weights):
        d = span * k / tot
        res.append((t, t + d * (0.75 if w["w"].endswith("…") else 0.95)))
        t += d
    return res


t = LEAD
lines = []
for ln in script:
    if ln["id"] > 0:
        t += ln["gap"]
    p = os.path.join(HERE, "voice", f"line_{ln['id']:02d}.wav")
    if os.path.exists(p):
        info = sf.info(p)
        dur = info.frames / info.samplerate
    else:
        n = len(ln["text"].split())
        dur = 0.36 * n + 0.25 * ln["text"].count("…") + (0.0 if ln["int"] < 8 else 0.15 * n)
    words = layout(ln["show"])
    al = aligned.get(str(ln["id"]))
    times = [(a["s"], a["e"]) for a in al] if al and len(al) == len(words) else estimate(words, dur)
    for w, (s, e) in zip(words, times):
        w["s"], w["e"] = round(t + s, 3), round(t + e, 3)
    ent = dict(id=ln["id"], act=ln["act"], int=ln["int"], text=ln["text"],
               start=round(t, 3), end=round(t + dur, 3), dur=round(dur, 3), words=words)
    lines.append(ent)
    t += dur

total = t + 4.5
out = {"fps": 60, "total": round(total, 3), "lines": lines}
json.dump(out, open(os.path.join(HERE, "timeline.json"), "w"), ensure_ascii=False, indent=1)
src = os.path.join(HERE, "..", "src")
if os.path.isdir(src):
    json.dump(out, open(os.path.join(src, "timeline.json"), "w"), ensure_ascii=False, indent=1)
print(f"total {total:.2f}s")
for l in lines:
    print(f"{l['id']:2d} {l['start']:6.2f}-{l['end']:6.2f} {l['act']:7s} {l['text'][:50]}")
