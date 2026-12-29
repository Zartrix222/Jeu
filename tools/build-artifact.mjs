// Prépare la version Artifact dans dist/ : mêmes fichiers, sans les balises propres à la PWA.
import { readFileSync, writeFileSync, mkdirSync, copyFileSync, rmSync } from 'node:fs';
rmSync('dist', { recursive: true, force: true });
for (const d of ['dist/js', 'dist/css']) mkdirSync(d, { recursive: true });
const html = readFileSync('index.html', 'utf8').replace(/<!-- PWA -->[\s\S]*?<!-- \/PWA -->\n/, '');
if (/manifest|Content-Security/.test(html)) throw new Error('Balises PWA encore présentes');
writeFileSync('dist/index.html', html);
for (const f of ['css/app.css', ...['app', 'ui', 'data', 'detect', 'store', 'vault'].map(n => `js/${n}.js`)]) copyFileSync(f, 'dist/' + f);
