// Décors : forêt de bouleaux, sol de feuilles mortes, vues du dessus et du dessous.
const NIGHT = ['#0f1a2c', '#1c2d47', '#39557a', '#6d8db2'];
const LEAVES = ['#3a3136', '#463a3f', '#2c272d', '#51444a', '#353541', '#5b4b4d'];

// Tronc vertical, vu de face.
function birch(c, r, x, base, w, o) {
  const top = -30, lean = r.range(-0.035, 0.035), ph = r.range(0, 9);
  const edge = side => {
    const pts = [];
    for (let y = top; y <= base; y += 14) {
      const flare = 1 + 1.5 * Math.exp(-(base - y) / (w * 0.75));
      const thin = lerp(0.8, 1, (y - top) / (base - top));
      pts.push([x + (y - base) * lean + noise(y * 0.006, ph) * w * 0.16
        + side * (w / 2) * thin * flare + noise(y * 0.05, ph + side * 3) * w * 0.035, y]);
    }
    return pts;
  };
  const L = edge(-1), R = edge(1);
  const mid = y => x + (y - base) * lean + noise(y * 0.006, ph) * w * 0.16;
  // branches nues
  for (let i = 0; i < (o.twigs || 0); i++) {
    const y = r.range(10, base * 0.55), s = r() < 0.5 ? -1 : 1;
    twig(c, r, mid(y), y, -Math.PI / 2 + s * r.range(0.5, 1), r.range(60, 130) * (w / 40 + 0.4), w * 0.1, o.twig || o.shade, 2);
  }
  trace(c, L.concat(R.slice().reverse()));
  c.fillStyle = grad(c, x - w * 0.55, 0, x + w * 0.55, 0, [[0, o.shade], [0.28, o.lit], [0.6, o.lit], [1, o.dark]]);
  c.fill();
  c.save();
  c.clip();
  if (o.mark) {
    for (let y = top; y < base; y += r.range(0.12, 0.42) * w) {
      const s = r(), len = w * r.range(0.14, 0.5), th = w * r.range(0.03, 0.09);
      const cx = mid(y) + (s < 0.4 ? -w * 0.5 : s < 0.75 ? w * 0.5 : r.range(-0.3, 0.3) * w);
      blob(c, [[cx - len, y, 1], [cx - len * 0.2, y - th], [cx + len, y + th * 0.4, 1], [cx + len * 0.1, y + th]], o.mark, 0);
      if (o.detail && r() < 0.35) {
        ink(c, [[cx - len * 0.7, y + th * 2.4], [cx + len * 0.8, y + th * 2.8]], Math.max(1, w * 0.018), { color: o.mark, wobble: 0 });
      }
    }
    // cicatrices en forme d'œil
    for (let i = 0; i < (o.detail ? 3 : 1); i++) {
      const y = r.range(0, base * 0.8), cx = mid(y) + r.range(-0.25, 0.25) * w, k = w * r.range(0.2, 0.34);
      blob(c, [[cx - k * 1.5, y + k * 0.3, 1], [cx - k * 0.3, y - k * 0.55], [cx + k * 1.5, y + k * 0.1, 1], [cx + k * 0.3, y + k * 0.8]], o.mark, 0);
      if (o.detail) for (let j = 0; j < 3; j++) {
        ink(c, [[cx - k * 1.8, y - k * (0.5 + j * 0.3)], [cx, y - k * (1 + j * 0.35)], [cx + k * 1.7, y - k * (0.5 + j * 0.3)]], w * 0.02, { color: o.mark, wobble: 0 });
      }
    }
    // écorce noire au pied
    for (let i = 0; i < w * 0.8; i++) {
      const px = x + r.range(-1, 1) * w, h = r.range(0.3, 1.7) * w;
      ink(c, [[px, base + 4], [px * 0.85 + x * 0.15, base - h]], w * r.range(0.03, 0.09), { color: o.mark, wobble: 0 });
    }
  }
  c.fillStyle = grad(c, 0, base - w * 3.4, 0, base, [[0, 'rgba(14,16,26,0)'], [1, 'rgba(14,16,26,.72)']]);
  c.fillRect(x - w * 2, base - w * 3.4, w * 4, w * 3.4);
  c.restore();
  if (o.ink) {
    inkLine(c, L, o.ink, { seed: ph });
    inkLine(c, R, o.ink * 1.2, { seed: ph + 1 });
  }
}
function twig(c, r, x, y, a, len, w, color, depth) {
  const pts = [[x, y]];
  let px = x, py = y, an = a;
  for (let i = 0; i < 4; i++) {
    an += r.range(-0.25, 0.25);
    px += Math.cos(an) * len / 4; py += Math.sin(an) * len / 4;
    pts.push([px, py]);
    if (depth > 0 && i > 0) twig(c, r, px, py, an + (r() < 0.5 ? -1 : 1) * r.range(0.4, 0.8), len * 0.5, w * 0.6, color, depth - 1);
  }
  const line = curve(pts, false, 0);
  for (let i = 1; i < line.length; i++) {
    c.beginPath();
    c.moveTo(...line[i - 1]); c.lineTo(...line[i]);
    c.lineWidth = Math.max(0.7, w * (1 - i / line.length));
    c.strokeStyle = color; c.lineCap = 'round';
    c.stroke();
  }
}
function leaf(c, x, y, s, a, fold, fill, line = 1.2) {
  c.save();
  c.translate(x, y); c.rotate(a); c.scale(s, s * fold);
  c.beginPath();
  c.moveTo(-1, 0);
  c.quadraticCurveTo(-0.5, -0.75, 0.15, -0.5); c.lineTo(0.35, -0.62); c.quadraticCurveTo(0.7, -0.2, 1.15, 0.05);
  c.quadraticCurveTo(0.6, 0.35, 0.3, 0.62); c.lineTo(0.1, 0.45); c.quadraticCurveTo(-0.5, 0.6, -1, 0);
  c.fillStyle = fill; c.fill();
  c.restore();
  if (line) {
    c.save();
    c.translate(x, y); c.rotate(a);
    c.beginPath();
    c.moveTo(-s, 0); c.quadraticCurveTo(-s * 0.5, -s * 0.75 * fold, s * 0.15, -s * 0.5 * fold);
    c.lineTo(s * 0.35, -s * 0.62 * fold); c.quadraticCurveTo(s * 0.7, -s * 0.2 * fold, s * 1.15, s * 0.05 * fold);
    c.quadraticCurveTo(s * 0.6, s * 0.35 * fold, s * 0.3, s * 0.62 * fold); c.lineTo(s * 0.1, s * 0.45 * fold);
    c.quadraticCurveTo(-s * 0.5, s * 0.6 * fold, -s, 0);
    c.moveTo(-s * 1.4, s * 0.1); c.lineTo(s * 0.8, 0);
    c.strokeStyle = '#120f14'; c.lineWidth = line; c.stroke();
    c.restore();
  }
}
function litter(c, r, w, y0, y1, n, big = 13) {
  c.fillStyle = grad(c, 0, y0, 0, y1, [[0, '#4a5468'], [0.12, '#343441'], [0.5, '#262329'], [1, '#141217']]);
  c.fillRect(0, y0, w, y1 - y0);
  for (let i = 0; i < n; i++) {
    const d = (i / n) ** 1.25, y = lerp(y0 + 4, y1 + 10, d);
    const s = lerp(1.6, big, d) * r.range(0.6, 1.3);
    c.globalAlpha = lerp(0.35, 1, Math.min(1, d * 3));
    leaf(c, r.range(-20, w + 20), y, s, r.range(-0.7, 0.7) + (r() < 0.5 ? Math.PI : 0), r.range(0.25, 0.8), r.pick(LEAVES), s > 4 ? 1.1 : 0);
  }
  c.globalAlpha = 1;
  c.fillStyle = grad(c, 0, y0, 0, y1, [[0, 'rgba(110,145,190,.34)'], [0.3, 'rgba(60,80,120,.12)'], [1, 'rgba(8,7,12,.5)']]);
  c.fillRect(0, y0, w, y1 - y0);
}
function mist(c, w, y0, y1, a) {
  const m = (y0 + y1) / 2;
  c.fillStyle = grad(c, 0, y0, 0, y1, [[0, 'rgba(122,158,200,0)'], [0.55, `rgba(122,158,200,${a})`], [1, 'rgba(122,158,200,0)']]);
  c.fillRect(0, y0, w, y1 - y0);
  return m;
}

const SETS = {};
function buildForest(k) {
  boil.frame = 0;
  const w = 2400, r = rng(11);
  const spread = (n, f) => {
    for (let i = 0; i < n; i++) f((i + r.range(0.1, 0.9)) / n * w);
  };
  SETS.far = layer(1700, H, k, c => {
    c.fillStyle = grad(c, 0, 0, 0, 470, [[0, NIGHT[0]], [0.35, NIGHT[1]], [0.75, NIGHT[2]], [1, NIGHT[3]]]);
    c.fillRect(0, 0, 1700, H);
    spread(95, x => birch(c, r, x, r.range(405, 425), r.range(5, 11), { lit: '#3d587c', shade: '#2f4767', dark: '#2a405f' }));
    mist(c, 1700, 180, 470, 0.45);
    spread(52, x => birch(c, r, x, r.range(425, 445), r.range(11, 19), { lit: '#5e7a9d', shade: '#3b5475', dark: '#33496a', mark: '#2b3f5c', twigs: 1, twig: '#33496a' }));
    mist(c, 1700, 230, 520, 0.5);
    c.fillStyle = grad(c, 0, 0, 0, 300, [[0, 'rgba(8,14,28,.6)'], [1, 'rgba(8,14,28,0)']]);
    c.fillRect(0, 0, 1700, 300);
  });
  SETS.mid = layer(w, H, k, c => {
    c.save();
    litter(c, r, w, 440, H, 5200);
    c.restore();
    c.fillStyle = grad(c, 0, 405, 0, 500, [[0, 'rgba(122,158,200,0)'], [0.4, 'rgba(122,158,200,.55)'], [1, 'rgba(122,158,200,0)']]);
    c.fillRect(0, 405, w, 95);
    spread(26, x => birch(c, r, x, r.range(456, 486), r.range(20, 32), { lit: '#94a9c1', shade: '#5b7391', dark: '#465d7b', mark: '#1e2a40', twigs: 2, twig: '#3c5170', ink: 1.6 }));
    mist(c, w, 330, 540, 0.42);
    c.fillStyle = grad(c, 0, 0, 0, 260, [[0, 'rgba(8,14,28,.55)'], [1, 'rgba(8,14,28,0)']]);
    c.globalCompositeOperation = 'source-atop';
    c.fillRect(0, 0, w, 260);
  });
  // Gros troncs à part : les lettres cousues se glissent derrière eux.
  SETS.front = layer(w, H, k, c => {
    spread(10, x => birch(c, r, x, r.range(505, 530), r.range(42, 58), { lit: '#c3cdd8', shade: '#7c8fa8', dark: '#586b86', mark: '#141a29', twigs: 3, twig: '#46597a', ink: 2.4, detail: 1 }));
    c.fillStyle = grad(c, 0, 0, 0, 260, [[0, 'rgba(8,14,28,.55)'], [1, 'rgba(8,14,28,0)']]);
    c.globalCompositeOperation = 'source-atop';
    c.fillRect(0, 0, w, 260);
  });
  SETS.near = layer(w, H, k, c => {
    [190, 1080, 1890].forEach(x => birch(c, r, x, 742, r.range(100, 122), { lit: '#aeb9c8', shade: '#5a6a83', dark: '#36445c', mark: '#0d111c', ink: 4, detail: 1 }));
    c.globalCompositeOperation = 'source-atop';
    c.fillStyle = 'rgba(10,16,32,.42)';
    c.fillRect(0, 0, w, H);
    c.globalCompositeOperation = 'source-over';
    for (let i = 0; i < 15; i++) {
      const gx = r.range(0, w);
      for (let j = 0; j < 7; j++) {
        const a = r.range(-0.6, 0.6), h = r.range(40, 120);
        ink(c, [[gx + j * 6, H + 5], [gx + j * 6 + a * h * 0.4, H - h * 0.6], [gx + j * 6 + a * h, H - h]], 4, { color: '#0c0c12', wobble: 0 });
      }
    }
  });
  // Arrière-plan flou pour les gros plans, et version filée pour l'action.
  const flat = layer(W, H, k * 0.5, c => { put(c, SETS.far, -200, 0); put(c, SETS.mid, -500, 0); put(c, SETS.front, -500, 0); });
  SETS.soft = layer(W, H, k * 0.5, c => {
    const n = 14;
    for (let i = 0; i < n; i++) {
      c.globalAlpha = 1 / (i + 1);
      put(c, flat, Math.cos(i * 2.4) * Math.sqrt(i) * 1.7, Math.sin(i * 2.4) * Math.sqrt(i) * 1.7);
    }
  });
  SETS.rush = layer(W, H, k * 0.5, c => {
    for (let i = 0; i < 90; i++) {
      c.globalAlpha = 1 / (i + 1);
      put(c, flat, ((i * 37) % 90 - 45) * 2.6 - 130, 0, 1.2);
    }
    c.globalAlpha = 1;
  });
  SETS.bark = layer(660, 900, k, c => {
    const g = rng(5);
    c.fillStyle = grad(c, 0, 0, 660, 0, [[0, '#74859c'], [0.12, '#b4c0cd'], [0.55, '#a7b4c3'], [1, '#5c6e88']]);
    c.fillRect(0, 0, 660, 900);
    for (let i = 0; i < 420; i++) {
      const x = g.range(-20, 660), y = g.range(0, 900), l = g.range(10, 70);
      ink(c, [[x, y], [x + l * 0.5, y + g.range(-4, 4)], [x + l, y + g.range(-3, 3)]], g.range(1, 4), { color: g.pick(['#31405a', '#52637d', '#8696aa', '#dce3ea']), wobble: 0 });
    }
    [[628, 170, 58], [640, 560, 70], [560, 860, 70], [90, 850, 52]].forEach(([x, y, s]) => {
      blob(c, [[x - s * 1.5, y + s * 0.2, 1], [x - s * 0.4, y - s * 0.4], [x + s * 1.4, y, 1], [x + s * 0.3, y + s * 0.55]], '#1a2133', 0);
      for (let j = 0; j < 6; j++) ink(c, [[x - s * 1.8, y + s * (0.1 - j * 0.12)], [x, y - s * (0.5 + j * 0.13)], [x + s * 1.7, y - j * s * 0.1]], 3, { color: '#28324a', wobble: 0 });
    });
    const e = [];
    for (let y = -10; y <= 910; y += 16) e.push([3 + noise(y * 0.05, 4) * 4, y]);
    inkLine(c, e, 8);
  });
  // Vue du ciel : la clairière.
  SETS.above = layer(1500, 1500, k * 0.9, c => {
    const g = rng(21);
    c.fillStyle = glow(c, 750, 750, 60, 900, [[0, '#8ba6cb'], [0.5, '#6382ab'], [1, '#2c4364']]);
    c.fillRect(0, 0, 1500, 1500);
    c.save();
    c.translate(750, 750); c.rotate(0.24);
    for (let i = 0; i < 2600; i++) {
      const y = (g() + g() + g() - 1.5) * 82;
      c.globalAlpha = 0.3;
      leaf(c, g.range(-900, 900), y, g.range(4, 15), g() * TAU, 0.7, g.pick(['#3b3a45', '#4a4650', '#32323e']), 0);
    }
    c.restore();
    radial(c, g, 750, 750, 46, 215, 1150, { lit: '#d5dfea', dark: '#8197b3', mark: '#2e3e58' });
    c.fillStyle = glow(c, 750, 750, 250, 1000, [[0, 'rgba(10,18,36,0)'], [1, 'rgba(10,18,36,.75)']]);
    c.fillRect(0, 0, 1500, 1500);
  });
  // Contre-plongée : la lune entre les cimes.
  const moonSky = (c, mx, my, mr, n, g, cx, cy) => {
    c.fillStyle = glow(c, mx, my, mr * 0.6, 1000, [[0, '#7f9cc9'], [0.22, '#3e5a88'], [0.6, '#182844'], [1, '#0a1222']]);
    c.fillRect(0, 0, W, H);
    c.fillStyle = '#f3f6f7';
    c.beginPath(); c.arc(mx, my, mr, 0, TAU); c.fill();
    c.save(); c.clip();
    for (let i = 0; i < 26; i++) {
      const a = g() * TAU, d = Math.sqrt(g()) * mr, s = g.range(0.08, 0.3) * mr;
      c.fillStyle = glow(c, mx + Math.cos(a) * d, my + Math.sin(a) * d, 0, s, [[0, 'rgba(168,186,208,.42)'], [1, 'rgba(182,198,216,0)']]);
      c.fillRect(mx - mr, my - mr, mr * 2, mr * 2);
    }
    c.restore();
    c.fillStyle = glow(c, mx, my, mr, mr * 1.7, [[0, 'rgba(196,216,250,0)'], [0.01, 'rgba(196,216,250,.55)'], [1, 'rgba(120,160,230,0)']]);
    c.fillRect(0, 0, W, H);
    radial(c, g, cx, cy, n, mr * 1.12, 1100, { lit: '#8fa5c2', dark: '#2c4060', mark: '#131d30', dense: 1 });
    c.fillStyle = glow(c, mx, my, mr * 1.1, 900, [[0, 'rgba(8,13,26,0)'], [1, 'rgba(8,13,26,.7)']]);
    c.fillRect(0, 0, W, H);
  };
  SETS.moonLow = layer(W, H, k, c => moonSky(c, 640, 205, 200, 34, rng(8), 640, 60));
  SETS.moonUp = layer(W, H, k, c => moonSky(c, 640, 360, 232, 46, rng(33), 640, 360));
  SETS.grain = layer(640, 360, 1, c => {
    const im = c.createImageData(640, 360), g = rng(2);
    for (let i = 0; i < im.data.length; i += 4) {
      const v = g() * 255;
      im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 26;
    }
    c.putImageData(im, 0, 0);
  });
}
// Bouleaux en étoile autour d'un point de fuite.
function radial(c, r, cx, cy, n, rIn, rOut, o) {
  const order = [];
  for (let i = 0; i < n; i++) order.push({ a: (i + r.range(-0.4, 0.4)) / n * TAU, k: r.range(1, 1.55) });
  order.sort((p, q) => q.k - p.k).forEach(({ a, k }) => {
    c.save();
    c.translate(cx, cy); c.rotate(a);
    const a0 = rIn * k, w0 = r.range(2, 4), w1 = r.range(24, 44), bend = r.range(-30, 30);
    const at = u => [lerp(a0, rOut, u), bend * Math.sin(u * 2.4)];
    for (let i = 0; i < (o.dense ? 6 : 3); i++) {
      const [x, y] = at(r.range(0, 0.3));
      twig(c, r, x, y, Math.PI + r.range(-0.75, 0.75), r.range(50, 125), 3.2, o.dense ? '#22334f' : '#a9bbd0', 2);
    }
    const up = [], dn = [];
    for (let i = 0; i <= 24; i++) {
      const [x, y] = at(i / 24), w = lerp(w0, w1, i / 24) / 2;
      up.push([x, y - w]); dn.push([x, y + w]);
    }
    trace(c, up.concat(dn.reverse()));
    c.fillStyle = grad(c, 0, -14, 0, 14, [[0, o.lit], [1, o.dark]]);
    c.fill();
    c.save(); c.clip();
    for (let u = 0.02; u < 1; u += r.range(0.006, 0.03)) {
      const [x, y] = at(u), w = lerp(w0, w1, u);
      const s = r() < 0.5 ? -0.5 : 0.5;
      ink(c, [[x, y + s * w * 1.1], [x + r.range(-3, 3), y + s * w * r.range(-0.4, 0.5)]], w * r.range(0.08, 0.22), { color: o.mark, wobble: 0 });
    }
    c.restore();
    inkLine(c, up, 1.6, { color: o.mark });
    c.restore();
  });
}
function forest(c, x, { near = true, y = 0, between } = {}) {
  put(c, SETS.far, -60 - x * 0.18, y * 0.3);
  put(c, SETS.mid, -80 - x * 0.62, y);
  if (between) between();
  put(c, SETS.front, -80 - x * 0.62, y);
  if (near) put(c, SETS.near, -x * 1.25 - 40, y * 1.4);
}
// Feuilles en vol, calculées depuis le temps seul.
function flurry(c, t, n, seed, { vx = -120, vy = 30, size = 10, burst = 0, cx = 640, cy = 560, dark = 0 } = {}) {
  const r = rng(seed);
  for (let i = 0; i < n; i++) {
    const s = size * r.range(0.5, 1.5), a0 = r() * TAU, sp = r.range(-5, 5), z = r.range(0.6, 1.5), ph = r() * 9;
    let x, y;
    if (burst) {
      const a = r.range(-Math.PI * 0.95, -Math.PI * 0.05), v = burst * r.range(0.3, 1.1);
      x = cx + r.range(-60, 60) + Math.cos(a) * v * (1 - Math.exp(-t * 2.2));
      y = cy + Math.sin(a) * v * (1 - Math.exp(-t * 2.6)) + 190 * t * t * r.range(0.5, 1.2) + Math.sin(t * 5 + ph) * 8;
    } else {
      x = ((r() * 1600 + vx * z * t) % 1600 + 1600) % 1600 - 160;
      y = ((r() * 900 + vy * z * t + Math.sin(t * 2.2 + ph) * 34) % 900 + 900) % 900 - 90;
    }
    leaf(c, x, y, s, a0 + sp * t, 0.25 + 0.6 * Math.abs(Math.sin(t * 3 + ph)), dark ? '#0f1118' : r.pick(['#4a3d40', '#5d4c4b', '#37313a', '#6a5650']), 1.4);
  }
}
