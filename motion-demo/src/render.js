// Rendu image par image avec vrai flou de mouvement (moyenne de sous-images).
//   node src/render.js planche 0 26 2 sortie.jpg     planche contact, 2 images/s
//   VERTICAL=1 node src/render.js ...               même chose en 1080×1920
//   FILM=scroll VERTICAL=1 node src/render.js ...   un autre film (src/scroll.html)
//   node src/render.js segment 0 780 sortie.mp4      images [0, 780[ à 60 i/s
const { chromium } = require('playwright'), sharp = require('sharp'), { spawn } = require('child_process'), path = require('path');
const IPS = 60, OBTURATION = .8 / IPS, V = !!process.env.VERTICAL, W = V ? 1080 : 1920, H = V ? 1920 : 1080;
sharp.concurrency(1);

async function ouvrir() {
  const nav = await chromium.launch({ args: ['--force-gpu-mem-available-mb=4096'] }), page = await nav.newPage({ viewport: { width: W, height: H } });
  page.on('pageerror', e => { console.error('page:', e.message); process.exitCode = 1; });
  await page.goto('file://' + path.join(__dirname, (process.env.FILM || 'film') + '.html') + (V ? '#vertical' : '')); await page.evaluate(() => pret);
  const cdp = await page.context().newCDPSession(page);
  const photo = async t => { await page.evaluate(t => seek(t), t); return Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 98, optimizeForSpeed: true })).data, 'base64'); };
  return { nav, page, photo };
}
async function image({ page, photo }, t, max) {
  const n = await page.evaluate(([t, o, m]) => echantillons(t, o, 4.5, m), [t, OBTURATION, max]);
  if (n === 1) return { n, px: await sharp(await photo(t)).removeAlpha().raw().toBuffer() };
  const acc = new Uint16Array(W * H * 3); let avant = Promise.resolve();
  for (let i = 0; i < n; i++) {                       // décodage de la sous-image i pendant la capture de i + 1
    const jpg = await photo(t + OBTURATION * i / n); await avant;
    avant = sharp(jpg).removeAlpha().raw().toBuffer().then(b => { for (let k = 0; k < acc.length; k++) acc[k] += b[k]; });
  }
  await avant;
  const px = Buffer.allocUnsafe(acc.length); for (let k = 0; k < px.length; k++) px[k] = (acc[k] + (n >> 1)) / n;
  return { n, px };
}
(async () => {
  const [mode, a, b, c, d] = process.argv.slice(2), f = await ouvrir();
  if (mode === 'planche') {
    const vues = [], cw = +(process.env.CW || 480), ch = Math.round(cw * H / W), cols = +(process.env.COLS || 4);
    for (let t = +a; t < +b - 1e-6; t += 1 / +c) { const { px } = await image(f, Math.round(t * IPS) / IPS, 6); vues.push(await sharp(px, { raw: { width: W, height: H, channels: 3 } }).resize(cw, ch).toBuffer()); }
    await sharp({ create: { width: cw * cols, height: ch * Math.ceil(vues.length / cols), channels: 3, background: '#444' } })
      .composite(vues.map((v, i) => ({ input: v, raw: { width: cw, height: ch, channels: 3 }, left: (i % cols) * cw, top: Math.floor(i / cols) * ch }))).jpeg({ quality: 88 }).toFile(d);
  } else {
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${W}x${H}`, '-r', IPS, '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-threads', '1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', c], { stdio: ['pipe', 'inherit', 'inherit'] });
    const fin = new Promise((ok, ko) => ff.on('close', x => x ? ko(new Error('ffmpeg ' + x)) : ok())); let total = 0; const t0 = Date.now();
    for (let i = +a; i < +b; i++) { const { n, px } = await image(f, i / IPS, 24); total += n; if (!ff.stdin.write(px)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); await fin; console.log(`${a}-${b}: ${total} sous-images, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  await f.nav.close();
})().catch(e => { console.error(e); process.exit(1); });
