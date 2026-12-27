// Le réveil furieux du film « demain » : corps rendu en 3D (21 angles, jaune et rouge), visage dessiné ici et calé sur la voix.
// Les sourcils sont ses aiguilles : à dix heures dix, il est en colère. Unités : rayon du boîtier = 1, y vers le haut.
const RV = {}, rad = d => d * Math.PI / 180, PENTE = Math.sin(rad(4));
const chargeReveil = src => Promise.all([...Array(21).keys()].flatMap(i => ['a', 'b'].map(v => charge(`reveil_${v}_${i}`, `${src}reveil_${v}_${String(i).padStart(2, '0')}.webp`))));
const POIGNET = { g_un: [-.075, -.61], g_deux: [0, -.61], g_trois: [0, -.61], g_paume: [0, -.61], g_poing: [0, -.61], g_cote: [-.11, -.60], g_toi: [.32, -.10] };      // où le bras rejoint le gant, dans l'image (unités du gant)
const FARD = r => .62 * borne((r - .45) / .55), teint = r => `rgb(${[246, 232, 214].map((c, i) => Math.round(c * (1 - FARD(r) * (1 - [255, 112, 84][i] / 255))))})`;      // il rougit
const DEUX = [document.createElement('canvas'), document.createElement('canvas')];
function corps(g, yaw, rage) {                       // fondu entre deux angles voisins, puis entre jaune et rouge
  const f = borne((yaw + 15) / 1.5, 0, 19.999), n = Math.floor(f), q = f - n, T0 = 1000;
  ['a', 'b'].forEach((v, k) => { if (k ? rage <= .004 : rage >= .996) return; const c = DEUX[k]; if (c.width !== T0) c.width = c.height = T0; const h = c.getContext('2d'); h.globalAlpha = 1; h.clearRect(0, 0, T0, T0); h.drawImage(PL[`reveil_${v}_${n}`], 0, 0, T0, T0); if (q > .02) { h.globalAlpha = q; h.drawImage(PL[`reveil_${v}_${n + 1}`], 0, 0, T0, T0); }
    g.save(); g.globalAlpha *= k ? (rage >= .996 ? 1 : rage) : 1; g.imageSmoothingQuality = 'high'; g.drawImage(c, -1.8, -1.8 - .16, 3.6, 3.6); g.restore(); });
}
function plan(g, yaw, d, f) { const c = Math.cos(rad(yaw)), s = Math.sin(rad(yaw)); g.save(); g.transform(c, -s * PENTE, 0, 1, d * s, d * c * PENTE); f(g); g.restore(); }      // dessine sur un plan parallèle au cadran, à la distance d
const ligne = (g, br, piv) => { const a = rad(mix(-15, 27, br)); return [piv, a]; };
function yeux(g, o) {
  const piv = mix(.34, .075, o.br), a = rad(mix(-13, 27, o.br)), R0 = .215;
  for (const s of [-1, 1]) {
    const ex = s * .325, ey = .085 - .03 * o.br;
    plan(g, o.yaw, .33, g => {                       // globe
      g.save(); g.beginPath(); const m = Math.max(.02, 1 - o.clin); g.ellipse(ex, -ey, R0, R0 * m, 0, 0, 7); g.fillStyle = 'rgba(70,25,20,.28)'; g.save(); g.translate(.012, .03); g.fill(); g.restore();
      const d = g.createRadialGradient(ex - .07, -ey - .08, .02, ex, -ey, R0 * 1.08); d.addColorStop(0, '#fff'); d.addColorStop(.62, '#fdfaf7'); d.addColorStop(1, '#d9c9cf'); g.fillStyle = d; g.fill(); g.clip();
      if (o.veine > .01) { g.strokeStyle = `rgba(226,40,34,${.55 * o.veine})`; g.lineWidth = .010; for (let k = 0; k < 5; k++) { const b = (k - 2) * .42 + (s > 0 ? 0 : Math.PI); g.beginPath(); g.moveTo(ex + R0 * Math.cos(b), -ey + R0 * Math.sin(b)); g.quadraticCurveTo(ex + R0 * .82 * Math.cos(b + .18), -ey + R0 * .82 * Math.sin(b + .18), ex + R0 * .60 * Math.cos(b - .05), -ey + R0 * .60 * Math.sin(b - .05)); g.stroke(); } }
      const p = o.pupille || .092, gx = ex + borne(o.gx - s * .10 * o.br, -1, 1) * .105, gy = -ey - o.gy * .095 + .035 * o.br; g.fillStyle = '#1c0a1a'; g.beginPath(); g.arc(gx, gy, p, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(gx - p * .36, gy - p * .40, p * .30, 0, 7); g.fill();
      g.fillStyle = 'rgba(70,20,30,.16)'; g.beginPath(); g.ellipse(ex, -ey - R0 * .95, R0 * 1.3, R0 * .55, 0, 0, 7); g.fill(); g.restore(); });
    plan(g, o.yaw, .335, g => {                      // paupière : tout ce qui dépasse au-dessus de l'aiguille prend la couleur du cadran
      g.save(); g.beginPath(); g.arc(ex, -ey, R0 + .012, 0, 7); g.clip(); g.fillStyle = o.peau; const y = x => -(piv + Math.abs(x) * Math.tan(a)); g.beginPath(); g.moveTo(ex - .3, y(ex - .3)); g.lineTo(ex + .3, y(ex + .3)); g.lineTo(ex + .3, -1); g.lineTo(ex - .3, -1); g.fill(); g.restore(); });
  }
  const main = (s, l, w) => plan(g, o.yaw, .37, g => { g.save(); g.translate(0, -piv); g.rotate(s > 0 ? -a : a); g.scale(s, 1); g.shadowColor = 'rgba(60,15,20,.38)'; g.shadowBlur = .05 * o.ech; g.shadowOffsetY = .030 * o.ech; g.fillStyle = '#23101f'; g.beginPath(); g.moveTo(-.02, -w * .42); g.lineTo(l * .80, -w * .5); g.quadraticCurveTo(l * 1.0, -w * .40, l, 0); g.quadraticCurveTo(l * 1.0, w * .40, l * .80, w * .5); g.lineTo(-.02, w * .42); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = 'rgba(255,255,255,.16)'; g.fillRect(.08, -w * .33, l * .72, w * .16); g.restore(); });
  main(-1, .56, .105); main(1, .64, .088);
  plan(g, o.yaw, .39, g => { const d = g.createRadialGradient(-.025, -piv - .03, .005, 0, -piv, .085); d.addColorStop(0, '#ffe9a6'); d.addColorStop(.5, '#f7b22c'); d.addColorStop(1, '#a85a08'); g.fillStyle = d; g.beginPath(); g.arc(0, -piv, .078, 0, 7); g.fill(); });
}
function bouche(g, o) {                              // ouv 0 à 1, larg 0 à 1, moue 0 à 1 (coins tombants), sourire = moue négative
  const h = .50 * o.ouv, w = mix(.17, .44, o.larg) * mix(1, 1.16, o.moue > 0 ? o.moue : 0), y0 = .36, haut = -h * .42, bas = h * .58, m = o.moue;
  plan(g, o.yaw, .305, g => {
    g.save(); g.translate(0, y0 + .02 * o.ouv); const chemin = () => { const c = .13 * m, ht = haut - .045 * m, hb = bas + .045 * o.ouv - .05 * m * (1 - o.ouv); g.beginPath(); g.moveTo(-w, c * .8 + haut * .1); g.bezierCurveTo(-w * .86, haut - .06 * m - .02, -w * .45, ht, 0, ht); g.bezierCurveTo(w * .45, ht, w * .86, haut - .06 * m - .02, w, c * .8 + haut * .1); g.bezierCurveTo(w * .96, bas + .02 * m, w * .52, hb, 0, hb); g.bezierCurveTo(-w * .52, hb, -w * .96, bas + .02 * m, -w, c * .8 + haut * .1); };
    if (o.ouv > .05) {
      chemin(); g.fillStyle = '#4a0614'; g.fill(); g.save(); chemin(); g.clip(); const d = g.createLinearGradient(0, haut, 0, bas); d.addColorStop(0, 'rgba(0,0,0,.45)'); d.addColorStop(.6, 'rgba(0,0,0,0)'); g.fillStyle = d; g.fillRect(-1, haut - .1, 2, h + .2);
      g.fillStyle = '#ff5d6c'; g.beginPath(); g.ellipse(0, bas + .02, w * .62, h * .46, 0, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.18)'; g.beginPath(); g.ellipse(-w * .16, bas - h * .28, w * .22, h * .06, -.1, 0, 7); g.fill();
      const dh = Math.min(.085, h * .34); g.fillStyle = '#fffaf3'; g.beginPath(); g.moveTo(-w, -1); g.lineTo(w, -1); g.lineTo(w * .92, haut + dh * .6 + .05 * m); g.quadraticCurveTo(0, haut + dh * 1.5 - .02 * m, -w * .92, haut + dh * .6 + .05 * m); g.fill(); g.restore();
      chemin(); g.lineWidth = .036; g.lineJoin = 'round'; g.strokeStyle = '#23101f'; g.stroke();
    } else { g.lineWidth = .046; g.lineCap = 'round'; g.strokeStyle = '#23101f'; g.beginPath(); g.moveTo(-w * .8, .075 * m); g.quadraticCurveTo(0, -.115 * m, w * .8, .075 * m); g.stroke(); }
    g.restore(); });
}
function bras(g, s, m, o) {                          // bras souple : de l'épaule au poignet
  const P0 = [s * .90, .20], pg = POIGNET[m.g], mir = m.mir ? -1 : 1, r = rad(m.rot || 0), k = m.k, wx = mir * pg[0] * k, wy = -pg[1] * k, x = m.x + wx * Math.cos(r) - wy * Math.sin(r), y = -m.y + wx * Math.sin(r) + wy * Math.cos(r);
  const dx = x - P0[0], dy = y - P0[1], L0 = Math.hypot(dx, dy) || 1, c = (m.coude ?? .30) * s, nx = -dy / L0, ny = dx / L0, C = [(P0[0] + x) / 2 + nx * c * -1, (P0[1] + y) / 2 + ny * c * -1 + .06];
  for (const [w, col, ox] of [[.150, '#1d0b1c', 0], [.120, '#3a1a35', 0], [.036, 'rgba(255,255,255,.20)', -.026]]) { g.lineWidth = w; g.lineCap = 'round'; g.strokeStyle = col; g.beginPath(); g.moveTo(P0[0] + ox, P0[1] + ox); g.quadraticCurveTo(C[0] + ox, C[1] + ox, x + ox, y + ox); g.stroke(); }
}
function gant(g, m) { const i = PL[m.g], t = 2.3 * m.k; g.save(); g.translate(m.x, -m.y); g.rotate(rad(m.rot || 0)); g.scale(m.mir ? -1 : 1, 1); g.imageSmoothingQuality = 'high'; g.drawImage(i, -t / 2, -t / 2 - .12 * m.k, t, t); g.restore(); }
// o : x, y, r (pixels), yaw, roulis, sx, sy, rage, br, gx, gy, clin, ouv, larg, moue, veine, marteau, G et D (mains : x, y, rot, k, g, mir, coude)
function dessineReveil(g, o) {
  if (o.r < 2) return; g.save(); g.translate(o.x, o.y);
  if (o.ombre > .01) { g.save(); g.globalAlpha = .42 * o.ombre; g.translate(0, o.r * 1.20 + (o.haut || 0)); g.scale(1, .13); const w = o.r * 1.12 * (1 - .25 * borne((o.haut || 0) / o.r)), d = g.createRadialGradient(0, 0, w * .2, 0, 0, w); d.addColorStop(0, 'rgba(30,8,30,1)'); d.addColorStop(1, 'rgba(30,8,30,0)'); g.fillStyle = d; g.beginPath(); g.arc(0, 0, w, 0, 7); g.fill(); g.restore(); }
  g.rotate(rad(o.roulis)); g.scale(o.r * o.sx, o.r * o.sy); o.ech = o.r;
  const mains = [[-1, o.G], [1, o.D]]; for (const [s, m] of mains) if (m && m.derriere) { bras(g, s, m, o); gant(g, m); }
  if (o.marteau !== undefined) { const s = Math.sin(rad(o.yaw)); g.save(); g.translate(-.1 * s, -1.02); g.rotate(o.marteau); g.drawImage(PL.marteau, -.5, -.80, 1.0, 1.0); g.restore(); }
  corps(g, o.yaw, o.rage); if (FARD(o.rage) > .01) plan(g, o.yaw, .295, g => { g.globalCompositeOperation = 'multiply'; g.globalAlpha = FARD(o.rage); g.fillStyle = 'rgb(255,112,84)'; g.beginPath(); g.arc(0, 0, .812, 0, 7); g.fill(); }); yeux(g, o); bouche(g, o);
  for (const [s, m] of mains) if (m && !m.derriere) { bras(g, s, m, o); gant(g, m); }
  g.restore();
}
