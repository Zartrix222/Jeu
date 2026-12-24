// Extrait les instants des bruitages d'un film : FILM=scroll VERTICAL=1 node src/partition.js build/scroll.json
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => {
  const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', e => { console.error('page:', e.message); process.exitCode = 1; });
  await p.goto('file://' + path.join(__dirname, (process.env.FILM || 'film') + '.html') + (process.env.VERTICAL ? '#vertical' : '')); await p.evaluate(() => pret);
  const i = await p.evaluate(() => INFO); fs.writeFileSync(process.argv[2], JSON.stringify(i)); console.log(`durée ${i.duree} s, ${i.sons.length} sons`); await b.close();
})();
