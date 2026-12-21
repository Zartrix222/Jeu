"""Composition originale + sound design, calés sur timeline.json.
Rendu des pistes MIDI avec FluidSynth (soundfont MuseScore General, licence MIT),
effets et mixage avec pedalboard. Sortie : stems/music.wav (musique + SFX, sans voix)."""
import json, os, subprocess
import numpy as np
import mido
import soundfile as sf
from pedalboard import Pedalboard, Reverb, Compressor, HighpassFilter, LowpassFilter, Gain, Distortion, Chorus, Delay, LowShelfFilter, HighShelfFilter
import sfx
from sfx import SR

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stems")
os.makedirs(OUT, exist_ok=True)
SF2 = "/usr/share/sounds/sf2/MuseScore_General_Full.sf2"

TL = json.load(open(os.path.join(HERE, "timeline.json")))
L = {l["id"]: l for l in TL["lines"]}
TOTAL = TL["total"]
N = int(TOTAL * SR) + SR

# ---------------------------------------------------------------- repères
S = lambda i: L[i]["start"]
E = lambda i: L[i]["end"]
T_I = E(0) + 0.15                   # début acte I (piano)
T_II = S(4) - 0.5                   # montée
T_III = S(8)                        # explosion (impact sur « TU »)
T_IV = E(11) + 0.2                  # souffle
T_V = S(15) - 0.25                  # réveil
T_VI = S(19)                        # climax
T_PRE = E(20)                       # silence avant « FAIS CE PREMIER PAS »
T_FAIS = S(21)
T_GO = S(22)                        # COMMENCE
T_FIN = S(23)


# ---------------------------------------------------------------- MIDI
class Part:
    def __init__(self, name, program, channel=0, vol=100):
        self.name, self.program, self.ch, self.vol = name, program, channel, vol
        self.ev = []  # (time, kind, a, b)

    def note(self, t, d, p, v):
        v = int(np.clip(v, 1, 127))
        self.ev.append((t, 1, p, v))
        self.ev.append((t + d, 0, p, 0))

    def chord(self, t, d, ps, v):
        for p in ps:
            self.note(t, d, p, v)

    def cc(self, t, c, val):
        self.ev.append((t, 2, c, int(np.clip(val, 0, 127))))

    def ramp(self, t0, t1, v0, v1, c=11, steps=40):
        for k in range(steps + 1):
            a = k / steps
            self.cc(t0 + (t1 - t0) * a, c, v0 + (v1 - v0) * a)

    def write(self):
        mid = mido.MidiFile(ticks_per_beat=960)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage("set_tempo", tempo=1_000_000))  # 1 temps = 1 s
        tr.append(mido.Message("program_change", program=self.program, channel=self.ch))
        tr.append(mido.Message("control_change", control=7, value=self.vol, channel=self.ch))
        tr.append(mido.Message("control_change", control=11, value=127, channel=self.ch))
        last = 0
        for t, kind, a, b in sorted(self.ev, key=lambda e: (e[0], e[1])):
            tick = int(round(max(t, 0) * 960))
            dt = tick - last
            last = tick
            if kind == 1:
                tr.append(mido.Message("note_on", note=a, velocity=b, channel=self.ch, time=dt))
            elif kind == 0:
                tr.append(mido.Message("note_off", note=a, velocity=0, channel=self.ch, time=dt))
            else:
                tr.append(mido.Message("control_change", control=a, value=b, channel=self.ch, time=dt))
        p = os.path.join(OUT, self.name + ".mid")
        mid.save(p)
        wav = os.path.join(OUT, self.name + ".wav")
        subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.6", "-r", str(SR),
                        "-o", "synth.polyphony=1024", "-F", wav, SF2, p], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x, _ = sf.read(wav, always_2d=True)
        y = np.zeros((2, N))
        n = min(N, len(x))
        y[:, :n] = x[:n].T
        return y


# Harmonie (ré mineur) : i – VI – III – VII
D2, A2 = 38, 45
CH = {
    "Dm": [50, 53, 57], "Bb": [46, 50, 53], "F": [53, 57, 60], "C": [48, 52, 55],
    "Gm": [55, 58, 62], "A": [45, 49, 52], "D": [50, 54, 57], "Eb": [51, 55, 58],
}
BASS = {"Dm": 38, "Bb": 34, "F": 41, "C": 36, "Gm": 43, "A": 33, "D": 38, "Eb": 39}
PROG = ["Dm", "Bb", "F", "C"]

piano = Part("piano", 0, 0, 110)
strings = Part("strings", 49, 1, 110)      # cordes lentes
lows = Part("lows", 48, 2, 115)            # ostinato graves (ensemble)
brass = Part("brass", 61, 3, 105)
horns = Part("horns", 60, 4, 100)
choir = Part("choir", 52, 5, 100)
timp = Part("timp", 47, 6, 120)
perc = Part("perc", 0, 9, 110)
cello = Part("cello", 42, 7, 110)
pad = Part("pad", 89, 8, 90)


def piano_arp(t0, t1, bpm, prog, vel=55, bars_per_chord=1, octave=12, rh=True):
    beat = 60 / bpm
    bar = 4 * beat
    t, k = t0, 0
    while t < t1 - 0.1:
        c = prog[(k // bars_per_chord) % len(prog)]
        notes = CH[c]
        piano.note(t, bar * 0.98, BASS[c], vel + 5)
        piano.note(t, bar * 0.98, BASS[c] + 12, vel - 8)
        pat = [notes[0] + octave, notes[1] + octave, notes[2] + octave, notes[1] + octave + 12,
               notes[2] + octave, notes[1] + octave, notes[0] + octave + 12, notes[2] + octave]
        if rh:
            for j, p in enumerate(pat):
                tt = t + j * beat / 2
                if tt < t1 - 0.05:
                    piano.note(tt, beat * 1.4, p, vel - 10 + (6 if j % 4 == 0 else 0) + np.random.randint(-4, 4))
        t += bar
        k += 1


np.random.seed(3)

# ---------------- ACCROCHE : impact + basse
# (SFX gérés plus bas)

# ---------------- ACTE I : piano seul + nappe sombre
piano_arp(T_I, T_II + 0.3, 72, PROG, vel=52)
for i, c in enumerate(PROG * 4):
    t = T_I + i * (4 * 60 / 72)
    if t >= T_II:
        break
    pad.chord(t, 4 * 60 / 72, [BASS[c] + 12, CH[c][1]], 50)
pad.ramp(T_I, T_I + 4, 20, 90)
strings.chord(S(3) - 0.2, T_II - S(3) + 1.0, [50, 57, 62], 60)
strings.ramp(S(3) - 0.2, T_II, 30, 100)

# ---------------- ACTE II : pulsation, ostinato grave, crescendo
bpm2 = 92
beat2 = 60 / bpm2
t, k = T_II, 0
prog2 = ["Dm", "Dm", "Bb", "Bb", "F", "F", "C", "C"]
while t < T_III - 0.6:
    c = prog2[(k // 8) % 8]
    lows.note(t, beat2 * 0.45, BASS[c], 70 + min(50, k * 1.2))
    lows.note(t, beat2 * 0.45, BASS[c] + 12, 60 + min(50, k * 1.2))
    t += beat2 / 2
    k += 1
lows.ramp(T_II, T_III - 0.6, 60, 127)
for i in range(64):
    t = T_II + i * 4 * beat2
    if t >= T_III - 0.6:
        break
    c = PROG[i % 4]
    strings.chord(t, 4 * beat2, [CH[c][0], CH[c][2], CH[c][0] + 12], 75)
    piano.note(t, 4 * beat2, BASS[c], 70)
    piano.chord(t, 4 * beat2, [p + 12 for p in CH[c]], 62)
strings.ramp(T_II, T_III - 0.6, 70, 120)
# timbales qui roulent avant l'explosion
for j in range(int((T_III - 0.6 - (T_III - 3.2)) / 0.07)):
    tt = T_III - 3.2 + j * 0.07
    timp.note(tt, 0.1, 38, 40 + j * 2)

# ---------------- ACTE III : explosion orchestrale
bpm3 = 92
beat3 = 60 / bpm3
hits3 = [S(8), S(9), S(10), S(11)]
chords3 = ["Dm", "Bb", "F", "C"]
for i, t in enumerate(hits3):
    c = chords3[i]
    nxt = hits3[i + 1] if i + 1 < len(hits3) else T_IV - 0.3
    d = nxt - t
    strings.chord(t, d, [CH[c][0], CH[c][1], CH[c][2], CH[c][0] + 12, CH[c][2] + 12], 118)
    lows.chord(t, d, [BASS[c] - 12, BASS[c]], 120)
    brass.chord(t, min(d, 1.6), [BASS[c], BASS[c] + 7, BASS[c] + 12, CH[c][1]], 120)
    horns.chord(t, d, [CH[c][0], CH[c][1] + 12, CH[c][2]], 110 if i < 3 else 120)
    choir.chord(t, d, [CH[c][0] + 12, CH[c][1] + 12, CH[c][2] + 12], 100 if i < 2 else 115)
    perc.note(t, 1.5, 49 if i % 2 == 0 else 57, 120)
    timp.note(t, 0.5, BASS[c] if BASS[c] > 40 else BASS[c] + 12, 127)
    # ostinato de cordes graves en croches
    tt = t + beat3 / 2
    while tt < nxt - 0.05:
        cello.note(tt, beat3 * 0.4, BASS[c] + 12, 100)
        cello.note(tt, beat3 * 0.4, BASS[c] + 24, 85)
        tt += beat3 / 2
strings.ramp(T_IV - 1.5, T_IV + 1.0, 127, 0, steps=20)
lows.ramp(T_IV - 1.0, T_IV + 0.5, 127, 0, steps=20)
choir.ramp(T_IV - 1.5, T_IV + 1.5, 127, 0, steps=20)
horns.ramp(T_IV - 1.5, T_IV + 1.0, 127, 0, steps=20)

# ---------------- ACTE IV : souffle (piano doux, cordes chaudes)
strings.cc(T_IV + 1.05, 11, 100)
lows.cc(T_IV + 0.6, 11, 127)
choir.cc(T_IV + 1.6, 11, 127)
horns.cc(T_IV + 1.1, 11, 127)
prog4 = ["Bb", "F", "Gm", "Eb"]
piano_arp(T_IV + 0.4, T_V, 68, prog4, vel=50)
for i in range(16):
    t = T_IV + 0.4 + i * 4 * 60 / 68
    if t >= T_V - 0.2:
        break
    c = prog4[i % 4]
    strings.chord(t, 4 * 60 / 68, [CH[c][0] + 12, CH[c][2] + 12], 55)
strings.ramp(T_IV + 1.1, T_V, 40, 85)

# ---------------- ACTE V : réveil (timbales, ostinato, crescendo)
bpm5 = 100
beat5 = 60 / bpm5
prog5 = ["Dm", "Bb", "F", "C"]
t, k = T_V, 0
while t < T_VI - 0.5:
    c = prog5[(k // 16) % 4]
    cello.note(t, beat5 * 0.22, BASS[c] + 12, 80 + min(45, k * 0.6))
    cello.note(t, beat5 * 0.22, BASS[c] + 24, 70 + min(45, k * 0.6))
    if k % 4 == 0:
        timp.note(t, 0.3, 38 if BASS[c] < 40 else 45, 90 + min(37, k))
    t += beat5 / 4
    k += 1
for i in range(16):
    t = T_V + i * 4 * beat5
    if t >= T_VI - 0.4:
        break
    c = prog5[i % 4]
    strings.chord(t, 4 * beat5, [CH[c][0], CH[c][2], CH[c][0] + 12, CH[c][1] + 12], 100)
    horns.chord(t, 4 * beat5, [CH[c][0], CH[c][2]], 85 + i * 6)
    piano.chord(t, 2 * beat5, [BASS[c], BASS[c] + 12] + [p + 12 for p in CH[c]], 75)
strings.ramp(T_V, T_VI - 0.5, 70, 127)
horns.ramp(T_V, T_VI - 0.5, 50, 127)
for j in range(int(2.4 / 0.06)):
    timp.note(T_VI - 2.6 + j * 0.06, 0.08, 38, 50 + j * 2)

# ---------------- ACTE VI : climax
prog6 = ["Bb", "C", "Dm", "F"]
seg = (T_PRE - T_VI) / 4
for i, c in enumerate(prog6):
    t = T_VI + i * seg
    d = seg
    strings.chord(t, d, [CH[c][0], CH[c][1], CH[c][2], CH[c][0] + 12, CH[c][2] + 12, CH[c][1] + 24], 125)
    lows.chord(t, d, [BASS[c] - 12, BASS[c]], 125)
    brass.chord(t, d * 0.9, [BASS[c], BASS[c] + 7, BASS[c] + 12, CH[c][1] + 12], 127)
    horns.chord(t, d, [CH[c][0] + 12, CH[c][1] + 12, CH[c][2] + 12], 125)
    choir.chord(t, d, [CH[c][0] + 12, CH[c][1] + 12, CH[c][2] + 12, CH[c][0] + 24], 125)
    perc.note(t, 1.5, 49, 127)
    tt = t
    while tt < t + d - 0.05:
        cello.note(tt, beat5 * 0.22, BASS[c] + 12, 115)
        cello.note(tt, beat5 * 0.22, BASS[c] + 24, 100)
        tt += beat5 / 4
# « Alors arrête d'attendre… » : retenue, tension sur le V (La)
for p_ in [strings, lows, brass, horns, choir]:
    p_.ramp(S(20) - 0.3, S(20) + 0.4, 127, 60, steps=10)
strings.chord(S(20) - 0.2, T_FAIS - S(20) - 0.5, [45, 52, 57, 61, 64], 90)   # La majeur (dominante)
strings.ramp(S(20) + 0.4, T_FAIS - 0.75, 60, 127)
for j in range(int((T_FAIS - 0.75 - S(20)) / 0.06)):
    timp.note(S(20) + j * 0.06, 0.08, 45, 45 + j * 1.5)
for p_ in [lows, brass, horns, choir]:
    p_.cc(T_FAIS - 0.5, 11, 127)
strings.cc(T_FAIS - 0.6, 11, 127)

# FAIS CE PREMIER PAS : coup (Bb → C) puis COMMENCE : ré MAJEUR
fais_d = T_GO - T_FAIS
brass.chord(T_FAIS, fais_d - 0.15, [34, 41, 46, 50, 53], 127)
strings.chord(T_FAIS, fais_d - 0.1, [46, 50, 53, 58, 62, 65], 120)
choir.chord(T_FAIS, fais_d - 0.1, [58, 62, 65], 120)
lows.chord(T_FAIS, fais_d - 0.1, [22, 34], 127)
timp.note(T_FAIS, 0.4, 46, 127)
perc.note(T_FAIS, 1.0, 57, 127)

end_ring = T_FIN + L[23]["dur"] + 4.0
Dmaj = [50, 54, 57, 62, 66, 69, 74]
strings.chord(T_GO, end_ring - T_GO, Dmaj, 127)
strings.ramp(T_GO + 2.0, end_ring, 127, 0, steps=60)
brass.chord(T_GO, 3.5, [26, 38, 45, 50, 54, 57], 127)
horns.chord(T_GO, 6.0, [62, 66, 69], 127)
horns.ramp(T_GO + 2.0, T_GO + 6.0, 127, 0)
choir.chord(T_GO, end_ring - T_GO, [62, 66, 69, 74], 127)
choir.ramp(T_GO + 1.5, end_ring, 127, 0, steps=60)
lows.chord(T_GO, 6.0, [26, 38], 127)
lows.ramp(T_GO + 2.0, T_GO + 6.0, 127, 0)
timp.note(T_GO, 0.6, 38, 127)
perc.note(T_GO, 3.0, 49, 127)
perc.note(T_GO, 3.0, 57, 127)
# piano final, intime, sur la dernière phrase
fin_notes = [(0.0, 62), (0.6, 66), (1.2, 69), (1.8, 74), (2.6, 78), (3.4, 81)]
for dt, p in fin_notes:
    piano.note(T_FIN - 0.4 + dt, 4.0, p, 48)
piano.note(T_FIN - 0.4, 6.0, 38, 50)
piano.note(T_FIN - 0.4, 6.0, 50, 45)
pad.chord(T_GO + 0.5, end_ring - T_GO, [50, 57, 62, 66], 60)
pad.cc(T_GO, 11, 100)
pad.ramp(T_GO + 3, end_ring, 100, 0, steps=40)

# ---------------------------------------------------------------- rendu stems
print("rendu des stems MIDI…")
stems = {p.name: p.write() for p in [piano, strings, lows, brass, horns, choir, timp, perc, cello, pad]}


def fx(x, board):
    return board(x.astype(np.float32), SR)


hall = lambda room=0.85, wet=0.35: Reverb(room_size=room, damping=0.5, wet_level=wet, dry_level=1.0 - wet * 0.6, width=1.0)
stems["piano"] = fx(stems["piano"], Pedalboard([HighpassFilter(60), LowShelfFilter(200, -2), hall(0.8, 0.38)]))
stems["strings"] = fx(stems["strings"], Pedalboard([HighpassFilter(80), hall(0.9, 0.35)]))
stems["lows"] = fx(stems["lows"], Pedalboard([HighpassFilter(30), hall(0.7, 0.2)]))
stems["cello"] = fx(stems["cello"], Pedalboard([HighpassFilter(50), hall(0.6, 0.2)]))
stems["brass"] = fx(stems["brass"], Pedalboard([Distortion(6), LowpassFilter(5000), hall(0.85, 0.3)]))
stems["horns"] = fx(stems["horns"], Pedalboard([hall(0.9, 0.35)]))
stems["choir"] = fx(stems["choir"], Pedalboard([HighpassFilter(150), hall(0.95, 0.45)]))
stems["timp"] = fx(stems["timp"], Pedalboard([LowShelfFilter(100, 4), hall(0.8, 0.3)]))
stems["perc"] = fx(stems["perc"], Pedalboard([HighpassFilter(300), hall(0.8, 0.3)]))
stems["pad"] = fx(stems["pad"], Pedalboard([LowpassFilter(3000), Chorus(), hall(0.9, 0.4)]))

gains = dict(piano=1.0, strings=0.9, lows=0.85, cello=0.55, brass=0.6, horns=0.7, choir=0.55, timp=0.9, perc=0.35, pad=0.45)
music = np.zeros((2, N), dtype=np.float32)
for k, g in gains.items():
    s = stems[k]
    music[:, : s.shape[1]] += s[:, :N] * g

# ---------------------------------------------------------------- SFX
fxbus = np.zeros((2, N), dtype=np.float32)


def place(x, t, g=1.0, end_at=False):
    x = np.asarray(x, dtype=np.float32)
    i = int(t * SR) - (x.shape[1] if end_at else 0)
    a, b = max(0, i), min(N, i + x.shape[1])
    if b > a:
        fxbus[:, a:b] += x[:, a - i: b - i] * g


hit_rev = Pedalboard([Reverb(room_size=0.95, wet_level=0.4, dry_level=0.8, width=1.0)])
H = lambda x: hit_rev(x.astype(np.float32), SR)

# accroche
place(H(sfx.boom(4.0, 140, 34)), S(0) - 0.02, 1.0)
place(sfx.subdrop(3.0), S(0) - 0.02, 0.6)
place(H(sfx.shatter()), S(0) + 0.75, 0.55)
place(H(sfx.braam(3.5)), S(0) - 0.02, 0.35)
# acte I : battement de cœur discret + whooshes doux
place(sfx.heartbeat(), T_I + 0.2, 0.35)
place(sfx.heartbeat(), T_I + 1.2, 0.3)
place(H(sfx.shimmer()), S(3) + 0.9, 0.25)  # « parfait »
place(H(sfx.shatter()), S(3) + 1.25, 0.2)   # le cercle se brise
# acte II
place(sfx.whoosh(0.9, 0.5), S(4), 0.4, end_at=False)
for i in range(int((T_III - T_II) / (4 * beat2 / 2))):
    tt = T_II + i * 2 * beat2
    if tt < T_III - 1:
        place(sfx.heartbeat(), tt, 0.35 + 0.02 * i)
place(H(sfx.taiko(1.5, 70)), S(5) + 0.6, 0.6)  # « tomber »
place(sfx.whoosh(1.0, 0.7, 2000, 200), S(5) + 0.1, 0.45)
place(H(sfx.boom(2.5, 120, 40)), S(6), 0.7)   # « Et alors ?! »
place(sfx.riser(4.5), T_III - 0.45, 0.55, end_at=True)
# acte III : trois coups + direction
for i, t in enumerate(hits3):
    place(H(sfx.boom(3.0, 130, 36)), t - 0.01, 0.95 if i < 3 else 0.75)
    place(H(sfx.taiko(1.2, 85)), t - 0.01, 0.8)
    place(sfx.braam(2.5, 36.71 if i != 1 else 29.14), t - 0.01, 0.3)
    if i < 3:
        place(sfx.whoosh(0.7, 0.55), t - 0.55, 0.35)
place(sfx.whoosh(1.4, 1.0, 200, 7000), S(10) + 1.2, 0.5)  # « changer de direction »
# taiko groove sous l'acte III
t = T_III
while t < T_IV - 0.8:
    for off, a in [(0, 0.7), (beat3 * 1.5, 0.45), (beat3 * 2, 0.6), (beat3 * 3, 0.5), (beat3 * 3.5, 0.4)]:
        if t + off < T_IV - 0.8:
            place(sfx.taiko(0.8, 100, 0.2), t + off, a * 0.6)
    t += 4 * beat3
place(H(sfx.boom(5.0, 100, 32, body_decay=2.0)), E(11) - 0.2, 0.7)   # fin de l'explosion
# acte IV : shimmer
place(H(sfx.shimmer(4.0, (587.3, 880, 1174.7, 1318.5))), S(14) + 1.6, 0.3)  # « une chance »
# acte V
place(H(sfx.boom(3.0, 110, 40)), T_V + 0.25, 0.55)   # « relève-toi »
place(sfx.whoosh(0.8, 0.5), S(16) - 0.3, 0.3)
place(sfx.whoosh(0.8, 0.5), S(17) - 0.3, 0.3)
place(sfx.whoosh(1.2, 0.9, 200, 8000), S(18) + 0.2, 0.45)  # « avance » (vitesse)
t = T_V
k = 0
while t < T_VI - 0.4:
    place(sfx.taiko(0.6, 110, 0.15), t, 0.25 + 0.004 * k)
    t += beat5
    k += 1
place(sfx.riser(5.0), T_VI - 0.4, 0.65, end_at=True)
# acte VI
place(H(sfx.boom(4.0, 150, 32)), T_VI - 0.01, 1.0)
place(sfx.braam(4.0), T_VI - 0.01, 0.45)
for i in range(4):
    place(H(sfx.taiko(1.2, 85)), T_VI + i * seg, 0.7)
t = T_VI
while t < T_PRE - 0.3:
    for off, a in [(0, 0.7), (beat5 * 0.75, 0.4), (beat5 * 1.5, 0.6), (beat5 * 2, 0.6), (beat5 * 3, 0.55), (beat5 * 3.5, 0.5)]:
        if t + off < S(20) - 0.2:
            place(sfx.taiko(0.8, 100, 0.2), t + off, a * 0.6)
    t += 4 * beat5
place(sfx.riser(T_FAIS - S(20)), T_FAIS - 0.45, 0.6, end_at=True)
place(H(sfx.boom(4.0, 140, 34)), T_FAIS - 0.01, 1.0)
place(sfx.braam(3.0, 29.14), T_FAIS - 0.01, 0.45)
place(sfx.whoosh(0.5, 0.45), T_GO - 0.45, 0.4)
place(H(sfx.boom(6.0, 170, 30, body_decay=2.5)), T_GO - 0.01, 1.0)
place(sfx.subdrop(4.0, 80, 26), T_GO - 0.01, 0.8)
place(H(sfx.shimmer(6.0, (1174.7, 1480, 1760, 2349.3))), T_GO + 0.3, 0.35)
place(H(sfx.boom(4.0, 90, 34, body_decay=1.5, click=0.1)), E(23) + 0.6, 0.45)  # dernier coup sourd

# silences stratégiques : on coupe la musique juste avant les phrases clés
def duck_window(t0, t1, fade=0.04):
    env = np.ones(N, dtype=np.float32)
    a, b = int(t0 * SR), int(t1 * SR)
    f = int(fade * SR)
    env[a:b] = 0
    env[max(0, a - f):a] = np.linspace(1, 0, min(f, a))
    return env

env = np.ones(N, dtype=np.float32)
for t0, t1 in [(T_III - 0.42, T_III - 0.01), (T_VI - 0.38, T_VI - 0.01), (T_FAIS - 0.42, T_FAIS - 0.01), (T_GO - 0.12, T_GO - 0.01)]:
    env *= duck_window(t0, t1)
music *= env
fxbus_env = env.copy()
fxbus *= fxbus_env

master = music * 0.85 + fxbus * 0.9
sf.write(os.path.join(OUT, "music_only.wav"), music.T, SR, subtype="FLOAT")
sf.write(os.path.join(OUT, "sfx_only.wav"), fxbus.T, SR, subtype="FLOAT")
sf.write(os.path.join(OUT, "music.wav"), master.T, SR, subtype="FLOAT")
print("ok", master.shape[1] / SR, "s, crête", np.max(np.abs(master)))
