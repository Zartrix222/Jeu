// Outils communs à tous les films : format, courbes, textes, mesure de vitesse pour le flou.
/* ---------- format : film.html = 1920×1080, film.html#vertical = 1080×1920 (TikTok) ----------
   En vertical, textes et boutons restent dans x < 960 et 180 < y < 1450 : l'interface de TikTok couvre le reste. */
const V = window.VERTICAL || location.hash === '#vertical', W = V ? 1080 : 1920, H = V ? 1920 : 1080, CX = W / 2;
const L = (h, v) => (V ? v : h);
document.documentElement.classList.toggle('v', V);

/* ---------- outils ---------- */
const borne = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const P = (t, a, b) => borne((t - a) / (b - a));
const mix = (a, b, p) => a + (b - a) * p;
const io = p => (p < .5 ? 8 * p ** 4 : 1 - 8 * (1 - p) ** 4);
const io3 = p => (p < .5 ? 4 * p ** 3 : 1 - 4 * (1 - p) ** 3);
const out = p => 1 - (1 - p) ** 4;
const out3 = p => 1 - (1 - p) ** 3;
const inn = p => p ** 3;
const ressort = (t, t0, f = 1.9, d = 8) => (t < t0 ? 0 : 1 - Math.exp(-d * (t - t0)) * Math.cos(2 * Math.PI * f * (t - t0)));
const stage = document.getElementById('stage');
const suivis = [];                                  // éléments dont on mesure la vitesse (flou)
function el(parent, cls = '', html = '', tag = 'div') {
  const e = document.createElement(tag); if (cls[0] === '#') e.id = cls.slice(1); else e.className = cls;
  e.innerHTML = html; parent.appendChild(e); return e;
}
const css = (e, o) => Object.assign(e.style, o);
const px = (e, x, y, w, h) => css(e, { left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px' });
const voir = (e, b) => { e.style.display = b ? 'block' : 'none'; return b; };
function texte(parent, str, x, y, size, o = {}) {   // une ligne découpée en mots
  const d = el(parent, 'txt'); css(d, { left: x + 'px', top: y + 'px', fontSize: size + 'px', ...o });
  d.mots = str.split(' ').map((m, i, a) => { const s = el(d, 'w', m + (i < a.length - 1 ? ' ' : ''), 'span'); suivis.push(s); return s; });
  return d;
}
function pousse(s, t, t0, o = {}) {                 // entrée d'un mot : montée + mise au point
  const p = out(P(t, t0, t0 + (o.d || .42))), q = 1 - p;
  css(s, { transform: `translate(${(o.x || 0) * q}px,${(o.y ?? 70) * q}px) rotate(${(o.r || 0) * q}deg) scale(${1 + (o.s || 0) * q})`,
    opacity: borne(p * 1.6), filter: q > .02 ? `blur(${(o.b ?? 16) * q}px)` : 'none' });
}
const mots = l => l.flatMap(t => t.mots);
const lignes = (parent, l, x, y, pas, size, o) => l.map((s, i) => texte(parent, s, x, y + i * pas, size, o));
const doc = e => { let x = 0, y = 0, w = e.offsetWidth, h = e.offsetHeight; while (e && e !== stage) { x += e.offsetLeft; y += e.offsetTop; e = e.offsetParent; } return { x, y, w, h }; };

/* ---------- mesure de vitesse : combien de sous-images pour un flou net ---------- */
function coins() {
  return suivis.map(e => { if (e.offsetParent === null) return null; const r = e.getBoundingClientRect(); if (!r.width || r.right < -200 || r.left > W + 200 || r.bottom < -200 || r.top > H + 200) return null; return [r.left, r.top, r.right, r.bottom]; });
}
function echantillons(t, obturation, pas = 4.5, max = 24) {
  seek(t); const a = coins(); seek(t + obturation); const b = coins(); let d = 0;
  a.forEach((r, i) => { if (r && b[i]) for (let k = 0; k < 4; k++) { const c = borne(r[k], -60, k % 2 ? H + 60 : W + 60), e = borne(b[i][k], -60, k % 2 ? H + 60 : W + 60); d = Math.max(d, Math.abs(c - e)); } });
  return d < .7 ? 1 : Math.min(max, Math.max(2, Math.ceil(d / pas)));
}
