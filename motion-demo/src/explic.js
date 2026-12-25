// Mise en scène partagée par les vidéos explicatives (« Citron. Clé. Nuage. », « Le premier domino », « Suivez la balle »).
// Les instants viennent de voix.js : M(ligne, mot) = moment où le mot est prononcé.
const T = VOIX.map(l => l.t), F = VOIX.map(l => l.t + l.dur), M = (i, k) => VOIX[i].mots[k][1];
const SONS = [], son = (t, type, o = {}) => SONS.push({ t: +t.toFixed(3), type, ...o });
const TON = { clair: '#7cffc9', vif: '#10a56d', sombre: '#07603f', blanc: '#eafff6', bijou: ['#ffe571', '#ffd21f', '#e0a800'], chapitre: ['#1b3a2f', '#0b1b15', 'rgba(190,255,228,.26)'], ...(window.TON || {}) };
const NB = '\u00a0', alea = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const fondu = (t, a, b, d = .25) => P(t, a, a + d) * (1 - P(t, b, b + d));
const teinte = (a, b, p) => `rgb(${a.map((x, i) => Math.round(mix(x, b[i], p)))})`;
const persp = (parent, d = 1900, y = 540) => { const p = el(parent, 'abs'); css(p, { width: W + 'px', height: H + 'px', perspective: d + 'px', perspectiveOrigin: `960px ${y}px` }); return p; };
const t3 = (x, y, z = 0, rx = 0, ry = 0, rz = 0, k = 1) => `translate3d(${x}px,${y}px,${z}px) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg) scale(${k})`;
const D3 = e => { e.style.transformStyle = 'preserve-3d'; return e; };

const BLOCS = [];                    // tous les textes, pour le contrôle des marges
/* ---------- texte : chaque mot arrive quand il est dit ---------- */
function bloc(parent, i, k, l, y, pas, taille, o = {}) {
  const b = el(parent, 'abs'); css(b, { width: W + 'px', height: H + 'px', color: o.c || 'inherit', transformOrigin: `${o.x === undefined ? CX : o.x + 300}px ${y + 100}px`, zIndex: o.z || 5 });
  const L1 = l.map((s, n) => texte(b, s, o.x ?? 0, y + n * pas, taille, o.x === undefined ? { width: W + 'px', textAlign: 'center' } : {})), m = mots(L1), quand = o.quand || m.map((_, n) => M(i, k + n));
  if (o.trait) { const e = m[m.length - 1]; e.style.position = 'relative'; b.tr = el(e, 'abs'); css(b.tr, { left: '.02em', top: 'auto', bottom: '-.14em', width: '100%', height: '.075em', borderRadius: '.05em', background: o.trait, transformOrigin: '0 50%' }); }
  const o2 = { b, m, l: l.join(' '), a: quand[0], pose(t, fin, d = .24, dy = -60) {
    if (!voir(b, t > quand[0] - .12 && t < fin + d)) return; const s = P(t, fin, fin + d);
    css(b, { opacity: 1 - s, filter: s ? `blur(${14 * s}px)` : 'none', transform: `translateY(${dy * inn(s)}px) scale(${1 + .014 * (t - quand[0])})` });
    m.forEach((e, n) => pousse(e, t, quand[n] - .07, { y: 34, d: .42, b: 18, s: .06 })); if (b.tr) b.tr.style.transform = `scaleX(${io3(P(t, quand[m.length - 1] + .12, quand[m.length - 1] + .55))})`; } }; BLOCS.push(o2); return o2;
}
/* ---------- raccord : la scène suivante s'ouvre comme une fenêtre ---------- */
function scene(cls) { const s = el(stage, 'scene ' + cls); s.bord = el(stage, 'abs'); suivis.push(s.bord); return s; }
function ouvre(S, t, t0, fin, r0, d = .52) {
  if (!voir(S, t > t0 && t < fin)) { S.bord.style.display = 'none'; return false; }
  const p = io3(P(t, t0, t0 + d)); S.style.opacity = P(t, t0, t0 + .13); if (p >= 1) { S.style.clipPath = 'none'; S.bord.style.display = 'none'; return true; }
  const w = mix(r0[2], W + 60, p), h = mix(r0[3], H + 60, p), x = mix(r0[0], CX, p) - w / 2, y = mix(r0[1], H / 2, p) - h / 2; S.bord.style.display = 'block'; px(S.bord, x, y, w, h);
  S.style.clipPath = `inset(${y}px ${W - x - w}px ${H - y - h}px ${x}px round ${mix(r0[4] ?? 40, 40, p)}px)`; return true;
}
/* ---------- décor ---------- */
function lames(S) { const l = [[-300, -620, 1700, -20], [420, -820, 1500, 16], [900, 160, 1900, -34], [-700, 330, 1500, 24], [1250, -560, 1300, 40]].map(([x, y, s, r]) => { const e = el(S, 'lame'); px(e, x, y, s, s * .8); e.r = r; return e; });
  return t => l.forEach((e, i) => e.style.transform = `translate(${26 * Math.sin(t * .35 + i * 1.7)}px,${20 * Math.cos(t * .3 + i)}px) rotate(${e.r + 5 * Math.sin(t * .22 + i)}deg)`); }
const FORMES = { bille: c => `<div style="width:100%;height:100%;border-radius:50%;background:radial-gradient(circle at 34% 28%,${TON.blanc},${TON.clair} 28%,${TON.vif} 70%,${TON.sombre})"></div>`, cube: c => `<div style="width:100%;height:100%;border-radius:26%;background:linear-gradient(145deg,${TON.bijou[0]},${TON.bijou[1]} 45%,${TON.bijou[2]})"></div>`,
  anneau: c => `<div style="width:100%;height:100%;border-radius:50%;border:5px solid ${c}"></div>`, mini: c => `<svg width="100%" height="100%" viewBox="0 0 100 66"><rect width="100" height="66" rx="13" fill="${c === '#fff' ? 'rgba(255,255,255,.14)' : '#fff'}"/><path d="M14 46C30 44 30 24 46 30S70 40 86 16" fill="none" stroke="${c === '#fff' ? TON.clair : TON.vif}" stroke-width="5" stroke-linecap="round"/></svg>`,
  eclat: c => `<svg width="100%" height="100%" viewBox="0 0 100 100"><path d="M50 0C54 34 66 46 100 50 66 54 54 66 50 100 46 66 34 54 0 50 34 46 46 34 50 0Z" fill="${c === '#fff' ? TON.clair : TON.vif}"/></svg>` };
function satellites(S, c, l) { const es = l.map(([f, x, y, s, z], i) => { const e = el(S, 'abs', FORMES[f](c)); px(e, x - s / 2, y - s / 2, s, f === 'mini' ? s * .66 : s); if (z > 1.3) e.style.filter = 'blur(5px)'; suivis.push(e); return e; });
  return (t, a, cam = 0) => es.forEach((e, i) => { const k = ressort(t, a + .07 * i, 1.4, 6); if (voir(e, k > .01)) e.style.transform = `translate(${cam * l[i][4] + 12 * Math.sin(t * .9 + i * 2)}px,${16 * Math.cos(t * .8 + i * 1.3)}px) rotate(${(i % 2 ? 1 : -1) * (8 + 9 * (t - a))}deg) scale(${k})`; }); }
/* ---------- objets 3D : 21 vues de -12,5° à +12,5°, fondues entre elles ---------- */
const PL = {}; const charge = (n, src) => new Promise((ok, ko) => { const i = PL[n] = new Image(); i.onload = ok; i.onerror = () => ko(new Error('image manquante : ' + src)); i.src = src; });
function objet(parent, nom, taille) { const c = el(parent, 'abs', '', 'canvas'); c.width = c.height = 640; px(c, -taille / 2, -taille / 2, taille, taille); const g = c.getContext('2d'); let vu = -9; suivis.push(c);
  c.tourne = a => { const f = borne((a + 12.5) / 1.25, 0, 19.999); if (Math.abs(f - vu) < .01) return; vu = f; const n = Math.floor(f), d = (i, o) => { g.globalAlpha = o; g.drawImage(PL[nom], (i % 7) * 640, Math.floor(i / 7) * 640, 640, 640, 0, 0, 640, 640); }; g.clearRect(0, 0, 640, 640); d(n, 1); if (f - n > .02) d(n + 1, f - n); }; return c; }
/* ---------- titre de chapitre : gros au centre, puis rangé en haut ---------- */
function chapitre(S, i, n, nom, sombre) { const e = el(S, 'pastille', (typeof n === 'number' ? `<span style="opacity:.55;margin-right:.32em">${n}</span>` : n) + nom); css(e, { left: '960px', top: '540px', height: '250px', padding: '0 110px', fontSize: '138px', zIndex: 8, ...(sombre ? { background: `linear-gradient(155deg,${TON.chapitre[0]},${TON.chapitre[1]})`, color: '#fff', border: `2px solid ${TON.chapitre[2]}` } : { background: '#fff', color: 'var(--encre)', boxShadow: '0 30px 80px rgba(12,60,42,.18)' }) }); suivis.push(e);
  return t => { const a = T[i] - .1, m = io3(P(t, T[i + 1] - .42, T[i + 1] + .08)), k = ressort(t, a, 1.5, 8) * mix(1 + .03 * (t - a), .33, m); css(e, { transform: `translate(-50%,-50%) translateY(${-452 * m}px) scale(${k})`, opacity: P(t, a, a + .08) }); return m; }; }
