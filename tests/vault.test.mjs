import test from 'node:test';
import assert from 'node:assert/strict';
import { writeFileSync, mkdtempSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { zip, crc32, sha256 } from '../js/vault.js';

globalThis.localStorage = { d: {}, getItem(k) { return this.d[k] ?? null; }, setItem(k, v) { this.d[k] = v; }, removeItem(k) { delete this.d[k]; } };
const st = await import('../js/store.js');
const { QUESTIONS, NETS } = await import('../js/data.js');

test('CRC et SHA-256 connus', async () => {
  assert.equal(crc32(new TextEncoder().encode('123456789')), 0xcbf43926);
  assert.equal(await sha256(new TextEncoder().encode('abc')), 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad');
});
test('ZIP lisible par un outil externe', async () => {
  const f = join(mkdtempSync(join(tmpdir(), 'sm-')), 'a.zip');
  writeFileSync(f, Buffer.from(await zip([['rapport.txt', 'Été'], ['pieces/1 é.bin', new Uint8Array([0, 1, 2, 255])]]).arrayBuffer()));
  const out = execFileSync('python3', ['-I', '-c', 'import zipfile,sys;z=zipfile.ZipFile(sys.argv[1]);print(z.testzip(),z.namelist(),z.read("rapport.txt").decode())', f]).toString();
  assert.match(out, /None \['rapport.txt', 'pieces\/1 é.bin'\] Été/);
});
test('score : bornes, incomplet, risques', () => {
  st.load();
  assert.equal(st.score(), null);
  const S = st.state();
  for (const q of QUESTIONS) S.a[q.id] = q.good;
  assert.equal(st.score().total, 100); assert.equal(st.risks().length, 0);
  for (const q of QUESTIONS) S.a[q.id] = q.good === 'oui' ? 'non' : 'oui';
  assert.equal(st.score().total, 0); assert.equal(st.risks().length, QUESTIONS.length);
  for (const r of st.risks()) st.fixRisk(r.key);
  assert.equal(st.score().total, 100);
  S.nets = ['tiktok'];
  assert.equal(st.score().total, 65);
  for (const i of NETS.tiktok.items) S.set['tiktok.' + i.id] = 'ok';
  assert.equal(st.score().total, 100);
  S.leaks.push({ id: 'x', name: 'Perso', t: 1, hit: true, kinds: ['mdp', 'tel'], done: [] });
  assert.equal(st.score().total, 94); st.fixRisk('l:x:mdp'); assert.equal(st.score().total, 97);
  S.find.nom = { r: 'found', t: 1 }; assert.equal(st.score().total, 94);
});
test('état importé invalide : nettoyé', () => {
  st.replaceState({ nets: ['pirate', 'tiktok'], log: [{ t: 'x' }, { t: 5, s: '<b>' }], leaks: 'non' });
  assert.deepEqual(st.state().nets, ['tiktok']); assert.equal(st.state().log.length, 1); assert.deepEqual(st.state().leaks, []);
});
