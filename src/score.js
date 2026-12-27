// Bande-son entièrement synthétisée, calculée d'avance pour rester calée sur l'image.
async function renderScore(rate = 44100) {
  const Ctx = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  const ac = new Ctx(2, Math.ceil((FILM_LENGTH + 0.4) * rate), rate);
  const out = ac.createDynamicsCompressor();
  out.threshold.value = -14; out.ratio.value = 5; out.attack.value = 0.004; out.release.value = 0.18;
  const master = ac.createGain(); master.gain.value = 0.8;
  out.connect(master).connect(ac.destination);

  const r = rng(404);
  const nb = ac.createBuffer(1, rate * 3, rate), nd = nb.getChannelData(0);
  for (let i = 0; i < nd.length; i++) nd[i] = r() * 2 - 1;
  // réverbération de sous-bois
  const ib = ac.createBuffer(2, rate * 2.4, rate);
  for (let ch = 0; ch < 2; ch++) { const d = ib.getChannelData(ch); for (let i = 0; i < d.length; i++) d[i] = (r() * 2 - 1) * (1 - i / d.length) ** 3.2; }
  const rev = ac.createConvolver(); rev.buffer = ib;
  const wet = ac.createGain(); wet.gain.value = 0.32; rev.connect(wet).connect(out);

  const N = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  const hz = n => { const s = n.includes('#') ? 1 : 0; return 440 * 2 ** ((N[n[0]] + s + 12 * (+n[n.length - 1] + 1) - 69) / 12); };
  const env = (t, a, peak, d, send = 0) => {
    const g = ac.createGain();
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(peak, t + a); g.gain.exponentialRampToValueAtTime(0.0001, t + a + d);
    g.connect(out);
    if (send) { const s = ac.createGain(); s.gain.value = send; g.connect(s).connect(rev); }
    return g;
  };
  const osc = (type, f, t, len, dest, f2) => {
    const o = ac.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t);
    if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + len);
    o.connect(dest); o.start(t); o.stop(t + len + 0.05); return o;
  };
  const hiss = (t, len, peak, type, f, q = 1, { f2, a = 0.004, send = 0.3 } = {}) => {
    const s = ac.createBufferSource(); s.buffer = nb; s.loop = true;
    const b = ac.createBiquadFilter(); b.type = type; b.Q.value = q;
    b.frequency.setValueAtTime(f, t); if (f2) b.frequency.exponentialRampToValueAtTime(f2, t + len);
    s.connect(b).connect(env(t, a, peak, len, send)); s.start(t, r() * 2); s.stop(t + len + a + 0.1);
  };
  const box = (n, t, v = 0.2) => {
    const f = hz(n);
    osc('sine', f, t, 1.5, env(t, 0.002, v, 1.4, 0.7));
    osc('sine', f * 3.01, t, 0.5, env(t, 0.001, v * 0.28, 0.4, 0.5));
    osc('sine', f * 5.43, t, 0.15, env(t, 0.001, v * 0.14, 0.12, 0.3));
  };
  const thump = (t, v = 1, f = 120) => { osc('sine', f, t, 0.5, env(t, 0.003, v, 0.55, 0.25), 32); hiss(t, 0.16, v * 0.4, 'lowpass', 900); };
  const snare = (t, v = 0.4) => { hiss(t, 0.18, v, 'bandpass', 1900, 0.6, { send: 0.5 }); osc('triangle', 210, t, 0.1, env(t, 0.002, v * 0.7, 0.12), 120); };
  const brass = (notes, t, len, v = 0.1) => notes.forEach(n => {
    const b = ac.createBiquadFilter(); b.type = 'lowpass'; b.Q.value = 2;
    b.frequency.setValueAtTime(300, t); b.frequency.linearRampToValueAtTime(2300, t + 0.06); b.frequency.exponentialRampToValueAtTime(420, t + len);
    b.connect(env(t, 0.015, v, len, 0.4));
    osc('sawtooth', hz(n), t, len, b); osc('sawtooth', hz(n) * 1.007, t, len, b);
  });
  const sub = (n, t, len, v = 0.5) => { osc('sine', hz(n), t, len, env(t, 0.01, v, len)); osc('triangle', hz(n) * 2, t, len, env(t, 0.01, v * 0.25, len * 0.7)); };
  const growl = (t, len, v = 0.3) => {
    const g = ac.createGain(), m = ac.createOscillator(), md = ac.createGain();
    m.frequency.value = 23; md.gain.value = 0.5; g.gain.value = 0.5; m.connect(md).connect(g.gain); m.start(t); m.stop(t + len + 0.6);
    const b = ac.createBiquadFilter(); b.type = 'lowpass'; b.frequency.value = 380; b.Q.value = 5;
    const e = ac.createGain(); e.gain.setValueAtTime(0.0001, t); e.gain.linearRampToValueAtTime(v, t + len * 0.35); e.gain.linearRampToValueAtTime(0.0001, t + len);
    osc('sawtooth', 52, t, len, b, 41); osc('sawtooth', 77, t, len, b, 60);
    b.connect(g).connect(e); e.connect(out); e.connect(rev);
  };
  const scratch = (t, v = 0.3) => { hiss(t, 0.09, v, 'bandpass', 3600, 2.5, { f2: 1700, send: 0.4 }); };
  const seq = (from, text, play) => text.trim().split(/\s+/).forEach((n, i) => { if (n !== '-') play(n, from + i * BEAT / 2, i); });

  // vent
  const w = ac.createBufferSource(); w.buffer = nb; w.loop = true;
  const wf = ac.createBiquadFilter(); wf.type = 'bandpass'; wf.frequency.value = 420; wf.Q.value = 0.7;
  const wg = ac.createGain(); wg.gain.setValueAtTime(0, 0);
  for (let t = 0.5; t < FILM_LENGTH; t += 1.3) wg.gain.linearRampToValueAtTime(0.022 + 0.03 * r(), t);
  wg.gain.linearRampToValueAtTime(0, FILM_LENGTH);
  w.connect(wf).connect(wg).connect(out); w.start(0);

  // 1. boîte à musique et petits pas
  seq(0, 'G5 E5 G5 E5 A5 G5 E5 - F5 D5 F5 D5 G5 F5 D5 B4 C5 -', (n, t) => box(n, t));
  seq(0, 'C4 - E4 - F4 - C4 - D4 - F4 - G4 - B3 - C4 -', (n, t) => box(n, t, 0.1));
  for (let i = 1; i < 9; i++) hiss(i * BEAT - 0.3, 0.1, 0.09, 'bandpass', 2400, 0.8);
  // 2. les pattes
  [5.7, 6.3].forEach(t => { thump(t, 1, 95); hiss(t, 0.7, 0.2, 'bandpass', 1500, 0.5); });
  growl(6.5, 1.5, 0.5);
  // 3. gravure
  osc('sine', 55, 7.8, 5.4, env(7.8, 1, 0.13, 4.4));
  for (let i = 0; i < 26; i++) scratch(8.25 + i * 0.118, 0.5 + 0.35 * r());
  [11.35, 11.95].forEach(t => { hiss(t, 0.28, 0.55, 'highpass', 1600, 1, { f2: 4200 }); thump(t, 0.6, 150); });
  growl(12, 1.3, 0.5);
  // 4-5. cœur, puis montée
  for (let t = 13.2; t < 16.8; t += BEAT) { thump(t, 0.55, 70); thump(t + 0.17, 0.35, 62); }
  box('E5', 13.8, 0.13); box('D#5', 14.4, 0.13); box('E5', 15, 0.13); box('D#5', 15.6, 0.13);
  osc('sine', 1318, 16.05, 0.5, env(16.05, 0.003, 0.14, 1.2, 1)); osc('sine', 1396, 16.05, 0.5, env(16.05, 0.003, 0.1, 1.2, 1));
  osc('sawtooth', 40, 16.7, 1.3, env(16.7, 1.15, 0.2, 0.15), 190);
  hiss(16.7, 0.2, 0.36, 'bandpass', 300, 1, { a: 1.1, f2: 3000 });
  // 6-7. le thème, en mineur et en colère
  thump(18, 1.1, 130); hiss(18, 1.6, 0.35, 'highpass', 3000);
  ['A1', 'A1', 'F1', 'F1', 'G1', 'G1', 'E1'].forEach((n, i) => { sub(n, 18 + i * BEAT, 0.55, 0.6); thump(18 + i * BEAT, 0.7); if (i % 2) snare(18 + i * BEAT, 0.5); });
  seq(18, 'E4 C4 E4 C4 F4 E4 C4 - D4 B3 D4 B3 E4 D4', (n, t) => brass([n, n.replace('4', '3').replace('B3', 'B2')], t, 0.26, 0.11));
  [[18, ['A2', 'E3', 'C4']], [19.2, ['F2', 'C3', 'A3']], [20.4, ['G2', 'D3', 'B3']], [21.3, ['E2', 'B2', 'G#3']]].forEach(([t, ch]) => brass(ch, t, 0.8, 0.09));
  // 8. l'œil : tout s'arrête
  thump(22.2, 1, 90); osc('sine', 62, 22.2, 1.6, env(22.2, 0.02, 0.35, 1.5));
  osc('triangle', 900, 23.1, 0.22, env(23.1, 0.004, 0.2, 0.26, 0.6), 2600);
  box('B5', 23.4, 0.08); box('F5', 23.55, 0.08);
  // 9. paf
  hiss(24, 0.1, 0.4, 'bandpass', 500, 1, { a: 0.24, f2: 3500 });
  thump(24.3, 1.4, 170); thump(24.34, 1, 90); hiss(24.3, 0.9, 0.7, 'lowpass', 5200, 0.5, { f2: 400 }); snare(24.3, 0.8);
  brass(['A1', 'A2', 'E3', 'A3'], 24.55, 0.7, 0.16); thump(24.55, 0.9);
  // 10. il s'envole
  osc('sine', 1900, 25.2, 1.45, env(25.2, 0.05, 0.11, 1.7, 0.7), 420);
  hiss(25.2, 1.1, 0.2, 'bandpass', 1400, 1, { f2: 300 });
  ['E6', 'B6', 'E7'].forEach((n, i) => box(n, 26.72 + i * 0.05, 0.16));
  // 11. reprise guillerette
  seq(27.6, 'G5 E5 G5 E5 A5 G5 E5 - F5 D5 F5 D5 G5 F5 D5 - G5 E5 G5 C6 A5 G5', (n, t) => { box(n, t, 0.2); });
  ['C3', 'G2', 'F2', 'C3', 'D3', 'G2', 'G2', 'B2', 'C3', 'E3', 'F2'].forEach((n, i) => {
    const t = 27.6 + i * BEAT;
    osc('triangle', hz(n), t, 0.3, env(t, 0.006, 0.34, 0.3)); thump(t, 0.35, 80);
    hiss(t + 0.3, 0.07, 0.11, 'highpass', 5200);
  });
  box('C5', 34.2, 0.24); box('E5', 34.2, 0.16); box('C6', 34.2, 0.16); osc('triangle', hz('C2'), 34.2, 0.5, env(34.2, 0.005, 0.4, 0.5));
  const mix = await ac.startRendering();
  // saturation douce : les gros impacts gardent du corps sans écrêter
  for (let ch = 0; ch < 2; ch++) {
    const d = mix.getChannelData(ch);
    for (let i = 0; i < d.length; i++) d[i] = Math.tanh(d[i] * 1.15) * 0.92;
  }
  return mix;
}
