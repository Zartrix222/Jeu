// Coffre-fort local. AES-GCM 256 bits, clé dérivée d'une phrase secrète par PBKDF2-SHA-256.
// Une clé aléatoire (DEK) chiffre les données ; la phrase secrète ne chiffre que cette clé.
// Rien n'est envoyé : tout reste dans IndexedDB, sur l'appareil.

const DB = 'shieldme-vault', ITER = 600000;
const enc = new TextEncoder(), dec = new TextDecoder();
const rnd = n => crypto.getRandomValues(new Uint8Array(n));
export const uid = () => [...rnd(12)].map(b => b.toString(16).padStart(2, '0')).join('');

let key = null; // clé de données, non exportable, en mémoire tant que le coffre est ouvert

// ---------- IndexedDB ----------
let dbp = null;
const db = () => dbp ||= new Promise((ok, ko) => {
  const r = indexedDB.open(DB, 1);
  r.onupgradeneeded = () => { r.result.createObjectStore('meta'); r.result.createObjectStore('items', { keyPath: 'id' }); r.result.createObjectStore('files', { keyPath: 'id' }); };
  r.onsuccess = () => { r.result.onclose = () => { dbp = null; }; ok(r.result); };
  r.onerror = () => { dbp = null; ko(r.error); };
});
const wait = r => new Promise((ok, ko) => { r.onsuccess = () => ok(r.result); r.onerror = () => ko(r.error); });
const read = async (store, fn) => wait(fn((await db()).transaction(store).objectStore(store)));
const write = async (stores, fn) => {
  const tx = (await db()).transaction(stores, 'readwrite');
  return new Promise((ok, ko) => { tx.oncomplete = () => ok(); tx.onerror = tx.onabort = () => ko(tx.error || new Error('Écriture annulée')); fn(tx); });
};

// ---------- Chiffrement ----------
const derive = async (pass, salt, iter) => crypto.subtle.deriveKey(
  { name: 'PBKDF2', hash: 'SHA-256', salt, iterations: iter },
  await crypto.subtle.importKey('raw', enc.encode(pass.normalize('NFKC')), 'PBKDF2', false, ['deriveKey']),
  { name: 'AES-GCM', length: 256 }, false, ['wrapKey', 'unwrapKey']);

const wrap = async (dek, pass) => {
  const salt = rnd(16), iv = rnd(12);
  return { v: 1, salt, iv, iter: ITER, wrapped: new Uint8Array(await crypto.subtle.wrapKey('raw', dek, await derive(pass, salt, ITER), { name: 'AES-GCM', iv })) };
};
const unwrap = async (meta, pass, extractable = false) => {
  const kek = await derive(pass, meta.salt, meta.iter);
  try { return await crypto.subtle.unwrapKey('raw', meta.wrapped, kek, { name: 'AES-GCM', iv: meta.iv }, { name: 'AES-GCM' }, extractable, ['encrypt', 'decrypt']); }
  catch { throw new Error('Phrase secrète incorrecte.'); }
};
const seal = async (id, data, k = key) => {
  const iv = rnd(12);
  return { id, iv, ct: new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData: enc.encode(id) }, k, data)) };
};
const open = async (rec, k = key) => crypto.subtle.decrypt({ name: 'AES-GCM', iv: rec.iv, additionalData: enc.encode(rec.id) }, k, rec.ct);
const sealJson = (id, o, k) => seal(id, enc.encode(JSON.stringify(o)), k);
const openJson = async (rec, k) => JSON.parse(dec.decode(await open(rec, k)));
const need = () => { if (!key) throw new Error('Le coffre est verrouillé.'); };

export const sha256 = async buf => [...new Uint8Array(await crypto.subtle.digest('SHA-256', buf))].map(b => b.toString(16).padStart(2, '0')).join('');

// ---------- API ----------
export const isOpen = () => !!key;
export const lock = () => { key = null; };
export const exists = async () => !!(await read('meta', s => s.get('k')));

export async function create(pass) {
  if (await exists()) throw new Error('Un coffre existe déjà sur cet appareil.');
  const dek = await crypto.subtle.generateKey({ name: 'AES-GCM', length: 256 }, true, ['encrypt', 'decrypt']);
  const meta = await wrap(dek, pass);
  await write(['meta'], tx => tx.objectStore('meta').put(meta, 'k'));
  key = await unwrap(meta, pass);
}
export async function unlock(pass) { key = await unwrap(await read('meta', s => s.get('k')), pass); }
export async function changePass(old, next) {
  const dek = await unwrap(await read('meta', s => s.get('k')), old, true);
  const meta = await wrap(dek, next);
  await write(['meta'], tx => tx.objectStore('meta').put(meta, 'k'));
}
export async function list() {
  need();
  const all = await Promise.all((await read('items', s => s.getAll())).map(r => openJson(r)));
  return all.sort((a, b) => (b.when || '').localeCompare(a.when || '') || b.created - a.created);
}
// files : tableau de File à ajouter. Chaque original est gardé intact et son empreinte calculée à l'import.
export async function save(item, files = []) {
  need();
  const added = [], recs = [];
  for (const f of files) {
    const buf = await f.arrayBuffer(), id = uid();
    added.push({ id, name: f.name || 'capture', type: f.type || '', size: buf.byteLength, sha256: await sha256(buf), added: Date.now() });
    recs.push(await seal(id, buf));
  }
  const now = Date.now();
  const full = { ...item, id: item.id || uid(), files: [...(item.files || []), ...added], created: item.created || now, updated: now };
  const rec = await sealJson(full.id, full);
  const old = item.id && await read('items', s => s.get(item.id));
  const gone = old ? (await openJson(old)).files.filter(f => !full.files.some(x => x.id === f.id)) : [];
  await write(['items', 'files'], tx => {
    tx.objectStore('items').put(rec);
    for (const r of recs) tx.objectStore('files').put(r);
    for (const f of gone) tx.objectStore('files').delete(f.id);
  });
  return full;
}
export async function remove(item) {
  need();
  await write(['items', 'files'], tx => { tx.objectStore('items').delete(item.id); for (const f of item.files) tx.objectStore('files').delete(f.id); });
}
export async function file(id) {
  need();
  const rec = await read('files', s => s.get(id));
  if (!rec) throw new Error('Pièce introuvable dans le coffre.');
  return open(rec);
}
export async function destroy() {
  lock();
  if (dbp) { (await dbp).close(); dbp = null; }
  await new Promise((ok, ko) => { const r = indexedDB.deleteDatabase(DB); r.onsuccess = ok; r.onerror = () => ko(r.error); r.onblocked = ok; });
}

// ---------- Sauvegarde chiffrée ----------
const b64 = u8 => { let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000)); return btoa(s); };
const unb64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const packRec = r => ({ id: r.id, iv: b64(r.iv), ct: b64(r.ct) });
const unpackRec = r => ({ id: String(r.id), iv: unb64(r.iv), ct: unb64(r.ct) });

export async function backup(state) {
  need();
  const meta = await read('meta', s => s.get('k'));
  const items = await read('items', s => s.getAll()), ids = await read('files', s => s.getAllKeys());
  const head = { app: 'ShieldMe', v: 1, date: new Date().toISOString(), meta: { iter: meta.iter, salt: b64(meta.salt), iv: b64(meta.iv), wrapped: b64(meta.wrapped) }, state: packRec(await sealJson('state', state)), items: items.map(packRec) };
  // Les pièces sont ajoutées une par une pour ne pas saturer la mémoire du téléphone.
  const parts = [JSON.stringify(head).slice(0, -1), ',"files":['];
  for (let i = 0; i < ids.length; i++) parts.push(new Blob([(i ? ',' : '') + JSON.stringify(packRec(await read('files', s => s.get(ids[i]))))]));
  parts.push(']}');
  return new Blob(parts, { type: 'application/json' });
}
export async function restore(text, pass) {
  let b;
  try { b = JSON.parse(text); } catch { throw new Error('Ce fichier n’est pas une sauvegarde ShieldMe.'); }
  if (b?.app !== 'ShieldMe' || b.v !== 1 || !b.meta || !Array.isArray(b.items) || !Array.isArray(b.files)) throw new Error('Ce fichier n’est pas une sauvegarde ShieldMe.');
  if (!(b.meta.iter >= 100000 && b.meta.iter <= 5000000)) throw new Error('Sauvegarde invalide.');
  const meta = { v: 1, iter: b.meta.iter, salt: unb64(b.meta.salt), iv: unb64(b.meta.iv), wrapped: unb64(b.meta.wrapped) };
  const from = await unwrap(meta, pass);
  const state = b.state ? await openJson(unpackRec(b.state), from).catch(() => null) : null;
  if (!await exists()) {
    // Vérifier que tout se déchiffre avant d'écrire quoi que ce soit.
    const items = b.items.map(unpackRec), files = b.files.map(unpackRec);
    for (const r of [...items, ...files]) await open(r, from);
    await write(['meta', 'items', 'files'], tx => { tx.objectStore('meta').put(meta, 'k'); for (const r of items) tx.objectStore('items').put(r); for (const r of files) tx.objectStore('files').put(r); });
    key = from;
    return { count: items.length, state };
  }
  need();
  const mine = new Map((await list()).map(i => [i.id, i]));
  const items = [], files = [], wanted = new Set();
  for (const r of b.items) {
    const it = await openJson(unpackRec(r), from);
    if (mine.has(it.id) && mine.get(it.id).updated >= it.updated) continue;
    items.push(await sealJson(it.id, it)); it.files.forEach(f => wanted.add(f.id));
  }
  for (const r of b.files) if (wanted.has(r.id)) files.push(await seal(r.id, await open(unpackRec(r), from)));
  await write(['items', 'files'], tx => { for (const r of items) tx.objectStore('items').put(r); for (const r of files) tx.objectStore('files').put(r); });
  return { count: items.length, state };
}

// ---------- ZIP (sans compression) ----------
const CRC = (() => { const t = new Uint32Array(256); for (let i = 0; i < 256; i++) { let c = i; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[i] = c >>> 0; } return t; })();
export const crc32 = u8 => { let c = 0xffffffff; for (let i = 0; i < u8.length; i++) c = CRC[(c ^ u8[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
export function zip(entries, now = new Date()) {
  const time = now.getHours() << 11 | now.getMinutes() << 5 | now.getSeconds() >> 1, day = (now.getFullYear() - 1980) << 9 | (now.getMonth() + 1) << 5 | now.getDate();
  const out = [], dir = []; let off = 0;
  for (const [name, data] of entries) {
    const u8 = typeof data === 'string' ? enc.encode(data) : new Uint8Array(data), nm = enc.encode(name);
    const h = (sig, extra) => { const v = new DataView(new ArrayBuffer(extra ? 46 : 30)); let o = 0; const w2 = x => { v.setUint16(o, x, true); o += 2; }, w4 = x => { v.setUint32(o, x, true); o += 4; };
      w4(sig); if (extra) w2(20); w2(20); w2(0x0800); w2(0); w2(time); w2(day); w4(crc); w4(u8.length); w4(u8.length); w2(nm.length); w2(0); if (extra) { w2(0); w2(0); w2(0); w4(0); w4(off); } return new Uint8Array(v.buffer); };
    const crc = crc32(u8);
    out.push(h(0x04034b50), nm, u8); dir.push(h(0x02014b50, true), nm);
    off += 30 + nm.length + u8.length;
  }
  const size = dir.reduce((a, x) => a + x.length, 0), e = new DataView(new ArrayBuffer(22));
  e.setUint32(0, 0x06054b50, true); e.setUint16(8, entries.length, true); e.setUint16(10, entries.length, true); e.setUint32(12, size, true); e.setUint32(16, off, true);
  return new Blob([...out, ...dir, e.buffer], { type: 'application/zip' });
}
