import test from 'node:test';
import assert from 'node:assert/strict';
import { scan, redact, luhn, ibanOk, nirOk, checkProfile, crossProfiles, readPhoto } from '../js/detect.js';

const ids = t => scan(t).map(h => h.rule.id);
const one = (t, id, text) => { const h = scan(t).find(x => x.rule.id === id); assert.ok(h, `${id} attendu dans « ${t} », obtenu ${ids(t)}`); if (text) assert.equal(h.text, text); };

test('sommes de contrôle', () => {
  assert.ok(luhn('4111 1111 1111 1111')); assert.ok(!luhn('4111 1111 1111 1112'));
  assert.ok(ibanOk('FR76 3000 6000 0112 3456 7890 189')); assert.ok(!ibanOk('FR76 3000 6000 0112 3456 7890 188'));
  const body = '255081416802538'.slice(0, 13); const key = String(97 - Number(BigInt(body) % 97n)).padStart(2, '0');
  assert.ok(nirOk(body + key)); assert.ok(!nirOk(body + '00'));
});

test('informations détectées', () => {
  one('Mon num : 06 12 34 56 78 !', 'tel', '06 12 34 56 78');
  one('appelle +33 6 12 34 56 78', 'tel');
  one('écris à lea.martin@exemple.fr.', 'email', 'lea.martin@exemple.fr');
  one("J'habite au 12 rue des Lilas, 69003 Lyon", 'adresse', '12 rue des Lilas');
  one("J'habite au 12 rue des Lilas, 69003 Lyon", 'ville', '69003 Lyon');
  one('4 bis avenue de la République demain', 'adresse', '4 bis avenue de la République');
  one('IBAN FR76 3000 6000 0112 3456 7890 189 merci', 'iban', 'FR76 3000 6000 0112 3456 7890 189');
  one('carte 4111 1111 1111 1111', 'carte');
  one('je suis au lycée Victor Hugo', 'ecole', 'lycée Victor Hugo');
  one('mdp : Soleil2024!', 'mdp');
  one('Je suis né le 14/03/2009', 'naissance', '14/03/2009');
  one('née le 1er juillet 2008', 'naissance');
  one("j'ai 15 ans", 'age');
  one("j'habite à Marseille", 'habite');
  one('48.8566, 2.3522', 'gps');
  one('https://maps.app.goo.gl/abc123', 'carte-lien');
  one('AB-123-CD garée devant', 'plaque');
  one('Snap : lea.mrt', 'reseau', 'lea.mrt');
  one("Je m'appelle Léa Martin", 'nom', 'Léa Martin');
  one('je finis tous les mardis à 17h30', 'routine');
  one('je suis seule à la maison', 'seul');
  one('on part en vacances du 12 au 20', 'absence');
  one('mon ip 82.64.12.9', 'ip');
});

test('pas de fausse alerte sur du texte banal', () => {
  for (const t of ['Trop bien ce son, merci à tous !', 'On se voit à 18h ?', 'il y a 20 ans déjà', 'Version 2.0 sortie en 2026', '3 rues plus loin', 'commande 12345678', 'La place est libre', '10 000 abonnés merci', '192.168.1.1', 'une minute de plus'])
    assert.deepEqual(ids(t), [], t);
});

test('masquage', () => {
  const t = 'Tel 0612345678 ok'; assert.equal(redact(t, scan(t)), 'Tel ████████ ok');
});

test('profils', () => {
  const r = checkProfile({ pseudo: 'lea2009', nom: 'Léa Martin', bio: '15 ans, lycée Victor Hugo', public: true });
  assert.ok(r.some(x => /2009/.test(x.label)) && r.some(x => /nom complet/.test(x.label)) && r.some(x => /tablissement/.test(x.label)));
  assert.equal(crossProfiles([{ net: 'A', pseudo: 'lea_mrt' }, { net: 'B', pseudo: 'lea.mrt69' }]).length, 1);
  assert.equal(crossProfiles([{ net: 'A', pseudo: 'nuage' }, { net: 'B', pseudo: 'granit' }]).length, 0);
  assert.deepEqual(checkProfile({ pseudo: 'nuage', nom: 'Nuage', bio: '' }).filter(x => x.sev > 2), []);
});

test('EXIF : GPS, appareil et date', () => {
  // JPEG minimal avec IFD0 {Make, ExifIFD, GPSIFD}
  const b = new ArrayBuffer(400), v = new DataView(b); let w = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  v.setUint16(0, 0xffd8); v.setUint16(2, 0xffe1); v.setUint16(4, 300); w(6, 'Exif'); const T = 12;
  v.setUint16(T, 0x4949); v.setUint16(T + 2, 42, true); v.setUint32(T + 4, 8, true);
  const e = (o, tag, type, c, val) => { v.setUint16(o, tag, true); v.setUint16(o + 2, type, true); v.setUint32(o + 4, c, true); v.setUint32(o + 8, val, true); };
  v.setUint16(T + 8, 2, true); e(T + 10, 0x10f, 2, 6, 150); e(T + 22, 0x8825, 4, 1, 50); w(T + 150, 'Apple');
  v.setUint16(T + 50, 4, true); e(T + 52, 1, 2, 2, 0); w(T + 60, 'N'); e(T + 64, 2, 5, 3, 160); e(T + 76, 3, 2, 2, 0); w(T + 84, 'W'); e(T + 88, 4, 5, 3, 184);
  [48, 51, 24].forEach((x, i) => { v.setUint32(T + 160 + i * 8, x, true); v.setUint32(T + 164 + i * 8, 1, true); });
  [2, 21, 0].forEach((x, i) => { v.setUint32(T + 184 + i * 8, x, true); v.setUint32(T + 188 + i * 8, 1, true); });
  v.setUint16(306, 0xffd9);
  const r = readPhoto(b);
  assert.equal(r.format, 'JPEG'); assert.equal(r.device, 'Apple');
  assert.ok(Math.abs(r.gps.lat - 48.8567) < 0.001 && Math.abs(r.gps.lon + 2.35) < 0.001);
  assert.equal(readPhoto(new ArrayBuffer(3)).readable, false);
});
