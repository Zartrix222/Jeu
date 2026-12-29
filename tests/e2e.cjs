// Parcours complet dans Chromium au format iPhone. Lancer : node tests/e2e.cjs
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), os = require('os'), assert = require('assert/strict');
const root = path.join(__dirname, '..'), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'sm-'));
const MIME = { html: 'text/html', js: 'text/javascript', css: 'text/css', png: 'image/png', webmanifest: 'application/manifest+json' };
const srv = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': MIME[f.split('.').pop()] || 'text/plain' }); r.end(d); }); });
const PASS = 'cactus-lanterne-orage-9';
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1';

(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${srv.address().port}/`, br = await chromium.launch();
  const used = new Set(), present = new Set(), out = [], errs = []; let n = 0;
  const open = async (w = 440, h = 956, init) => {
    const c = await br.newContext({ viewport: { width: w, height: h }, isMobile: true, hasTouch: true, locale: 'fr-FR', timezoneId: 'Europe/Paris', userAgent: UA, reducedMotion: 'reduce', acceptDownloads: true });
    await c.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: base });
    const p = await c.newPage(); p.setDefaultTimeout(5000);
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
    p.on('request', q => { if (!q.url().startsWith(base) && !/^(blob|data):/.test(q.url())) out.push(q.url()); });
    await p.exposeFunction('__used', a => used.add(a));
    await p.addInitScript(() => { addEventListener('click', e => { const b = e.target.closest?.('[data-act]'); if (b) window.__used(b.dataset.act); }, true); addEventListener('submit', e => window.__used('form:' + e.target.dataset.form), true); });
    if (init) await p.addInitScript(init);
    await p.goto(base); await p.waitForSelector('.shield');
    return p;
  };
  const step = async (name, fn) => { await fn(); n++; console.log('ok', name); };
  const scanActs = async p => { for (const a of await p.$$eval('[data-act],[data-form]', e => e.map(x => x.dataset.act || 'form:' + x.dataset.form))) present.add(a); const bad = await p.$$eval('[aria-pressed],[aria-checked]', e => e.filter(x => !/^(true|false|mixed)$/.test(x.getAttribute('aria-pressed') ?? x.getAttribute('aria-checked'))).map(x => x.outerHTML.slice(0, 90))); assert.deepEqual(bad, [], 'état de bouton invalide'); };
  const go = async (p, r) => { await p.evaluate(x => { location.hash = x; }, r); await p.waitForFunction(x => document.querySelector('#view').textContent.length > 40 && location.hash === '#' + x, r); await p.waitForTimeout(60); await scanActs(p); };
  const tap = async (p, s) => { await scanActs(p); await p.locator(s).first().click(); await p.waitForTimeout(50); await scanActs(p); };
  const text = p => p.innerText('#view');
  const save = async (p, trigger) => { await tap(p, trigger); await p.waitForSelector('#dlg h2:has-text("Fichier prêt")'); await scanActs(p); const [d] = await Promise.all([p.waitForEvent('download'), p.click('#dlg [data-act=fsave]')]); const f = path.join(tmp, Date.now() + '-' + d.suggestedFilename()); await d.saveAs(f); return f; };
  const png = path.join(tmp, 'capture.png'), jpg = path.join(tmp, 'gps.jpg');

  try {
    const main = await open(), vault = await open();
    const p = main; // sert à fabriquer les images d'essai
    // Fichiers d'essai : une vraie image, puis la même avec un bloc EXIF GPS.
    const raw = await p.evaluate(() => { const c = document.createElement('canvas'); c.width = 60; c.height = 90; const g = c.getContext('2d'); g.fillStyle = '#39f'; g.fillRect(0, 0, 60, 90); return [c.toDataURL('image/png'), c.toDataURL('image/jpeg')].map(x => x.split(',')[1]); });
    fs.writeFileSync(png, Buffer.from(raw[0], 'base64'));
    { const T = Buffer.alloc(220), e = (o, t, y, c, v) => { T.writeUInt16LE(t, o); T.writeUInt16LE(y, o + 2); T.writeUInt32LE(c, o + 4); T.writeUInt32LE(v, o + 8); };
      T.write('II'); T.writeUInt16LE(42, 2); T.writeUInt32LE(8, 4); T.writeUInt16LE(2, 8); e(10, 0x10f, 2, 6, 150); e(22, 0x8825, 4, 1, 50); T.write('Apple', 150); T.writeUInt16LE(4, 50); e(52, 1, 2, 2, 0x4e); e(64, 2, 5, 3, 160); e(76, 3, 2, 2, 0x45); e(88, 4, 5, 3, 184);
      [48, 51, 24, 2, 21, 7].forEach((x, i) => { T.writeUInt32LE(x, 160 + i * 8); T.writeUInt32LE(1, 164 + i * 8); });
      const j = Buffer.from(raw[1], 'base64'), len = Buffer.alloc(2); len.writeUInt16BE(T.length + 8); fs.writeFileSync(jpg, Buffer.concat([j.subarray(0, 2), Buffer.from([0xff, 0xe1]), len, Buffer.from('Exif\0\0'), T, j.subarray(2)])); }

    const partA = async () => { const p = main;
    await step('accueil sans faux score', async () => { const t = await text(p); assert.match(t, /score non calculé/); assert.doesNotMatch(t, /sur 100/); await scanActs(p); });
    await step('bilan : réponses, retour, score', async () => {
      await tap(p, 'text=Faire mon bilan'); await tap(p, '[data-act=ans][data-v=non]'); await tap(p, '[data-act=qback]'); await tap(p, '[data-act=ans][data-v=non]');
      for (let i = 1; i < 20; i++) await tap(p, `[data-act=ans][data-v=${i % 7 === 0 ? 'nsp' : i % 2 ? 'oui' : 'non'}]`);
      await tap(p, '.chip:has-text("TikTok")'); await tap(p, '[data-act=qend]'); assert.match(await text(p), /sur 100/);
    });
    const scoreNow = async () => +(await p.innerText('.shield b'));
    await step('corriger un risque augmente le score', async () => { const a = await scoreNow(); await tap(p, '[data-act=fix]'); assert.ok(await scoreNow() > a); await go(p, 'risques'); await tap(p, '[data-act=fix]'); });
    await step('score conservé après rechargement', async () => { await go(p, 'accueil'); const a = await scoreNow(); await p.reload(); await p.waitForSelector('.shield b'); assert.equal(await scoreNow(), a); await tap(p, 'summary'); assert.match(await text(p), /65 %/); });
    await step('courbe et historique', async () => { await go(p, 'historique'); await p.locator('.chart circle').first().tap(); assert.match(await p.innerText('#ctip'), /sur 100/); });
    await step('refaire le bilan', async () => { await go(p, 'accueil'); await tap(p, '[data-act=redo]'); assert.match(await text(p), /Question 1 sur 20/); });
    await step('recherche guidée : lien seulement après accord', async () => {
      await go(p, 'recherche'); assert.equal(await p.locator('[data-search][href]').count(), 0);
      await p.fill('#i-f-nom', 'Zoé Exemple'); await p.fill('#i-f-tel', '+33 6 12 34 56 78'); assert.equal(await p.locator('[data-search][href]').count(), 0);
      await tap(p, '[data-act=flip]'); assert.equal(await p.getAttribute('[data-search=nom]', 'href'), 'https://www.google.com/search?q=' + encodeURIComponent('"Zoé Exemple"'));
      assert.match(decodeURIComponent(await p.getAttribute('[data-search=tel]', 'href')), /"0612345678" OR "06 12 34 56 78"/);
      await tap(p, '[data-act=put][data-v=ddg]'); assert.match(await p.getAttribute('[data-search=nom]', 'href'), /^https:\/\/duckduckgo/); assert.equal(await p.inputValue('#i-f-nom'), 'Zoé Exemple');
      await tap(p, '[data-act=find][data-v=found]'); await tap(p, '[data-act=findend]');
    });
    await step('analyse de profils', async () => {
      await go(p, 'profils'); await p.fill('#i-pf-pseudo', 'zoe2009'); await p.fill('#i-pf-nom', 'Zoé Exemple'); await p.fill('#i-pf-bio', '<img src=x onerror=alert(1)> lycée Jean Moulin'); await tap(p, '[data-act=flip]'); await tap(p, 'text=Analyser ce profil');
      const t = await text(p); assert.match(t, /2009/); assert.match(t, /lycée Jean Moulin/);
      await p.selectOption('#i-pf-net', 'Discord'); await p.fill('#i-pf-pseudo', 'zoe_2'); await tap(p, 'text=Analyser ce profil'); await p.fill('#i-pf-pseudo', 'x'); await tap(p, '[data-act=profdel]');
    });
    await step('analyse de texte, sans exécution de code injecté', async () => {
      await go(p, 'texte'); await p.fill('#i-f-text', 'Salut <script>x</script><b>Zoé</b>, 06 12 34 56 78, 12 rue des Lilas'); await tap(p, 'button:has-text("Analyser")');
      assert.equal(await p.locator('mark').count(), 2); assert.equal(await p.locator('.out script, .out b').count(), 0);
      await tap(p, '[data-act=copyred]'); const c = await p.evaluate(() => navigator.clipboard.readText()); assert.doesNotMatch(c, /06 12|Lilas/); await tap(p, '[data-act=scanclear]'); assert.equal(await p.locator('mark').count(), 0);
    });
    await step('photo : GPS trouvé, copie nettoyée', async () => {
      await go(p, 'photo'); await p.setInputFiles('[data-in=photo]', jpg); await p.waitForSelector('text=Position GPS présente'); assert.match(await text(p), /48\.8566/);
      const f = await save(p, '[data-act=photoclean]'), b = fs.readFileSync(f); assert.equal(b.readUInt16BE(0), 0xffd8); assert.equal(b.indexOf('Exif'), -1);
    });
    await step('fuites : suivi et rappel calendrier', async () => {
      await go(p, 'fuites'); await p.fill('#i-f-leak', 'a@b.fr'); await tap(p, 'button:has-text("Ajouter")'); assert.equal(await p.locator('[data-act=leakset]').count(), 0);
      await p.fill('#i-f-leak', 'perso'); await tap(p, 'button:has-text("Ajouter")'); await tap(p, '[data-act=leakset][data-v="1"]'); await tap(p, '[data-act=leakkind][data-v=mdp]'); assert.equal(await p.getAttribute('[data-act=leakset][data-v="1"]', 'aria-pressed'), 'true'); assert.equal(await p.getAttribute('[data-act=leakkind][data-v=mdp]', 'aria-pressed'), 'true'); await tap(p, '[data-act=leakdone]'); assert.equal(await p.getAttribute('[data-act=leakdone]', 'aria-checked'), 'true');
      const f = await save(p, 'text=Créer le rappel'); const i = fs.readFileSync(f, 'utf8'); assert.match(i, /RRULE:FREQ=MONTHLY;INTERVAL=1\r\n/); assert.match(i, /DTSTART:\d{8}T180000/);
      await tap(p, '[data-act=leakdel]'); await tap(p, '#dlg [data-v=ok]'); assert.equal(await p.locator('[data-act=leakset]').count(), 0);
    });
    await step('réseaux : cases, guides, « pas chez moi »', async () => {
      await go(p, 'reseaux'); await tap(p, '[data-act=use][data-k=discord]');
      for (const k of ['tiktok', 'snapchat', 'instagram', 'discord']) {
        await go(p, k); await tap(p, '[data-act=chk]'); assert.equal(await p.getAttribute('[data-act=chk]', 'aria-checked'), 'true');
        await tap(p, '.item summary'); await tap(p, '.item details[open] [data-act=na]'); await tap(p, '[data-act=netlog]'); await tap(p, '[data-act=guide]');
        await tap(p, '[data-act=gstep][data-v=ok]'); await tap(p, '[data-act=gback]'); await tap(p, '[data-act=gstep][data-v=na]');
        for (let i = 0; i < 20 && await p.locator('[data-act=gstep]').count(); i++) await tap(p, '[data-act=gstep][data-v=""]');
        assert.equal(await p.evaluate(() => location.hash), '#' + k);
      }
    });
    await step('urgence : étapes, numéros, modèles', async () => {
      await go(p, 'sos'); assert.deepEqual(await p.$$eval('.calls a', a => a.map(x => x.getAttribute('href'))), ['tel:17', 'sms:114', 'tel:3018', 'tel:112']);
      await tap(p, '[data-act=sos]'); await tap(p, '[data-act=sosreset]'); await tap(p, '#dlg [data-v=ok]'); assert.equal(await p.locator('[aria-checked=true]').count(), 0);
      await go(p, 'signaler'); assert.ok((await p.$$eval('#view a[target=_blank]', a => a.every(x => x.href.startsWith('https://') && x.rel.includes('noopener')))));
      await go(p, 'contacts'); await tap(p, '[data-act=copynum][data-v="3018"]'); assert.equal(await p.evaluate(() => navigator.clipboard.readText()), '3018');
      for (const t of ['plateforme', 'site', 'moteur', 'faits', 'proche', 'etab']) { await go(p, 'messages'); await tap(p, `[data-act=tpl][data-v=${t}]`); assert.ok((await p.innerText('#msg')).length > 150); await tap(p, '[data-act=tpl][data-v=""]'); }
      await tap(p, '[data-act=tpl][data-v=site]'); await p.fill('#i-m-url', 'https://exemple.fr/a'); await p.fill('#i-m-date', '2026-12-24'); await tap(p, '[data-act=kind]'); await tap(p, '[data-act=flip]');
      const m = await p.innerText('#msg'); assert.match(m, /exemple\.fr\/a/); assert.match(m, /24 décembre 2026/); assert.match(m, /mineur/); assert.match(await p.getAttribute('#mailto', 'href'), /^mailto:\?subject=.*RGPD/);
      await tap(p, '[data-act=copymsg]'); assert.match(await p.evaluate(() => navigator.clipboard.readText()), /exemple\.fr/);
    });
    };
    const partB = async () => { const p = vault;
    let zip, bak;
    await step('coffre : création et refus des phrases faibles', async () => {
      await go(p, 'coffre'); await p.fill('#p1', 'court'); await tap(p, 'text=Créer le coffre'); assert.match(await p.innerText('#verr'), /12 caractères/);
      await tap(p, '[data-act=genpass]'); assert.equal((await p.inputValue('#p1')).split('-').length, 7); await tap(p, '[data-act=eye]');
      await p.fill('#p1', PASS); await p.fill('#p2', PASS); await tap(p, '[data-act=flip]'); assert.equal(await p.inputValue('#p2'), PASS, 'phrase effacée par la case'); await tap(p, 'text=Créer le coffre'); await p.waitForSelector('[data-act=evnew]');
    });
    await step('coffre : ajout, rien en clair dans IndexedDB', async () => {
      await tap(p, '[data-act=evnew]'); await p.setInputFiles('[data-in=ev]', [{ name: 'capture é 1.png', mimeType: 'image/png', buffer: fs.readFileSync(png) }, { name: 'gps.jpg', mimeType: 'image/jpeg', buffer: fs.readFileSync(jpg) }]); await p.waitForTimeout(300);await p.waitForSelector('[data-act=evrmnew]'); await tap(p, '[data-act=evrmnew][data-i="1"]');
      await p.fill('#i-ev-title', 'MENACETEST'); await p.fill('#i-ev-pseudos', 'troll_42'); await p.fill('#i-ev-when', '2026-12-20T21:15'); await p.fill('#i-ev-url', 'javascript:alert(1)'); await p.fill('#i-ev-desc', 'Texte <b>gras</b>'); await tap(p, 'text=Enregistrer dans le coffre'); await p.waitForSelector('[data-act=evdel]');
      assert.match(await text(p), /MENACETEST[\s\S]*troll_42/); assert.equal(await p.locator('dd a').count(), 0); await p.waitForFunction(() => document.querySelector('img[data-file]')?.naturalWidth === 60);
      const dump = await p.evaluate(async () => { const d = await new Promise(r => { const q = indexedDB.open('shieldme-vault'); q.onsuccess = () => r(q.result); }); let s = JSON.stringify(localStorage); for (const n of d.objectStoreNames) for (const x of await new Promise(r => { const q = d.transaction(n).objectStore(n).getAll(); q.onsuccess = () => r(q.result); })) for (const v of Object.values(x)) s += v instanceof Uint8Array ? new TextDecoder('latin1').decode(v) : String(v); d.close(); return s; });
      for (const w of ['MENACETEST', 'troll_42', 'PNG', 'IHDR', PASS, 'Zoé', 'Lilas']) assert.ok(!dump.includes(w), 'en clair : ' + w);
    });
    await step('coffre : pièce, modification, export', async () => {
      await tap(p, '[data-act=evfile]'); await p.waitForSelector('#dlg.full img'); await scanActs(p); const o = await save(p, '[data-act=evorig]'); assert.ok(fs.readFileSync(o).equals(fs.readFileSync(png)), 'original altéré');
      await tap(p, '[data-act=evedit]'); await p.fill('#i-ev-title', 'Abandon'); await tap(p, '[data-act=evcancel]'); await tap(p, '#dlg [data-v=ok]'); assert.match(await text(p), /MENACETEST/);
      await tap(p, '[data-act=evedit]'); await p.setInputFiles('[data-in=ev]', jpg); await p.waitForSelector('[data-act=evrmnew]'); await tap(p, 'text=Enregistrer dans le coffre'); await p.waitForSelector('[data-act=evdel]');
      await tap(p, '[data-act=evedit]'); await p.locator('[data-act=evrm]').nth(1).click(); await tap(p, 'text=Enregistrer dans le coffre'); await p.waitForSelector('[data-act=evdel]'); assert.equal(await p.locator('[data-act=evfile]').count(), 1);
      zip = await save(p, '[data-act=vzip]');
      const r = require('child_process').execFileSync('python3', ['-I', '-c', 'import zipfile,sys,hashlib\nz=zipfile.ZipFile(sys.argv[1]);assert z.testzip() is None\nfor l in z.read("empreintes-sha256.txt").decode().split("\\n"):\n  if l:\n    h,n=l.split("  ");assert hashlib.sha256(z.read(n)).hexdigest()==h\nprint(z.namelist());print(z.read("rapport.html").decode())', zip]).toString();
      assert.match(r, /pieces\/001-capture_é_1\.png/); assert.match(r, /MENACETEST/); assert.match(r, /&lt;b&gt;gras/);
    });
    await step('coffre : filtre, sauvegarde, mauvaise phrase, changement', async () => {
      await tap(p, '[data-act=evcancel]');
      for (let i = 0; i < 3; i++) { await tap(p, '[data-act=evnew]'); await p.fill('#i-ev-title', 'Note ' + i); await tap(p, 'text=Enregistrer dans le coffre'); await p.waitForSelector('[data-act=evdel]'); await tap(p, '[data-act=evcancel]'); }
      await p.fill('#vq', 'troll'); await p.waitForFunction(() => document.querySelectorAll('#vlist [data-act=evshow]').length === 1); await p.fill('#vq', ''); await p.waitForFunction(() => document.querySelectorAll('#vlist [data-act=evshow]').length === 4);
      bak = await save(p, '[data-act=vbackup]'); assert.ok(!fs.readFileSync(bak, 'utf8').includes('MENACETEST'));
      await tap(p, '[data-act=evshow]'); await tap(p, '[data-act=evdel]'); await tap(p, '#dlg [data-v=ok]'); await p.waitForFunction(() => document.querySelectorAll('#vlist [data-act=evshow]').length === 3);
      await tap(p, '[data-act=vpass]'); await p.fill('#o1', 'mauvaise phrase'); await p.fill('#n1', PASS + 'bis'); await p.fill('#n2', PASS + 'bis'); await tap(p, '#dlg .btn.g'); await p.waitForFunction(() => /incorrecte/.test(document.querySelector('#verr').textContent));
      await p.fill('#o1', PASS); await tap(p, '#dlg .btn.g'); await p.waitForFunction(() => !document.querySelector('#dlg').open);
      await tap(p, '[data-act=vlock]'); await p.waitForSelector('[data-form=vopen]'); await p.fill('#p1', PASS); await tap(p, 'text=Ouvrir le coffre'); await p.waitForFunction(() => /incorrecte/.test(document.querySelector('#verr').textContent));
      await p.fill('#p1', PASS + 'bis'); await tap(p, 'text=Ouvrir le coffre'); await p.waitForSelector('[data-act=evnew]');
    });
    const restore = async (q, file, pass) => { await tap(q, '[data-act=restore]'); await q.setInputFiles('[data-in=bk]', file); await q.fill('#bp', pass); await tap(q, '#dlg .btn.g'); };
    await step('restauration : fusion, puis appareil neuf', async () => {
      await restore(p, bak, PASS); await p.waitForFunction(() => document.querySelectorAll('#vlist [data-act=evshow]').length === 4);
      const q = await open(); await go(q, 'coffre'); await restore(q, bak, 'faux faux faux'); await q.waitForFunction(() => /incorrecte/.test(document.querySelector('#verr').textContent));
      const junk = path.join(tmp, 'x.json'); fs.writeFileSync(junk, '{"a":1}'); await q.setInputFiles('[data-in=bk]', junk); await tap(q, '#dlg .btn.g'); await q.waitForFunction(() => /pas une sauvegarde/.test(document.querySelector('#verr').textContent));
      await q.setInputFiles('[data-in=bk]', bak); await q.fill('#bp', PASS); await tap(q, '#dlg .btn.g'); await q.waitForFunction(() => document.querySelectorAll('#vlist [data-act=evshow]').length === 4);
      await tap(q, '[data-act=evshow]:has-text("MENACETEST")'); await q.waitForFunction(() => document.querySelector('img[data-file]')?.naturalWidth === 60);
      await go(q, 'historique'); assert.match(await text(q), /Coffre-fort créé/); await q.context().close();
    });
    await step('hors ligne', async () => { await p.evaluate(() => navigator.serviceWorker.ready); await p.waitForTimeout(400); await p.context().setOffline(true); await p.goto(base + '#sos'); await p.waitForSelector('.calls'); await p.reload(); await p.waitForSelector('.calls'); await p.context().setOffline(false); });
    await step('phrase oubliée, effacement de l’historique et total', async () => {
      await go(p, 'coffre'); await tap(p, '[data-act=forgot]'); await tap(p, '#dlg [data-act=close]'); await tap(p, '[data-act=forgot]'); await tap(p, '#dlg [data-v=ok]'); await tap(p, '#dlg [data-v=ok]'); await p.waitForSelector('[data-form=vcreate]');
      await go(p, 'historique'); await tap(p, '[data-act=clearlog]'); await tap(p, '#dlg [data-v=ok]'); assert.match(await text(p), /Aucune vérification/);
      await go(p, 'limites'); await tap(p, '[data-act=wipe]'); await tap(p, '#dlg [data-v=ok]'); await tap(p, '#dlg [data-v=ok]'); await p.waitForFunction(() => /score non calculé/.test(document.querySelector('#view').textContent)); assert.match(await text(p), /score non calculé/);
    });
    };
    const partC = async () => {
    await step('aucun débordement à 360, 440 et 760 px, liens internes valides', async () => {
      const pages = ['accueil', 'bilan', 'risques', 'historique', 'identite', 'recherche', 'profils', 'texte', 'photo', 'fuites', 'reseaux', 'tiktok', 'snapchat', 'instagram', 'discord', 'coffre', 'sos', 'signaler', 'messages', 'contacts', 'limites'];
      await Promise.all([360, 440, 760].map(async w => { const q = await open(w); for (const r of pages) { await go(q, r); assert.ok(await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `débordement ${r} à ${w}`); for (const x of await q.$$eval('a[href^="#"]', a => a.map(y => y.getAttribute('href').slice(1)))) assert.ok(pages.includes(x), 'lien mort #' + x); } await q.context().close(); }));
    });
    };
    const lockT = async () => step('verrouillage : 5 minutes sans activité, ou absence prolongée', async () => {
      const q = await open(); await q.clock.install(); await q.reload(); await go(q, 'coffre');
      const unlock = async first => { await q.fill('#p1', PASS); if (first) { await q.fill('#p2', PASS); await tap(q, '[data-act=flip]'); } await tap(q, 'form .btn.g'); await q.waitForSelector('[data-act=evnew]'); };
      await unlock(true); await q.clock.fastForward(2e5); await q.waitForTimeout(100); assert.equal(await q.locator('[data-form=vopen]').count(), 0); await q.clock.fastForward(1.4e5); await q.waitForSelector('[data-form=vopen]');
      const vis = v => q.evaluate(x => { Object.defineProperty(document, 'visibilityState', { value: x, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }, v);
      await unlock(); await vis('hidden'); assert.ok(await q.isVisible('#veil')); await q.clock.fastForward(3e4); await vis('visible'); assert.ok(!await q.isVisible('#veil')); assert.equal(await q.locator('[data-act=evnew]').count(), 1);
      await vis('hidden'); await q.clock.fastForward(7e4); await vis('visible'); await q.waitForSelector('[data-form=vopen]'); await q.context().close();
    });
    const shareT = async () => step('feuille de partage iOS (simulée)', async () => {
      const q = await open(440, 956, () => { navigator.canShare = () => true; navigator.share = async d => { window.__f = d.files[0].name; }; });
      await go(q, 'fuites'); await tap(q, 'text=Créer le rappel'); await tap(q, '#dlg [data-act=fshare]'); assert.equal(await q.evaluate(() => window.__f), 'rappel-shieldme.ics'); assert.ok(!await q.evaluate(() => document.querySelector('#dlg').open)); await q.context().close();
    });
    await Promise.all([partA(), partB(), partC(), lockT(), shareT()]);
    const never = [...present].filter(a => !used.has(a));
    assert.deepEqual(never, [], 'boutons jamais testés : ' + never); assert.deepEqual(errs, []); assert.deepEqual(out, [], 'requêtes externes');
    console.log(`\n${n} parcours réussis, ${used.size} actions distinctes essayées, 0 erreur, 0 requête externe.`);
  } catch (e) { console.error('ÉCHEC', e.message.split('\n').slice(0, 12).join('\n'), e.stack.match(/e2e\.cjs:\d+:\d+/g)?.slice(0, 3), errs.slice(0, 5)); process.exitCode = 1; }
  await br.close(); srv.close(); fs.rmSync(tmp, { recursive: true, force: true });
})();
