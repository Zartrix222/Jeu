// État non sensible : réponses, cases cochées, dates de vérification. Aucun nom, texte ni adresse.
import { QUESTIONS, CATS, NETS, SEARCH, MANUAL, LEAK_DATA } from './data.js';

const KEY = 'shieldme.v1';
const blank = () => ({ a: {}, nets: [], set: {}, find: {}, leaks: [], sos: {}, sosStart: 0, log: [], bilan: 0 });
let S = blank();
export let persistent = true;

const obj = x => (x && typeof x === 'object' && !Array.isArray(x) ? x : {});
function clean(x) {
  const b = blank(), o = obj(x);
  return { a: obj(o.a), nets: Array.isArray(o.nets) ? o.nets.filter(n => NETS[n]) : b.nets, set: obj(o.set), find: obj(o.find),
    leaks: (Array.isArray(o.leaks) ? o.leaks : []).filter(l => l && l.id).map(l => ({ id: String(l.id), name: String(l.name || ''), t: +l.t || 0, hit: l.hit ?? null, kinds: Array.isArray(l.kinds) ? l.kinds : [], done: Array.isArray(l.done) ? l.done : [] })),
    sos: obj(o.sos), sosStart: +o.sosStart || 0, bilan: +o.bilan || 0,
    log: (Array.isArray(o.log) ? o.log : []).filter(e => e && +e.t).map(e => ({ t: +e.t, k: String(e.k || ''), s: String(e.s || ''), score: Number.isFinite(e.score) ? e.score : null })) };
}
export const state = () => S;
export const replaceState = x => { S = clean(x); save(); };
export function load() { try { S = clean(JSON.parse(localStorage.getItem(KEY) || '{}')); } catch { persistent = false; } save(); }
export function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); persistent = true; } catch { persistent = false; } }
export function wipe() { S = blank(); try { localStorage.removeItem(KEY); } catch { /* stockage indisponible */ } }

// ---------- Score ----------
const val = (q, a) => (a === q.good ? 1 : a === 'nsp' ? 0.5 : 0);
export const answered = () => QUESTIONS.filter(q => S.a[q.id]).length;
export const bilanDone = () => answered() === QUESTIONS.length;

export function netScore(k) {
  let got = 0, max = 0, done = 0, n = 0;
  for (const i of NETS[k].items) { const s = S.set[`${k}.${i.id}`]; if (s === 'na') continue; n++; max += i.w; if (s === 'ok') { got += i.w; done++; } }
  return { got, max, done, n, pct: max ? Math.round(100 * got / max) : 100 };
}
const openFinds = () => [...SEARCH, ...MANUAL].filter(s => S.find[s.id]?.r === 'found');
const openLeaks = () => S.leaks.flatMap(l => (l.hit ? l.kinds.filter(k => !l.done.includes(k)).map(k => ({ l, d: LEAK_DATA.find(x => x[0] === k) })) : [])).filter(x => x.d);

export function score() {
  if (!bilanDone()) return null;
  const cats = Object.entries(CATS).map(([id, name]) => {
    const qs = QUESTIONS.filter(q => q.cat === id), max = qs.reduce((s, q) => s + q.w, 0);
    return { id, name, pct: Math.round(100 * qs.reduce((s, q) => s + q.w * val(q, S.a[q.id]), 0) / max) };
  });
  const max = QUESTIONS.reduce((s, q) => s + q.w, 0), q = QUESTIONS.reduce((s, x) => s + x.w * val(x, S.a[x.id]), 0) / max;
  const nets = S.nets.map(k => ({ id: k, name: NETS[k].name, ...netScore(k) }));
  const nm = nets.reduce((s, n) => s + n.max, 0), n = nm ? nets.reduce((s, x) => s + x.got, 0) / nm : null;
  const malus = Math.min(15, openFinds().length * 3 + openLeaks().length * 3);
  const base = n === null ? q : q * 0.65 + n * 0.35;
  return { total: Math.max(0, Math.min(100, Math.round(base * 100 - malus))), q: Math.round(q * 100), n: n === null ? null : Math.round(n * 100), malus, cats, nets };
}
export const level = s => (s >= 85 ? ['Très bonne protection', 'Continue les vérifications régulières.'] : s >= 65 ? ['Bonne base', 'Quelques points restent à corriger.'] : s >= 40 ? ['À renforcer', 'Commence par les priorités ci-dessous.'] : ['Exposition forte', 'Avance point par point, dans l’ordre proposé.']);

// ---------- Risques et priorités ----------
const sev = w => (w >= 5 ? 3 : w >= 3 ? 2 : 1);
export function risks() {
  const out = [];
  for (const q of QUESTIONS) {
    const a = S.a[q.id];
    if (!a || a === q.good) continue;
    out.push({ key: `q:${q.id}`, w: a === 'nsp' ? q.w * 0.6 : q.w, sev: a === 'nsp' ? Math.min(2, sev(q.w)) : sev(q.w), cat: q.cat, title: a === 'nsp' ? `À vérifier : ${q.risk.charAt(0).toLowerCase()}${q.risk.slice(1)}` : q.risk, why: q.why, fix: q.fix, go: q.go });
  }
  for (const f of openFinds()) out.push({ key: `f:${f.id}`, w: f.w + 0.5, sev: sev(f.w), cat: 'public', title: `Trouvé en ligne : ${f.t.toLowerCase()}`, why: 'Tu as indiqué avoir trouvé des informations lors de la vérification guidée.', fix: f.fix, go: 'recherche' });
  for (const { l, d } of openLeaks()) out.push({ key: `l:${l.id}:${d[0]}`, w: d[2] + 0.5, sev: sev(d[2]), cat: 'comptes', title: `Fuite « ${l.name} » : ${d[1].toLowerCase()}`, why: 'Tu as indiqué que cette donnée figure dans une fuite.', fix: d[3], go: 'fuites' });
  for (const k of S.nets) for (const i of NETS[k].items) if (!S.set[`${k}.${i.id}`] && i.w >= 5) out.push({ key: `s:${k}.${i.id}`, w: i.w - 0.5, sev: 2, cat: 'reseaux', title: `${NETS[k].name} : ${i.t.charAt(0).toLowerCase()}${i.t.slice(1)} ?`, why: i.y, fix: i.p, go: k, todo: true });
  return out.sort((a, b) => b.w - a.w);
}
export function fixRisk(key) {
  const [t, x, y] = key.split(':');
  if (t === 'q') { const q = QUESTIONS.find(i => i.id === x); S.a[x] = q.good; }
  if (t === 'f') S.find[x] = { r: 'ok', t: Date.now() };
  if (t === 'l') S.leaks.find(l => l.id === x)?.done.push(y);
  if (t === 's') S.set[x] = 'ok';
  save();
}
export function log(k, s) {
  S.log.unshift({ t: Date.now(), k, s, score: score()?.total ?? null });
  S.log.length = Math.min(S.log.length, 200);
  save();
}
