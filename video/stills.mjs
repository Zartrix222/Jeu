// Usage : node stills.mjs out_dir t1 t2 ... (secondes)  — rendu d'images fixes pour contrôle
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'path';
const [outDir, ...times] = process.argv.slice(2);
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const composition = await selectComposition({serveUrl, id: 'Main', browserExecutable});
for (const t of times) {
  const frame = Math.round(parseFloat(t) * 60);
  await renderStill({serveUrl, composition, frame, output: `${outDir}/t${String(t).padStart(6, '0')}.jpg`, browserExecutable, imageFormat: 'jpeg', jpegQuality: 85, scale: 0.5});
}
console.log('ok');
