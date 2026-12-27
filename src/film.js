// Montage. Un temps = 0,6 s (100 bpm) ; chaque coupe tombe sur un temps.
const BEAT = 0.6, FILM_LENGTH = 34.8;
const at = (c, x, y, k, fn, rot = 0) => { c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); fn(); c.restore(); };
// Caméra : zoom autour d'un point, avec secousse.
function camera(c, { x = 640, y = 360, zoom = 1, rot = 0, shake = 0, t = 0 }, fn) {
  c.save();
  const f = Math.floor(t * 24);
  c.translate(640 + (hash(f, 1) - 0.5) * shake, 360 + (hash(f, 2) - 0.5) * shake);
  c.rotate(rot + (hash(f, 3) - 0.5) * shake * 0.0008);
  c.scale(zoom, zoom);
  c.translate(-x, -y);
  fn();
  c.restore();
}
const fade = (c, a, color = '#000') => { if (a > 0) { c.save(); c.globalAlpha = clamp(a); c.fillStyle = color; c.fillRect(-W, -H, W * 3, H * 3); c.restore(); } };
const hit = (t, when, len = 0.5) => (t < when ? 0 : (1 - prog(t, when, when + len)) ** 2);
const fog = (c, t, a = 0.3, y = 420) => {
  for (let i = 0; i < 3; i++) {
    const x = ((i * 620 + t * (22 + i * 14)) % 1900) - 300;
    c.fillStyle = glow(c, 0, 0, 0, 1, [[0, `rgba(150,182,220,${a})`], [1, 'rgba(150,182,220,0)']]);
    c.save(); c.translate(x, y + i * 34); c.scale(460, 74); c.fillRect(-1, -1, 2, 2); c.restore();
  }
};
let stage; // calque de travail pour les silhouettes
function silhouette(c, color, fn) {
  const m = c.getTransform();
  stage = stage || document.createElement('canvas');
  if (stage.width !== c.canvas.width || stage.height !== c.canvas.height) { stage.width = c.canvas.width; stage.height = c.canvas.height; }
  const s = stage.getContext('2d');
  s.setTransform(1, 0, 0, 1, 0, 0);
  s.clearRect(0, 0, stage.width, stage.height);
  s.setTransform(m);
  fn(s);
  s.setTransform(1, 0, 0, 1, 0, 0);
  s.globalCompositeOperation = 'source-in';
  s.fillStyle = color; s.fillRect(0, 0, stage.width, stage.height);
  s.globalCompositeOperation = 'source-over';
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(stage, 0, 0); c.restore();
}
function rays(c, x, y, n, r0, color, seed) {
  c.fillStyle = color;
  for (let i = 0; i < n; i++) {
    const a = (i + hash(i, seed)) / n * TAU, w = 0.008 + 0.03 * hash(i, seed + 1), r = r0 * (0.8 + 0.9 * hash(i, seed + 2));
    c.beginPath();
    c.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r);
    c.lineTo(x + Math.cos(a - w) * 1500, y + Math.sin(a - w) * 1500);
    c.lineTo(x + Math.cos(a + w) * 1500, y + Math.sin(a + w) * 1500);
    c.fill();
  }
}

const SHOTS = [
  // 1. La promenade
  { from: 0, to: 5.4, draw(c, u, p) {
    camera(c, { zoom: 1.03 + u * 0.008, y: 366 }, () => {
      forest(c, u * 175, { near: false, between() {
        stitched(c, 'PROMENONS-NOUS', 640, 104, 80, { pop: prog(u, 0.5, 2.1) });
        stitched(c, 'DANS LES BOIS', 640, 214, 80, { pop: prog(u, 2.3, 3.9) });
      } });
      fog(c, u, 0.32, 470);
      c.fillStyle = 'rgba(5,4,8,.45)';
      const x = lerp(360, 760, u / 5.4);
      c.beginPath(); c.ellipse(x, 650, 92, 12, 0, 0, TAU); c.fill();
      at(c, x, 646, 1.24, () => redSide(c, p * Math.PI / BEAT));
      flurry(c, p, 16, 4, { size: 9 });
      put(c, SETS.near, -u * 520 + 60, 0);
    });
    fade(c, 1 - prog(u, 0, 0.7));
  } },
  // 2. Les pattes
  { from: 5.4, to: 7.8, draw(c, u, p) {
    const d1 = easeIn(prog(u, 0.05, 0.3)), d2 = easeIn(prog(u, 0.65, 0.9));
    camera(c, { zoom: 1.12 - u * 0.02, y: 380, t: u, shake: 46 * hit(u, 0.3) + 60 * hit(u, 0.9) }, () => {
      forest(c, 700, { near: false });
      fog(c, u + 4, 0.35, 480);
      at(c, 640, 560, 0.62, () => redSide(c, 0, { still: 1 }));
      if (u > 0.05) at(c, 236, 640 - 800 * (1 - d1), 1.02, () => wolfLeg(c, 1));
      if (u > 0.65) at(c, 1050, 648 - 800 * (1 - d2), 1.02, () => wolfLeg(c, -1));
      if (p > 0.3) flurry(c, p - 0.3, 46, 9, { burst: 420, cx: 236, cy: 640, size: 15 });
      if (p > 0.9) flurry(c, p - 0.9, 52, 19, { burst: 460, cx: 1050, cy: 645, size: 16 });
    });
  } },
  // 3. Le loup grave l'écorce, puis corrige la chanson
  { from: 7.8, to: 13.2, draw(c, u, p) {
    const s1 = u > 3.55, s2 = u > 4.15;
    camera(c, { zoom: 1.02 + u * 0.012, x: 640, y: 360, t: u, shake: 26 * hit(u, 3.55, 0.3) + 30 * hit(u, 4.15, 0.35) }, () => {
      c.save(); c.translate(-u * 6, 0); put(c, SETS.soft, -20, -20, 1.08); c.restore();
      at(c, lerp(-620, -62, easeOut(prog(u, 0, 0.5))), Math.sin(p * 2.2) * 5, 1, () => wolfHead(c, {
        grin: smooth(prog(p, 1.2, 4.3)) * 0.95 + 0.05, open: lerp(0.55, 0.28, prog(p, 2, 4)) + (s2 ? 0.25 : 0), brow: 1, pupil: [6, 1],
      }));
      put(c, SETS.bark, 694, -60);
      const w = (a, b) => prog(u, a, b);
      carved(c, 'PENDANT', 738, 62, 76, { show: w(0.45, 1.35) });
      carved(c, 'QUE LE', 738, 184, 76, { show: w(1.35, 1.95) });
      carved(c, 'LOUP', 738, 306, 88, { show: w(1.95, 2.55) });
      const dead = '#6b5a4c';
      carved(c, "N'", 738, 444, 84, { show: w(2.55, 2.75), color: s1 ? dead : undefined });
      carved(c, 'Y EST', 850, 444, 84, { show: w(2.75, 3.1), color: s2 ? '#ff5a24' : undefined });
      carved(c, 'PAS', 738, 578, 84, { show: w(3.1, 3.4), color: s2 ? dead : undefined });
      const slash = (x, y, len, k) => {
        for (let i = 0; i < 3; i++) {
          const a = [x + i * 26, y + i * 10], b = [x + len + i * 26, y + 116 - i * 14], e = [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
          ink(c, [a, [(a[0] + e[0]) / 2 + 6, (a[1] + e[1]) / 2 - 8], e], 21, { color: '#0d0b10', wobble: 0.3 });
          ink(c, [a, [(a[0] + e[0]) / 2 + 9, (a[1] + e[1]) / 2 - 11], e], 5, { color: '#e9eef4', wobble: 0.3 });
        }
      };
      if (s1) { slash(712, 434, 90, prog(u, 3.55, 3.68)); if (u < 3.8) spark(c, 780, 490, 120, 5); }
      if (s2) { slash(722, 566, 210, prog(u, 4.15, 4.3)); if (u < 4.4) spark(c, 860, 620, 160, 9); }
    });
  } },
  // 4. Vue du ciel
  { from: 13.2, to: 15, draw(c, u, p) {
    const z = lerp(1.75, 1.0, easeOut(prog(u, 0, 1.8)));
    camera(c, { x: 750, y: 750, zoom: z, rot: -0.12 + u * 0.06 }, () => {
      put(c, SETS.above);
      c.save();
      c.globalAlpha = 0.72;
      c.translate(750, 750); c.rotate(-0.95);
      c.translate(0, lerp(-760, -150, smooth(prog(p, 0.1, 1.4))));
      const claw = s => [[s * 120, 60], [s * 190, 130], [s * 150, 250], [s * 122, 330, 1], [s * 118, 262], [s * 88, 322, 1], [s * 92, 252], [s * 56, 296, 1], [s * 78, 226], [s * 122, 140], [s * 70, 90]];
      blob(c, [[-60, -500], [-130, -200], ...claw(-1), [-52, 118], [-62, 190, 1], [-24, 158], [0, 164], [24, 158], [62, 190, 1], [52, 118], ...claw(1).reverse(), [130, -200], [60, -500]], '#0a0e1a', 0.8);
      c.restore();
      at(c, 750, 750, 1, () => {
        form(c, [[-13, -4], [-6, -13], [6, -12], [14, -2], [9, 11], [-4, 14], [-12, 8]], { fill: '#c4281c', line: 2.4, shade: g => blob(g, [[2, -14], [18, -6], [14, 14], [-2, 16], [4, 0]], RED_D) });
      });
    });
  } },
  // 5. Elle ouvre les yeux, et grandit
  { from: 15, to: 18, draw(c, u, p) {
    const g = easeIn(prog(p, 1.75, 2.95));
    camera(c, { zoom: 1 + u * 0.035, y: 380, t: u, shake: 6 * prog(u, 1.7, 2) + 40 * g }, () => {
      forest(c, 420, { near: false });
      fog(c, u + 8, 0.35, 470);
      fade(c, 0.34, '#070a16');
      const k = lerp(1.05, 5.4, g);
      c.fillStyle = 'rgba(4,3,8,.6)';
      c.beginPath(); c.ellipse(640, 636, 90 * k, 13 * k, 0, 0, TAU); c.fill();
      if (g > 0) flurry(c, p - 1.75, 70, 41, { burst: 640, cx: 640, cy: 630, size: 14 });
      at(c, 640, 632 + g * 420, k, () => redFront(c, { eyes: smooth(prog(p, 1.05, 1.3)), puff: g * 1.2, sway: Math.sin(p * 4) * 3 }));
    });
    // le loup, de dos : ses oreilles tombent
    const e = smooth(prog(p, 1.9, 2.7));
    const ear = s => [[s * 118, 560], [s * (128 + e * 40), 470 + e * 40], [s * (150 + e * 118), 366 + e * 176, 1], [s * (196 + e * 34), 480 + e * 58], [s * 214, 590]];
    c.save(); c.translate(640 + Math.sin(p * 2) * 3, 34 + e * 26);
    form(c, [...fur([[-560, 780], [-420, 706], [-300, 660], [-214, 590]], { gap: 26, len: 24, lean: -14, seed: 2 }), ...curve(ear(-1).reverse(), false), ...fur([[-118, 560], [0, 540], [118, 560]], { gap: 20, len: 16, lean: 0, seed: 5 }), ...curve(ear(1), false), ...fur([[214, 590], [300, 660], [420, 706], [560, 780]], { gap: 26, len: 24, lean: 14, seed: 7 })], { raw: 1, fill: '#0c0b11', line: 5, color: '#33415f' });
    c.restore();
  } },
  // 6. Contre-plongée
  { from: 18, to: 20.4, draw(c, u, p) {
    camera(c, { zoom: 1.16 - easeOut(prog(u, 0, 0.5)) * 0.16 + u * 0.02, y: 350, t: u, shake: 50 * hit(u, 0, 0.6) + 14 * hit(u, 1.2, 0.3) }, () => {
      put(c, SETS.moonLow, -26, -14, 1.04);
      flurry(c, p, 26, 61, { vx: 330, vy: 60, size: 10, dark: 1 });
      colossus(c, p, { eyes: 1 + 0.5 * hit(u, 1.2) });
      flurry(c, p, 9, 65, { vx: 620, vy: 120, size: 17 });
    });
    fade(c, hit(u, 0, 0.25), '#fff');
  } },
  // 7. Le sourire
  { from: 20.4, to: 22.2, draw(c, u, p) {
    const w = u < 0.9 ? 'TU VEUX' : 'MANGER';
    const b = u < 0.9 ? 0 : 0.9;
    camera(c, { zoom: 1 + u * 0.05 + (b ? 0.08 : 0), y: 360, t: u, shake: 16 * hit(u, b, 0.25) }, () => {
      put(c, SETS.moonLow, -260, -90, 1.4);
      flurry(c, p, 14, 71, { vx: 260, vy: 50, size: 11, dark: 1 });
      at(c, 640, 388, 1.03, () => bust(c, { word: w, sway: Math.sin(p * 4) * 7 }));
    });
  } },
  // 8. Dans l'œil du loup
  { from: 22.2, to: 24, draw(c, u, p) {
    const small = easeOut(prog(u, 0.9, 1.15)), wide = lerp(0.8, 1.1, small);
    camera(c, { zoom: 1.02 + u * 0.03, t: u, shake: 3 + 9 * small * (1 - prog(u, 1.2, 1.8)) }, () => {
      c.fillStyle = '#17161c'; c.fillRect(-60, -60, W + 120, H + 120);
      const r = rng(90);
      for (let i = 0; i < 150; i++) {
        const a = r() * TAU, d = r.range(1.08, 1.9), l = r.range(0.06, 0.22);
        const q = k => [640 + Math.cos(a) * 480 * k, 360 + Math.sin(a) * 285 * wide * k + Math.cos(a) * 20];
        ink(c, [q(d), q(d + l * 0.5), q(d + l)], r.range(3, 8), { color: r() < 0.6 ? '#09080c' : '#2b2a33' });
      }
      const lid = [[142, 384, 1], [250, 236 - 40 * small], [440, 118 - 58 * small], [680, 84 - 50 * small], [900, 168 - 40 * small], [1040, 260], [1140, 396, 1], [1010, 530 + 12 * small], [820, 618 + 24 * small], [600, 640 + 26 * small], [360, 570 + 20 * small]];
      form(c, lid, {
        fill: GOLD, line: 22,
        shade: g => {
          g.fillStyle = glow(g, 640, 340, 60, 620, [[0, '#ffdc6e'], [0.55, '#e8ae35'], [1, '#a06a14']]);
          g.fillRect(0, 0, W, H);
          at(g, 640, 352, 1.02, () => bust(g, { word: u < 0.9 ? 'MANGER' : 'QUI\u2009?', gold: 1 }));
          g.fillStyle = 'rgba(255,214,100,.2)'; g.fillRect(0, 0, W, H);
          g.fillStyle = grad(g, 0, 70, 0, 250, [[0, 'rgba(50,25,0,.6)'], [1, 'rgba(50,25,0,0)']]); g.fillRect(0, 0, W, 260);
          blob(g, [[300, 250], [400, 180], [450, 190], [380, 270], [330, 320]], 'rgba(255,250,220,.55)');
        },
      });
      const rad = lerp(74 + Math.sin(p * 9) * 3, 13, small) + hash(boil.frame) * 1.5;
      c.fillStyle = '#060406'; c.beginPath(); c.arc(640, 330, rad, 0, TAU); c.fill();
    });
  } },
  // 9. PAF !
  { from: 24, to: 25.2, draw(c, u, p) {
    const scene = (g, x) => {
      at(g, -40 + (u > 0.3 ? -40 : 0), 20, 1, () => wolfHead(g, { grin: -1, open: 1, brow: 0, ears: 0.8, pupil: [10, 0], jaw: u > 0.3 ? 50 : 0 }));
      g.save(); g.translate(x, 380); g.rotate(Math.PI / 2 + 0.06); g.scale(3.1, 3.1);
      form(g, [[-74, -420], [70, -420], [64, -170], [-66, -170]], { fill: RED, line: 3, shade: k => blob(k, [[10, -430], [90, -430], [90, -160], [20, -160]], RED_D) });
      fist(g); g.restore();
    };
    const f = Math.floor((u - 0.3) * 24);
    if (u < 0.3) {
      camera(c, { zoom: 1.05, t: u, shake: 10 }, () => {
        put(c, SETS.rush);
        c.save(); c.globalAlpha = 0.5; rays(c, 700, 380, 40, 620, '#dfe9f5', boil.frame); c.restore();
        scene(c, lerp(1560, 905, prog(u, 0.02, 0.3) ** 1.7));
      });
    } else if (f < 6) {
      const [bg, fg] = [['#fff', '#0a0709'], ['#0a0709', '#d3261a'], ['#d3261a', '#0a0709'], ['#0a0709', '#fff'], ['#fff', '#d3261a'], ['#d3261a', '#0a0709']][f];
      c.fillStyle = bg; c.fillRect(0, 0, W, H);
      rays(c, 760, 380, 46, 330, fg, f);
      const blow = g => camera(g, { zoom: 1.02 + f * 0.05, x: 660, t: u, shake: 40 }, () => scene(g, 850 - f * 7));
      if (f < 2) blow(c); else silhouette(c, fg, blow);
    } else {
      const v = u - 0.55;
      camera(c, { zoom: 1 + v * 0.06, t: u, shake: 40 * hit(v, 0, 0.5) }, () => {
        c.fillStyle = '#120a10'; c.fillRect(-90, -90, W + 180, H + 180);
        rays(c, 640, 360, 54, 250, '#5d110e', 3 + Math.floor(v * 12));
        const star = (k, seed) => { const out = []; for (let i = 0; i < 28; i++) { const a = i / 28 * TAU, d = (i % 2 ? 0.66 : 1.02 + 0.3 * hash(i, seed)) * k; out.push([640 + Math.cos(a) * 480 * d, 360 + Math.sin(a) * 280 * d, 1]); } return out; };
        const k = backOut(prog(v, 0, 0.18));
        form(c, star(k * 1.08, 2), { fill: '#f2bd3a', line: 9 });
        form(c, star(k * 0.86, 2), { fill: '#fbf3df', line: 6 });
        stitched(c, 'PAF !', 640, 366, 230 * (0.7 + 0.3 * k), { pop: 1, tilt: -0.05 });
      });
    }
  } },
  // 10. Bon voyage
  { from: 25.2, to: 27.6, draw(c, u, p) {
    camera(c, { zoom: 1.12 - u * 0.03, rot: u * 0.05 - 0.05 }, () => {
      put(c, SETS.moonUp, -90, -52, 1.14);
      flurry(c, p, 22, 81, { vx: 40, vy: -150, size: 11, dark: 1 });
      const q = prog(p, 0, 1.5), k = 2.7 * (1 - q) ** 2.2 + 0.06, to = easeOut(q);
      if (q < 1) at(c, lerp(560, 1046, to), lerp(640, 132, to), k, () => wolfTumble(c, p * 9));
      if (u > 1.45 && u < 2.3) {
        const v = Math.sin(prog(u, 1.45, 2.3) * Math.PI);
        c.save(); c.globalCompositeOperation = 'lighter';
        c.fillStyle = glow(c, 1046, 132, 0, 190, [[0, `rgba(255,232,170,${0.75 * v})`], [1, 'rgba(255,200,90,0)']]);
        c.fillRect(840, -60, 412, 400); c.restore();
        at(c, 1046, 132, v * 1.25, () => blob(c, [[0, -110, 1], [9, -9], [110, 0, 1], [9, 9], [0, 110, 1], [-9, 9], [-110, 0, 1], [-9, -9]], '#fffbe8', 0), u * 0.8);
      }
    });
    fade(c, hit(u, 0, 0.2), '#fff');
  } },
  // 11. La promenade reprend
  { from: 27.6, to: 34.8, draw(c, u, p) {
    const st = p * Math.PI / BEAT, bob = -Math.abs(Math.sin(st)) * 15, nod = Math.sin(st * 2 - 0.8);
    camera(c, { zoom: 1.02 + u * 0.006, y: 362 }, () => {
      c.save(); c.translate(-u * 26 + 60, 0); put(c, SETS.soft, -110, -40, 1.24); c.restore();
      fog(c, u * 2, 0.3, 560);
      // guirlande
      const row = (text, y, x0, t0) => {
        const n = text.length, step = 76, drop = easeOut(prog(u, t0, t0 + 0.7));
        const rope = i => [x0 + (i - (n - 1) / 2) * step, y - 190 * (1 - drop) + 26 * (1 - ((i - (n - 1) / 2) / (n / 2)) ** 2) + Math.sin(p * 3 + i * 0.5) * 2.5];
        const line = []; for (let i = -1; i <= n; i++) line.push(rope(i));
        line.unshift([-40, y - 60 - 190 * (1 - drop)]); line.push([W + 40, y - 60 - 190 * (1 - drop)]);
        ink(c, line, 6, { taper: 0 }); ink(c, line, 3, { taper: 0, color: '#a47a45' });
        [...text].forEach((ch, i) => {
          if (ch === ' ') return;
          const [x, yy] = rope(i), odd = i % 2;
          at(c, x, yy, 1, () => {
            form(c, [[-34, 0, 1], [34, 0, 1], [32, 78, 1], [0, 62, 1], [-32, 78, 1]], { fill: odd ? '#e6d9c3' : RED, line: 3, wobble: 0.4, shade: g => blob(g, [[14, -4], [40, -4], [40, 90], [20, 90]], odd ? '#c0af94' : RED_D) });
            c.font = "46px 'Alfa Slab One'"; c.textAlign = 'center'; c.textBaseline = 'middle';
            c.fillStyle = odd ? '#8e1c14' : '#f4e6cf'; c.fillText(ch, 0, 33);
          }, Math.sin(p * 4 + i * 0.9) * 0.07);
        });
      };
      row('PROMENONS-NOUS', 26, 640, 0.3);
      row('DANS LES BOIS', 138, 640, 1.0);
      // monture
      c.save();
      c.translate(0, bob);
      at(c, 452, 270 + nod * 7, 0.8, () => wolfHead(c, { grin: -1, open: 0.95, brow: 0, ears: 0.62 + nod * 0.05, pupil: [-15 + (u > 3 ? 14 : 0), u > 3 ? 3 : -8] }), 0.05);
      at(c, 356, 520 + nod * 3, 0.98, () => redSide(c, 0, { still: 1, look: nod * 0.05 }));
      const hump = fur([[-60, 640], [30, 520], [150, 440], [300, 418], [430, 436], [520, 468]], { gap: 30, len: 20, lean: -12, seed: 14 });
      form(c, [...hump, ...curve([[520, 468], [590, 560], [610, 680], [600, 830]]), [-60, 830]], {
        raw: 1, fill: '#201f27', line: 6,
        shade: g => {
          blob(g, [[-90, 640], [120, 560], [330, 560], [480, 640], [560, 860], [-90, 860]], '#15141a');
          const r = rng(55);
          for (let i = 0; i < 44; i++) { const x = r.range(0, 500), y = r.range(480, 740); ink(g, [[x, y], [x - 16, y + 8], [x - 30, y + 20]], 3, { color: '#0d0c11' }); }
        },
      });
      // col et nœud rouge
      form(c, [[506, 404, 1], [574, 396, 1], [630, 480], [664, 600], [668, 850, 1], [572, 850, 1], [580, 640], [552, 500]], {
        fill: RED, line: 5.5,
        shade: g => {
          blob(g, [[560, 390], [720, 560], [700, 860], [636, 860], [632, 640], [600, 490]], RED_D);
          ink(g, [[530, 410], [578, 500], [604, 640]], 3); ink(g, [[606, 680], [612, 760], [606, 830]], 3);
        },
      });
      [-1, 1].forEach(s => form(c, [[624, 648, 1], [624 + s * 54, 598], [624 + s * 100, 616], [624 + s * 96, 684], [624 + s * 48, 696]], {
        fill: RED_L, line: 5.5,
        shade: g => { blob(g, [[624, 668], [624 + s * 100, 658], [624 + s * 100, 720], [624, 710]], RED_D); ink(g, [[624, 646], [624 + s * 40, 640], [624 + s * 66, 628]], 3); },
      }));
      form(c, [[604, 626], [644, 626], [648, 672], [600, 672]], { fill: RED, line: 5.5 });
      c.restore();
      flurry(c, p, 14, 91, { size: 11 });
    });
    // fermeture à l'iris sur ses yeux
    const k = smooth(prog(u, 5.1, 6.1));
    if (k > 0) {
      const R = lerp(980, 64, k) * (1 - easeIn(prog(u, 6.4, 6.75)));
      c.save(); c.fillStyle = '#050407'; c.beginPath(); c.rect(-10, -10, W + 20, H + 20);
      if (R > 0.5) c.arc(366, 300, R, 0, TAU, true);
      c.fill(); c.restore();
    }
    stitched(c, 'FIN', 640, 360, 150, { pop: prog(u, 6.0, 6.5) });
  } },
];

function drawFilm(c, time, scale) {
  const t = clamp(time, 0, FILM_LENGTH - 0.001);
  const p = Math.floor(t * 12 + 1e-6) / 12; // personnages animés « par deux »
  boil.frame = Math.floor(t * 8) % 97;
  const shot = SHOTS.find(s => t >= s.from && t < s.to) || SHOTS[SHOTS.length - 1];
  c.setTransform(scale, 0, 0, scale, 0, 0);
  c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
  c.save();
  shot.draw(c, t - shot.from, Math.max(0, p - shot.from));
  c.restore();
  c.setTransform(scale, 0, 0, scale, 0, 0);
  // étalonnage : nuit bleue, vignettage, grain
  c.save();
  c.globalCompositeOperation = 'soft-light';
  c.fillStyle = 'rgba(40,72,130,.3)'; c.fillRect(0, 0, W, H);
  c.globalCompositeOperation = 'source-over';
  c.fillStyle = glow(c, 640, 350, 380, 860, [[0, 'rgba(4,6,14,0)'], [1, 'rgba(4,6,14,.72)']]);
  c.fillRect(0, 0, W, H);
  c.globalCompositeOperation = 'overlay';
  const g = Math.floor(t * 12);
  c.translate(-hash(g, 5) * 200, -hash(g, 6) * 120);
  c.drawImage(SETS.grain.cv, 0, 0, 1480, 840);
  c.restore();
}
