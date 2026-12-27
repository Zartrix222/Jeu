// Exporte le film en MP4 : node tools/render.js [sortie.mp4] [hauteur]
// Nécessite playwright et ffmpeg.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const { once } = require('events');
const os = require('os'), http = require('http'), fs = require('fs'), path = require('path');

(async () => {
  const root = path.join(__dirname, '..');
  const out = path.resolve(process.argv[2] || path.join(root, 'out', 'promenons-nous.mp4'));
  const scale = Number(process.argv[3] || 1080) / 720, fps = 24;
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
  const server = http.createServer((req, res) => {
    const file = path.join(root, path.normalize(req.url === '/' ? '/index.html' : req.url.split('?')[0]));
    if (!file.startsWith(root) || !fs.existsSync(file)) { res.statusCode = 404; return res.end(); }
    res.setHeader('content-type', types[path.extname(file)] || 'application/octet-stream');
    res.end(fs.readFileSync(file));
  }).listen(0);
  await once(server, 'listening');
  const open = async () => {
    const browser = await chromium.launch();
    const page = await browser.newPage();
    page.on('pageerror', e => { console.error(e); process.exitCode = 1; });
    await page.goto(`http://localhost:${server.address().port}/`);
    await page.evaluate(async k => {
      await window.filmReady;
      buildForest(k);
      window.shotCanvas = Object.assign(document.createElement('canvas'), { width: W * k, height: H * k });
    }, scale);
    return { browser, page };
  };
  const crew = await Promise.all(Array.from({ length: Math.min(4, os.cpus().length) }, open));
  const page = crew[0].page;
  const length = await page.evaluate(() => FILM_LENGTH);

  const wav = `${out}.wav`;
  const pcm = await page.evaluate(async () => {
    const b = await renderScore(48000), l = b.getChannelData(0), r = b.getChannelData(1);
    const d = new Int16Array(b.length * 2);
    for (let i = 0; i < b.length; i++) { d[i * 2] = clamp(l[i], -1, 1) * 32767; d[i * 2 + 1] = clamp(r[i], -1, 1) * 32767; }
    const u = new Uint8Array(d.buffer); let s = '';
    for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768));
    return btoa(s);
  });
  fs.writeFileSync(wav, Buffer.from(pcm, 'base64'));

  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', fps, '-i', '-', '-f', 's16le', '-ar', 48000, '-ac', 2, '-i', wav,
    '-c:v', 'libx264', '-crf', 25, '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.floor(length * fps);
  const shoot = (p, i) => p.evaluate(([t, k]) => {
    drawFilm(window.shotCanvas.getContext('2d'), t, k);
    return window.shotCanvas.toDataURL('image/jpeg', 0.95).slice(23);
  }, [i / fps, scale]);
  for (let i = 0; i < total; i += crew.length) {
    const batch = await Promise.all(crew.map(({ page: p }, j) => (i + j < total ? shoot(p, i + j) : null)));
    for (const jpg of batch.filter(Boolean)) {
      if (!ff.stdin.write(Buffer.from(jpg, 'base64'))) await once(ff.stdin, 'drain');
    }
    if (i % 120 === 0) console.log(`${i}/${total}`);
  }
  ff.stdin.end();
  await once(ff, 'close');
  fs.unlinkSync(wav);
  await Promise.all(crew.map(m => m.browser.close()));
  server.close();
  console.log(out);
})();
