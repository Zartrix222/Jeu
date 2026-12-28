// Petit moteur 3D des films « néon » : vraie caméra, flou de mouvement, profondeur de champ, halo, textes nets par-dessus.
// Une image = plusieurs sous-images (temps, caméra et lentille légèrement décalés) additionnées, puis un halo, puis les textes.
const T3 = THREE, DEBOUT = location.hash === '#vertical', LV = (large, debout) => DEBOUT ? debout : large, W = DEBOUT ? 1080 : 1920, H = DEBOUT ? 1920 : 1080, IPS = 60, OBT = .75 / IPS, V3 = (x, y, z) => new T3.Vector3(x, y, z), C3 = c => new T3.Color(c);
const borne = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, p) => a + (b - a) * p, P = (t, a, b) => borne((t - a) / (b - a)), out = p => 1 - (1 - p) ** 3, out5 = p => 1 - (1 - p) ** 5, inn = p => p * p * p, io = p => p < .5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2, io2 = p => p * p * (3 - 2 * p), dos = p => 1 + 2.7 * (p - 1) ** 3 + 1.7 * (p - 1) ** 2;
const alea = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }, halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const ressort = (t, a, f = 2, k = 8) => t <= a ? 0 : 1 - Math.exp(-k * (t - a)) * Math.cos(2 * Math.PI * f * (t - a));
const bruit = (t, g = 0) => { const n = Math.floor(t), f = io2(t - n); return mix(alea(n + g * 57), alea(n + 1 + g * 57), f) * 2 - 1; };        // -1 à 1, continu
const ORANGE = C3('#ff6a0a'), AMBRE = C3('#ffa52a'), BLANC = C3('#ffffff'), NOIR = C3('#000000');

const toile = document.getElementById('toile'), R = new T3.WebGLRenderer({ canvas: toile, antialias: false, preserveDrawingBuffer: true, stencil: false }); R.setPixelRatio(1); R.setSize(W, H, false); R.autoClear = false; R.info.autoReset = false; R.shadowMap.enabled = true; R.shadowMap.type = T3.PCFShadowMap; R.toneMapping = T3.NoToneMapping;

/* ---------- chaîne d'image ---------- */
const cible = (w, h, profondeur = false) => new T3.WebGLRenderTarget(w, h, { type: T3.HalfFloatType, format: T3.RGBAFormat, minFilter: T3.LinearFilter, magFilter: T3.LinearFilter, depthBuffer: profondeur, generateMipmaps: false });
const VERT = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }', scP = new T3.Scene(), camP = new T3.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new T3.Mesh(new T3.PlaneGeometry(2, 2)); quad.frustumCulled = false; scP.add(quad);
const filtre = (frag, uni = {}, opt = {}) => new T3.ShaderMaterial({ vertexShader: VERT, fragmentShader: 'varying vec2 u; ' + frag, uniforms: uni, depthTest: false, depthWrite: false, ...opt });
const ADD = { transparent: true, blending: T3.CustomBlending, blendSrc: T3.OneFactor, blendDst: T3.OneFactor, blendEquation: T3.AddEquation, blendSrcAlpha: T3.OneFactor, blendDstAlpha: T3.OneFactor };
const passe = (m, vers) => { quad.material = m; R.setRenderTarget(vers); R.render(scP, camP); };
const rS = cible(W, H, true), rA = cible(W, H), rT = cible(W, H), rTA = cible(W, H), NIV = 7, pyr = [...Array(NIV).keys()].map(k => cible(Math.max(4, W >> (k + 1)), Math.max(4, H >> (k + 1))));
const fAcc = filtre('uniform sampler2D a; uniform float k; void main(){ gl_FragColor = min(texture2D(a, u), vec4(30.)) * k; }', { a: { value: null }, k: { value: 1 } }, ADD);
const fBas = filtre(`uniform sampler2D a; uniform vec2 p; uniform float seuil; vec3 q(vec2 d){ return texture2D(a, u + d * p).rgb; }
  void main(){ vec3 c = q(vec2(0.)) * .125 + (q(vec2(-2., -2.)) + q(vec2(2., -2.)) + q(vec2(-2., 2.)) + q(vec2(2., 2.))) * .03125 + (q(vec2(0., -2.)) + q(vec2(0., 2.)) + q(vec2(-2., 0.)) + q(vec2(2., 0.))) * .0625 + (q(vec2(-1., -1.)) + q(vec2(1., -1.)) + q(vec2(-1., 1.)) + q(vec2(1., 1.))) * .125;
  if (seuil >= 0.) { float m = max(c.r, max(c.g, c.b)); c *= smoothstep(seuil, seuil + .35, m); } gl_FragColor = vec4(c, 1.); }`, { a: { value: null }, p: { value: new T3.Vector2() }, seuil: { value: -1 } });
const fHaut = filtre(`uniform sampler2D a; uniform vec2 p; uniform float k; vec3 q(float x, float y){ return texture2D(a, u + vec2(x, y) * p).rgb; }
  void main(){ gl_FragColor = vec4((q(0., 0.) * 4. + (q(-1., 0.) + q(1., 0.) + q(0., -1.) + q(0., 1.)) * 2. + q(-1., -1.) + q(1., -1.) + q(-1., 1.) + q(1., 1.)) / 16. * k, 1.); }`, { a: { value: null }, p: { value: new T3.Vector2() }, k: { value: 1 } }, ADD);
const fFin = filtre(`uniform sampler2D a, b, c; uniform float halo, expo, vign, flash, noir, sat, graine, film; uniform vec3 fcoul;
  float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  vec3 doux(vec3 x){ return mix(x, 1. - exp(-(x - .72) / .28) * .28, step(.72, x)); }
  vec3 aces(vec3 x){ return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
  void main(){ vec3 x = texture2D(a, u).rgb + texture2D(b, u).rgb * halo; vec2 d = u - .5; float v = 1. - vign * smoothstep(.25, .95, length(d * vec2(.95, 1.25))); x *= expo * v;
  vec3 y = film > .5 ? aces(x * .82) : doux(x + max(0., max(x.r, x.g) - 1.) * vec3(.0, .22, .12)); float l = dot(y, vec3(.2126, .7152, .0722)); y = mix(vec3(l), y, sat); y = mix(y, fcoul, flash); y *= 1. - noir;
  y = mix(y * 12.92, 1.055 * pow(max(y, vec3(1e-5)), vec3(1. / 2.4)) - .055, step(.0031308, y)); vec4 t = texture2D(c, u); y = t.rgb + y * (1. - t.a); y += (h(gl_FragCoord.xy + graine) + h(gl_FragCoord.yx * 1.7 + graine) - 1.) * 1.6 / 255.; gl_FragColor = vec4(y, 1.); }`,
  { a: { value: rA.texture }, b: { value: pyr[0].texture }, c: { value: rTA.texture }, halo: { value: .6 }, expo: { value: 1 }, vign: { value: .4 }, flash: { value: 0 }, noir: { value: 0 }, sat: { value: 1 }, graine: { value: 0 }, film: { value: 0 }, fcoul: { value: C3('#fff') } });
R.setClearColor(0x000000, 1); const hud = new T3.Scene(), camH = new T3.OrthographicCamera(0, W, 0, -H, -10, 10); hud.visible = true;
const E = { scene: null, cam: new T3.PerspectiveCamera(42, W / H, .05, 900), foyer: V3(0, 0, 0), lentille: 0, halo: .6, seuil: .25, expo: 1, vign: .45, flash: 0, fcoul: BLANC, noir: 0, sat: 1, film: 0, dx: 0, dy: 0, zoom: 1, min: 8 };      // état de l'image, fixé par poser(t)
let poser = () => {}; const mobiles = [];
function objectif() { const c = E.cam; c.updateProjectionMatrix(); const e = c.projectionMatrix.elements; e[0] *= E.zoom; e[5] *= E.zoom; e[8] -= E.dx; e[9] -= E.dy; }      // décale et grossit l'image sans changer la perspective (format large)
function projette(l) { E.cam.updateMatrixWorld(); objectif(); const m = new T3.Matrix4().multiplyMatrices(E.cam.projectionMatrix, E.cam.matrixWorldInverse), v = V3(0, 0, 0); return l.map(p => { v.copy(p); const d = v.clone().applyMatrix4(E.cam.matrixWorldInverse).z; if (d > -.3) return null; v.applyMatrix4(m); return [v.x * W / 2, v.y * H / 2]; }); }
function combien(t) {                                 // nombre de sous-images : selon la vitesse à l'écran
  poser(t); const av = new T3.Vector3(), p = E.cam.position, sc = E.scene; E.cam.getWorldDirection(av); const dr = av.clone().cross(E.cam.up).normalize(), ha = dr.clone().cross(av), rep = []; for (const d of [3, 9, 30]) for (const a of [-.25, 0, .25]) for (const b of [-.4, 0, .4]) rep.push(p.clone().addScaledVector(av, d).addScaledVector(dr, a * d).addScaledVector(ha, b * d)); const nb = rep.length;
  const suit = () => mobiles.filter(o => o.visible && racine(o) === E.scene).map(o => o.getWorldPosition(new T3.Vector3())), mA = suit(), a = projette([...rep, ...mA]), min = E.min, hA = etatHud(); poser(t + OBT); let m = 0; if (E.scene !== sc) return 10; const b = projette([...rep, ...suit()]), hB = etatHud();
  if (a.length === b.length) a.forEach((q, i) => { if (q && b[i] && Math.abs(q[0]) < W && Math.abs(q[1]) < H) m = Math.max(m, Math.hypot(q[0] - b[i][0], q[1] - b[i][1])); }); let mh = 0; for (const k in hA) if (hB[k]) mh = Math.max(mh, Math.hypot(hA[k][0] - hB[k][0], hA[k][1] - hB[k][1]), 300 * Math.abs(hA[k][2] - hB[k][2]));
  return Math.round(borne(Math.max(min, 4 + m / 4.5, mh / 4), 6, 22));
}
const racine = o => { while (o.parent) { if (!o.parent.visible) return null; o = o.parent; } return o; }, etatHud = () => { const r = {}; hud.children.forEach(o => { if (o.visible) r[o.id] = [o.position.x, o.position.y, o.scale.x]; }); return r; };
function photographie(t, N) {
  const n = N || combien(t); poser(t); const h0 = JSON.stringify(etatHud()), a0 = hud.children.map(o => o.visible ? o.material.opacity : 0).join(); poser(t + OBT); const fixe = h0 === JSON.stringify(etatHud()) && a0 === hud.children.map(o => o.visible ? o.material.opacity : 0).join(); R.setRenderTarget(rA); R.clear(); R.setRenderTarget(rTA); R.setClearColor(0, 0); R.clear();
  for (let i = 0; i < n; i++) {
    poser(t + OBT * (i + .5) / n); const c = E.cam, x = halton(i + 1, 2) - .5, y = halton(i + 1, 3) - .5; objectif();
    if (E.lentille > 0) { const a = 6.2832 * halton(i + 1, 5), r = E.lentille * Math.sqrt(halton(i + 1, 7)), av = new T3.Vector3(); c.updateMatrixWorld(); const dr = V3(1, 0, 0).applyQuaternion(c.quaternion), ha = V3(0, 1, 0).applyQuaternion(c.quaternion), up = c.up.clone(); c.getWorldDirection(av); const D = E.foyer.clone().sub(c.position).dot(av), cible_ = c.position.clone().addScaledVector(av, Math.max(.5, D)); c.position.addScaledVector(dr, r * Math.cos(a)).addScaledVector(ha, r * Math.sin(a)); c.up.copy(ha); c.lookAt(cible_); c.up.copy(up); }
    c.projectionMatrix.elements[8] += 2.4 * x / W; c.projectionMatrix.elements[9] += 2.4 * y / H; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    R.setRenderTarget(rS); R.setClearColor(0x000000, 1); R.clear(); R.render(E.scene, c); fAcc.uniforms.a.value = rS.texture; fAcc.uniforms.k.value = 1 / n; passe(fAcc, rA);
    if ((!fixe || !i) && hud.children.some(o => o.visible)) { fAcc.uniforms.k.value = fixe ? 1 : 1 / n; R.setRenderTarget(rT); R.setClearColor(0, 0); R.clear(); R.render(hud, camH); fAcc.uniforms.a.value = rT.texture; passe(fAcc, rTA); }
  }
  let src = rA; pyr.forEach((r, k) => { fBas.uniforms.a.value = src.texture; fBas.uniforms.p.value.set(1 / src.width, 1 / src.height); fBas.uniforms.seuil.value = k ? -1 : E.seuil; passe(fBas, r); src = r; });
  for (let k = NIV - 1; k > 0; k--) { fHaut.uniforms.a.value = pyr[k].texture; fHaut.uniforms.p.value.set(1 / pyr[k].width, 1 / pyr[k].height); fHaut.uniforms.k.value = .78; passe(fHaut, pyr[k - 1]); }
  const f = fFin.uniforms; f.halo.value = E.halo; f.expo.value = E.expo; f.vign.value = E.vign; f.flash.value = E.flash; f.fcoul.value = E.fcoul; f.noir.value = E.noir; f.sat.value = E.sat; f.film.value = E.film; f.graine.value = (Math.round(t * IPS) % 97) * 3.7; passe(fFin, null); R.info.reset(); return n;
}

/* ---------- textes ---------- */
function planche(dessin, w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; dessin(c.getContext('2d'), w, h); const t = new T3.CanvasTexture(c); t.colorSpace = T3.NoColorSpace; t.premultiplyAlpha = true; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = T3.LinearMipmapLinearFilter; return t; }
const mesure = document.createElement('canvas').getContext('2d'), POL = (s, g = 800) => `${g} ${s}px Geist`;
function largeur(l, s, esp, g) { mesure.font = POL(s, g); mesure.letterSpacing = esp * s + 'px'; return Math.max(...l.map(x => mesure.measureText(x).width)); }
function ecrit(lignes, s, { coul = '#fff', ombre = null, lueur = 0, esp = -.045, g = 800, inter = 1.04, marge = .35, contour = null } = {}) {      // lignes de texte -> texture, taille en pixels
  const l = [].concat(lignes), w = Math.ceil(largeur(l, s, esp, g) + 2 * marge * s), h = Math.ceil(s * inter * l.length + 2 * marge * s);
  return { w, h, t: planche(c => { c.font = POL(s, g); c.letterSpacing = esp * s + 'px'; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; const pose = (f, dx, dy) => l.forEach((x, i) => { c.fillStyle = f; c.fillText(x, w / 2 + esp * s / 2 + dx, marge * s + s * (inter * i + .80) + dy); });
    if (lueur) { c.shadowColor = 'rgba(255,96,0,.75)'; c.shadowBlur = lueur; pose('rgba(255,96,0,.9)', 0, 0); c.shadowBlur = 0; c.shadowColor = 'transparent'; } if (ombre === 'douce') { c.shadowColor = 'rgba(0,0,0,.55)'; c.shadowBlur = s * .42; pose(coul, 0, 0); c.shadowColor = 'rgba(0,0,0,.85)'; c.shadowBlur = s * .13; c.shadowOffsetY = s * .04; } else if (ombre) { const n = LV(Math.ceil(s * .045), 6); for (let k = n; k > 0; k--) pose(ombre, k / n * s * .036, k / n * s * .060); } if (contour) { c.lineJoin = 'round'; c.lineWidth = s * .085; c.strokeStyle = contour; l.forEach((x, i) => c.strokeText(x, w / 2 + esp * s / 2, marge * s + s * (inter * i + .80))); } pose(coul, 0, 0); }, w, h) };
}
function affiche(lignes, s, o) {                      // texte à plat, en pixels d'écran, net
  const e = ecrit(lignes, s, o), m = new T3.Mesh(new T3.PlaneGeometry(e.w, e.h), new T3.MeshBasicMaterial({ map: e.t, transparent: true, depthTest: false, depthWrite: false, blending: T3.CustomBlending, blendSrc: T3.OneFactor, blendDst: T3.OneMinusSrcAlphaFactor, blendSrcAlpha: T3.OneFactor, blendDstAlpha: T3.OneMinusSrcAlphaFactor }));
  m.material.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'gl_FragColor = texture2D(map, vMapUv) * opacity;'); }; m.visible = false; hud.add(m); m.w = e.w; m.h = e.h; m.met = (x, y, k = 1, r = 0, a = 1) => { m.visible = a > .003 && k > .003; m.position.set(x, -y, 0); m.scale.setScalar(k); m.rotation.z = -r; m.material.opacity = a; }; return m;
}
function enseigne(lignes, haut, { coul = '#fff', force = 1, s = 160, ...o } = {}) {      // texte posé dans la scène ; haut : taille des lettres en unités du monde
  const e = ecrit(lignes, s, { coul: '#fff', ...o }), k = haut / s, m = new T3.Mesh(new T3.PlaneGeometry(e.w * k, e.h * k), new T3.MeshBasicMaterial({ map: e.t, color: C3(coul).multiplyScalar(force), transparent: true, depthWrite: false, side: T3.DoubleSide, fog: false })); m.larg = e.w * k; return m;
}

/* ---------- matières néon ---------- */
const plat = (c, k = 1, o = {}) => new T3.MeshBasicMaterial({ color: c.clone().multiplyScalar(k), ...o });
const matCorps = (c, k = 1) => new T3.ShaderMaterial({ uniforms: { c: { value: c.clone() }, k: { value: k } }, vertexShader: 'varying vec3 n; void main(){ n = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec3 n; uniform vec3 c; uniform float k; void main(){ vec3 m = normalize(n); float a = .70 + .30 * max(0., m.z) + .16 * max(0., m.y) - .10 * max(0., -m.y); gl_FragColor = vec4(c * a * k, 1.); }' });
const matCoque = (c, k = 1, fond = .035) => new T3.ShaderMaterial({ uniforms: { c: { value: c.clone() }, k: { value: k }, f: { value: fond } }, vertexShader: 'varying vec3 n, v; void main(){ vec4 p = modelViewMatrix * vec4(position, 1.); v = -p.xyz; n = normalize(normalMatrix * normal); gl_Position = projectionMatrix * p; }', fragmentShader: 'varying vec3 n, v; uniform vec3 c; uniform float k, f; void main(){ float r = 1. - abs(dot(normalize(n), normalize(v))); gl_FragColor = vec4(c * (f + 1.1 * pow(r, 5.) + .16 * r * r) * k, 1.); }', side: T3.DoubleSide });
const traitMat = {}; function trait(c, ep, k = 1) { const id = c.getHexString() + ep + k; return traitMat[id] ||= new T3.LineMaterial({ color: c.clone().multiplyScalar(k), linewidth: ep, worldUnits: true, fog: false }); }
const lignes = (pts, c, ep, k) => { const g = new T3.LineSegmentsGeometry(); g.setPositions(pts); const l = new T3.LineSegments2(g, trait(c, ep, k)); l.frustumCulled = false; return l; };
function aretes(geo, c = ORANGE, ep = .02, { k = 1.15, face = .05, angle = 25 } = {}) {      // objet néon : faces presque noires, arêtes lumineuses
  const g = new T3.Group(), e = new T3.EdgesGeometry(geo, angle), m = new T3.Mesh(geo, new T3.MeshBasicMaterial({ color: c.clone().multiplyScalar(face), polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2, side: T3.DoubleSide })); g.add(m, lignes(e.attributes.position.array, c, ep, k)); g.face = m; return g;
}
const cercle = (r, n = 72, y = 0) => { const p = []; for (let i = 0; i < n; i++) for (const j of [i, i + 1]) p.push(r * Math.cos(j / n * 6.28319), y, r * Math.sin(j / n * 6.28319)); return p; };
const flaque = (r, c = ORANGE, k = .55) => { const m = new T3.Mesh(new T3.CircleGeometry(r, 48), new T3.ShaderMaterial({ uniforms: { c: { value: c.clone() }, k: { value: k } }, vertexShader: 'varying vec2 u; void main(){ u = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 u; uniform vec3 c; uniform float k; void main(){ float d = 1. - min(1., length(u)); gl_FragColor = vec4(c * k * d * d * (.6 + .4 * d), 1.); }', transparent: true, depthWrite: false, blending: T3.AdditiveBlending })); m.rotation.x = -Math.PI / 2; m.position.y = .012; return m; };
/* sol quadrillé : lignes lissées, qui s'éteignent au loin et s'allument près des lumières */
function quadrille(c = ORANGE, pas = 1) {
  const L = [...Array(6)].map(() => new T3.Vector4(0, 0, 0, 0)), m = new T3.ShaderMaterial({ uniforms: { c: { value: c.clone() }, pas: { value: pas }, base: { value: .20 }, port: { value: 26 }, L: { value: L } }, vertexShader: 'varying vec3 p; void main(){ vec4 q = modelMatrix * vec4(position, 1.); p = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }',
    fragmentShader: `varying vec3 p; uniform vec3 c; uniform float pas, base, port; uniform vec4 L[6]; float g(vec2 x, float e){ vec2 f = max(fwidth(x), vec2(1e-5)), d = abs(fract(x - .5) - .5); vec2 a = vec2(e) + f * .75, r = 1. - smoothstep(a - f * .75, a + f * .75, d); r *= min(vec2(1.), vec2(e) * 2.2 / f + .25); return max(r.x, r.y); }
    void main(){ vec2 x = p.xz / pas; float d = distance(p, cameraPosition), a = g(x, .010) * exp(-d / port), k = base; vec3 s = vec3(0.); for (int i = 0; i < 6; i++) { if (L[i].w <= 0.) continue; float r = distance(p.xz, L[i].xy); float w = L[i].w / (1. + r * r * L[i].z); k += w; s += c * w * .035; } gl_FragColor = vec4(c * a * k + s + c * .0018, 1.); }` });
  const s = new T3.Mesh(new T3.PlaneGeometry(1600, 1600), m); s.rotation.x = -Math.PI / 2; s.lum = L; s.eteint = () => L.forEach(l => l.set(0, 0, 0, 0)); s.eclaire = (i, x, z, r, k) => L[i].set(x, z, 1 / (r * r), k); return s;
}
const voute = () => { const m = new T3.Mesh(new T3.SphereGeometry(700, 24, 16), new T3.ShaderMaterial({ side: T3.BackSide, depthWrite: false, uniforms: { k: { value: 1 }, c: { value: ORANGE.clone() } }, vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec3 d; uniform float k; uniform vec3 c; void main(){ float h = abs(d.y); gl_FragColor = vec4(c * (.030 * exp(-h * 9.) + .010 * exp(-h * 2.5)) * k, 1.); }' })); m.renderOrder = -10; m.frustumCulled = false; return m; };

/* ---------- le bonhomme : pictogramme articulé, 1,83 de haut, tourné vers +z ---------- */
function bonhomme(c = ORANGE, k = 1) {
  const mat = matCorps(c, k), g = new T3.Group(), os = (par, x, y, z = 0) => { const o = new T3.Group(); o.position.set(x, y, z); par.add(o); return o; }, cap = (par, r, l) => { const m = new T3.Mesh(new T3.CapsuleGeometry(r, l, 8, 20), mat); m.position.y = -l / 2; par.add(m); return m; };
  const bas = os(g, 0, .86), tor = os(bas, 0, 0), ge = new T3.RoundedBoxGeometry(.50, .64, .25, 6, .11); { const p = ge.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) * mix(.80, 1, P(y, -.32, .2))); } ge.computeVertexNormals(); } const tr = new T3.Mesh(ge, mat); tr.position.y = .27; tor.add(tr);
  const cou = os(tor, 0, .60), te = new T3.Mesh(new T3.SphereGeometry(.168, 28, 20), mat); te.position.y = .20; cou.add(te); const br = s => { const e = os(tor, s * .285, .485), b = cap(e, .074, .27), c = os(e, 0, -.27), a = cap(c, .068, .27), m = os(c, 0, -.30); return { e, c, m }; }, ja = s => { const h = os(bas, s * .115, -.02), a = cap(h, .098, .37), q = os(h, 0, -.37), b = cap(q, .092, .37); return { h, q }; };
  const G = br(1), D = br(-1), JG = ja(1), JD = ja(-1);
  Object.assign(g, { mat, bas, tor, cou, mainG: G.m, mainD: D.m, pose(p) { const o = { ...REPOS, ...p }; bas.position.set(o.x, .86 + o.y, o.z); bas.rotation.set(o.bx, o.tour, o.bz); tor.rotation.set(o.dos, o.vrille, o.pen); cou.rotation.set(o.tete, o.tourne, o.incl); G.e.rotation.set(-o.gx, o.gy, o.gz); D.e.rotation.set(-o.dx, -o.dy, -o.dz); G.c.rotation.set(-o.gc, 0, 0); D.c.rotation.set(-o.dc, 0, 0); JG.h.rotation.set(-o.ax, 0, o.az); JD.h.rotation.set(-o.bbx, 0, -o.bbz); JG.q.rotation.x = o.ac; JD.q.rotation.x = o.bbc; return g; } }); g.pose({}); mobiles.push(G.m, D.m, cou); return g;
}
const REPOS = { x: 0, y: 0, z: 0, bx: 0, bz: 0, tour: 0, dos: 0, vrille: 0, pen: 0, tete: 0, tourne: 0, incl: 0, gx: 0, gy: 0, gz: .07, gc: .08, dx: 0, dy: 0, dz: .07, dc: .08, ax: 0, az: .015, ac: 0, bbx: 0, bbz: .015, bbc: 0 };
const POSE = {
  debout: t => ({ y: .004 * Math.sin(2.1 * t), dos: .012 * Math.sin(1.7 * t), gz: .08 + .015 * Math.sin(2.1 * t), dz: .08 + .015 * Math.sin(2.1 * t + .5), tourne: .06 * Math.sin(.9 * t) }),
  marche: (ph, k = 1) => { const s = Math.sin(ph), c = Math.cos(ph); return { ax: .55 * s * k, bbx: -.55 * s * k, ac: (.12 + .55 * Math.max(0, c)) * k, bbc: (.12 + .55 * Math.max(0, -c)) * k, gx: -.55 * s * k, dx: .55 * s * k, gc: .35 * k, dc: .35 * k, y: -.045 * k * Math.abs(s), dos: .06 * k, vrille: .08 * s * k }; },
  peur: t => ({ y: -.05 + .012 * Math.sin(61 * t), x: .012 * Math.sin(53 * t), dos: .16 + .02 * Math.sin(47 * t), gx: 1.5, gz: .10, gy: -.55, gc: 1.75 + .05 * Math.sin(57 * t), dx: 1.5, dz: .10, dy: -.55, dc: 1.75 + .05 * Math.sin(51 * t), ax: .28, ac: .50 + .10 * Math.sin(43 * t), bbx: .28, bbc: .50 + .10 * Math.sin(43 * t + 2.4), az: -.03, bbz: -.03, tete: .20 }),
  bouton: p => ({ dx: mix(2.5, .82, p), dz: .02, dc: mix(.75, .10, p), dos: mix(-.10, .34, p), gx: mix(.2, -.5, p), gc: .4, ax: mix(0, .45, p), ac: mix(.05, .55, p), bbx: mix(0, -.25, p), bbc: .15, y: mix(.01, -.07, p), tete: mix(-.05, .15, p) }),
  assis: t => ({ y: -.66, dos: .30, ax: 1.60, ac: 1.75, bbx: 1.50, bbc: 1.65, gx: 1.05, gc: .45, dx: 1.05, dc: .45, tete: .35 + .04 * Math.sin(1.3 * t) }),
  haut: t => ({ tete: -.55, dos: -.10, gz: .10, dz: .10, y: .004 * Math.sin(2 * t) }),
  victoire: t => ({ gx: 0, gz: 2.65 + .06 * Math.sin(5 * t), gc: .1, dx: 0, dz: 2.65 + .06 * Math.sin(5 * t + 1), dc: .1, tete: -.25, dos: -.08 }),
  vol: t => ({ dx: 3.05, dz: .04, dc: 0, gx: -.25, gz: .16, gc: .2, dos: -.05, tete: -.30, ax: .10 + .06 * Math.sin(9 * t), ac: .25, bbx: -.12 - .06 * Math.sin(9 * t), bbc: .12 }),
};
const fond = (a, b, p) => { const r = {}, x = { ...REPOS, ...a }, y = { ...REPOS, ...b }; for (const k in x) r[k] = mix(x[k], y[k], p); return r; };
