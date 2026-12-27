// Outils de dessin : courbes, encre à épaisseur variable, aplats ombrés, lettrages.
const W = 1280, H = 720, TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const smooth = t => t * t * (3 - 2 * t);
const easeOut = t => 1 - (1 - t) ** 3;
const easeIn = t => t * t * t;
const backOut = t => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2;

function rng(seed) {
  let a = seed >>> 0;
  const f = () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  f.range = (lo, hi) => lo + (hi - lo) * f();
  f.pick = list => list[Math.floor(f() * list.length)];
  return f;
}
const hash = (a, b = 0) => {
  const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453;
  return s - Math.floor(s);
};
function noise(x, seed = 0) {
  const i = Math.floor(x), f = x - i;
  return lerp(hash(i, seed), hash(i + 1, seed), smooth(f)) * 2 - 1;
}

function layer(w, h, scale, paint) {
  const cv = document.createElement('canvas');
  cv.width = Math.ceil(w * scale);
  cv.height = Math.ceil(h * scale);
  const c = cv.getContext('2d');
  c.scale(scale, scale);
  paint(c);
  return { cv, w, h };
}
const put = (c, l, x = 0, y = 0, k = 1) => c.drawImage(l.cv, x, y, l.w * k, l.h * k);

// Le trait « respire » : les points bougent un peu, huit fois par seconde.
const boil = { frame: 0, amount: 0.8 };

// Points [x, y] ou [x, y, 1] pour un angle vif. Renvoie une ligne lissée.
function curve(pts, closed = false, wobble = boil.amount) {
  const n = pts.length, out = [];
  const p = pts.map(([x, y, k], i) => [
    x + (hash(i * 3.7 + x * 0.01, boil.frame) - 0.5) * 2 * wobble,
    y + (hash(i * 5.3 + y * 0.01, boil.frame + 40) - 0.5) * 2 * wobble, k]);
  const at = i => closed ? p[(i + n) % n] : p[clamp(i, 0, n - 1)];
  const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const b = at(i), d = at(i + 1);
    const a = b[2] ? b : at(i - 1), e = d[2] ? d : at(i + 2);
    const steps = clamp(Math.ceil(Math.hypot(d[0] - b[0], d[1] - b[1]) / 9), 2, 40);
    for (let s = 0; s < steps; s++) {
      const t = s / steps, t2 = t * t, t3 = t2 * t;
      const f = k => 0.5 * (2 * b[k] + (d[k] - a[k]) * t
        + (2 * a[k] - 5 * b[k] + 4 * d[k] - e[k]) * t2
        + (3 * b[k] - a[k] - 3 * d[k] + e[k]) * t3);
      out.push([f(0), f(1)]);
    }
  }
  out.push(closed ? out[0].slice() : p[n - 1].slice(0, 2));
  return out;
}
function trace(c, line) {
  c.beginPath();
  c.moveTo(line[0][0], line[0][1]);
  for (let i = 1; i < line.length; i++) c.lineTo(line[i][0], line[i][1]);
}

const INK = '#0b090d';
// Trait d'encre : un ruban dont l'épaisseur varie, effilé aux bouts si taper.
function inkLine(c, line, w = 3, { color = INK, taper = 0, seed = 1 } = {}) {
  const n = line.length;
  if (n < 2) return;
  const left = [], right = [];
  for (let i = 0; i < n; i++) {
    const a = line[Math.max(0, i - 1)], b = line[Math.min(n - 1, i + 1)];
    const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1;
    const u = i / (n - 1);
    let k = 0.78 + 0.32 * noise(i * 0.13, seed);
    if (taper) k *= Math.min(1, Math.sin(Math.PI * clamp(u, 0.02, 0.98)) ** 0.6 * 1.1);
    const h = w * k / 2;
    left.push([line[i][0] - dy / d * h, line[i][1] + dx / d * h]);
    right.push([line[i][0] + dy / d * h, line[i][1] - dx / d * h]);
  }
  trace(c, left.concat(right.reverse()));
  c.fillStyle = color;
  c.fill();
}
const ink = (c, pts, w, o = {}) => inkLine(c, curve(pts, false, o.wobble), w, { taper: 1, ...o });

// Forme fermée : aplat, ombres découpées dans la forme, puis contour.
function form(c, pts, { fill, line = 3.4, shade, color, raw, wobble, seed } = {}) {
  const poly = raw ? pts.concat([pts[0]]) : curve(pts, true, wobble);
  trace(c, poly);
  if (fill) { c.fillStyle = fill; c.fill(); }
  if (shade) {
    c.save();
    c.clip();
    shade(c);
    c.restore();
  }
  if (line) inkLine(c, poly, line, { color, seed });
  return poly;
}
function blob(c, pts, fill, wobble) {
  trace(c, curve(pts, true, wobble));
  c.fillStyle = fill;
  c.fill();
}
const mirror = pts => pts.map(([x, y, k]) => [-x, y, k]);
const sym = half => half.concat(mirror(half).reverse().filter(p => Math.abs(p[0]) > 0.5));

// Hérisse une courbe de mèches de poils.
function fur(pts, { gap = 22, len = 18, lean = 14, seed = 3, side = 1 } = {}) {
  const line = curve(pts, false, 0), out = [];
  let acc = 0, k = 0;
  out.push(line[0]);
  for (let i = 1; i < line.length; i++) {
    const a = line[i - 1], b = line[i], d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    acc += d;
    if (acc < gap * (0.6 + 0.8 * hash(k, seed))) continue;
    acc = 0; k++;
    const tx = (b[0] - a[0]) / d, ty = (b[1] - a[1]) / d;
    const l = len * (0.45 + 0.9 * hash(k, seed + 9)), s = lean * (0.6 + 0.8 * hash(k, seed + 5));
    const j = noise(k + boil.frame * 7.3, seed) * 0.8;
    out.push([b[0] + ty * l * side + tx * s + j, b[1] - tx * l * side + ty * s + j]);
    out.push([b[0] + tx * 3, b[1] + ty * 3]);
  }
  out.push(line[line.length - 1]);
  return out;
}

// Rangée de dents emboîtées entre deux courbes (haut et bas de la gueule).
function teeth(c, top, bottom, n, { fill = '#d8cda6', dark = '#a5976c', gap = 0.1, line = 2.4 } = {}) {
  const a = curve(top, false, 0), b = curve(bottom, false, 0);
  const on = (l, u) => {
    const f = clamp(u) * (l.length - 1), i = Math.min(l.length - 2, Math.floor(f));
    return [lerp(l[i][0], l[i + 1][0], f - i), lerp(l[i][1], l[i + 1][1], f - i)];
  };
  const mix = (p, q, t) => [lerp(p[0], q[0], t), lerp(p[1], q[1], t)];
  const tooth = (from, to, u0, u1) => {
    const p0 = on(from, u0), p1 = on(from, u1), um = (u0 + u1) / 2;
    const tip = mix(on(from, um), on(to, um), 1 - gap);
    const b0 = mix(p0, on(to, u0), 0.42), b1 = mix(p1, on(to, u1), 0.42);
    form(c, [[...p0, 1], b0, [...tip, 1], b1, [...p1, 1]], {
      fill, line, wobble: 0.4,
      shade: k => blob(k, [[...p1, 1], b1, [...tip, 1], mix(on(from, um), p1, 0.45)], dark, 0),
    });
  };
  for (let i = 0; i < n; i++) tooth(b, a, (i + 0.5) / (n + 0.5), Math.min(1, (i + 1.5) / (n + 0.5)));
  for (let i = 0; i < n; i++) tooth(a, b, i / (n + 0.5), (i + 1) / (n + 0.5));
}

function grad(c, x0, y0, x1, y1, stops) {
  const g = c.createLinearGradient(x0, y0, x1, y1);
  stops.forEach(([o, col]) => g.addColorStop(o, col));
  return g;
}
function glow(c, x, y, r0, r1, stops) {
  const g = c.createRadialGradient(x, y, r0, x, y, r1);
  stops.forEach(([o, col]) => g.addColorStop(o, col));
  return g;
}

// Mot en feutrine rouge, cousu de fil clair.
function stitched(c, text, x, y, size, { pop = 1, tilt = 0, fill = '#b32018', thread = '#f4dcc0', letter } = {}) {
  if (pop <= 0) return;
  c.save();
  c.font = `${size}px 'Alfa Slab One'`;
  c.textBaseline = 'middle';
  c.textAlign = 'center';
  c.lineJoin = 'round';
  const gap = size * 0.12;
  const widths = [...text].map(ch => c.measureText(ch).width + gap);
  let cx = x - widths.reduce((a, b) => a + b, 0) / 2;
  [...text].forEach((ch, i) => {
    const w = widths[i];
    const p = clamp(pop * (1 + text.length * 0.16) - i * 0.16);
    if (p > 0 && ch !== ' ') {
      const k = backOut(p);
      c.save();
      c.translate(cx + w / 2, y + (hash(i, size) - 0.5) * size * 0.1 + (letter ? letter(i) : 0));
      c.rotate(tilt + (hash(i, 7) - 0.5) * 0.13 + noise(boil.frame * 0.5 + i, 3) * 0.008);
      c.scale(k, k);
      c.lineWidth = size * 0.24; c.strokeStyle = 'rgba(8,4,8,.55)';
      c.strokeText(ch, size * 0.05, size * 0.09);
      c.lineWidth = size * 0.23; c.strokeStyle = '#2b0708'; c.strokeText(ch, 0, 0);
      c.lineWidth = size * 0.17; c.strokeStyle = fill; c.strokeText(ch, 0, 0);
      c.fillStyle = grad(c, 0, -size / 2, 0, size / 2, [[0, '#d63a2c'], [0.55, fill], [1, '#7e1410']]);
      c.fillText(ch, 0, 0);
      c.setLineDash([size * 0.085, size * 0.06]);
      c.lineWidth = Math.max(1.6, size * 0.032); c.strokeStyle = thread;
      c.strokeText(ch, 0, 0);
      c.restore();
    }
    cx += w;
  });
  c.restore();
}

// Lettres gravées à la griffe : tracés anguleux, sur une grille 0..1.
const GLYPHS = {
  A: ['0,1 .5,0 1,1', '.2,.65 .85,.6'], D: ['.1,0 .1,1', '0,0 .95,.45 .05,1'],
  E: ['.1,0 .1,1', '.05,.02 .95,0', '.1,.5 .75,.46', '.05,1 .95,.95'],
  L: ['.15,0 .1,1', '.05,1 .95,.93'], N: ['.08,1 .1,0', '.1,.02 .9,.98', '.9,1 .92,0'],
  O: ['.5,0 0,.5 .5,1', '.45,1 1,.5 .48,0'], P: ['.12,0 .1,1', '.05,0 .95,.25 .1,.56'],
  Q: ['.5,0 0,.5 .5,1', '.45,1 1,.5 .48,0', '.55,.65 1.02,1.1'],
  S: ['.95,.05 .1,.25 .9,.7 .05,1'], T: ['0,.05 1,0', '.5,0 .48,1'],
  U: ['.08,0 .15,.9 .5,1', '.45,1 .88,.85 .92,0'], Y: ['0,0 .5,.5', '1,0 .35,1'],
  "'": ['.4,0 .25,.28'],
};
function carved(c, text, x, y, size, { show = 1, hot = 0, color = '#d9822b', seed = 1 } = {}) {
  const strokes = [];
  let cx = x;
  [...text].forEach(ch => {
    const w = ch === "'" ? 0.3 : ch === ' ' ? 0.45 : 0.66;
    (GLYPHS[ch] || []).forEach(s => strokes.push(s.split(' ').map(p => {
      const [u, v] = p.split(',').map(Number);
      return [cx + u * size * w, y + v * size, 1];
    })));
    cx += (w + 0.17) * size;
  });
  strokes.forEach((s, i) => {
    const p = clamp(show * strokes.length - i);
    if (p <= 0) return;
    const end = s[s.length - 1], prev = s[s.length - 2];
    const pts = p < 1 ? s.slice(0, -1).concat([[lerp(prev[0], end[0], p), lerp(prev[1], end[1], p), 1]]) : s;
    const o = { seed: seed + i, wobble: 0.3 };
    ink(c, pts.map(([a, b, k]) => [a + 2, b + 3, k]), size * 0.23, { ...o, color: '#17110f' });
    ink(c, pts, size * 0.165, { ...o, color });
    ink(c, pts.map(([a, b, k]) => [a - 1.5, b - 1.5, k]), size * 0.055, { ...o, color: '#ffd58a' });
    if (p < 1 || (hot && i === strokes.length - 1)) spark(c, pts[pts.length - 1][0], pts[pts.length - 1][1], size * 0.5, i);
  });
  return cx - x;
}
function spark(c, x, y, r, seed) {
  c.save();
  c.globalCompositeOperation = 'lighter';
  c.fillStyle = glow(c, x, y, 0, r, [[0, 'rgba(255,220,150,.9)'], [1, 'rgba(255,140,30,0)']]);
  c.fillRect(x - r, y - r, r * 2, r * 2);
  for (let i = 0; i < 7; i++) {
    const a = hash(i, seed + boil.frame) * TAU, l = r * (0.5 + hash(i + 9, seed + boil.frame));
    ink(c, [[x, y], [x + Math.cos(a) * l, y + Math.sin(a) * l]], 3, { color: '#fff0c0' });
  }
  c.restore();
}

// Un sourire dont les dents forment un mot.
const wordCache = {};
function grinWord(c, word, x, y, w, h, color, bend = 0.42) {
  const key = word;
  if (!wordCache[key]) {
    const cv = document.createElement('canvas');
    let k = cv.getContext('2d');
    k.font = "200px 'Anton'";
    cv.width = Math.ceil(k.measureText(word).width) + 8;
    cv.height = 176;
    k = cv.getContext('2d');
    k.font = "200px 'Anton'";
    k.fillStyle = '#fff';
    k.textBaseline = 'alphabetic';
    k.fillText(word, 4, 174);
    wordCache[key] = cv;
  }
  const src = wordCache[key];
  const tmp = document.createElement('canvas');
  const s = 2;
  tmp.width = w * s; tmp.height = h * 2 * s;
  const t = tmp.getContext('2d');
  const cols = Math.ceil(w * s);
  for (let i = 0; i < cols; i++) {
    const u = i / cols * 2 - 1;
    const lift = u * u * h * bend, tall = h * (1 - 0.5 * u * u);
    t.drawImage(src, i / cols * src.width, 0, src.width / cols + 0.5, src.height, i, (h * 0.7 - lift) * s, 1.2, tall * s);
  }
  t.globalCompositeOperation = 'source-in';
  t.fillStyle = color;
  t.fillRect(0, 0, tmp.width, tmp.height);
  c.drawImage(tmp, x - w / 2, y - h * 0.7, w, h * 2);
}
