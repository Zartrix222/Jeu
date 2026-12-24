// Le film est une fonction pure du temps : seek(t) pose chaque élément pour l'instant t.
// Aucune animation CSS, aucun minuteur : n'importe quelle image se calcule seule, dans n'importe quel ordre.
const DUREE = 27;

/* ---------- format : film.html = 1920×1080, film.html#vertical = 1080×1920 (TikTok) ----------
   En vertical, textes et boutons restent dans x < 960 et 180 < y < 1450 : l'interface de TikTok couvre le reste. */
const V = location.hash === '#vertical', W = V ? 1080 : 1920, H = V ? 1920 : 1080, CX = W / 2;
const L = (h, v) => (V ? v : h);
document.documentElement.classList.toggle('v', V);
const C1 = { x: CX, y: L(500, 820) };                                                   // bulle
const LENT = L({ x: 1480, y: 540 }, { x: 540, y: 1130 });                               // objectif
const PAN = L({ x: 150, y: 470, w: 1620, h: 420 }, { x: 60, y: 780, w: 960, h: 560 });  // table de montage
const COD = L({ x: 150, y: 400, f: 35, lh: 64 }, { x: 80, y: 660, f: 36, lh: 66 });     // code
const B4 = L({ x0: 260, x1: 1660, y: 704, r: 44 }, { x0: 140, x1: 930, y: 1010, r: 50 }); // piste de la bille
const TEL = L({ x: 1450, y: 540, w: 430, h: 880, z: 5.2 }, { x: 540, y: 1150, w: 400, h: 820, z: 3.6 });
const BTN = L({ x: 1500, y: 744, w: 1200 }, { x: 882, y: 1090, w: 840 });               // champ et bouton d'envoi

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

/* ---------- décors ---------- */
function arcs(s, n = 5) { return Array.from({ length: n + L(0, 2) }, (_, i) => { const a = el(s, 'arc'); const r = 420 + i * 230; px(a, L(1500, 860) - r, L(80, 180) - r, 2 * r, 2 * r); a.style.background = `radial-gradient(closest-side, transparent ${100 - 9000 / r}%, rgba(255,110,60,.055) 100%)`; return a; }); }
const S1 = el(stage, 'scene dark'), S2 = el(stage, 'scene verm'), S3 = el(stage, 'scene'), S4 = el(stage, 'scene cream');
const S5 = el(stage, 'scene cream'), S7 = el(stage, 'scene dark'), S8 = el(stage, 'scene cream');
const halo = el(stage, '#halo'), ball = el(stage, '#ball');
const blanc = el(ball, '', '', 'i');
const fleche = el(ball, '', '<svg viewBox="0 0 200 200" width="200" height="200"><path d="M100 146V58M62 94l38-38 38 38" fill="none" stroke="#fff" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/></svg>', 'b');
suivis.push(ball);

/* --- 1. la question, puis « Oui. » --- */
const arc1 = arcs(S1);
const bulle = el(S1, '#bubble'); el(bulle, '#tail');
const TQ = L(104, 140), q1 = lignes(S1, L(['T’es capable de faire ça'], ['T’es capable', 'de faire ça']), 0, 0, 0, TQ, { color: '#f3ece1' });
const pt = el(S1, 'txt', '?'); css(pt, { fontSize: TQ + 'px', color: '#ff5324', clipPath: 'inset(-10% -10% 33% -10%)' });
const pts = [0, 1].map(() => el(S1, 'tdot'));
const oui = el(S1, 'txt'); const TO = L(560, 520); css(oui, { fontSize: TO + 'px', letterSpacing: '-.05em' });
const lettres = [...'Oui'].map(c => { const s = el(oui, 'w', c, 'span'); suivis.push(s); return s; });
const onde = el(S1, 'ring'); suivis.push(bulle, onde);

/* --- 2. pas de caméra, pas de montage --- */
const plan2 = el(S2, 'abs'); css(plan2, { width: 2 * W + 'px', height: H + 'px' }); suivis.push(plan2);
const t2a = lignes(plan2, ['Pas de', 'caméra.'], L(150, 80), L(330, 260), L(200, 215), L(210, 230));
const lens = el(plan2, '#lens', `<svg viewBox="-350 -350 700 700" width="700" height="700"><defs>
 <radialGradient id="g1" cx="38%" cy="30%"><stop offset="0" stop-color="#4a3d45"/><stop offset=".55" stop-color="#1c171e"/><stop offset="1" stop-color="#0b090d"/></radialGradient>
 <radialGradient id="g2" cx="35%" cy="28%"><stop offset="0" stop-color="#6d3b3a"/><stop offset=".4" stop-color="#2b1519"/><stop offset="1" stop-color="#0a070b"/></radialGradient></defs>
 <circle r="335" fill="url(#g1)"/><circle r="300" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="3"/>
 <g id="crans"></g><circle r="232" fill="#0b090d"/><circle r="215" fill="url(#g2)"/><path id="iris" fill="#17131a" fill-rule="evenodd" stroke="#000" stroke-opacity=".5" stroke-width="2"/><g id="lames" stroke="#fff" stroke-opacity=".13" stroke-width="2.5"></g>
 <ellipse cx="-88" cy="-112" rx="64" ry="34" transform="rotate(-38 -88 -112)" fill="#fff" fill-opacity=".14"/><circle r="215" fill="none" stroke="#ff8a5f" stroke-opacity=".35" stroke-width="3"/></svg>`);
css(lens, { left: LENT.x - 350 + 'px', top: LENT.y - 350 + 'px' });
document.getElementById('crans').innerHTML = Array.from({ length: 60 }, (_, i) => `<path d="M0 -${i % 5 ? 318 : 308}V-328" stroke="#f3ece1" stroke-opacity="${i % 5 ? .25 : .7}" stroke-width="4" transform="rotate(${i * 6})"/>`).join('');
const t2b = lignes(plan2, L(['Pas de montage.'], ['Pas de', 'montage.']), W + L(150, 80), L(150, 260), 200, L(210, 206));
const panel = el(S2, '#panel'); suivis.push(panel);
const regle = el(panel, 'abs', `<svg width="${PAN.w}" height="60">${Array.from({ length: Math.floor(PAN.w / 20) + 1 }, (_, i) => `<path d="M${i * 20 + 1} ${i % 5 ? 34 : 20}V48" stroke="#f3ece1" stroke-opacity="${i % 5 ? .18 : .5}" stroke-width="2"/>`).join('')}</svg>`);
const clips = [[40, 0, 330, '#ff5324'], [380, 0, 250, '#f3ece1'], [640, 0, 420, '#ff8a5f'], [1070, 0, 500, '#ff5324'],
  [120, 1, 460, '#5a4a52'], [590, 1, 300, '#7d6a72'], [900, 1, 560, '#5a4a52'], [40, 2, 700, '#ffd2a8'], [750, 2, 360, '#c98f6b'], [1120, 2, 420, '#ffd2a8']]
  .map(([x, r, w, c]) => { const e = el(panel, 'clip'); px(e, x * PAN.w / 1620, 92 + r * L(100, 148), w * PAN.w / 1620 , L(74, 122)); e.style.background = c; e.x0 = x; e.w0 = w; e.r = r; suivis.push(e); return e; });

/* --- 3. le code --- */
css(S3, { background: '#131016', color: '#f3ece1' });
const t3 = lignes(S3, L(['Rien que du code.'], ['Rien que', 'du code.']), L(150, 80), L(150, 220), 195, L(170, 210));
const CODE = [
  ['c', '// le film est une fonction du temps\n'], ['k', 'const '], ['', 'bille = cercle('], ['n', '' + B4.r], ['', ')\n'], ['', 'bille.couleur = '], ['s', '"vermillon"\n'],
  ['', 'bille.x = mix('], ['n', '' + B4.x0], ['', ', '], ['n', '' + B4.x1], ['', ', doux(t))\n'], ['', 'flou = vitesse(bille) * '], ['n', '0.8\n'], ['', 'image(t * '], ['n', '60'], ['', ')']];
const NC = CODE.reduce((a, c) => a + c[1].length, 0);
const code = el(S3, '#code'); css(code, { left: COD.x + 'px', top: COD.y + 'px', font: `500 ${COD.f}px/${COD.lh}px Mono` });
const caret = el(stage, 'abs'); css(caret, { background: '#f3ece1', zIndex: 40, borderRadius: '4px' }); suivis.push(caret);
const PV = L({ x: 1190, y: 424, k: 600 / 1920 }, { x: 372, y: 1100, k: 336 / 1080 });      // aperçu : la scène 4, en miniature

/* --- 4. accélère, freine --- */
const S4c = el(S4, 'abs'); css(S4c, { width: W + 'px', height: H + 'px' });
const X4 = t => mix(B4.x0, B4.x1, io3(P(t, 11.0, 12.5))), V4 = 2 * (B4.x1 - B4.x0);
const piste = el(S4c, 'abs'); px(piste, B4.x0 - 60, B4.y + B4.r, B4.x1 - B4.x0 + 120, 4); piste.style.background = 'rgba(15,13,18,.18)';
const traits = Array.from({ length: 61 }, (_, i) => { const e = el(S4c, 'abs'); e.x = B4.x0 + i * (B4.x1 - B4.x0) / 60; css(e, { borderRadius: '5px', background: '#0f0d12' }); let a = 11, b = 12.5; for (let k = 0; k < 24; k++) { const m = (a + b) / 2; X4(m) < e.x ? a = m : b = m; } e.t = a; e.v = Math.abs(X4(a + .01) - X4(a - .01)) / .02 / V4; return e; });
const spectres = Array.from({ length: 14 }, (_, i) => { const e = el(S4c, 'abs'); const t0 = 11 + 1.5 * (i + .4) / 14; e.t = t0; px(e, X4(t0) - B4.r, B4.y - B4.r, 2 * B4.r, 2 * B4.r); css(e, { borderRadius: '50%', border: '4px solid #ff5324' }); return e; });
const t4 = [texte(S4c, 'Accélère,', L(200, 80), L(290, 420), L(164, 176)), texte(S4c, 'puis freine.', L(0, 80), L(290, 600), L(164, 176))];

/* --- 5. le flou, 6. carte -> téléphone --- */
const t5 = lignes(S5, L(['Le flou suit la vitesse.'], ['Le flou suit', 'la vitesse.']), 0, L(130, 240), 180, L(150, 184));
const IMG = ['arche', 'verre', 'chrome'], PAS = L(540, 600), CW = L(480, 540), CH = L(600, 675), CY = L(380, 710), NCARTES = 13, CIBLE = 10, XC = CX - CW / 2;
const cartes = Array.from({ length: NCARTES }, (_, i) => { const e = el(S5, 'card'); const n = (i - CIBLE + 32) % 3; e.style.backgroundImage = `url(../assets/${IMG[n]}.jpg)`; suivis.push(e); return e; });
const filets = Array.from({ length: 12 }, (_, i) => { const e = el(S5, 'abs'); px(e, 0, L(330, 640) + ((i * 173) % L(690, 830)), 300 + (i * 97) % 380, 3); css(e, { background: 'linear-gradient(90deg,transparent,rgba(255,83,36,.7))', zIndex: 5 }); return e; });
const t6 = lignes(S5, ['Chaque plan', 'sort du', 'précédent.'], L(150, 80), L(260, 190), L(190, 170), L(180, 164));
const persp = el(S5, 'abs'); css(persp, { width: W + 'px', height: H + 'px', perspective: '2200px' });
const phone = el(persp, '#phone');
const ombre = el(phone, 'layer'); css(ombre, { background: 'radial-gradient(closest-side, rgba(70,40,20,.5), rgba(70,40,20,.2) 62%, transparent)' });
const NL = 10, couches = Array.from({ length: NL }, (_, i) => { const e = el(phone, 'layer'); e.style.background = i === NL - 1 ? '#0a080c' : `linear-gradient(120deg,#6b5f66,#2b252b 40%,#8a7c82 60%,#3a3238)`; return e; });
const ecran = el(phone, 'layer'); css(ecran, { overflow: 'hidden', background: '#0f0d12' }); suivis.push(ecran);
const image = el(ecran, 'abs'); css(image, { backgroundImage: 'url(../assets/chrome.jpg)', backgroundSize: '100% 100%' });
const ui = el(ecran, 'abs', `<svg width="430" height="880" viewBox="0 0 430 880" font-family="Brico" font-weight="700"><rect x="150" y="22" width="130" height="36" rx="18" fill="#000"/>
 <text x="42" y="52" font-size="25" fill="#f3ece1" letter-spacing="0">9:41</text><rect x="352" y="32" width="42" height="20" rx="6" fill="none" stroke="#f3ece1" stroke-width="2.5"/><rect x="356" y="36" width="27" height="12" rx="3" fill="#f3ece1"/>
 <rect x="42" y="748" width="346" height="8" rx="4" fill="#fff" fill-opacity=".2"/><rect id="lu" x="42" y="748" width="120" height="8" rx="4" fill="#ff5324"/>
 <circle cx="215" cy="812" r="34" fill="#f3ece1"/><rect x="203" y="797" width="8" height="30" rx="3" fill="#0f0d12"/><rect x="219" y="797" width="8" height="30" rx="3" fill="#0f0d12"/>
 <path d="M128 798l-24 14 24 14zM302 798l24 14-24 14z" fill="#f3ece1"/></svg>`);
const voile = el(ecran, 'abs'); css(voile, { inset: 0, width: '100%', height: '100%', background: '#0f0d12' });
const reflet = el(ecran, 'abs'); css(reflet, { width: '200%', height: '100%', background: 'linear-gradient(105deg,transparent 40%,rgba(255,255,255,.17) 50%,transparent 60%)' });

/* --- 7. le son --- */
const arc7 = arcs(S7);
const t7 = lignes(S7, L(['Et le son tombe', 'pile sur l’image.'], ['Et le son', 'tombe pile', 'sur l’image.']), 0, L(150, 220), 180, L(170, 172));
const NB = L(74, 45), BY = L(800, 1230), BX = L(160, 90), BL = W - 2 * BX, SX = L(1, .66), barres = Array.from({ length: NB }, (_, i) => { const e = el(S7, 'bar'); e.x = BX + i * BL / (NB - 1); e.style.left = e.x - 6 + 'px'; return e; });
const COUPS = [[19.5, L(430, 230)], [20.0, L(800, 440)], [20.375, L(1130, 650)], [20.75, L(1480, 860)]];   // [instant, x] : partagés avec la bande-son
const ondes7 = COUPS.map(() => { const e = el(S7, 'ring'); suivis.push(e); return e; });

/* --- 8. à toi --- */
const pill = el(S8, '#pill'); suivis.push(pill);
const t8 = lignes(S8, L(['Dis-moi ce', 'qu’on raconte.'], ['Dis-moi', 'ce qu’on', 'raconte.']), 0, L(190, 270), L(190, 205), L(200, 220));
const saisie = el(S8, 'txt'); css(saisie, { left: CX - BTN.w / 2 + L(70, 54) + 'px', top: BTN.y - L(39, 31) + 'px', fontSize: L(66, 51) + 'px', fontWeight: 600, letterSpacing: '-.02em', color: '#6d6067' });
const clic = el(S8, 'ring'); suivis.push(clic);

/* ---------- mesures (une fois les polices prêtes) ---------- */
const M = {};
function centre(d) { d.style.left = (W - d.offsetWidth) / 2 + 'px'; }
function prepare() {
  const g = TQ / 104, f = TO / 560, n = q1.length, fin = q1[n - 1].offsetWidth + 36 * g + pt.offsetWidth, wq = Math.max(fin, q1[0].offsetWidth);
  const x0 = CX - wq / 2, y0 = i => C1.y - 48 * g + (i - (n - 1) / 2) * TQ * 1.1; M.bw = wq + 170; M.bh = L(270, 430);
  q1.forEach((l, i) => css(l, { left: x0 + 'px', top: y0(i) + 'px' })); css(pt, { left: x0 + fin - pt.offsetWidth + 'px', top: y0(n - 1) + 'px' });
  M.q = { x: x0 + fin - pt.offsetWidth / 2 - 3 * g, y: y0(n - 1) + TQ * .755, r: 13.5 * g };
  const wo = oui.offsetWidth, yo = L(250, 540); css(oui, { left: CX - (wo + 150 * f) / 2 + 'px', top: yo + 'px' });
  M.pt = { x: CX + (wo + 150 * f) / 2 - 38 * f, y: yo + TO * .80 - 62 * f, r: 62 * f };
  if (!V) t4[1].style.left = 1720 - t4[1].offsetWidth + 'px'; [...t5, ...t7, ...t8].forEach(centre);
}

/* ---------- la bille : le fil rouge du film ---------- */
function bille(t) {
  const b = { x: CX, y: C1.y, r: 17, sx: 1, sy: 1, a: 1, blanc: 0, halo: 0, fl: 0 };
  if (t < 2.45) {                                    // point du milieu -> point du « ? »
    const p = io3(P(t, .32, .95)); b.x = mix(CX, M.q.x, p); b.y = mix(C1.y - 9 * Math.max(0, Math.sin((t + .1) * 14)) * (1 - P(t, .25, .35)), M.q.y, p) - 70 * Math.sin(Math.PI * p); b.r = mix(17, M.q.r, p); b.halo = .5;
    const s = P(t, 2.25, 2.45); b.sy = 1 - .35 * s; b.sx = 1 + .3 * s;
  } else if (t < 4.62) {                             // saut, puis chute : devient le point de « Oui. »
    const p = P(t, 2.45, 3.5); b.x = mix(M.q.x, M.pt.x, io3(p)); const h = p < .42 ? out3(p / .42) : 1 - inn((p - .42) / .58);
    b.y = p < .42 ? mix(M.q.y, L(170, 330), h) : mix(M.pt.y, L(170, 330), h); b.r = mix(M.q.r, M.pt.r, out(P(t, 2.5, 3.2))); b.halo = .9;
    const v = p < 1 ? inn(P(t, 3.05, 3.5)) * .3 : 0, e = t > 3.5 ? Math.exp(-9 * (t - 3.5)) * Math.cos(20 * (t - 3.5)) * .38 : 0;
    b.sy = 1 + v - e; b.sx = 1 - v * .6 + e * .8; b.y += b.r * (1 - Math.min(1, b.sy));
    b.r *= 1 - .16 * Math.sin(Math.PI * P(t, 4.0, 4.24));
  } else if (t < 5.75) { b.x = LENT.x; b.y = LENT.y; b.r = 30 * ressort(t, 4.72); b.blanc = 1; b.x += -W * io(P(t, 5.52, 5.98)); }
  else if (t < 8.95) {                               // poignée de la tête de lecture
    b.blanc = 1; const tl = tete(t); b.x = tl.x; b.y = tl.y; b.r = 17 * ressort(t, 5.95) * (1 - P(t, 7.5, 7.7)); b.a = b.r > .5 ? 1 : 0;
  } else if (t < 12.85) {                            // naît dans l'aperçu, puis la caméra y plonge
    const c = apercu(t); const x = X4(t), v = Math.abs(X4(t + .01) - X4(t - .01)) / .02 / V4;
    b.x = c.x + x * c.k; b.y = c.y + B4.y * c.k; b.r = B4.r * c.k * ressort(t, 9.0); b.sx = 1 + .32 * v; b.sy = 1 - .2 * v;
    const an = P(t, 12.6, 12.85); b.x -= 60 * io3(an); b.sx += .15 * an; b.sy -= .1 * an;
  } else if (t < 15.75) {                            // filé
    const p = out3(P(t, 12.85, 13.35)); b.x = mix(B4.x1 - 60, CX, p); b.y = mix(B4.y, CY + CH * .488, io3(P(t, 12.9, 14.5)));
    const v = vit5(t); b.r = mix(B4.r, .0935 * CW, P(t, 14, 15)); b.sx = 1 + .55 * v; b.sy = 1 - .28 * v; b.a = 1 - P(t, 14.95, 15.2); b.halo = .5 * P(t, 13.4, 14.4) * b.a;
  } else if (t < 18.3) b.a = 0;
  else if (t < 21.5) {                               // rebonds : un son par impact
    const y0 = 540; const pts = [[18.75, CX, y0], ...COUPS.map(([a, x]) => [a, x, 0]), [21.5, CX, 0]];
    b.r = mix(.0935 * cadre6(t).iw * cadre6(t).k, 46, io3(P(t, 18.36, 19.15))); b.a = P(t, 18.3, 18.42); b.halo = .9;
    let i = 0; while (i < pts.length - 2 && t >= pts[i + 1][0]) i++;
    const [ta, xa] = pts[i], [tb, xb] = pts[i + 1], sol = BY - 11 - b.r;
    if (t < 18.75) { const f = cadre6(t); b.x = f.bx; b.y = f.by; }
    else if (i === 0) { const f = cadre6(18.75), p = P(t, ta, tb); b.x = mix(f.bx, xb, io3(p)); b.y = p < .45 ? f.by - 140 * out3(p / .45) : mix(f.by - 140, sol, ((p - .45) / .55) ** 2); }
    else { const p = P(t, ta, tb), h = 900 * (tb - ta) ** 1.15; b.x = mix(xa, xb, p); b.y = sol - 4 * h * p * (1 - p) * (i === 4 ? L(.36, .5) : L(1, .82)); }
    const vy = Math.abs(bRaw(t)) * P(t, 19.12, 19.35); b.sy = 1 + .16 * vy; b.sx = 1 - .1 * vy;
    const der = COUPS.filter(c => c[0] <= t).pop(); if (der) { const e = Math.exp(-22 * (t - der[0])) * .42; b.sy -= e; b.sx += e * .8; b.y += b.r * e; }
  } else {                                           // devient le bouton d'envoi
    const p = P(t, 21.56, 22.2), sol = BY - 11 - 46; b.x = mix(CX, BTN.x, io3(p)); b.y = mix(sol, BTN.y, p) - 330 * 4 * p * (1 - p) * .8; b.r = mix(46, 58, p);
    const e = Math.exp(-20 * (t - 21.5)) * .42; b.sy = 1 - e; b.sx = 1 + e * .8; b.fl = ressort(t, 22.2, 1.6, 9);
    const c = Math.sin(Math.PI * P(t, 24.95, 25.2)); b.r *= 1 - .17 * c;
  }
  return b;
}
const bRaw = t => { const f = (s) => { const pts = [18.75, ...COUPS.map(c => c[0]), 21.5]; for (let i = 0; i < pts.length - 1; i++) if (s < pts[i + 1]) return P(s, pts[i], pts[i + 1]); return 1; }; return 2 * f(t) - 1; };

/* ---------- trajectoires partagées ---------- */
function tete(t) {                                   // tête de lecture du montage, puis curseur du code
  const x = PAN.x + PAN.w * mix(420, 900, P(t, 5.9, 7.4)) / 1620 + W * (1 - io(P(t, 5.52, 5.98)));
  const p = io3(P(t, 7.42, 7.86)); return { x: mix(x, COD.x + 6, p), y: mix(PAN.y - 24, COD.y + 4, p), h: mix(PAN.h + 40, 50, p), w: mix(5, 5, p), p };
}
function apercu(t) {
  const s = ressort(t, 8.75, 1.7, 8), z = io3(P(t, 9.95, 10.65)), k = PV.k * Math.pow(1 / PV.k, z), q = (k - PV.k) / (1 - PV.k);
  const ks = k * (z > 0 ? 1 : Math.max(.001, s)), dx = (k - ks) * W / 2, dy = (k - ks) * H / 2;
  return { k: ks, x: PV.x * (1 - q) + dx, y: PV.y * (1 - q) + dy, z, zoom: k / PV.k, vu: t > 8.75 };
}
const DEC = t => PAS * CIBLE * (1 - out3(P(t, 12.95, 14.85)));
const vit5 = t => borne(Math.abs(DEC(t + .01) - DEC(t - .01)) / .02 / (PAS * CIBLE * 1.574));
function cadre6(t) {                                 // la carte grandit en téléphone, puis on y entre
  const m = io3(P(t, 15.6, 16.35)), z = io3(P(t, 18.2, 18.95));
  const w = mix(CW, TEL.w, m), h = mix(CH, TEL.h, m), cx = mix(CX, TEL.x, m), cy = mix(CY + CH / 2, TEL.y, m), k = Math.pow(TEL.z, z);
  const ih = Math.max(h, w * 1.25), iw = ih * .8, bx0 = (.504 - .5) * iw, by0 = (.488 - .5) * ih;
  const fx = mix(cx, CX, z), fy = mix(cy, H / 2, z);
  return { m, z, w, h, k, iw, ih, x: fx - bx0 * k * z, y: fy - by0 * k * z, bx: fx + bx0 * (1 - z), by: fy + by0 * (1 - z), ry: (-30 * Math.sin(Math.PI * Math.min(1, m * .5)) + 44 * io3(P(t, 16.3, 18.3))) * (1 - z) * (m > 0 ? 1 : 0), rx: 5 * m * (1 - z) };
}

/* ---------- la pellicule ---------- */
function seek(t) {
  const derive = (a, d, k = .035) => 1 + k * P(t, a, a + d);          // rien n'est jamais tout à fait immobile

  if (voir(S1, t < 4.75)) {
    const secousse = t > 3.5 ? Math.exp(-10 * (t - 3.5)) * Math.sin(62 * (t - 3.5)) * 13 : 0;
    S1.style.transform = `translateY(${secousse}px)`;
    arc1.forEach((a, i) => a.style.transform = `translate(${-40 * t + i * 8}px,${26 * t}px) scale(${1 + .02 * t})`);
    const g = io3(P(t, .3, .82)), part = inn(P(t, 2.45, 2.95)), w = mix(230, M.bw, g), h = mix(132, M.bh, g), ent = .8 + .2 * ressort(t, -.12, 1.8, 9);
    px(bulle, CX - w / 2, C1.y - h / 2, w, h); bulle.style.borderRadius = mix(66, 76, g) + 'px';
    const T = `perspective(1600px) translateY(${-760 * part}px) rotateX(${mix(9, 0, P(t, 0, 2.4)) + 38 * part}deg) rotateY(${mix(-7, 4, P(t, 0, 2.4))}deg) scale(${ent * derive(0, 2.4)})`;
    css(bulle, { transform: T, opacity: 1 - P(t, 2.8, 2.95) });
    const to = e => `${CX - e.offsetLeft}px ${C1.y - e.offsetTop}px`;
    [...q1, pt].forEach(e => css(e, { transformOrigin: to(e), transform: T, opacity: 1 - P(t, 2.75, 2.95) }));
    mots(q1).forEach((m, i) => pousse(m, t, [.62, .78, 1.0, 1.14, 1.36][i], { y: 46 }));
    pt.style.opacity = P(t, 1.52, 1.66) * (1 - P(t, 2.75, 2.95)); pt.style.filter = `blur(${10 * (1 - P(t, 1.52, 1.72))}px)`;
    pts.forEach((d, i) => { const s = i ? 1 : -1; css(d, { transform: `translate(${CX + s * 56}px,${C1.y - 9 * Math.max(0, Math.sin((t + .1) * 14 - s * .9))}px) scale(${1 - P(t, .26, .42)})` }); });
    voir(oui, t > 2.9);
    lettres.forEach((l, i) => { const p = out(P(t, 3.02 + i * .1, 3.46 + i * .08)), q = 1 - p, e = t > 3.5 ? Math.exp(-8 * (t - 3.5)) * Math.sin(24 * (t - 3.5)) * (6 + i * 7) : 0;
      css(l, { transform: `translateY(${620 * q - e}px) rotate(${(i - 1) * 14 * q}deg)`, opacity: borne(p * 3) }); });
    css(oui, { transformOrigin: '50% 60%', transform: `scale(${derive(3.5, 1.2, .02)})` });
    const o = P(t, 3.5, 4.15); voir(onde, o > 0 && o < 1); css(onde, { transform: `translate(${M.pt.x}px,${M.pt.y}px) scale(${.6 + 5.4 * out(o)})`, opacity: (1 - o) * .8, borderWidth: 5 * (1 - o) + 1 + 'px' });
  }

  if (voir(S2, t > 4.2 && t < 7.9)) {
    const r = t < 4.72 ? mix(M.pt.r * .92, 2100, inn(P(t, 4.22, 4.68))) : 3000;
    S2.style.clipPath = `circle(${r}px at ${M.pt.x}px ${M.pt.y}px)`;
    const w = io(P(t, 5.52, 5.98)); plan2.style.transform = `translateX(${-W * w}px)`;
    const u = P(t, 4.6, 5.6);
    pousse(t2a[0].mots[0], t, 4.5, { x: -160, y: 0 }); pousse(t2a[0].mots[1], t, 4.58, { x: -160, y: 0 }); pousse(t2a[1].mots[0], t, 4.7, { x: -220, y: 0 });
    lens.style.transform = `translateX(${500 * (1 - out(P(t, 4.45, 5.0)))}px) rotate(${90 * (1 - out(P(t, 4.45, 5.4))) - 14 * u}deg) scale(${derive(4.5, 1.2, .05)})`;
    const f = mix(176, 40, io3(P(t, 5.0, 5.4))), n = 8, rot = mix(0, 1.1, io3(P(t, 5.0, 5.4)));
    const pt8 = Array.from({ length: n }, (_, i) => { const a = rot + i * 2 * Math.PI / n; return [Math.cos(a) * f, Math.sin(a) * f, Math.cos(a + 1.15) * 214, Math.sin(a + 1.15) * 214]; });
    document.getElementById('iris').setAttribute('d', `M214 0A214 214 0 1 0 -214 0A214 214 0 1 0 214 0ZM${pt8.map(p => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('L')}Z`);
    document.getElementById('lames').innerHTML = pt8.map(p => `<path d="M${p[0]} ${p[1]}L${p[2]} ${p[3]}"/>`).join('');
    mots(t2b).forEach((m, i) => pousse(m, t, [5.78, 5.86, 6.02][i], { x: 260, y: 0 }));
    const lv = inn(P(t, 7.4, 7.75)); t2b.forEach(l => l.style.transform = `translateY(${L(-460, -900) * lv}px)`);
    const g = io3(P(t, 7.38, 7.84)); px(panel, mix(PAN.x, 0, g) + W * (1 - w), mix(PAN.y, 0, g), mix(PAN.w, W, g), mix(PAN.h, H, g));
    panel.style.borderRadius = mix(34, 0, g) + 'px'; panel.style.boxShadow = '0 50px 110px rgba(90,20,0,.4)'; regle.style.opacity = 1 - P(t, 7.2, 7.4);
    clips.forEach((c, i) => { const e = out(P(t, 5.85 + i * .025, 6.25 + i * .025)), k = 6.78 + ((i * 7) % 10) * .042, p = inn(P(t, k, k + .42));
      css(c, { transform: `translate(${120 * (1 - e)}px,${L(620, 900) * p}px) rotate(${((i % 2) * 2 - 1) * 24 * p}deg) scaleX(${mix(.4, 1, e)})`, opacity: borne(e * 2) }); });
  }

  const tl = tete(t), n = Math.floor(NC * P(t, 8.0, 9.55)), ap = apercu(t);
  if (voir(S3, t >= 7.84 && t < 10.7)) {
    S3.style.transformOrigin = '0 0'; S3.style.transform = `translate(${ap.x * (ap.z > 0 ? 1 : 0) - (ap.z > 0 ? PV.x * ap.zoom : 0)}px,${ap.z > 0 ? ap.y - PV.y * ap.zoom : 0}px) scale(${ap.zoom})`;
    mots(t3).forEach((m, i) => pousse(m, t, 7.92 + [0, .18, .3, .42][i]));
    let reste = n; code.innerHTML = CODE.map(([c, s]) => { const k = borne(reste, 0, s.length); reste -= k; return `<span class="${c}">${s.slice(0, k)}</span>`; }).join('');
  }
  if (voir(caret, t > 5.5 && t < 10.3)) {
    let ligne = 0, col = 0, vu = 0; for (const [, s] of CODE) for (const ch of s) { if (vu++ >= n) break; ch === '\n' ? (ligne++, col = 0) : col++; }
    const cx = tl.p < 1 ? tl.x : COD.x + 6 + col * COD.f * .6, cy = tl.p < 1 ? tl.y : COD.y + 4 + ligne * COD.lh, z = ap.z > 0 ? ap.zoom : 1;
    const X = ap.z > 0 ? ap.x + (cx - PV.x) * z : cx, Y = ap.z > 0 ? ap.y + (cy - PV.y) * z : cy;
    px(caret, X - 2.5, Y, 5 * z, tl.h * z); caret.style.opacity = t > 9.6 ? (Math.sin((t - 9.6) * 14) > -.2 ? 1 : 0) : 1;
  }

  if (voir(S4, t > 8.75 && t < 13.4)) {
    const s = inn(P(t, 12.85, 13.25));
    css(S4, { transformOrigin: '0 0', transform: `translate(${ap.x}px,${ap.y}px) scale(${ap.k})`, borderRadius: ap.z < 1 ? 44 * (1 - ap.z) + 'px' : 0, zIndex: 3 });
    S4c.style.transform = `translateX(${L(-2300, -1500) * s}px)`;
    traits.forEach(e => { const p = out(P(t, e.t, e.t + .3)), h = 14 + L(190, 320) * e.v * p; css(e, { left: e.x - L(4, 3) + 'px', top: B4.y + B4.r + 28 + 'px', width: L(8, 6) + 'px', height: h + 'px', background: p > 0 ? `rgb(${mix(180, 255, p * e.v)},${mix(168, 83, p * e.v)},${mix(155, 36, p * e.v)})` : 'rgba(15,13,18,.2)' }); });
    spectres.forEach(e => { const p = P(t, e.t, e.t + .9); e.style.opacity = t < e.t ? 0 : mix(.55, .16, p); });
    pousse(t4[0].mots[0], t, 11.02, { x: -420, y: 0, d: .5 }); t4[1].mots.forEach((m, i) => pousse(m, t, [11.55, 11.76][i], { x: 340, y: 0, d: .75 }));
  }

  if (voir(S5, t > 12.95 && t < 19.0)) {
    const d = DEC(t), v = vit5(t), f = cadre6(t), av = inn(P(t, 15.55, 16.0));
    S5.style.transform = `translateX(${W * (1 - out3(P(t, 12.95, 13.3)))}px)`; S5.style.zIndex = 4; css(S5, { background: t < 13.32 ? 'none' : '', overflow: t < 13.32 ? 'visible' : 'hidden' });
    cartes.forEach((c, i) => { const x = XC + (i - CIBLE) * PAS + d + (i < CIBLE ? -1 : 1) * 1300 * av; const vu = x > -900 && x < 2300 && !(i === CIBLE && t > 15.55);
      if (voir(c, vu)) { px(c, x, CY + (i === CIBLE ? 0 : 26 * Math.sin(i * 2.4)), CW, CH); c.style.transform = `perspective(1600px) rotateY(${borne((x - XC) / 1400, -1, 1) * -22}deg) scale(${i === CIBLE ? 1 + .0 * v : .94})`; c.style.backgroundPosition = `${50 + (x - XC) / 60}% 50%`; if (i === CIBLE) css(c, { backgroundSize: '100% 100%', backgroundPosition: '0 0' }); } });
    filets.forEach((e, i) => { e.style.transform = `translateX(${((i * 611 + d * 1.6) % 2700 + 2700) % 2700 - 500}px)`; e.style.opacity = v; });
    const sort = inn(P(t, 15.4, 15.8));
    if (t5.map(l => voir(l, t < 15.85))[0]) { t5.forEach(l => l.style.transform = `translateY(${L(-360, -640) * sort}px)`); mots(t5).forEach((m, i) => { pousse(m, t, 13.45 + [0, .14, .36, .58, .68][i], { y: 60 }); });
      const m = mots(t5)[1], b = 26 * v * P(t, 13.55, 13.75); m.style.color = '#ff5324'; if (b > .4) { m.style.filter = `url(#fx)`; fx.setAttribute('stdDeviation', `${b} 0`); } else if (t > 14) m.style.filter = 'none'; }
    t6.forEach((l, k) => l.mots.forEach((m, i) => pousse(m, t, [[16.0, 16.26], [16.55, 16.8], [16.95]][k][i], { y: 90 })));
    t6.forEach((l, k) => l.style.transform = `translate(${-1500 * inn(P(t, 18.15, 18.62))}px,0) scale(${derive(16, 2.4, .02)})`);
    if (voir(persp, t > 15.55)) {
      css(persp, { perspectiveOrigin: `${f.x}px ${f.y}px` });
      phone.style.transform = `translate3d(${f.x}px,${f.y}px,0) scale(${f.k}) rotateX(${f.rx}deg) rotateY(${f.ry}deg)`;
      const e = 15 * f.m, R = mix(30, 62, f.m);
      couches.forEach((c, i) => { px(c, -f.w / 2 - e, -f.h / 2 - e, f.w + 2 * e, f.h + 2 * e); css(c, { borderRadius: R + e + 'px', transform: `translateZ(${(i - NL + 1) * 4.2 * f.m}px)`, opacity: f.m > .02 ? 1 : 0 }); });
      px(ombre, -f.w * .82, -f.h * .56, f.w * 1.64, f.h * 1.26); css(ombre, { transform: 'translateZ(-60px)', opacity: f.m * (1 - f.z) }); voir(ombre, f.m > .02 && f.z < .98);
      px(ecran, -f.w / 2, -f.h / 2, f.w, f.h); css(ecran, { borderRadius: R + 'px', transform: 'translateZ(1px)', boxShadow: f.m < .9 ? `0 40px 80px rgba(70,40,20,${.28 * (1 - f.m)})` : 'none' });
      px(image, (f.w - f.iw) / 2, (f.h - f.ih) / 2, f.iw, f.ih);
      css(ui, { opacity: P(t, 16.15, 16.5) * (1 - P(t, 18.2, 18.5)), transform: `scale(${f.w / 430},${f.h / 880})`, transformOrigin: '0 0' }); lu.setAttribute('width', mix(40, 300, P(t, 16.2, 18.4)));
      voile.style.opacity = P(t, 18.3, 18.8); reflet.style.transform = `translateX(${mix(-110, 60, P(t, 16.1, 17.7))}%)`;
    }
  }

  if (voir(S7, t >= 18.72 && t < 22.0)) {
    S7.style.zIndex = 5; S7.style.opacity = P(t, 18.72, 18.95);
    arc7.forEach((a, i) => a.style.transform = `translate(${-30 * (t - 18) + i * 8}px,${20 * (t - 18)}px)`);
    mots(t7).forEach((m, i) => pousse(m, t, VOIX8 + [0, .1, .2, .46, .8, .98, 1.14][i], { s: i === 4 ? .5 : 0 }));
    const naît = io3(P(t, 18.8, 19.35));
    barres.forEach((b, i) => { let h = 22, c = 0; for (const [t0, x0] of [...COUPS, [21.5, CX]]) if (t > t0) { const dt = t - t0, dx = Math.abs(b.x - x0), fr = dx - 1500 * SX * dt; const e = Math.exp(-5 * dt) * Math.exp(-((fr / 170 / SX) ** 2)) + .85 * Math.exp(-7.5 * dt) * Math.exp(-((dx / 130 / SX) ** 2)) * Math.min(1, dt * 14); h += 330 * e; c = Math.max(c, e); }
      const vis = borne(naît * 1.6 - Math.abs(i - NB / 2) / NB * 1.2); h *= vis; css(b, { top: BY - h / 2 + 'px', height: h + 'px', opacity: mix(.5, 1, borne(c * 2)) * vis, background: `rgb(255,${mix(232, 100, borne(c * 1.6))},${mix(220, 55, borne(c * 1.6))})` }); });
    ondes7.forEach((o, i) => { const [t0, x] = COUPS[i], p = P(t, t0, t0 + .55); voir(o, p > 0 && p < 1); css(o, { transform: `translate(${x}px,${BY - 10}px) scale(${.4 + 3 * out(p)},${.12 + .7 * out(p)})`, opacity: (1 - p) * .9 }); });
  }

  if (voir(S8, t > 21.5)) {
    S8.style.zIndex = 6; S8.style.clipPath = `circle(${mix(20, 1500, io3(P(t, 21.5, 22.05)) * .6 + out(P(t, 21.5, 22.05)) * .4)}px at ${CX}px ${BY - 11}px)`;
    const g = ressort(t, 21.78, 1.35, 7.5), w = mix(150, BTN.w, g); if (voir(pill, t > 21.78)) { px(pill, CX - w / 2, BTN.y - 78, w, 156); pill.style.transform = `scale(${derive(22, 4, .012)})`; }
    mots(t8).forEach((m, i) => pousse(m, t, VOIX9 + [.52, .74, .88, 1.06][i], { y: 90 }));
    t8.forEach(l => l.style.transform = `scale(${derive(22.5, 3.5, .015)})`);
    const S = 'Une idée, une phrase, un jeu', k = Math.floor(S.length * P(t, 23.75, 24.75)); voir(saisie, t > 22.35);
    saisie.innerHTML = S.slice(0, k) + `<span style="display:inline-block;width:5px;height:1em;margin-left:6px;vertical-align:-.14em;border-radius:3px;background:#ff5324;opacity:${t < 23.75 || t > 24.8 ? +(Math.sin(t * 9) > -.1) : 1}"></span>`;
    const o = P(t, 25.08, 25.75); voir(clic, o > 0 && o < 1); css(clic, { transform: `translate(${BTN.x}px,${BTN.y}px) scale(${.58 + 1.5 * out(o)})`, opacity: (1 - o) * .7 });
  }

  const b = bille(t);
  voir(ball, b.a > 0 && b.r > .4); css(ball, { transform: `translate(${b.x}px,${b.y}px) scale(${b.r / 100 * b.sx},${b.r / 100 * b.sy})`, opacity: b.a });
  blanc.style.opacity = b.blanc; fleche.style.opacity = borne(b.fl); fleche.style.transform = `translateY(${(1 - b.fl) * 60}px) scale(.9)`;
  voir(halo, b.halo > .01); css(halo, { transform: `translate(${b.x}px,${b.y}px) scale(${b.r / 62})`, opacity: b.halo });
}
let VOIX8 = 19.45, VOIX9 = 22.3;

/* flou directionnel du mot « flou » */
el(document.body, '', '<svg width="0" height="0" style="position:absolute"><filter id="fx" x="-60%" width="220%" y="-20%" height="140%"><feGaussianBlur id="fxb" stdDeviation="0 0"/></filter></svg>');
const fx = document.getElementById('fxb'), lu = document.getElementById('lu');

/* ---------- mesure de vitesse : combien de sous-images pour un flou net ---------- */
function coins() {
  return suivis.map(e => { if (e.offsetParent === null) return null; const r = e.getBoundingClientRect(); if (!r.width || r.right < -200 || r.left > W + 200 || r.bottom < -200 || r.top > H + 200) return null; return [r.left, r.top, r.right, r.bottom]; });
}
function echantillons(t, obturation, pas = 4.5, max = 24) {
  seek(t); const a = coins(); seek(t + obturation); const b = coins(); let d = 0;
  a.forEach((r, i) => { if (r && b[i]) for (let k = 0; k < 4; k++) { const c = borne(r[k], -60, k % 2 ? H + 60 : W + 60), e = borne(b[i][k], -60, k % 2 ? H + 60 : W + 60); d = Math.max(d, Math.abs(c - e)); } });
  return d < .7 ? 1 : Math.min(max, Math.max(2, Math.ceil(d / pas)));
}
window.pret = (async () => {
  await Promise.all([document.fonts.load('800 100px Brico'), document.fonts.load('500 30px Mono'), ...IMG.map(i => { const m = new Image(); m.src = `../assets/${i}.jpg`; return m.decode(); })]);
  prepare(); seek(0);
})();
