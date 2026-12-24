// « Citron. Clé. Nuage. » : une vidéo explicative sur la mémoire, qui teste vraiment le spectateur.
// Les instants viennent de assets/memoire/voix.js : M(ligne, mot) = moment où le mot est prononcé.
const T = VOIX.map(l => l.t), F = VOIX.map(l => l.t + l.dur), M = (i, k) => VOIX[i].mots[k][1];
const DUREE = Math.ceil(F[23] + 2.6), QUIZ = M(19, 1) - .08, DEPART = QUIZ - 50;
const SONS = [], son = (t, type, o = {}) => SONS.push({ t: +t.toFixed(3), type, ...o });
const NB = '\u00a0', alea = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const fondu = (t, a, b, d = .25) => P(t, a, a + d) * (1 - P(t, b, b + d));
const teinte = (a, b, p) => `rgb(${a.map((x, i) => Math.round(mix(x, b[i], p)))})`;
const persp = (parent, d = 1900, y = 540) => { const p = el(parent, 'abs'); css(p, { width: W + 'px', height: H + 'px', perspective: d + 'px', perspectiveOrigin: `960px ${y}px` }); return p; };
const t3 = (x, y, z = 0, rx = 0, ry = 0, rz = 0, k = 1) => `translate3d(${x}px,${y}px,${z}px) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg) scale(${k})`;
const D3 = e => { e.style.transformStyle = 'preserve-3d'; return e; };

const BLOCS = [];                    // tous les textes, pour le contrôle des marges
/* ---------- texte : chaque mot arrive quand il est dit ---------- */
function bloc(parent, i, k, l, y, pas, taille, o = {}) {
  const b = el(parent, 'abs'); css(b, { width: W + 'px', height: H + 'px', color: o.c || 'inherit', transformOrigin: `${o.x === undefined ? 960 : o.x + 300}px ${y + 100}px`, zIndex: o.z || 5 });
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
  const w = mix(r0[2], W + 60, p), h = mix(r0[3], H + 60, p), x = mix(r0[0], 960, p) - w / 2, y = mix(r0[1], 540, p) - h / 2; S.bord.style.display = 'block'; px(S.bord, x, y, w, h);
  S.style.clipPath = `inset(${y}px ${W - x - w}px ${H - y - h}px ${x}px round ${mix(r0[4] ?? 40, 40, p)}px)`; return true;
}
/* ---------- décor ---------- */
function lames(S) { const l = [[-300, -620, 1700, -20], [420, -820, 1500, 16], [900, 160, 1900, -34], [-700, 330, 1500, 24], [1250, -560, 1300, 40]].map(([x, y, s, r]) => { const e = el(S, 'lame'); px(e, x, y, s, s * .8); e.r = r; return e; });
  return t => l.forEach((e, i) => e.style.transform = `translate(${26 * Math.sin(t * .35 + i * 1.7)}px,${20 * Math.cos(t * .3 + i)}px) rotate(${e.r + 5 * Math.sin(t * .22 + i)}deg)`); }
const FORMES = { bille: c => `<div style="width:100%;height:100%;border-radius:50%;background:radial-gradient(circle at 34% 28%,#eafff6,#7cffc9 28%,#10a56d 70%,#07603f)"></div>`, cube: c => `<div style="width:100%;height:100%;border-radius:26%;background:linear-gradient(145deg,#ffe571,#ffd21f 45%,#e0a800)"></div>`,
  anneau: c => `<div style="width:100%;height:100%;border-radius:50%;border:5px solid ${c}"></div>`, mini: c => `<svg width="100%" height="100%" viewBox="0 0 100 66"><rect width="100" height="66" rx="13" fill="${c === '#fff' ? 'rgba(255,255,255,.14)' : '#fff'}"/><path d="M14 46C30 44 30 24 46 30S70 40 86 16" fill="none" stroke="${c === '#fff' ? '#7cffc9' : '#10a56d'}" stroke-width="5" stroke-linecap="round"/></svg>`,
  eclat: c => `<svg width="100%" height="100%" viewBox="0 0 100 100"><path d="M50 0C54 34 66 46 100 50 66 54 54 66 50 100 46 66 34 54 0 50 34 46 46 34 50 0Z" fill="${c === '#fff' ? '#7cffc9' : '#10a56d'}"/></svg>` };
function satellites(S, c, l) { const es = l.map(([f, x, y, s, z], i) => { const e = el(S, 'abs', FORMES[f](c)); px(e, x - s / 2, y - s / 2, s, f === 'mini' ? s * .66 : s); if (z > 1.3) e.style.filter = 'blur(5px)'; suivis.push(e); return e; });
  return (t, a, cam = 0) => es.forEach((e, i) => { const k = ressort(t, a + .07 * i, 1.4, 6); if (voir(e, k > .01)) e.style.transform = `translate(${cam * l[i][4] + 12 * Math.sin(t * .9 + i * 2)}px,${16 * Math.cos(t * .8 + i * 1.3)}px) rotate(${(i % 2 ? 1 : -1) * (8 + 9 * (t - a))}deg) scale(${k})`; }); }
/* ---------- objets 3D : 21 vues de -12,5° à +12,5°, fondues entre elles ---------- */
const PL = {}; const charge = (n, src) => new Promise((ok, ko) => { const i = PL[n] = new Image(); i.onload = ok; i.onerror = () => ko(new Error('image manquante : ' + src)); i.src = src; });
function objet(parent, nom, taille) { const c = el(parent, 'abs', '', 'canvas'); c.width = c.height = 640; px(c, -taille / 2, -taille / 2, taille, taille); const g = c.getContext('2d'); let vu = -9; suivis.push(c);
  c.tourne = a => { const f = borne((a + 12.5) / 1.25, 0, 19.999); if (Math.abs(f - vu) < .01) return; vu = f; const n = Math.floor(f), d = (i, o) => { g.globalAlpha = o; g.drawImage(PL[nom], (i % 7) * 640, Math.floor(i / 7) * 640, 640, 640, 0, 0, 640, 640); }; g.clearRect(0, 0, 640, 640); d(n, 1); if (f - n > .02) d(n + 1, f - n); }; return c; }
/* ---------- scène 3D précalculée : le citron ouvre le nuage ---------- */
const CH = window.CHRONO || { images: 0 }, TS = T[10] - (CH.avance || .35);
function film3d(parent, w, r) { const c = el(parent, 'abs', '', 'canvas'); c.width = 1280; c.height = 720; const h = w * 9 / 16; px(c, -w / 2, -h / 2, w, h); c.style.borderRadius = r + 'px'; const g = c.getContext('2d'); let vu = -1; suivis.push(c);
  c.montre = f => { f = borne(f, 0, CH.images - 1); if (Math.abs(f - vu) < .01 || !CH.images) return; vu = f; const n = Math.floor(f); g.globalAlpha = 1; g.imageSmoothingQuality = 'high'; g.drawImage(PL['s' + n], 0, 0, 1280, 720); if (f - n > .02 && PL['s' + (n + 1)]) { g.globalAlpha = f - n; g.drawImage(PL['s' + (n + 1)], 0, 0, 1280, 720); } }; return c; }
/* ---------- les trois cartes ---------- */
const MOTS = [['citron', 'Citron', '#ffd21f'], ['cle', 'Clé', '#ffb84d'], ['nuage', 'Nuage', '#d9fff0']];
function trio(parent) { const p = persp(parent, 1900, 540), G = { base: '' };      // chaque carte a son propre espace 3D : deux plans qui se croisent seraient découpés
  const l = MOTS.map(([n, mot, c]) => { const g = el(p, 'abs'), o = { g };          // un seul plan par carte : dos ou face selon l'angle
    const f = (h, bg) => { const e = el(g, 'verre', h); px(e, -215, -280, 430, 560); css(e, { borderColor: 'rgba(150,255,212,.42)', boxShadow: '0 0 60px rgba(124,255,201,.16)', ...(bg ? { background: bg } : {}) }); suivis.push(e); return e; };
    o.dos = f('<div style="position:absolute;width:100%;top:150px;text-align:center;font-size:250px;color:rgba(124,255,201,.8)">?</div><div style="position:absolute;inset:18px;border-radius:26px;border:1.5px solid rgba(124,255,201,.2)"></div>', 'linear-gradient(155deg,#25503f 0%,#11291f 50%,#0a1a14 100%)');
    o.face = f(`<div style="position:absolute;width:100%;bottom:44px;text-align:center;font-size:84px">${mot}</div>`, `radial-gradient(420px 380px at 50% 38%, ${c}52, transparent 75%), linear-gradient(155deg,#25503f,#0f261d 60%,#0a1a14)`);
    const s = el(o.face, 'abs'); css(s, { left: '213px', top: '203px' }); o.s = s; o.o = objet(s, n, 520); return o; });
  return { p, G, l, pose(k, t, x, y, z, ry, face, e = 1) { const o = l[k], a = 180 * face, f = Math.cos((a + ry) * Math.PI / 180) < 0, b = a + ry - (f ? 180 : 0); voir(o.dos, !f); voir(o.face, f); o.g.style.transform = G.base + ' ' + t3(x, y, z, 0, b, 0, e); if (f) { const q = ressort(t, o.t0 ?? -9, 1.3, 6); o.o.tourne(12 * Math.sin(t * 1.1 + k * 2)); o.s.style.transform = `translate(${-b * 1.6}px,${7 * Math.sin(t * 1.5 + k)}px) scale(${.7 + .3 * q})`; } } }; }
/* ---------- titre de chapitre : gros au centre, puis rangé en haut ---------- */
function chapitre(S, i, n, nom, sombre) { const e = el(S, 'pastille', `<span style="opacity:.55;margin-right:.32em">${n}</span>${nom}`); css(e, { left: '960px', top: '540px', height: '250px', padding: '0 110px', fontSize: '138px', zIndex: 8, ...(sombre ? { background: 'linear-gradient(155deg,#1b3a2f,#0b1b15)', color: '#fff', border: '2px solid rgba(190,255,228,.26)' } : { background: '#fff', color: 'var(--encre)', boxShadow: '0 30px 80px rgba(12,60,42,.18)' }) }); suivis.push(e);
  return t => { const a = T[i] - .1, m = io3(P(t, T[i + 1] - .42, T[i + 1] + .08)), k = ressort(t, a, 1.5, 8) * mix(1 + .03 * (t - a), .33, m); css(e, { transform: `translate(-50%,-50%) translateY(${-452 * m}px) scale(${k})`, opacity: P(t, a, a + .08) }); return m; }; }
const ICO = { image: '<rect x="8" y="16" width="84" height="68" rx="14"/><circle cx="34" cy="40" r="8"/><path d="M14 76l26-24 16 14 14-12 18 18"/>', paquets: '<rect x="8" y="30" width="24" height="40" rx="7"/><rect x="38" y="30" width="24" height="40" rx="7"/><rect x="68" y="30" width="24" height="40" rx="7"/>', rappels: '<path d="M84 50a34 34 0 1 1-10-24"/><path d="M78 8v20H58"/><path d="M50 32v20l13 9"/>', test: '<path d="M34 36c0-24 34-22 34-1 0 15-17 14-17 29"/><path d="M51 82v.5" stroke-width="11"/>' };
const ico = (n, c, s, w = 7) => `<svg viewBox="0 0 100 100" width="${s}" height="${s}" style="position:static" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${ICO[n]}</svg>`;

/* ================= scènes ================= */
/* 1. les trois mots, 2. le compte à rebours */
const S1 = scene('nuit'), lam1 = lames(S1), C1 = trio(S1), voile = el(S1, 'scene'); voile.style.background = 'radial-gradient(1100px 620px at 50% 50%, rgba(5,13,10,.62), rgba(5,13,10,.12))';
C1.l.forEach((o, k) => o.t0 = M(1, k) + .06);
const x0 = bloc(S1, 0, 0, ['Retenez', 'ces trois mots.'], 330, 190, 190), x2 = bloc(S1, 2, 0, ['Dans cinquante secondes,', `je vous les redemande.`], 170, 112, 98);
/* 3. facile ? */
const S2 = scene('vert'), pan2 = el(S2, 'abs'), y3 = 380, x3a = bloc(pan2, 3, 0, [`Facile${NB}?`], 350, 0, 330), x3b = bloc(pan2, 3, 1, ['Pas si sûr.'], 370, 0, 290, { trait: '#ffd21f' }); x3b.b.style.left = '2300px';
const vit = Array.from({ length: 16 }, (_, i) => { const e = el(S2, 'abs'); px(e, 0, 60 + i * 62 + 20 * alea(i), 300 + 500 * alea(i + 40), 4); css(e, { borderRadius: '2px', background: 'linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.55))' }); return e; });
/* 4. le tri */
const S3 = scene('clair'), sat3 = satellites(S3, '#0c2019', [['bille', 90, 130, 70, 1], ['anneau', 780, 960, 56, .7], ['eclat', 860, 190, 54, .6]]), x4 = bloc(S3, 4, 0, ['Votre cerveau', 'a déjà commencé', 'à faire le tri.'], 372, 124, 106, { x: 120 });
const SOUV = ['Le prénom du voisin', 'Où sont vos clés', 'Le code du portail', 'Mardi, 14 h', 'La fin du film', 'Ce qu’il a dit', 'Le repas de lundi', 'Un mot de passe', 'Rappeler Mamie', 'La page 12', 'Un visage', 'Le nom de la rue', 'Cette chanson', 'Le parking, niveau 2'], GARDE = [1, 8];
const fiches = SOUV.map((s, i) => { const e = el(S3, 'blanc', `<div style="position:absolute;left:30px;top:32px;width:44px;height:44px;border-radius:14px;background:${GARDE.includes(i) ? '#10a56d' : '#cfe0d8'}"></div><div style="position:absolute;left:98px;top:33px;font-size:42px;font-weight:600;letter-spacing:-.03em;white-space:nowrap">${s}</div>`); px(e, -270, -54, 540, 108); suivis.push(e); return e; });
const scan = el(S3, 'abs'); px(scan, 1130, 516, 740, 8); css(scan, { borderRadius: '4px', background: 'linear-gradient(90deg, rgba(16,165,109,0), #10a56d 20%, #10a56d 80%, rgba(16,165,109,0))', zIndex: 4 });
const cpt = [['Gardés', '#10a56d', '#fff', 1270], ['Oubliés', '#0c2019', '#fff', 1670]].map(([n, b, c, x]) => { const e = el(S3, 'pastille num', ''); css(e, { left: x + 'px', top: '930px', height: '92px', padding: '0 40px', background: b, color: c, fontSize: '50px', zIndex: 6 }); e.n = n; suivis.push(e); return e; });
/* 5. la courbe de l'oubli */
const S4 = scene('nuit'), lam4 = lames(S4), P4 = persp(S4), G4 = D3(el(P4, 'abs')), cg = el(G4, 'verre'); px(cg, -690, -330, 1380, 660); suivis.push(cg);
const VX = p => 110 + p * 1150, VY = v => 560 - v * 4.1, oubli = p => 32.5 + 67.5 * Math.exp(-3.93 * p);
cg.innerHTML = `<svg width="1380" height="660"><defs><linearGradient id="aire" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7cffc9" stop-opacity=".38"/><stop offset="1" stop-color="#7cffc9" stop-opacity="0"/></linearGradient></defs>${[25, 50, 75, 100].map(v => `<path d="M110 ${VY(v)}H1270" stroke="rgba(190,255,228,.10)" stroke-width="2"/>`).join('')}<path d="M110 560H1290" stroke="rgba(190,255,228,.35)" stroke-width="3"/><path id="aire4" fill="url(#aire)"/><path id="trait4" fill="none" stroke="#7cffc9" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>${[[0, 'Maintenant'], [.22, '20 min'], [.45, '1 heure'], [.95, '1 jour']].map(([p, s]) => `<path d="M${VX(p)} 552v16" stroke="rgba(190,255,228,.6)" stroke-width="3"/><text x="${VX(p)}" y="612" text-anchor="middle" font-size="34" font-weight="600" letter-spacing="-1" fill="rgba(255,255,255,.72)">${s}</text>`).join('')}</svg>`;
const aire4 = cg.querySelector('#aire4'), trait4 = cg.querySelector('#trait4'), pt4 = el(cg, 'abs'); px(pt4, -60, -60, 120, 120); pt4.style.background = 'radial-gradient(circle, #fff 0 13%, #7cffc9 14% 21%, rgba(124,255,201,.4) 23%, rgba(124,255,201,0) 60%)'; suivis.push(pt4);
const nb4 = el(cg, 'txt num'), lg4 = el(cg, 'txt', 'encore en mémoire'); css(nb4, { right: '70px', top: '60px', fontSize: '190px', textAlign: 'right' }); css(lg4, { right: '76px', top: '250px', fontSize: '40px', fontWeight: 500, letterSpacing: '-.02em', color: 'rgba(255,255,255,.65)' });
const src4 = el(S4, 'txt', 'Mesures d’Ebbinghaus, 1885 : listes de syllabes apprises par cœur'); css(src4, { left: 0, width: W + 'px', textAlign: 'center', top: '1026px', fontSize: '28px', fontWeight: 500, letterSpacing: '-.01em', color: 'rgba(255,255,255,.5)' });
const x5a = bloc(S4, 5, 0, ['En une heure,'], 62, 0, 100), x5b = bloc(S4, 5, 3, ['plus de la moitié s’efface.'], 898, 0, 100, { quand: [3, 4, 5, 6, 11].map(k => M(5, k)) }), x6a = bloc(S4, 6, 0, ['Le lendemain,'], 62, 0, 100), x6b = bloc(S4, 6, 2, ['il en reste un tiers.'], 898, 0, 100);
/* 6. le reste, jugé inutile */
const S5 = scene('clair'), x7a = bloc(S5, 7, 0, [`Le reste${NB}?`], 440, 0, 190, { x: 120 }), x7b = bloc(S5, 7, 2, ['Il l’a jugé', 'inutile.'], 350, 176, 176, { x: 120 });
const garde = [...Array(100).keys()].sort((a, b) => alea(a + 900) - alea(b + 900)).slice(0, 34), pts = Array.from({ length: 100 }, (_, i) => { const e = el(S5, 'abs'), v = garde.includes(i); px(e, 1130 + (i % 10) * 66 - 22, 240 + Math.floor(i / 10) * 66 - 22, 44, 44); css(e, { borderRadius: '50%' }); e.v = v; if (!v) suivis.push(e); return e; });
/* 7. quatre cartes */
const S6 = scene('vert'), x8a = bloc(S6, 8, 0, ['Alors,', 'on va tricher.'], 300, 210, 220), x8b = bloc(S6, 8, 4, ['Avec quatre cartes.'], 130, 0, 150), P6 = persp(S6, 2400);
const main = [['image', 'L’image'], ['paquets', 'Les paquets'], ['rappels', 'Les rappels'], ['test', 'Le test']].map(([n, s], i) => { const e = el(P6, 'verre', `<div style="position:absolute;left:34px;top:26px;font-size:84px;color:#7cffc9">${i + 1}</div><div style="position:absolute;left:0;width:100%;top:150px;text-align:center">${ico(n, '#fff', 170)}</div><div style="position:absolute;left:0;width:100%;bottom:44px;text-align:center;font-size:54px">${s}</div>`); px(e, -180, -250, 360, 500); suivis.push(e); return e; });
/* 8. l'image */
const S7 = scene('clair'), sat7 = satellites(S7, '#0c2019', [['bille', 170, 300, 96, 1.2], ['cube', 1760, 420, 88, 1], ['eclat', 200, 760, 60, .7], ['anneau', 1770, 760, 64, .8]]), P7 = persp(S7), g7 = D3(el(P7, 'abs')), cadre = el(g7, 'abs'); px(cadre, -640, -365, 1280, 730); css(cadre, { borderRadius: '46px', background: '#fff', boxShadow: '0 40px 90px rgba(12,60,42,.22)' }); const f7 = film3d(g7, 1240, 34);
const tag7 = el(S7, 'pastille', '<span style="color:#7cffc9">1</span><span style="margin-left:.4em">L’image</span>'); css(tag7, { left: '960px', top: '88px', height: '84px', padding: '0 38px', fontSize: '46px', background: 'var(--encre)', color: '#fff' });
const ok7 = el(g7, 'pastille', '<svg style="position:static" width="58" height="58" viewBox="0 0 58 58"><path d="M12 31l12 12 23-27" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg><span style="margin-left:14px">Gardé</span>'); css(ok7, { left: '-720px', top: '-405px', height: '116px', padding: '0 46px 0 36px', fontSize: '62px', background: '#10a56d', color: '#fff', boxShadow: '0 20px 50px rgba(16,165,109,.4)' }); suivis.push(ok7);
const x10 = bloc(S7, 10, 0, ['Un citron, avec une clé, ouvre un nuage.'], 912, 0, 86), x11a = bloc(S7, 11, 0, ['C’est absurde.'], 906, 0, 104), x11b = bloc(S7, 11, 2, ['Donc ça reste.'], 906, 0, 104, { trait: '#10a56d' });
/* 9. les paquets */
const S8 = scene('nuit'), lam8 = lames(S8), ch2 = chapitre(S8, 12, 2, 'Les paquets', true), NUM = '0639980415', tuiles = Array.from({ length: 5 }, (_, g) => { const e = el(S8, 'verre'); px(e, 960 + (g - 2) * 330 - 146, 350, 292, 300); suivis.push(e); return e; });
const chif = [...NUM].map((c, i) => { const e = el(S8, 'txt num', c); css(e, { left: '-90px', top: '-115px', width: '180px', textAlign: 'center', fontSize: '218px', zIndex: 3 }); suivis.push(e); return e; });
const x13a = bloc(S8, 13, 0, ['Dix chiffres d’un coup, c’est trop.'], 850, 0, 104), x13b = bloc(S8, 13, 6, ['Deux par deux, ça passe.'], 850, 0, 104, { trait: '#7cffc9' });
/* 10. les rappels */
const S9 = scene('clair'), sat9 = satellites(S9, '#0c2019', [['cube', 120, 210, 78, 1], ['bille', 120, 860, 84, 1.2], ['eclat', 1820, 260, 58, .7]]), ch3 = chapitre(S9, 14, 3, 'Les rappels', false), P9 = persp(S9), g9 = D3(el(P9, 'abs')), c9 = el(g9, 'blanc'); px(c9, -760, -310, 1520, 620); suivis.push(c9);
const GX = x => 90 + x * 1340, GY = v => 540 - v * 3.7, XR = [.17, .42, .74], KR = [9, 4.6, 2, .8], BR = 14;
const seg9 = [0, ...XR].map((a, i) => { const z = XR[i] ?? 1, l = []; for (let n = 0; n <= 40; n++) { const x = a + (z - a) * n / 40; l.push([x, BR + (100 - BR) * Math.exp(-KR[i] * (x - a))]); } return l; });
const sans9 = 'M' + Array.from({ length: 80 }, (_, n) => { const x = n / 79; return `${GX(x).toFixed(1)} ${GY(BR + (100 - BR) * Math.exp(-KR[0] * x)).toFixed(1)}`; }).join('L');
c9.innerHTML = `<svg width="1520" height="620"><defs><linearGradient id="aire9" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10a56d" stop-opacity=".28"/><stop offset="1" stop-color="#10a56d" stop-opacity="0"/></linearGradient></defs><path d="M90 540H1450" stroke="#c4d6cd" stroke-width="3"/><path id="sans9" d="${sans9}" fill="none" stroke="#a9bfb4" stroke-width="5" stroke-dasharray="4 16" stroke-linecap="round"/><path id="fond9" fill="url(#aire9)"/><path id="trait9" fill="none" stroke="#10a56d" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const trait9 = c9.querySelector('#trait9'), fond9 = c9.querySelector('#fond9'), pt9 = el(c9, 'abs'); px(pt9, -60, -60, 120, 120); pt9.style.background = 'radial-gradient(circle, #fff 0 12%, #10a56d 13% 24%, rgba(16,165,109,.3) 26%, rgba(16,165,109,0) 60%)'; suivis.push(pt9);
const jr9 = ['Demain', '3 jours', '1 semaine'].map((s, i) => { const e = el(c9, 'pastille', s); css(e, { left: GX(XR[i]) + 'px', top: '70px', height: '84px', padding: '0 34px', fontSize: '46px', background: 'var(--encre)', color: '#fff' }); suivis.push(e); return e; }), sr9 = el(c9, 'txt', 'sans rappel'); css(sr9, { left: GX(.60) + 'px', top: '432px', fontSize: '36px', fontWeight: 500, letterSpacing: '-.02em', color: '#8aa297' });
const x16 = bloc(S9, 16, 0, ['À chaque fois, la courbe remonte.'], 915, 0, 98, { trait: '#10a56d' });
/* 11. le test */
const S10 = scene('vert'), ch4 = chapitre(S10, 17, 4, 'Le test', false), P10 = persp(S10, 2200), g10 = { base: '' };
const jauge = `<div style="position:absolute;left:54px;bottom:112px;font-size:34px;font-weight:500;letter-spacing:-.02em;color:rgba(255,255,255,.6)">Mémoire</div><div style="position:absolute;left:54px;right:54px;bottom:60px;height:30px;border-radius:15px;background:rgba(255,255,255,.13)"></div><div class="j" style="position:absolute;left:54px;bottom:60px;height:30px;width:30px;border-radius:15px;background:linear-gradient(90deg,#10a56d,#7cffc9)"></div>`;
const deux = [[`Relire`, Array.from({ length: 5 }, (_, i) => `<div style="position:absolute;left:54px;top:${196 + i * 52}px;height:24px;width:${[600, 540, 610, 480, 330][i]}px;border-radius:12px;background:rgba(255,255,255,.22)"></div><div class="s" style="position:absolute;left:46px;top:${186 + i * 52}px;height:44px;width:${[616, 556, 626, 496, 346][i]}px;border-radius:10px;background:rgba(255,210,31,.55);transform-origin:0 50%"></div>`).join('')],
  ['Chercher', ['C _ _ _ _ _', 'C _ _', 'N _ _ _ _'].map((s, i) => `<div class="m num" style="position:absolute;left:54px;top:${184 + i * 88}px;font-size:76px;letter-spacing:.02em;white-space:nowrap;color:#fff">${s}</div>`).join('')]].map(([n, h], i) => { const e = el(P10, 'verre', `<div style="position:absolute;left:54px;top:46px;font-size:92px">${n}</div>${h}${jauge}`); px(e, -360, -320, 720, 640); suivis.push(e); e.j = e.querySelector('.j'); suivis.push(e.j); e.s = [...e.querySelectorAll('.s,.m')]; return e; });
const x18a = bloc(S10, 18, 0, ['Relire, ça rassure.'], 905, 0, 104), x18b = bloc(S10, 18, 3, ['Chercher, ça muscle.'], 905, 0, 104, { trait: '#ffd21f' });
/* 12. la question */
const S11 = scene('nuit'), lam11 = lames(S11), C11 = trio(S11), x19 = bloc(S11, 19, 1, [`Ces trois mots${NB}?`], 96, 0, 150), av = el(S11, 'txt', 'À vous.'); css(av, { left: 0, width: W + 'px', textAlign: 'center', top: '935px', fontSize: '84px', color: '#7cffc9' }); suivis.push(av);
C11.l.forEach((o, k) => o.t0 = M(20, k) + .06);
/* 13. l'image a travaillé */
const S12 = scene('vert'), P12 = persp(S12), g12 = D3(el(P12, 'abs')), k12 = el(g12, 'abs'); px(k12, -460, -270, 920, 540); css(k12, { borderRadius: '44px', background: '#fff' }); const f12 = film3d(g12, 880, 30), x21a = bloc(S12, 21, 0, ['Vous', `les aviez${NB}?`], 350, 164, 160, { x: 110 }), x21b = bloc(S12, 21, 3, ['C’est l’image', 'qui a', 'travaillé.'], 330, 138, 130, { x: 110, trait: '#ffd21f' });
/* 14. l'envoi */
const S13 = scene('clair'), sat13 = satellites(S13, '#0c2019', [['bille', 1060, 170, 84, 1.1], ['eclat', 1000, 900, 60, .8], ['cube', 1850, 960, 80, 1.2]]), x22 = bloc(S13, 22, 0, ['Envoyez', 'cette vidéo', 'à quelqu’un', 'qui oublie tout.'], 236, 144, 128, { x: 120 });
const P13 = persp(S13), chat = D3(el(P13, 'blanc')); px(chat, -330, -440, 660, 880); css(chat, { borderRadius: '56px', overflow: 'hidden' }); suivis.push(chat);
el(chat, 'abs', '<div style="position:absolute;left:44px;top:40px;width:92px;height:92px;border-radius:50%;background:linear-gradient(145deg,#ffe571,#ffd21f 50%,#e0a800)"></div><div style="position:absolute;left:158px;top:46px;font-size:42px;white-space:nowrap">Celui qui oublie tout</div><div style="position:absolute;left:158px;top:96px;font-size:30px;font-weight:500;letter-spacing:-.01em;color:#7c948a;white-space:nowrap">en ligne hier, il croit</div><div style="position:absolute;left:0;top:166px;width:656px;height:2px;background:#e2ece7"></div>');
const env = el(chat, 'abs'); px(env, 130, 220, 486, 300); css(env, { borderRadius: '36px 36px 10px 36px', background: '#10a56d' }); const vig = el(env, 'abs'); px(vig, 243, 150, 0, 0); const f13 = film3d(vig, 462, 26); el(env, 'abs', '<svg width="486" height="300"><circle cx="243" cy="150" r="46" fill="#fff"/><path d="M230 126v48l38-24z" fill="#10a56d" stroke="#10a56d" stroke-width="7" stroke-linejoin="round"/></svg>'); suivis.push(env);
const rep = el(chat, 'pastille', `Quelle vidéo${NB}?`); css(rep, { left: '44px', top: '566px', height: '104px', padding: '0 42px', fontSize: '50px', borderRadius: '36px 36px 36px 10px', background: '#e4efea', color: 'var(--encre)', transformOrigin: '0 100%' }); suivis.push(rep);
const pts13 = el(chat, 'pastille', '<i></i><i></i><i></i>'); css(pts13, { left: '44px', top: '566px', height: '84px', padding: '0 30px', borderRadius: '36px 36px 36px 10px', background: '#e4efea', transformOrigin: '0 100%' }); [...pts13.children].forEach(i => css(i, { width: '18px', height: '18px', margin: '0 6px', borderRadius: '50%', background: '#7c948a' }));
const barre = el(chat, 'abs', '<div style="position:absolute;left:32px;top:26px;font-size:36px;font-weight:500;letter-spacing:-.02em;color:#8aa297;white-space:nowrap">Message</div><div style="position:absolute;right:12px;top:12px;width:72px;height:72px;border-radius:50%;background:#10a56d"><svg width="72" height="72"><path d="M36 52V22M23 34l13-13 13 13" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg></div>'); px(barre, 40, 744, 580, 96); css(barre, { borderRadius: '48px', background: '#eef5f1' });
/* 15. et demain */
const S14 = scene('nuit'), lam14 = lames(S14), nu14 = el(S14, 'abs'), o14 = objet(nu14, 'nuage', 900), x23 = bloc(S14, 23, 0, ['Et demain,', 'redemandez-lui.'], 170, 160, 160), P14 = persp(S14), n14 = el(P14, 'verre'); px(n14, -620, -130, 1240, 260); suivis.push(n14);
n14.innerHTML = '<div style="position:absolute;left:48px;top:54px;width:152px;height:152px;border-radius:40px;background:linear-gradient(145deg,#19c486,#0a7d52)"></div><div style="position:absolute;left:58px;top:64px">' + ico('test', '#fff', 132, 8) + '</div><div style="position:absolute;left:244px;top:50px;font-size:36px;font-weight:500;letter-spacing:-.02em;color:rgba(255,255,255,.6)">Demain, 9 h</div>'; const tp14 = el(n14, 'txt'); css(tp14, { left: '242px', top: '116px', fontSize: '96px', letterSpacing: '-.04em' });
/* le compte à rebours, au-dessus de tout */
const chrono = el(stage, 'verre'); px(chrono, -400, -115, 800, 230); css(chrono, { borderRadius: '115px', zIndex: 200, background: 'linear-gradient(155deg,#1b3a2f,#0a1a14)' }); suivis.push(chrono);
const minis = [0, 1, 2].map(i => { const e = el(chrono, 'abs', '?'); px(e, 74 + i * 96, 58, 84, 112); css(e, { borderRadius: '18px', background: 'linear-gradient(155deg,#2b5a48,#12291f)', border: '2px solid rgba(190,255,228,.35)', textAlign: 'center', fontSize: '66px', lineHeight: '108px', color: '#7cffc9' }); return e; }), cd = el(chrono, 'txt num'); css(cd, { left: '392px', top: '30px', fontSize: '164px' });

/* ================= repères ================= */
const A = { rev: T[2] - .2, pil: M(2, 1) - .1, S2: T[3] - .42, whip: M(3, 1) - .2, S3: T[4] - .42, S4: T[5] - .42, S5: T[7] - .42, S6: T[8] - .42, fan: M(8, 3) + .05, S7: TS - .07, S8: T[12] - .42, S9: T[14] - .42, S10: T[17] - .42, S11: T[19] - .46, S12: T[21] - .42, S13: T[22] - .42, S14: T[23] - .42 };
const TIR = i => T[4] - .15 + i * .2, G2 = M(13, 6) - .08, ENV = M(22, 2) + .1, FRAPPE = M(23, 2) + .25;
const CR9 = [M(15, 0) + .12, M(15, 3) - .05, M(15, 6) - .05], POS9 = (() => { const k = [[T[15] - .35, 0], [CR9[0], 1]]; return k; })();
function etat9(t) { const deb = [T[15] - .2, CR9[0] + .24, CR9[1] + .24, CR9[2] + .24], fin = [CR9[0], CR9[1], CR9[2], F[16] + .1]; const l = []; let bout = [0, 100];
  for (let i = 0; i < 4; i++) { if (t < deb[i] && i) { const p = io3(P(t, fin[i - 1], deb[i])), b = seg9[i - 1][40]; bout = [b[0], mix(b[1], 100, p)]; l.push(bout); break; } const q = P(t, deb[i], fin[i]) * 40; for (let n = 0; n <= Math.floor(q); n++) l.push(seg9[i][n]); const n = Math.floor(q); bout = n < 40 ? [mix(seg9[i][n][0], seg9[i][n + 1][0], q - n), mix(seg9[i][n][1], seg9[i][n + 1][1], q - n)] : seg9[i][40]; l.push(bout); if (q < 40) break; }
  return { l, bout }; }

/* ================= la pellicule ================= */
function seek(t) {
  /* 1-2 */
  if (voir(S1, t < A.S2 + .55)) {
    lam1(t); const c = io3(P(t, -.35, T[1] - .05)), pr = P(t, A.pil, A.pil + .55); C1.G.base = t3(960 + 330 * (1 - c), mix(620, 560, c), 760 * (1 - c), 8 * (1 - c), mix(-34, 5 * Math.sin(t * .7), c), 5 * (1 - c)); voile.style.opacity = 1 - P(t, T[1] - .3, T[1] + .05); x0.pose(t, T[1] - .28);
    for (let k = 0; k < 3; k++) { const f = ressort(t, M(1, k) - .16, .95, 6.5) * (1 - io3(P(t, A.rev + k * .08, A.rev + k * .08 + .42))), q = io3(P(t, A.pil + k * .05, A.pil + k * .05 + .5)), b = Math.exp(-5 * Math.max(0, t - M(1, k) + .1)) * (t > M(1, k) - .1 ? 1 : 0);
      C1.pose(k, t, mix((k - 1) * 520, -284 + k * 96, q), mix(12 * Math.sin(t * 1.3 + k), 56, q), 110 * b * (1 - q), (k - 1) * -9 * (1 - q), f, mix(1, .2, q)); C1.l[k].g.style.opacity = 1 - P(q, .9, 1); }
    x2.pose(t, A.S2 + .1, .3);
  }
  /* compte à rebours */
  if (voir(chrono, t > A.pil + .2 && t < QUIZ + .75)) {
    const a = ressort(t, A.pil + .22, 1.4, 7), m = io3(P(t, A.S2 - .05, A.S2 + .55)), r = io3(P(t, A.S11 - .05, A.S11 + .5)), q = m * (1 - r), s = Math.ceil(borne(QUIZ - t, 0, 50) - 1e-6), z = t > QUIZ ? 1 + .1 * Math.exp(-6 * (t - QUIZ)) * Math.sin(30 * (t - QUIZ)) : 1, e = inn(P(t, QUIZ + .32, QUIZ + .68));
    css(chrono, { transform: `translate(${mix(960, 1728, q)}px,${mix(616, 88, q)}px) scale(${a * mix(1, .37, q) * z * (1 - .5 * e)})`, opacity: P(t, A.pil + .2, A.pil + .3) * (1 - e) }); const s2 = `0:${String(s).padStart(2, '0')}`; if (cd.textContent !== s2) cd.textContent = s2; cd.style.color = s <= 5 ? '#ffd21f' : '#fff';
    minis.forEach((e, i) => e.style.transform = `scale(${ressort(t, A.pil + .42 + i * .06, 1.6, 8)})`); chrono.style.zIndex = 200;
  }
  /* 3 */
  if (ouvre(S2, t, A.S2, A.S3 + .55, [960, 616, 800, 230, 115])) { const w = io3(P(t, A.whip, A.whip + .46)); pan2.style.transform = `translateX(${-2300 * w}px)`; x3a.pose(t, 1e3); x3b.pose(t, 1e3); vit.forEach((e, i) => { const v = 1 + alea(i + 80); e.style.transform = `translateX(${2300 - ((t * 420 * v + i * 311) % 3000) - 5200 * v * w * .5}px)`; e.style.opacity = .35 + .65 * Math.sin(Math.PI * w); }); }
  /* 4 */
  if (ouvre(S3, t, A.S3, A.S4 + .55, [1500, 540, 300, 60])) {
    sat3(t, A.S3 + .2); x4.pose(t, A.S4 + .05); let jetes = 0, gardes = 0; scan.style.transform = `scaleX(${out3(P(t, A.S3 + .25, A.S3 + .6))})`; scan.style.opacity = .55 + .45 * Math.exp(-14 * (((t - TIR(0) - .34) % .2 + .2) % .2));
    fiches.forEach((e, i) => { const a = TIR(i), g = GARDE.includes(i), d = P(t, a, a + .34), s = P(t, a + .34, a + (g ? .8 : .86)); if (!voir(e, d > 0 && s < 1)) return; const x = 1500, y = mix(230, 520, out3(d));
      e.style.transform = g ? `translate(${mix(x, 1270, io3(s))}px,${mix(y, 930, io3(s))}px) scale(${mix(1.06, .3, io3(s))})` : `translate(${x + (i % 3 - 1) * 26 * d + (i % 2 ? 1 : -.25) * 760 * inn(s) + 60 * s}px,${y + 760 * s * s}px) rotate(${(i % 2 ? 46 : -34) * s}deg)`; e.style.opacity = (g ? 1 : 1 - .6 * s) * P(d, 0, .35); e.style.zIndex = 3; });
    SOUV.forEach((_, i) => { if (t > TIR(i) + .4) GARDE.includes(i) ? gardes++ : jetes++; }); [[gardes, 0], [jetes * 9 + Math.floor(P(t, TIR(0), F[4]) * 8), 1]].forEach(([n, j]) => { const e = cpt[j], s = `${e.n} ${n}`; if (e.textContent !== s) e.textContent = s; e.style.transform = `translate(-50%,-50%) scale(${ressort(t, A.S3 + .35 + j * .1, 1.5, 8)})`; });
  }
  /* 5 */
  if (ouvre(S4, t, A.S4, A.S5 + .55, [1600, 930, 300, 92, 46])) {
    lam4(t); const p = .45 * io3(P(t, T[5] - .05, M(5, 6) + .35)) + .5 * io3(P(t, T[6] - .1, M(6, 6))), v = oubli(p), n = Math.max(2, Math.ceil(p * 120)), l = Array.from({ length: n + 1 }, (_, i) => `${VX(p * i / n).toFixed(1)} ${VY(oubli(p * i / n)).toFixed(1)}`).join('L');
    trait4.setAttribute('d', 'M' + l); aire4.setAttribute('d', `M${VX(0)} 560L${l}L${VX(p)} 560Z`); pt4.style.transform = `translate(${VX(p)}px,${VY(v)}px) scale(${1 + .1 * Math.sin(t * 7)})`; const s = Math.round(v) + `${NB}%`; if (nb4.textContent !== s) nb4.textContent = s; nb4.style.color = teinte([255, 255, 255], [124, 255, 201], P(100 - v, 0, 60));
    const z = io3(P(t, T[5], M(5, 5))) * (1 - io3(P(t, T[6] - .1, M(6, 3)))), e = ressort(t, A.S4 + .1, .9, 5); G4.style.transform = t3(960 + 40 * z, 530 + 120 * (1 - e), -50 + 70 * z, 9 * (1 - e) + 1.5, mix(-13, 3, P(t, A.S4, F[6])), 0);
    x5a.pose(t, T[6] - .3); x5b.pose(t, T[6] - .32); x6a.pose(t, A.S5 + .05); x6b.pose(t, A.S5 + .05); src4.style.opacity = P(t, A.S4 + .6, A.S4 + 1);
  }
  /* 6 */
  if (ouvre(S5, t, A.S5, A.S6 + .55, [960, 540, 500, 260])) { x7a.pose(t, M(7, 2) - .26); x7b.pose(t, A.S6 + .05); const ch = M(7, 5) - .02;
    pts.forEach((e, i) => { const a = ressort(t, A.S5 + .12 + .012 * (i % 10 + Math.floor(i / 10)), 1.5, 9), u = Math.max(0, t - ch - .28 * alea(i)), y = e.v ? 0 : 2600 * u * u - 150 * Math.sin(Math.PI * P(u, 0, .16)), n = P(t, M(7, 0), M(7, 1) + .1); if (!voir(e, y < 1100)) return; e.style.transform = `translate(${e.v ? 0 : (alea(i + 200) - .5) * 260 * u}px,${y}px) scale(${a * (e.v ? 1 + .12 * P(t, ch + .2, ch + .5) : 1)})`; e.style.background = e.v ? '#10a56d' : teinte([16, 165, 109], [176, 198, 188], n); }); }
  /* 7 */
  if (ouvre(S6, t, A.S6, A.S7 + .6, [1430, 540, 660, 660, 60])) { x8a.pose(t, M(8, 4) - .26); x8b.pose(t, T[9] - .3); const un = io3(P(t, T[9] - .34, T[9] + .16));
    main.forEach((e, i) => { const a = ressort(t, A.fan + .06 * i, 1.0, 6), o = io3(P(t, M(8, 4) - .1, M(8, 5) + .3)), r = mix((i - 1.5) * 5, (i - 1.5) * 12.4, o), R = 1830, th = r * Math.PI / 180, x = 960 + R * Math.sin(th), y = mix(1190, 650, o) + R * (1 - Math.cos(th)) + 700 * (1 - a), z = i ? 1 : 0;
      const Y = i ? y + 900 * inn(un) : mix(y, 540, un), X = i ? x : mix(x, 960, un); e.style.transform = t3(X, Y, i ? i * 2 : 10 + 60 * Math.sin(Math.PI * un), 0, i ? 0 : 360 * un, i ? r : r * (1 - un), i ? 1 : mix(1, 1.42 + .03 * (t - T[9]), un)); }); }
  /* 8 */
  if (ouvre(S7, t, A.S7, A.S8 + .55, [960, 540, 511, 710, 57])) { sat7(t, A.S7 + .25); const a = ressort(t, A.S7 + .02, 1.0, 6), f = (t - TS) * 60, g = io3(P(t, M(11, 2) - .1, M(11, 2) + .4)); f7.montre(f); g7.style.transform = t3(960, mix(620, 500, a), -260 * (1 - a) - 30 * g, 3 * (1 - a), 7 * (1 - a) + 2.4 * Math.sin((t - TS) * .8), 0, .985 + .012 * (t - TS)); css(tag7, { transform: `translate(-50%,-50%) scale(${ressort(t, A.S7 + .25, 1.5, 8)})` });
    x10.pose(t, T[11] - .28); x11a.pose(t, M(11, 2) - .26); x11b.pose(t, A.S8 + .05); css(ok7, { transform: `translateZ(60px) rotate(${-6 + 14 * (1 - ressort(t, M(11, 4) - .1, 1.6, 7))}deg) scale(${ressort(t, M(11, 4) - .1, 1.6, 7)})`, opacity: P(t, M(11, 4) - .1, M(11, 4)) }); }
  /* 9 */
  if (ouvre(S8, t, A.S8, A.S9 + .55, [965, 500, 1352, 780, 48])) { lam8(t); ch2(t); const c0 = T[13] - .05, trop = M(13, 5) - .05, sec = t > trop && t < G2 ? (1 - P(t, trop + .3, G2)) * 1 : 0;
    chif.forEach((e, i) => { const g = i >> 1, a = c0 + i * .055, p = out(P(t, a, a + .3)), k = io3(P(t, G2 + g * .11, G2 + g * .11 + .34)), n = Math.min(1, P(t, a, a + .2)) * (1 - k), x = mix(960 + (i - 4.5) * 146, 960 + (g - 2) * 330 + (i % 2 ? 64 : -64), k) + n * 7 * Math.sin(t * 31 + i * 2.1) + sec * 26 * Math.sin(t * 74 + i), y = 500 + n * 6 * Math.cos(t * 27 + i * 1.3) + sec * 14 * Math.cos(t * 83 + i * 2) + 160 * (1 - p) - 26 * Math.sin(Math.PI * k);
      if (!voir(e, t > a)) return; css(e, { transform: `translate(${x}px,${y}px) scale(${mix(.92, 1, k)})`, opacity: p, color: teinte(teinte([255, 255, 255], [255, 124, 104], P(t, trop - .05, trop + .12)).match(/\d+/g).map(Number), [255, 255, 255], k), filter: t > trop && k < 1 ? `blur(${3.5 * P(t, trop, trop + .3) * (1 - k)}px)` : 'none' }); });
    tuiles.forEach((e, g) => { const a = ressort(t, G2 + .08 + g * .11, 1.6, 7.5), l = Math.exp(-5 * Math.max(0, t - M(13, 10) - g * .05)) * (t > M(13, 10) + g * .05 ? 1 : 0); if (voir(e, t > G2 + .08 + g * .11)) css(e, { transform: `scale(${mix(.6, 1, a)}) translateY(${-22 * l}px)`, opacity: borne(a * 1.5), borderColor: `rgba(124,255,201,${.24 + .7 * l})` }); });
    x13a.pose(t, G2 - .22); x13b.pose(t, A.S9 + .05); }
  /* 10 */
  if (ouvre(S9, t, A.S9, A.S10 + .55, [960, 499, 1616, 304, 40])) { sat9(t, A.S9 + .3); const m = ch3(t), { l, bout } = etat9(t), s = l.map(([x, v]) => `${GX(x).toFixed(1)} ${GY(v).toFixed(1)}`).join('L'), e = ressort(t, T[15] - .36, 1.1, 7);
    if (voir(g9, t > T[15] - .36)) { g9.style.transform = t3(960, 520 + 500 * (1 - e), 0, 10 * (1 - e) + 1, mix(-6, 5, P(t, T[15], F[16])), 0); trait9.setAttribute('d', 'M' + s); fond9.setAttribute('d', `M${GX(0)} 540L${s}L${GX(bout[0])} 540Z`); pt9.style.transform = `translate(${GX(bout[0])}px,${GY(bout[1])}px) scale(${1 + .1 * Math.sin(t * 7)})`; c9.querySelector('#sans9').style.opacity = P(t, CR9[0] + .1, CR9[0] + .5); sr9.style.opacity = P(t, CR9[1], CR9[1] + .3);
      jr9.forEach((p, i) => { const a = ressort(t, CR9[i] + .02, 1.6, 8); css(p, { transform: `translate(-50%,-50%) translateY(${50 * (1 - a) + (t > CR9[i] ? 0 : 0)}px) scale(${a})` }); }); }
    x16.pose(t, A.S10 + .05); }
  /* 11 */
  if (ouvre(S10, t, A.S10, A.S11 + .55, [960, 963, 700, 120])) { ch4(t); const f = io3(P(t, M(18, 3) - .3, M(18, 3) + .2)), e = ressort(t, T[18] - .34, 1.1, 7); g10.base = t3(960, 505 + 1150 * (1 - e), 0, 0, mix(7, -7, f), 0);
    deux.forEach((c, i) => { const v = i ? f : 1 - f; c.style.transform = g10.base + ' ' + t3((i ? 1 : -1) * mix(470, 440, v), 0, mix(-240, 60, v), 0, (i ? -1 : 1) * 10 * (1 - v)); c.style.opacity = mix(.42, 1, v); const q = i ? .12 + .8 * ressort(t, M(18, 5) - .1, 1.1, 5) * (t > M(18, 5) - .1 ? 1 : 0) : .12 + .04 * P(t, T[18], M(18, 2)); c.j.style.width = 612 * q + 'px';
      c.s.forEach((x, n) => i ? css(x, { opacity: .35 + .65 * P(t, M(18, 3) + n * .14, M(18, 3) + n * .14 + .15), transform: `translateX(${8 * Math.exp(-6 * Math.max(0, t - M(18, 3) - n * .14)) * Math.sin(40 * t) * (t > M(18, 3) + n * .14 ? 1 : 0)}px)` }) : x.style.transform = `scaleX(${io3(P(t, T[18] + n * .17 - .1, T[18] + n * .17 + .2))})`); });
    x18a.pose(t, M(18, 3) - .26); x18b.pose(t, A.S11 + .05); }
  /* 12 */
  if (ouvre(S11, t, A.S11, A.S12 + .6, [1728, 88, 296, 85, 42])) { lam11(t); x19.pose(t, T[20] - .3); const n = QUIZ + .34; C11.G.base = t3(960, 560, 0, 0, 5 * Math.sin((t - n) * .7));
    for (let k = 0; k < 3; k++) { const a = ressort(t, n + k * .07, .9, 6), f = ressort(t, M(20, k) - .16, .95, 6.5), b = t > M(20, k) - .1 ? Math.exp(-5 * (t - M(20, k) + .1)) : 0, w = io3(P(t, A.S12 - .15, A.S12 + .4)), i = Math.floor((t - n - .55) / .72), h = i === k || i === k + 3 ? Math.sin(Math.PI * ((t - n - .55) / .72 % 1)) * (t < T[20] - .25 ? 1 : 0) : 0; if (voir(C11.l[k].g, t > n + k * .07)) C11.pose(k, t, (k - 1) * 520 * mix(a, .1, w), 56 * (1 - a) + 12 * Math.sin(t * 1.3 + k) - 34 * h, 110 * b + 50 * h, (k - 1) * -9, f, mix(.2, 1, a)); }
    const q = P(t, F[19] + .15, T[20] - .25); css(av, { opacity: fondu(t, F[19] + .1, T[20] - .3, .2), transform: `scale(${1 + .05 * Math.sin(t * 5)})` }); }
  /* 13 */
  if (ouvre(S12, t, A.S12, A.S13 + .55, [960, 560, 430, 560])) { const a = ressort(t, A.S12 + .05, .9, 5.5); f12.montre(1e4); g12.style.transform = t3(mix(960, 1430, a), 540 + 8 * Math.sin(t * 1.4), -400 * (1 - a), 0, mix(30, -11 + 2 * Math.sin(t), a), 1.5, .9 + .015 * (t - A.S12)); x21a.pose(t, M(21, 3) - .26); x21b.pose(t, A.S13 + .05); }
  /* 14 */
  if (ouvre(S13, t, A.S13, A.S14 + .55, [1449, 544, 904, 530, 44])) { sat13(t, A.S13 + .25); x22.pose(t, A.S14 + .05); f13.montre(1e4); const a = ressort(t, A.S13 + .06, .95, 6), e = ressort(t, ENV, 1.15, 6.5), cl = Math.sin(Math.PI * P(t, ENV - .14, ENV + .06)); chat.style.transform = t3(1450, 540 + 700 * (1 - a), 0, 6 * (1 - a), mix(-20, -7 + 2 * Math.sin(t * .9), a), 1);
    css(env, { transform: `translate(${40 * (1 - e)}px,${430 * (1 - e)}px) scale(${mix(.35, 1, e)})`, opacity: P(t, ENV, ENV + .08), transformOrigin: '90% 100%' }); barre.lastChild.style.transform = `scale(${1 - .16 * cl})`; const d = M(22, 6) - .35, r = M(22, 6) + .28; voir(pts13, t > d && t < r); css(pts13, { display: t > d && t < r ? 'flex' : 'none', transform: `scale(${ressort(t, d, 1.6, 9)})` }); [...pts13.children].forEach((i, n) => i.style.transform = `translateY(${-9 * Math.max(0, Math.sin(t * 13 - n * .9))}px)`); css(rep, { display: t > r ? 'flex' : 'none', transform: `scale(${ressort(t, r, 1.6, 8)})` }); }
  /* 15 */
  if (ouvre(S14, t, A.S14, 1e4, [1270, 588, 340, 104])) { lam14(t); x23.pose(t, 1e4); const a = ressort(t, M(23, 1) + .1, 1.0, 6); nu14.style.transform = `translate(${1540 - 14 * (t - A.S14)}px,${860 + 12 * Math.sin(t)}px)`; nu14.style.opacity = .16 * P(t, A.S14 + .3, A.S14 + 1.2); o14.tourne(12 * Math.sin(t * .6)); if (voir(n14, t > M(23, 1) + .1)) n14.style.transform = t3(960, 730 + 420 * (1 - a), 0, 14 * (1 - a), 3 * Math.sin(t * .9), 0);
    const s = `Citron, clé, et…`, n = Math.floor(P(t, FRAPPE, FRAPPE + .95) * s.length + 1e-6), cur = n < s.length || Math.floor((t - FRAPPE) * 2.2) % 2 === 0, h = `${s.slice(0, n)}<span style="display:inline-block;width:8px;height:82px;margin-left:10px;vertical-align:-10px;border-radius:4px;background:#7cffc9;opacity:${cur ? 1 : 0}"></span>`; if (tp14.memo !== h) { tp14.innerHTML = h; tp14.memo = h; } }
}

/* ================= partition des bruitages ================= */
son(.05, 'nappe'); [0, 1, 2].forEach(k => { son(M(1, k) - .12, 'carte', { k }); son(M(20, k) - .12, 'carte', { k, fin: 1 }); son(A.rev + k * .08 + .1, 'retourne', { k }); }); son(A.pil, 'passe', { d: .6 }); son(A.pil + .45, 'pose');
['S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'S10', 'S11', 'S12', 'S13', 'S14'].forEach(k => son(A[k], 'fenetre', { d: .52 })); son(A.whip, 'passe', { d: .46 }); son(M(3, 1), 'pose');
SOUV.forEach((_, i) => son(TIR(i) + .33, GARDE.includes(i) ? 'garde' : 'jette', { i })); son(T[5], 'chute', { d: M(5, 6) + .35 - T[5] }); son(M(5, 6) + .3, 'pose'); son(T[6], 'chute', { d: M(6, 6) - T[6], b: 1 }); for (let i = 0; i < 16; i++) son(M(7, 5) + .02 + i * .02, 'grain', { i });
[0, 1, 2, 3].forEach(i => son(A.fan + .06 * i, 'distribue', { i })); son(M(8, 4), 'eventail'); son(T[9] - .3, 'passe', { d: .5 }); son(T[9], 'chapitre', { n: 0 }); [[12, 1], [14, 2], [17, 3]].forEach(([i, n]) => { son(T[i] - .1, 'chapitre', { n }); son(T[i + 1] - .4, 'range'); });
if (CH.images) { [.12, .5, .8].forEach(k => son(TS + CH.arrive * k, 'saut')); son(TS + CH.entre + .3, 'serrure'); son(TS + CH.tourne + .12, 'cliquet'); son(TS + CH.ouvre, 'porte'); } son(M(11, 4) - .08, 'garde', { i: 9 });
for (let i = 0; i < 10; i++) son(T[13] - .05 + i * .055, 'chiffre', { i }); son(M(13, 5), 'trop'); for (let g = 0; g < 5; g++) son(G2 + .2 + g * .11, 'paquet', { i: g }); son(M(13, 10), 'garde', { i: 4 });
CR9.forEach((t, i) => son(t, 'rebond', { i })); for (let n = 0; n < 5; n++) son(T[18] + n * .17 - .1, 'feutre', { i: n }); [0, 1, 2].forEach(n => son(M(18, 3) + n * .14, 'chiffre', { i: n * 3 })); son(M(18, 5) - .1, 'muscle');
for (let s = 5; s > 0; s--) son(QUIZ - s, 'seconde', { i: s }); son(QUIZ, 'zero'); [0, 1, 2].forEach(k => son(QUIZ + .34 + k * .07, 'distribue', { i: k })); for (let i = 0, t = QUIZ + .34 + .55 + .2; t < T[20] - .4; t += .72, i++) son(t, 'attente', { i });
son(ENV - .04, 'clic'); son(ENV, 'envoi'); son(M(22, 6) + .28, 'message'); son(M(23, 1) + .15, 'notif'); for (let i = 0; i < 15; i++) if (i !== 7 && i !== 12) son(FRAPPE + i * .95 / 16, 'touche', { i });
window.INFO = { duree: DUREE, sons: SONS, reperes: { mots: T[1], pilule: A.pil, facile: A.S2, tri: A.S3, courbe: A.S4, reste: A.S5, triche: A.S6, image: A.S7, paquets: A.S8, rappels: A.S9, test: A.S10, question: A.S11, zero: QUIZ, reponse: M(20, 0), travail: A.S12, envoi: A.S13, demain: A.S14 }, depart: DEPART, annonce: F[2] };

window.pret = (async () => {
  await Promise.all([document.fonts.load('700 100px Geist'), ...MOTS.map(([n]) => charge(n, `../assets/memoire/${n}.webp`)), ...Array.from({ length: CH.images }, (_, i) => charge('s' + i, `../build/scene/${String(i).padStart(3, '0')}.jpg`))]); seek(0);
})();
