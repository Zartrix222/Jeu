// « Pourquoi tu scrolles encore ? » : toute la vidéo est un fil qu'on fait défiler, puis qui s'arrête.
// Les instants viennent de assets/scroll/voix.js : M(ligne, mot) = moment où le mot est prononcé.
const T = VOIX.map(l => l.t), F = VOIX.map(l => l.t + l.dur), M = (i, k) => VOIX[i].mots[k][1];
const DUREE = Math.ceil(F[12] + 3.6);
const SONS = [];                                    // bruitages, relus par scroll_audio.py
const son = (t, type, o = {}) => SONS.push({ t: +t.toFixed(3), type, ...o });
const glisse = p => { const q = p * p * (3 - 2 * p); return 1 - (1 - q) ** 2.2; };          // coup de pouce
const trapeze = (p, a = .08, b = .62) => { const v = 1 / (a / 2 + (b - a) + (1 - b) / 3); return p < a ? v * p * p / (2 * a) : p < b ? v * (a / 2 + p - a) : v * (a / 2 + b - a + (1 - b) / 3 * (1 - (1 - (p - b) / (1 - b)) ** 3)); };
const teinte = (a, b, p) => `rgb(${a.map((x, i) => Math.round(mix(x, b[i], p)))})`;
const INK = [15, 13, 18], CREME = [243, 236, 225];
const derive = (t, a, d = 4, k = .025) => 1 + k * P(t, a, a + d);

/* un bloc de texte dont chaque mot arrive quand il est dit */
function parle(parent, i, k, l, y, pas, taille, o = {}) {
  const b = el(parent, 'abs'); css(b, { width: W + 'px', height: H + 'px', color: o.c || 'inherit', transformOrigin: '50% 25%' });
  const L1 = lignes(b, l, 80, y, pas, taille); const m = mots(L1);
  return { b, L1, m, a: M(i, k), pose(t, fin, d = .3) {
    if (!voir(b, t > this.a - .15 && t < fin + d)) return; const s = P(t, fin, fin + d);
    css(b, { opacity: 1 - s, transform: `translateY(${-70 * inn(s)}px) scale(${derive(t, this.a)})` });
    m.forEach((e, n) => pousse(e, t, M(i, k + n) - .07, { y: 60, d: .5 })); } };
}
function telephone(parent, w, h) {                  // téléphone 3D : tranches empilées + écran
  const g = el(parent, 'abs'); g.style.transformStyle = 'preserve-3d'; const NL = 10, e = 14, R = 62;
  const ombre = el(g, 'layer'); px(ombre, -w * .82, -h * .56, w * 1.64, h * 1.24); ombre.style.background = 'radial-gradient(closest-side, rgba(40,20,12,.5), rgba(40,20,12,.2) 62%, transparent)'; ombre.style.transform = 'translateZ(-60px)';
  for (let i = 0; i < NL; i++) { const c = el(g, 'layer'); px(c, -w / 2 - e, -h / 2 - e, w + 2 * e, h + 2 * e); css(c, { borderRadius: R + e + 'px', transform: `translateZ(${(i - NL + 1) * 4.2}px)`, background: i === NL - 1 ? '#0a080c' : 'linear-gradient(120deg,#6b5f66,#2b252b 40%,#8a7c82 60%,#3a3238)' }); }
  const ecran = el(g, 'layer'); px(ecran, -w / 2, -h / 2, w, h); css(ecran, { borderRadius: R + 'px', overflow: 'hidden', transform: 'translateZ(1px)', background: '#0f0d12' }); suivis.push(ecran);
  return { g, ecran, ombre, pose: o => g.style.transform = `translate3d(${o.x}px,${o.y}px,0) scale(${o.k || 1}) rotateX(${o.rx || 0}deg) rotateY(${o.ry || 0}deg) rotateZ(${o.rz || 0}deg)` };
}
const persp = (parent, y) => { const p = el(parent, 'abs'); css(p, { width: W + 'px', height: H + 'px', perspective: '2400px', perspectiveOrigin: `540px ${y}px` }); return p; };
function verrou(ecran, heure) {                     // écran verrouillé ; le point bas du « : » est repéré pour la bille
  const v = el(ecran, 'abs'), [a, b] = heure.split(':'), w = ecran.offsetWidth; css(v, { width: '100%', height: '100%', background: 'radial-gradient(420px 620px at 70% 12%, #55303a, #2a1822 55%, #150f17)', color: '#f3ece1' });
  el(v, 'abs', `<svg width="${w}" height="820"><rect x="${w / 2 - 62}" y="22" width="124" height="34" rx="17" fill="#000"/></svg>`);
  const f = (s, o) => { const t = el(v, 'txt', s); css(t, { fontSize: '128px', top: '150px', ...o }); return t; };
  f(a, { right: w / 2 + 18 + 'px' }); f(b, { left: w / 2 + 18 + 'px' });
  const p = y => { const d = el(v, 'abs'); px(d, w / 2 - 10, y, 20, 20); css(d, { borderRadius: '50%', background: '#f3ece1' }); return d; };
  p(196); return { v, bas: p(238) };
}

/* ---------- les publications du fil ---------- */
const coeur = 'M100 178C40 136 14 104 14 66 14 38 36 18 62 18c17 0 30 8 38 22 8-14 21-22 38-22 26 0 48 20 48 48 0 38-26 70-86 112Z';
const SVG = (c, vb = '0 0 1080 1920') => `<svg class="abs" viewBox="${vb}" width="1080" height="1920">${c}</svg>`;
const POSTS = [
  ['verm', '<circle cx="540" cy="1040" r="190" fill="#f3ece1"/><path d="M490 940v200l165-100z" fill="#ff5324" stroke="#ff5324" stroke-width="26" stroke-linejoin="round"/>'],
  ['arche'], ['verre'], ['chrome'],
  ['cream', `<g transform="translate(240,600) scale(3)"><path d="${coeur}" fill="#ff5324"/></g>`],
  ['dark', Array.from({ length: 15 }, (_, i) => { const h = 160 + 520 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * .6)); return `<rect x="${120 + i * 58}" y="${930 - h / 2}" width="30" height="${h}" rx="15" fill="${i % 4 ? '#f3ece1' : '#ff5324'}"/>`; }).join('')],
  ['peche', '<circle cx="540" cy="930" r="380" fill="#ff8a5f"/><circle cx="540" cy="930" r="260" fill="#ff5324"/><circle cx="540" cy="930" r="130" fill="#f3ece1"/>'],
  ['prune', '<path d="M610 480L330 1010h190l-60 420 290-560H550z" fill="#ffb185"/>'],
  ['cream', '<g fill="#0f0d12"><rect x="250" y="640" width="580" height="130" rx="65"/><rect x="250" y="850" width="430" height="130" rx="65" fill="#ff5324"/><rect x="250" y="1060" width="510" height="130" rx="65"/></g>'],
  ['verm', '<path d="M540 560l110 250 270 28-203 180 60 266-237-140-237 140 60-266-203-180 270-28z" fill="#f3ece1"/>']];
const CAP = c => `<g fill="${c}"><circle cx="122" cy="1390" r="40"/><rect x="186" y="1358" width="300" height="24" rx="12"/><rect x="186" y="1400" width="200" height="24" rx="12" opacity=".6"/></g>`;
const IMGS = ['arche', 'verre', 'chrome'];
function post(parent, n) {
  const [c, s] = POSTS[n % POSTS.length], im = IMGS.includes(c), p = el(parent, 'post ' + (im ? '' : c));
  if (im) p.style.background = `${c === 'verre' ? 'linear-gradient(rgba(255,246,236,.55), rgba(255,246,236,0) 45%)' : 'linear-gradient(rgba(15,13,18,.35), rgba(15,13,18,0) 45%, rgba(15,13,18,.45))'}, url(../assets/${c}_v.jpg) center/cover`;
  el(p, 'abs', SVG((s || '') + CAP(['cream', 'peche', 'verre'].includes(c) ? '#0f0d12' : '#f3ece1'))); suivis.push(p); return p;
}

/* ---------- 1. la question ---------- */
const S2 = el(stage, 'scene cream'), S1 = el(stage, 'scene dark');
const bande = el(S1, 'abs'), PRE = 4; [6, 3, 4, 1].forEach((n, i) => { post(bande, n).style.top = (i - PRE) * H + 'px'; });
const q1 = lignes(bande, ['Pourquoi', 'tu scrolles', 'encore'], 90, 560, 208, 196);
const qm = el(bande, 'txt', '?'); css(qm, { fontSize: '196px', color: '#ff5324', clipPath: 'inset(-10% -10% 33% -10%)', top: 560 + 416 + 'px' });
const qp = el(bande, 'abs');
/* ---------- 2. l'heure, la notification ---------- */
const t1 = parle(S2, 1, 0, ['Tu voulais', 'juste regarder', 'l’heure.'], 190, 150, 140);
const t2 = parle(S2, 2, 0, ['Et puis, une', 'notification.'], 230, 170, 158);
const TY = 1170, p2 = persp(S2, TY), tel = telephone(p2, 420, 880), v2 = verrou(tel.ecran, '21:47');
const notif = el(tel.ecran, 'abs', '<div style="position:absolute;left:20px;top:20px;width:68px;height:68px;border-radius:18px;background:#ff5324"></div><svg style="position:absolute;left:38px;top:36px" width="34" height="36"><path d="M4 3v30l27-15z" fill="#fff"/></svg><div style="position:absolute;left:106px;top:24px;font-size:27px;letter-spacing:-.02em">Nouvelle vidéo</div><div style="position:absolute;left:106px;top:60px;font-size:23px;font-weight:500;letter-spacing:-.01em;opacity:.75">Elle va te plaire.</div>');
css(notif, { left: '18px', top: '340px', width: '384px', height: '108px', borderRadius: '30px', background: 'rgba(255,240,228,.2)', color: '#f3ece1' });
const coin = el(tel.g, 'layer'); px(coin, 196, -452, 20, 20); coin.style.transform = 'translateZ(2px)';
const rouge = el(tel.ecran, 'abs verm'); css(rouge, { width: '100%', height: '100%' });

/* ---------- 3. le fil, 4. le pouce ---------- */
const S4 = el(stage, 'scene dark'); S4.style.background = 'none'; const fond4 = el(S4, 'scene dark');
const fil = el(S4, 'abs'); fil.style.overflow = 'hidden'; const roul = el(fil, 'abs'); roul.style.transformOrigin = '0 0';
const cartes = POSTS.map((_, n) => post(roul, n));
const DP = Math.max(F[3] + .12, M(3, 8) + .45), COUPS = [M(3, 2) - .42, M(3, 5) - .42, ...[0, .36, .68, .96, 1.2].map(x => DP + x)], DUR = [.46, .46, .36, .32, .28, .26, .24];
const FIN4 = T[5] + .55, V0 = COUPS[6] + .2;
const filF = t => COUPS.reduce((s, a, i) => s + glisse(P(t, a, a + DUR[i])), 0) + (t > V0 ? 5.2 * (t - V0) * P(t, V0, V0 + .5) : 0);
const tp = [parle(cartes[0], 3, 0, ['Une', 'vidéo.'], 230, 230, 250), parle(cartes[1], 3, 2, ['Puis', 'une autre.'], 230, 195, 200), parle(cartes[2], 3, 5, ['Et encore', 'une autre.'], 230, 195, 200, { c: '#0f0d12' })];
const t4 = parle(S4, 4, 0, ['Ton pouce', 'bouge', 'tout seul.'], 170, 162, 164);
/* ---------- 5. la machine à sous ---------- */
const corps = el(S4, 'abs'); px(corps, 58, 650, 860, 830); css(corps, { borderRadius: '80px', background: 'linear-gradient(160deg,#ff7a4d,#ff5324 45%,#d93a0c)', boxShadow: '0 60px 120px rgba(0,0,0,.5), inset 0 5px 0 rgba(255,255,255,.35), inset 0 -14px 0 rgba(90,15,0,.28)' }); suivis.push(corps);
const lampes = Array.from({ length: 11 }, (_, i) => { const e = el(corps, 'abs'); px(e, 75 + i * 71 - 13, 42, 26, 26); e.style.borderRadius = '50%'; return e; });
const FX = [103, 370, 637], FW = 236, FH = 600, FY = 760, HS = 236;
const DES = {
  bille: '<circle cx="100" cy="100" r="80" fill="url(#gb)"/>', coeur: `<path d="${coeur}" fill="#0f0d12" transform="translate(14,14) scale(.86)"/>`, play: '<path d="M52 34v132l112-66z" fill="#0f0d12" stroke="#0f0d12" stroke-width="18" stroke-linejoin="round"/>',
  etoile: '<path d="M100 14l26 58 62 7-46 42 13 62-55-32-55 32 13-62-46-42 62-7z" fill="#ff8a5f"/>', eclair: '<path d="M118 10L40 112h50l-16 78 84-106h-52z" fill="#4a2433"/>', pouce: '<rect x="30" y="62" width="140" height="34" rx="17" fill="#0f0d12"/><rect x="30" y="112" width="96" height="34" rx="17" fill="#ff5324"/>' };
const ORDRE = [['bille', 'coeur', 'play', 'etoile', 'eclair', 'pouce'], ['pouce', 'eclair', 'bille', 'play', 'coeur', 'etoile'], ['coeur', 'bille', 'etoile', 'pouce', 'play', 'eclair']];
const roues = FX.map((x, j) => { const f = el(S4, 'fen'); px(f, x, FY, FW, FH); f.style.borderRadius = '34px'; f.s = ORDRE[j].map((n, i) => { const e = el(f, 'abs', `<svg viewBox="0 0 200 200" width="190" height="190">${DES[n]}</svg>`); suivis.push(e); return e; }); f.v = el(f, 'abs'); css(f.v, { width: '100%', height: '100%', background: 'linear-gradient(rgba(60,30,20,.5), transparent 26%, transparent 74%, rgba(60,30,20,.5))' }); return f; });
const ligneG = el(S4, 'abs'); px(ligneG, 78, FY + FH / 2 - 3, 820, 6); css(ligneG, { background: '#ff5324', borderRadius: '3px' });
const levier = el(S4, 'abs'); css(levier, { background: 'linear-gradient(90deg,#8a7c82,#f3ece1 45%,#6b5f66)', borderRadius: '11px' }); const socle = el(S4, 'abs'); px(socle, 910, 1150, 52, 130); css(socle, { borderRadius: '0 26px 26px 0', background: '#2b252b' });
const t5a = parle(S4, 5, 0, ['C’est un peu', 'comme une', 'machine à sous'], 170, 142, 128);
const t5b = parle(S4, 5, 8, ['tu ne sais', 'jamais ce qui', 'vient après.'], 170, 150, 146);
const t6 = parle(S4, 6, 0, ['Alors tu', 'restes.', 'Au cas où.'], 150, 154, 158);
const TIRE = [M(5, 5) - .1, M(6, 3) - .1], ARR = [M(5, 10), M(5, 13), F[5] + .28];
const POS = [[3, 18], [1, 20], [4, 30]];            // position de départ et d'arrivée de chaque rouleau
const roue = (j, t) => { let p = POS[j][0] + (POS[j][1] - POS[j][0]) * trapeze(P(t, TIRE[0] + .28 + j * .05, ARR[j])); if (t > ARR[j]) p += .1 * Math.exp(-9 * (t - ARR[j])) * Math.sin(26 * (t - ARR[j])); const b = TIRE[1] + .28 + j * .05; if (t > b) p += 11 * (t - b) * P(t, b, b + .7); return p; };

/* ---------- 6. dehors ---------- */
const S6 = el(stage, 'scene'), ciel = [['#fff3e2', '#ffd6ad', '#ffb27c'], ['#3a1a30', '#a63a35', '#ff8246'], ['#0b0a12', '#15111d', '#2b1c2c']].map(c => { const e = el(S6, 'scene'); e.style.background = `linear-gradient(${c[0]}, ${c[1]} 45%, ${c[2]} 74%)`; return e; });
const alea = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const etoiles = Array.from({ length: 70 }, (_, i) => { const e = el(S6, 'abs'), r = 2 + 3.4 * alea(i + 9) ** 3; px(e, alea(i) * 1080, 40 + alea(i + 300) * 1180, 2 * r, 2 * r); css(e, { borderRadius: '50%', background: '#fff3e2' }); return e; });
const HAM = [[540, 790], [540, 930], [540, 1070], [524, 1160], [464, 1216], [392, 1200], [356, 1130], [366, 1056], [412, 1112]].map(([x, y]) => [Math.round(738 + (x - 448) * 1.4), Math.round(1000 + (y - 1000) * 1.28)]);
const hame = el(S6, 'abs', SVG(`<g fill="none" stroke="#f3ece1" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"><circle id="oeil" cx="${HAM[0][0]}" cy="${HAM[0][1] - 40}" r="40" stroke-dasharray="252"/><path id="trace" d="M${HAM.map(p => p.join(' ')).join('L')}"/><path id="fil" d="M${HAM[0][0]} ${HAM[0][1] - 80}V-200" stroke-width="3" opacity=".55"/></g>` + HAM.map((p, i) => `<circle class="ph" cx="${p[0]}" cy="${p[1]}" r="0" fill="#fff"/>`).join(''))); hame.style.transformOrigin = HAM[0][0] + 'px 0px';
const LT = Math.ceil(HAM.slice(1).reduce((a, q, i) => a + Math.hypot(q[0] - HAM[i][0], q[1] - HAM[i][1]), 0)) + 4, trace = document.getElementById('trace'), oeil = document.getElementById('oeil'), corde = document.getElementById('fil'), points = [...hame.querySelectorAll('.ph')];
const appat = el(hame, 'abs'); px(appat, HAM[4][0] - 10, HAM[4][1] - 10, 20, 20);
const t7a = parle(S6, 7, 0, ['Pendant', 'ce temps,', 'dehors,'], 190, 170, 180), t7b = parle(S6, 7, 4, ['le soleil', 's’est couché.'], 230, 164, 150, { c: '#f3ece1' });
const t8a = parle(S6, 8, 0, ['Ce n’est pas', 'de ta faute.'], 230, 170, 156, { c: '#f3ece1' }), t8b = parle(S6, 8, 6, ['C’est fait', 'pour ça.'], 230, 190, 200, { c: '#f3ece1' });
const terre = el(stage, 'scene', SVG('<path class="col" d="M0 1400C180 1300 330 1330 520 1400S860 1330 1080 1290V1920H0Z"/><path class="col" d="M0 1530C220 1450 420 1440 640 1510S960 1560 1080 1470V1920H0Z"/><path class="col" d="M0 1660C260 1600 560 1640 760 1690S1000 1700 1080 1660V1920H0Z"/><g id="maison"><path class="mur" d="M770 1480v-92l70-56 70 56v190H770z"/><rect id="fenetre" x="818" y="1402" width="44" height="46" rx="5"/></g>'));
const cols = [...terre.querySelectorAll('.col')], mur = terre.querySelector('.mur'), fenetre = document.getElementById('fenetre'); terre.querySelector('svg').appendChild(cols[1]); terre.querySelector('svg').appendChild(cols[2]);

/* ---------- 7. s'arrêter, 8. respirer ---------- */
const S9 = el(stage, 'scene'); const t10n = parle(S9, 10, 0, ['Pose-le.'], 330, 0, 238, { c: '#f3ece1' }); const aube = el(S9, 'scene cream'), t10j = parle(aube, 10, 0, ['Pose-le.'], 330, 0, 238); const p9 = persp(S9, 1150), tel9 = telephone(p9, 420, 860);
const mini = el(tel9.ecran, 'abs'); mini.style.transformOrigin = '0 0'; const minis = [3, 6, 1, 5, 2, 7, 4, 9].map(n => { const p = post(mini, n); return p; }); const v9 = verrou(tel9.ecran, '23:08'); v9.bas.style.background = '#ff5324';
const noir = el(tel9.ecran, 'abs'); css(noir, { width: '100%', height: '100%', background: '#070509' });
const t9a = parle(S9, 9, 0, ['Mais là,', 'tout de suite,'], 230, 170, 148, { c: '#f3ece1' }), t9b = parle(S9, 9, 5, ['tu peux', 't’arrêter.'], 230, 190, 196, { c: '#f3ece1' });
const t11 = parle(S9, 11, 0, ['Respire.'], 330, 0, 238), t12 = parle(S9, 12, 0, ['Juste', 'une minute.'], 230, 180, 172);
const souffles = Array.from({ length: 4 }, () => { const e = el(S9, 'anneau'); suivis.push(e); return e; });
const cadran = el(S9, 'abs', `<svg width="760" height="760" viewBox="-380 -380 760 760">${Array.from({ length: 60 }, (_, i) => `<path class="tic" d="M0 -318V-352" transform="rotate(${i * 6})" stroke-width="11" stroke-linecap="round"/>`).join('')}</svg>`); px(cadran, 160, 640, 760, 760); const tics = [...cadran.querySelectorAll('.tic')];
const halo = el(stage, '#halo'), ball = el(stage, '#ball'), plat = el(ball, '', '', 'i'), label = el(ball, '', '', 'b'); suivis.push(ball);

/* ---------- grands repères ---------- */
const A1 = T[1] - .5, NOT = M(2, 3) - .12, PLONGE = T[3] - .62, ZOOM = T[4] - .35, MACH = T[5] - .25, OUT5 = T[7] - .72, COUCHE = [T[7] + .5, M(7, 7) + .9];
const LEVE = T[9] - .75, STOP = M(9, 7) + .25, POSE = M(10, 0) + .62, SOUF = M(11, 0) - .1, INSP = 2.3, EXPI = 2.3, CHR = M(12, 2) + .75;
const pouls = t => { let x = 0; if (t > ZOOM && t < FIN4) x = Math.max(0, Math.sin((t - ZOOM) * 11.5)) ** 1.2; return x; };

/* ---------- la bille ---------- */
const ancre = (e, r) => { const b = e.getBoundingClientRect(); return { x: (b.left + b.right) / 2, y: (b.top + b.bottom) / 2, r }; };
const pouce = (t, L1) => { let y = 1330, s = 0; for (const [a, d] of L1) { const m = glisse(P(t, a, a + d * .8)) - io3(P(t, a + d * .85, a + d * 1.75)); y -= 520 * m; s = Math.max(s, Math.sin(Math.PI * P(t, a, a + d * .8))); } return { x: 760 - (1330 - y) * .12, y, r: 58, sy: 1 + .22 * s, sx: 1 - .12 * s, halo: 0 }; };
const souffle = t => t < SOUF ? 0 : t < SOUF + INSP ? .5 - .5 * Math.cos(Math.PI * (t - SOUF) / INSP) : .5 + .5 * Math.cos(Math.PI * P(t, SOUF + INSP, SOUF + INSP + EXPI));
const CLES = [                                      // [début, durée de passage, position(t), hauteur de l'arc]
  [-1, 0, t => pouce(t, [[-.3, .5]])],
  [.62, .42, () => ancre(qp, 26), 60],
  [A1 - .3, .3, t => pouce(t, [[A1, .5]]), 0],
  [A1 + .42, .42, () => ancre(v2.bas, 11), 90],
  [NOT - .12, .34, t => ({ ...ancre(coin, 66 * (1 + .16 * Math.exp(-7 * Math.max(0, t - NOT - .22)) * Math.cos(24 * (t - NOT - .22)))), lab: P(t, NOT + .1, NOT + .2) }), 170],
  [PLONGE + .15, .5, t => pouce(t, COUPS.map((a, i) => [a, DUR[i]])), 0],
  [ZOOM, .5, t => ({ x: 700 - 30 * pouls(t), y: 1290 - 400 * pouls(t), r: 54, sy: 1 + .1 * pouls(t) }), 0],
  [MACH + .3, .45, t => manche(t), 160],
  [OUT5 + .05, .85, t => ({ x: 540, y: mix(905, 1590, P(t, ...COUCHE) ** 1.5), r: mix(185, 205, P(t, ...COUCHE)), plat: .75, halo: 1, z: 30 }), 0],
  [T[8] - .1, .01, t => ({ ...ancre(appat, 50 * ressort(t, M(8, 9) - .05, 1.5, 6)), halo: .8 }), 0],
  [LEVE + .1, .6, t => { const u = P(t, LEVE + .5, STOP), s = Math.max(0, Math.sin(u * 15 * (1 - .3 * u))) * (1 - u) ** .6; return { x: 640, y: 1330 - 260 * s, r: 48 }; }, -60],
  [STOP + .05, .7, t => ({ x: 540, y: 1330 - 640 * io3(P(t, STOP, STOP + 1)) + 10 * Math.sin(t * 2), r: 46 }), 0],
  [T[11] - .5, .8, t => ({ x: 540, y: 1020, r: mix(92, 262, souffle(t)) }), 0],
  [T[12] - .55, .7, t => ({ x: 540, y: 1020, r: 238 + 5 * Math.exp(-8 * ((t - CHR + 60) % 1)) * (t > CHR ? 1 : 0), chr: P(t, T[12] + .1, T[12] + .45) }), 0]];
function manche(t) {                                // pommeau du levier
  let a = 0; for (const b of TIRE) a = Math.max(a, io3(P(t, b, b + .26)) * (1 - ressort(t, b + .3, 1.5, 6))); a = Math.max(-.12, a);
  const th = a * 2.1; return { x: 936, y: 1215 + decor5(t) - 340 * Math.cos(th), r: 56 * (1 + .1 * Math.sin(th)), py: 1215 + decor5(t) };
}
const decor5 = t => 2050 * io3(P(t, OUT5, OUT5 + .85));
function bille(t) {
  let i = 0; while (i < CLES.length - 1 && t >= CLES[i + 1][0]) i++;
  const D = { sx: 1, sy: 1, halo: 0, plat: 0, lab: 0, chr: 0, z: 80 }, b = { ...D, ...CLES[i][2](t) };
  if (i && t < CLES[i][0] + CLES[i][1]) { const a = { ...D, ...CLES[i - 1][2](t) }, p = P(t, CLES[i][0], CLES[i][0] + CLES[i][1]), q = io3(p); for (const k of ['x', 'y', 'r', 'sx', 'sy', 'halo', 'plat', 'lab', 'chr']) b[k] = mix(a[k], b[k], q); b.y -= (CLES[i][3] || 0) * 4 * p * (1 - p); b.z = Math.max(a.z, b.z); if (i === 8) b.z = 80; }
  return b;
}

/* ---------- la pellicule ---------- */
function seek(t) {
  const g1 = glisse(P(t, A1, A1 + .5));
  if (voir(S1, t < A1 + .55)) {
    const o = PRE * H * (1 - P(t, -.12, .98)) ** 3.4; bande.style.transform = `translateY(${o}px)`; S1.style.transform = `translateY(${-H * g1}px)`;
    const k = derive(t, .9, 3, .03); [...q1, qm].forEach(e => { e.style.transform = `scale(${k})`; e.style.transformOrigin = `${540 - e.offsetLeft}px ${900 - e.offsetTop}px`; });
    px(qp, 540 + (QM.x - 540) * k - 10, 900 + (QM.y - 900) * k - 10, 20, 20);
  }
  if (voir(S2, t > A1 && t < PLONGE + .72)) {
    S2.style.transform = t < A1 + .55 ? `translateY(${H * (1 - g1)}px)` : 'none';
    const z = io3(P(t, PLONGE, PLONGE + .62)), n = t > NOT + .2 ? Math.exp(-5 * (t - NOT - .2)) * Math.sin(72 * (t - NOT)) * 2.6 : 0, e = ressort(t, A1 + .16, 1.1, 5);
    t1.pose(t, T[2] - .2, .25); t2.pose(t, PLONGE + .02, .3); const k = Math.pow(2.75, z);
    tel.pose({ x: 540 + n * 3 * (1 - z), y: mix(mix(TY + 420, TY, e), 960, z), k, ry: mix(mix(-24, 9, io3(P(t, A1, NOT))), 0, z), rx: 4 * (1 - z), rz: n });
    const nn = ressort(t, NOT + .16, 1.5, 7); css(notif, { transform: `translateY(${-150 * (1 - nn)}px) scale(${.8 + .2 * nn})`, opacity: P(t, NOT + .16, NOT + .28) });
    rouge.style.opacity = P(t, PLONGE + .1, PLONGE + .45); tel.ombre.style.opacity = 1 - z;
  }
  if (voir(S4, t > PLONGE + .5 && t < OUT5 + .9)) {
    const zo = io3(P(t, ZOOM, ZOOM + .7)), ma = io3(P(t, MACH, MACH + .5)), f = filF(t), dy = decor5(t);
    voir(fond4, t > ZOOM - .05 && t < OUT5 + .9); fond4.style.transform = `translateY(${dy}px)`; fil.style.opacity = P(t, PLONGE + .5, PLONGE + .62);
    if (voir(fil, t < FIN4)) {
      const w = mix(mix(W, 350, zo), FW, ma), h = mix(mix(H, 760, zo), FH, ma), cy = mix(mix(H / 2, 1060, zo), FY + FH / 2, ma), s = w / W; px(fil, mix(540, 488, ma) - w / 2, cy - h / 2, w, h); fil.style.borderRadius = mix(46 * zo, 34, ma) + 'px'; fil.style.zIndex = 3;
      const off = h / 2 / s - H / 2; roul.style.transform = `scale(${s})`;
      cartes.forEach((c, n) => { const N = POSTS.length; let i = n + N * Math.round((f - n) / N); let y = (i - f) * H + off; if (voir(c, y > -H && y < h / s)) c.style.transform = `translateY(${y}px)`; });
      if (t < DP + 1) tp.forEach((x, i) => x.pose(t, i < 2 ? COUPS[i] + .5 : 99)); tp.forEach(x => { if (t > DP + 1) voir(x.b, false); });
      fil.style.filter = 'none'; if (t > MACH + .45) fil.style.opacity = 1 - P(t, MACH + .5, FIN4);
    }
    t4.pose(t, T[5] - .32, .25); t5a.pose(t, M(5, 8) - .3, .22); t5b.pose(t, T[6] - .3, .22); t6.pose(t, OUT5 - .02, .4);
    [t4, t5a, t5b, t6].forEach(x => x.b.style.zIndex = 9);
    const vis = voir(corps, t > MACH), a = ressort(t, MACH, 1.2, 6.5), sec = ARR.reduce((s, x) => s + (t > x ? Math.exp(-14 * (t - x)) * Math.sin(70 * (t - x)) * 7 : 0), 0) + dy;
    corps.style.transform = `translateY(${sec}px) scale(${.5 + .5 * a})`; corps.style.opacity = P(t, MACH, MACH + .12);
    const tourne = t > TIRE[0] + .3 && t < ARR[2] || t > TIRE[1] + .3; lampes.forEach((l, i) => { const on = tourne ? (Math.floor(t * 9) + i) % 3 === 0 : (Math.floor(t * 2.5) + i) % 2 === 0; l.style.background = on ? '#fff3e2' : '#a82c08'; l.style.boxShadow = on ? '0 0 22px rgba(255,243,226,.9)' : 'none'; });
    roues.forEach((r, j) => { if (!voir(r, vis)) return; const e = j === 1 ? P(t, MACH + .42, MACH + .52) : ressort(t, MACH + .16 + j * .04, 1.3, 7); css(r, { transform: `translateY(${sec}px) scale(${j === 1 ? 1 : e})`, opacity: borne(e * 2), zIndex: 2 }); const p = roue(j, t);
      r.s.forEach((s, i) => { let q = ((i - p) % 6 + 6 + 2) % 6 - 2; const y = FH / 2 - 95 - q * HS; if (voir(s, y > -200 && y < FH)) s.style.transform = `translate(${(FW - 190) / 2}px,${y}px)`; });
      const fl = t > ARR[j] ? Math.exp(-4 * (t - ARR[j])) : 0; r.v.style.boxShadow = `inset 0 0 0 ${10 * fl}px rgba(255,83,36,${fl})`; });
    if (voir(ligneG, vis)) css(ligneG, { transform: `translateY(${sec}px)`, opacity: .8 * P(t, MACH + .4, MACH + .6), zIndex: 3 });
    if (voir(levier, t > MACH + .2)) { const m = manche(t), h = m.y - m.py, k = out3(P(t, MACH + .2, MACH + .6)); px(levier, 925, Math.min(m.y, m.py), 22, Math.max(4, Math.abs(h) * k)); levier.style.zIndex = 1; } css(socle, { transform: `translateY(${dy}px) scaleX(${out3(P(t, MACH + .2, MACH + .45))})`, transformOrigin: '0 50%' }); voir(socle, t > MACH + .2);
  }
  const nuit = P(t, M(7, 5) - .1, COUCHE[1] + .3), soir = P(t, T[7] + .15, M(7, 4) - .1);
  if (voir(S6, t > OUT5 && t < POSE + 1.5)) {
    const y = -1920 * (1 - io3(P(t, OUT5, OUT5 + .85))); S6.style.transform = `translateY(${y}px)`; S6.style.zIndex = 20; ciel[1].style.opacity = soir; ciel[2].style.opacity = nuit;
    etoiles.forEach((e, i) => e.style.opacity = P(t, M(7, 6) + alea(i + 50) * 1.6, M(7, 6) + 1 + alea(i + 50) * 1.6) * (.45 + .4 * Math.sin(t * (1 + 2 * alea(i + 70)) + i)));
    t7a.b.style.color = teinte(INK, CREME, P(soir, .25, .7)); t7a.pose(t, M(7, 4) - .28, .22); t7b.pose(t, T[8] - .3, .25); t8a.pose(t, M(8, 6) - .28, .22); t8b.pose(t, T[9] - .3, .25);
    const h0 = M(8, 0) + .1, h1 = M(8, 6), up = inn(P(t, LEVE - .1, LEVE + .5));
    if (voir(hame, t > h0 && t < LEVE + .6)) {
      hame.style.transform = `translateY(${-1500 * up}px) rotate(${2.4 * Math.sin((t - h0) * 1.5)}deg)`; points.forEach((p, i) => { const e = ressort(t, h0 + i * .13, 1.4, 7); p.setAttribute('r', (i % 2 ? 12 : 16) * e * (1 + .2 * Math.sin(t * 3 + i))); });
      const d = P(t, h1 - .2, h1 + .75); trace.setAttribute('stroke-dasharray', `${LT * io3(d)} 4000`); oeil.setAttribute('stroke-dasharray', `${252 * P(d, 0, .25)} 300`); corde.setAttribute('opacity', .55 * P(d, .6, 1));
    }
  }
  if (voir(terre, t > OUT5 && t < POSE + 1.5)) {
    terre.style.transform = `translateY(${-1920 * (1 - io3(P(t, OUT5, OUT5 + .85)))}px)`; terre.style.zIndex = 40; const C = [[[214, 120, 84], [92, 34, 46], [30, 22, 34]], [[176, 84, 62], [62, 24, 38], [22, 17, 27]], [[122, 52, 44], [38, 18, 28], [14, 11, 18]]];
    cols.forEach((p, i) => p.setAttribute('fill', nuit > 0 ? teinte(C[i][1], C[i][2], nuit) : teinte(C[i][0], C[i][1], soir))); mur.setAttribute('fill', teinte([92, 40, 40], [11, 9, 14], Math.max(soir, nuit))); fenetre.setAttribute('fill', teinte([60, 24, 28], [255, 190, 110], P(t, M(7, 7), M(7, 7) + .12)));
  }
  if (voir(S9, t > LEVE)) {
    const m = ressort(t, LEVE, .75, 4.2), u = io3(P(t, M(10, 0) - .12, POSE)), a = P(t, POSE, POSE + 1.15), s = inn(P(t, T[11] - .75, T[11] + .1)); S9.style.zIndex = 60; voir(aube, a > 0); aube.style.clipPath = a < 1 ? `circle(${1950 * (.35 * a + .65 * a * a * (3 - 2 * a))}px at 540px 1230px)` : 'none';
    const rebond = t > POSE ? Math.exp(-9 * (t - POSE)) * Math.abs(Math.sin(15 * (t - POSE))) * 22 : 0;
    if (voir(p9, t < T[11] + .15)) { tel9.pose({ x: 540, y: mix(mix(2200, 1130, m), 1210, u) - rebond + 900 * s, rx: mix(4, 70, u), ry: mix(-16, 0, io3(P(t, LEVE, STOP))) * (1 - u), rz: -14 * u, k: mix(1, 1.06, u) }); tel9.ombre.style.opacity = mix(.5, 1, u); }
    const D = 15, pf = P(t, LEVE - .4, STOP), ff = D * (1 - (1 - pf) ** 2.6); mini.style.transform = `scale(${420 / W})`;
    minis.forEach((c, n) => { const N = minis.length, i = n + N * Math.round((ff - n) / N), y = (i - ff) * 2048 * 1.08; if (voir(c, Math.abs(y) < 2300 && i <= D - 1)) { c.style.transform = `translateY(${y}px)`; c.style.height = '2212px'; } });
    v9.v.style.transform = `translateY(${(D - ff) * 860 * 1.0}px)`; noir.style.opacity = P(t, M(10, 0) + .05, POSE - .05);
    t9a.pose(t, M(9, 5) - .26, .22); t9b.pose(t, T[10] - .3, .25); t10n.pose(t, T[11] - .55, .35); t10j.pose(t, T[11] - .55, .35);
    t11.pose(t, T[12] - .5, .35); if (t > SOUF) t11.b.style.transform += ` scale(${1 + .05 * souffle(t)})`; t12.pose(t, 999);
    const fin = P(t, T[12] - .7, T[12] - .2); souffles.forEach((e, i) => { const r = mix(110, 262 + 62 * (i + 1), souffle(t - .1 * (i + 1))); if (voir(e, t > SOUF - .3 && fin < 1)) css(e, { transform: `translate(540px,1020px) scale(${r / 200})`, opacity: (.8 - .17 * i) * P(t, SOUF + .35, SOUF + 1) * (1 - fin) }); });
    const c = out3(P(t, T[12] - .1, T[12] + .8)); if (voir(cadran, t > T[12] - .1)) tics.forEach((e, i) => { const passe = t > CHR + (i ? 60 - i : 999), on = P(c * 60, i, i + 6); e.setAttribute('stroke', passe ? 'rgba(15,13,18,.16)' : '#ff5324'); e.setAttribute('opacity', on); });
  }
  const b = bille(t), txt = b.chr > 0 ? (t < CHR ? '1:00' : '0:' + (59 - Math.floor(t - CHR))) : '1';
  voir(ball, b.r > .5); css(ball, { transform: `translate(${b.x}px,${b.y}px) scale(${b.r / 100 * b.sx},${b.r / 100 * b.sy})`, zIndex: b.z }); plat.style.opacity = b.plat;
  if (label.textContent !== txt) label.textContent = txt; css(label, { opacity: Math.max(b.lab, b.chr), fontSize: b.chr > 0 ? '84px' : '124px', top: b.chr > 0 ? '57px' : '36px' });
  voir(halo, b.halo > .01 && b.r > .5); css(halo, { transform: `translate(${b.x}px,${b.y}px) scale(${b.r / 90})`, opacity: b.halo, zIndex: b.z - 1 });
}

/* ---------- partition des bruitages ---------- */
[0, .12, .26, .44, .7].forEach((x, i) => son(x, 'cran', { f: 1 - i * .12 })); son(1.0, 'pose'); son(A1, 'glisse', { d: .5 }); son(A1 + .8, 'tic');
son(NOT + .18, 'notif'); son(NOT + .2, 'vibre'); son(PLONGE, 'plonge', { d: .7 }); COUPS.forEach((a, i) => son(a, 'glisse', { d: DUR[i], f: 1 + i * .1 }));
for (let t = V0, f0 = filF(V0); t < FIN4; t += .004) if (Math.floor(filF(t) + .5) > Math.floor(f0 + .5)) { son(t, 'cran', { f: .8 }); f0 = filF(t); }
son(MACH, 'plonge', { d: .5 }); TIRE.forEach(a => { son(a, 'levier'); }); for (let j = 0; j < 3; j++) { let p0 = roue(j, TIRE[0]); for (let t = TIRE[0]; t < OUT5 + .3; t += .004) { const p = roue(j, t); if (t < ARR[j] + .02 || t > TIRE[1]) if (Math.floor(p + .5) > Math.floor(p0 + .5)) { son(t, 'roue', { j }); p0 = p; } } }
ARR.forEach((a, j) => son(a, 'arret', { j })); son(OUT5, 'monte', { d: 1 }); son(M(7, 7), 'lampe'); HAM.forEach((_, i) => son(M(8, 0) + .1 + i * .13, 'etoile', { i })); son(M(8, 6) - .2, 'trait', { d: .95 });
son(LEVE, 'monte', { d: .8 }); for (let i = 1, t = LEVE; i < 15 && t < STOP; t += .004) if (15 * (1 - (1 - P(t, LEVE - .4, STOP)) ** 2.6) > i) { son(t, 'cran', { f: .7 }); i++; }
son(POSE, 'choc'); son(SOUF, 'souffle', { d: INSP, d2: EXPI }); son(T[12] - .1, 'cadran', { d: .9 }); for (let t = CHR, i = 0; t < DUREE; t++, i++) son(t, 'seconde', { i });
window.INFO = { duree: DUREE, arret: STOP, pose: POSE, souffle: SOUF, ciel: OUT5, chrono: CHR, sons: SONS };

const QM = { x: 0, y: 0 };
window.pret = (async () => {
  stage.insertAdjacentHTML('beforeend', '<svg width="0" height="0" class="abs"><defs><radialGradient id="gb" cx="35%" cy="28%"><stop offset="0" stop-color="#ffb08a"/><stop offset=".4" stop-color="#ff5324"/><stop offset="1" stop-color="#b52a05"/></radialGradient></defs></svg>');
  await Promise.all([document.fonts.load('800 100px Brico'), document.fonts.load('500 20px Brico'), ...IMGS.map(i => { const m = new Image(); m.src = `../assets/${i}_v.jpg`; return m.decode(); })]);
  qm.style.left = 90 + q1[2].offsetWidth + 50 + 'px'; QM.x = qm.offsetLeft + qm.offsetWidth / 2 - 6; QM.y = qm.offsetTop + 196 * .755; seek(0);
})();
