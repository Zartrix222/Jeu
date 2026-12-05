{
/* ---------- Données de référence ---------- */
const CATS = window.CATS || [];
const CAT = Object.fromEntries(CATS.map(c => [c.id, c]));
const DIFF = ["", "Très facile", "Facile", "Moyenne", "Difficile", "Très difficile"];
const DIFF_DAYS = [0, 0.5, 1.5, 3, 6, 12];
const COST = ["Gratuit", "Faible", "Modéré", "Élevé"];
const COST_HINT = ["0 €/mois", "0 à 3 €/mois", "2 à 15 €/mois", "10 à 60 €/mois"];
const COST_RANGE = [[0, 0], [0, 3], [2, 15], [10, 60]];
const PRIO = { haute: "Haute", normale: "Normale", basse: "Basse" };
const ST = { keep: "Conservée", think: "À réfléchir", reject: "Refusée" };
const ST_VERB = { keep: "Conserver", think: "Réfléchir", reject: "Refuser" };
const ST_ICON = { keep: "i-check", think: "i-think", reject: "i-no" };
const BASE_PHASE = { utilitaires: 1, administration: 1, moderation: 1, securite: 1, tickets: 2, vocal: 2, niveaux: 2, notifications: 2, automatisations: 2, gaming: 3, economie: 3, "mini-jeux": 3, animation: 3, ia: 4, innovantes: 4, "tableau-de-bord": 4 };
const PHASES = [
  { n: "Fondations", c: "#949ba4", d: "Structure du projet, base de données, hébergement, journaux d'erreurs, déploiement des commandes." },
  { n: "Socle du serveur", c: "#5865F2", d: "Ce qui protège et organise le serveur dès le premier jour." },
  { n: "Organisation et engagement", c: "#23A55A", d: "Support, progression, vocal et automatisations." },
  { n: "Divertissement et communauté", c: "#F0B232", d: "Jeux, économie et animations." },
  { n: "Outils avancés", c: "#EB459E", d: "IA, idées innovantes et tableau de bord web." }
];
const KEY = "botprep-v1", UIKEY = "botprep-ui-v1";
const clientId = Math.random().toString(36).slice(2, 10);

/* ---------- État ---------- */
const blank = () => ({ v: 1, name: "Projet bot Discord", items: {}, custom: [], validated: null, updatedAt: 0 });
let state = blank();
try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.v === 1) state = Object.assign(blank(), s); } catch (e) {}
let ui = { status: "all", diff: "all", cost: "all", orig: false, sort: "default" };
try { Object.assign(ui, JSON.parse(localStorage.getItem(UIKEY)) || {}); } catch (e) {}
const openSet = new Set();
const compare = [];
let query = "";

const $ = s => document.querySelector(s);
const esc = v => String(v ?? "").replace(/[&<>"']/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
const ico = (id, cls = "") => `<svg viewBox="0 0 24 24" class="${cls}"><use href="#${id}"/></svg>`;
const plural = (n, s, p) => `${n} ${n > 1 ? (p || s + "s") : s}`;
const fmt = n => n.toLocaleString("fr-FR", { maximumFractionDigits: 1 });
const norm = s => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");

function allFeatures() {
  const base = CATS.flatMap(c => c.f.map(f => Object.assign({ cat: c.id }, f)));
  const mine = state.custom.map(f => Object.assign({ custom: true }, f));
  return base.concat(mine);
}
function featuresOf(catId) { return allFeatures().filter(f => f.cat === catId); }
function findF(id) { return allFeatures().find(f => f.id === id); }
const it = id => state.items[id] || {};
const prio = id => it(id).p || "normale";
function patch(id, obj) {
  const cur = Object.assign({}, it(id), obj);
  Object.keys(cur).forEach(k => { if (cur[k] === undefined || cur[k] === "" || (k === "p" && cur[k] === "normale")) delete cur[k]; });
  if (Object.keys(cur).length) state.items[id] = cur; else delete state.items[id];
}
function counts(list) {
  const c = { total: list.length, keep: 0, think: 0, reject: 0, none: 0 };
  list.forEach(f => { c[it(f.id).s || "none"]++; });
  c.decided = c.total - c.none;
  return c;
}

/* ---------- Sauvegarde : appareil + stockage du site ---------- */
let db = null, dbRef = null, writing = false, dirty = false, timer = 0, undoSnap = null;
function setSave(txt, cls) { const el = $("#save-state"); el.textContent = txt; el.className = "save " + (cls || ""); }
function save(opts) {
  state.updatedAt = Date.now();
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
  if (!(opts && opts.quiet)) refreshChrome();
  if (dbRef) { setSave("Enregistrement…", "busy"); clearTimeout(timer); timer = setTimeout(flush, 700); }
  else setSave("Enregistré localement", "local");
}
async function flush() {
  if (!dbRef) return;
  if (writing) { dirty = true; return; }
  writing = true; dirty = false;
  try { await dbRef.set({ state: JSON.parse(JSON.stringify(state)), by: clientId, at: state.updatedAt }); setSave("Enregistré", ""); }
  catch (e) { setSave("Enregistré localement", "local"); if (e && e.code === "invalid_argument") dbRef = null; }
  writing = false;
  if (dirty) flush();
}
async function connectStore() {
  if (!window.claude || !window.claude.use) { setSave("Enregistré localement", "local"); return; }
  try { db = await window.claude.use("db"); } catch (e) { db = null; }
  if (!db) { setSave("Enregistré localement", "local"); return; }
  dbRef = db.doc("projet/plan");
  let first = true;
  const t = setTimeout(() => { if (first) setSave("Enregistré localement", "local"); }, 10000);
  dbRef.onSnapshot(snap => {
    const wasFirst = first;
    if (!snap.metadata.fromCache) { first = false; clearTimeout(t); }
    if (snap.exists) {
      const d = snap.data();
      if (d && d.state && d.by !== clientId && (d.at || 0) > (state.updatedAt || 0)) {
        state = Object.assign(blank(), JSON.parse(JSON.stringify(d.state)));
        try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
        render();
      } else if (d && wasFirst && !snap.metadata.fromCache && (d.at || 0) < (state.updatedAt || 0)) flush();
      if (!snap.metadata.hasPendingWrites) setSave("Enregistré", "");
    } else if (wasFirst && !snap.metadata.fromCache && state.updatedAt) { flush(); }
    else if (!snap.metadata.fromCache) setSave("Enregistré", "");
  }, () => { clearTimeout(t); setSave("Enregistré localement", "local"); dbRef = null; });
}
let dlP = (window.claude && window.claude.use) ? window.claude.use("downloads").catch(() => null) : Promise.resolve(null);

/* ---------- Petits composants ---------- */
function diffMeter(x) {
  const col = ["", "#23a55a", "#7cc35b", "#f0b232", "#f57c3a", "#f23f43"][x] || "#5865f2";
  return `<span class="diff" style="--d:${col}" title="Difficulté : ${DIFF[x]}">${[1, 2, 3, 4, 5].map(i => `<i class="${i <= x ? "f" : ""}"></i>`).join("")}</span>`;
}
function stackBar(c, cls = "") {
  const t = c.total || 1;
  return `<div class="stack-bar ${cls}"><i class="k-keep" style="width:${c.keep / t * 100}%"></i><i class="k-think" style="width:${c.think / t * 100}%"></i><i class="k-reject" style="width:${c.reject / t * 100}%"></i></div>`;
}
function ring(c) {
  const r = 8, L = 2 * Math.PI * r, t = c.total || 1;
  let off = 0;
  const seg = (n, col) => { const len = n / t * L; const s = `<circle r="${r}" cx="11" cy="11" fill="none" stroke="${col}" stroke-width="3" stroke-dasharray="${len} ${L - len}" stroke-dashoffset="${-off}" transform="rotate(-90 11 11)"/>`; off += len; return n ? s : ""; };
  return `<svg class="ring" viewBox="0 0 22 22"><circle r="${r}" cx="11" cy="11" fill="none" stroke="#4e5058" stroke-width="3"/>${seg(c.keep, "#23a55a")}${seg(c.think, "#f0b232")}${seg(c.reject, "#f23f43")}</svg>`;
}
function catIcon(id) { return CAT[id] ? `c-${id}` : "c-perso"; }

/* Mise en forme du texte d'aperçu façon Discord */
function dtext(s) {
  return esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/(^|[\s(])([@#][\wÀ-ÿ'’.-]*[\wÀ-ÿ])/g, '$1<span class="mention">$2</span>').replace(/\n/g, "<br>");
}
function preview(f) {
  const p = f.p;
  if (!p) return `<div class="no-prev">Cette fonctionnalité agit en arrière-plan : pas de message visible à prévisualiser.</div>`;
  const bn = state.name.replace(/^projet\s+/i, "") || "Bot", bot = esc(bn.charAt(0).toUpperCase() + bn.slice(1));
  let h = `<div class="dc">`;
  if (p.pu) h += `<div class="dc-msg" style="margin:0 0 10px"><div class="dc-av user">M</div><div><div class="dc-name">Max <span class="dc-time">Aujourd'hui à 14:01</span></div><div class="dc-text">${dtext(p.pu)}</div></div></div>`;
  else if (f.e && f.e.trim().startsWith("/")) h += `<div class="dc-used"><b>Max</b> a utilisé <code>${esc(f.e.split(" ")[0])}</code></div>`;
  h += `<div class="dc-msg"><div class="dc-av" style="background:var(--blurple)">${ico("i-bot")}</div><div><div class="dc-name">${bot} <span class="dc-app">APP</span> <span class="dc-time">Aujourd'hui à 14:02</span></div>`;
  if (p.m) h += `<div class="dc-text">${dtext(p.m)}</div>`;
  if (p.welcome) h += `<div class="dc-welcome"><div class="a">N</div><div><b>Bienvenue Nova !</b>Tu es notre 1 248e membre</div></div>`;
  if (p.rank) h += `<div class="dc-rank"><div class="a">N</div><div><div class="row"><b>Nova</b><span class="lv">Niv. 12</span></div><div class="row"><small>Rang n°7 sur le serveur</small><small>1 920 / 3 000 XP</small></div><i></i></div></div>`;
  if (p.t || p.d || p.f || p.bar) {
    h += `<div class="dc-embed" style="border-left-color:${esc(p.c || "#5865F2")}">`;
    if (p.t) h += `<div class="t">${dtext(p.t)}</div>`;
    if (p.d) h += `<div class="d">${dtext(p.d)}</div>`;
    if (p.bar) h += p.bar.map(([l, w]) => `<div class="dc-bar"><div><span>${esc(l)}</span><span>${w} %</span></div><i style="--w:${w}%;--c:${esc(p.c || "#5865F2")}"></i></div>`).join("");
    if (p.f) h += `<div class="dc-fields">${p.f.map(([n, v, inl]) => `<div class="dc-field ${inl ? "in" : ""}"><b>${dtext(n)}</b><span>${dtext(v)}</span></div>`).join("")}</div>`;
    if (p.ft) h += `<div class="dc-foot">${esc(p.ft)}</div>`;
    h += `</div>`;
  }
  if (p.sel) h += `<div class="dc-sel"><span>${esc(p.sel)}</span>${ico("i-chev")}</div>`;
  if (p.b) h += `<div class="dc-btns">${p.b.map(b => { const [l, s] = b.split(":"); return `<span class="${s || "s"}">${esc(l)}</span>`; }).join("")}</div>`;
  return h + `</div></div></div>`;
}

/* ---------- Carte de fonctionnalité ---------- */
function card(f, showCat) {
  const s = it(f.id), open = openSet.has(f.id), pr = prio(f.id), inCmp = compare.includes(f.id);
  const k = f.k || 0;
  return `<article class="card ${s.s ? "s-" + s.s : ""} ${open ? "open" : ""}" data-id="${esc(f.id)}">
  <div class="c-main" data-act="toggle" role="button" tabindex="0" aria-expanded="${open}">
    <div class="c-top"><div class="c-titles"><div class="c-name">${esc(f.n)}</div><span class="c-cmd">${esc(f.c || "Fonctionnalité")}</span>${showCat ? `<span class="c-cat">${esc(CAT[f.cat] ? CAT[f.cat].n : "")}</span>` : ""}</div>${ico("i-chev", "chev")}</div>
    <p class="c-desc">${esc(f.d)}</p>
    <div class="badges">${diffMeter(f.x || 3)}<span class="tag">${DIFF[f.x || 3]}</span><span class="tag cost${k}">${COST[k]}</span>${f.o ? `<span class="tag orig">${ico("i-spark")}Idée originale</span>` : ""}${f.custom ? `<span class="tag perso">Mon idée</span>` : ""}${pr !== "normale" ? `<span class="tag p-${pr}">Priorité ${PRIO[pr].toLowerCase()}</span>` : ""}${s.note ? `<span class="tag">Commentaire</span>` : ""}</div>
  </div>
  <div class="c-foot">
    <div class="decide" role="group" aria-label="Décision">${["keep", "think", "reject"].map(d => `<button type="button" class="b-${d} ${s.s === d ? "on" : ""}" data-act="decide" data-v="${d}" aria-pressed="${s.s === d}" title="${ST_VERB[d]}">${ico(ST_ICON[d])}<span>${ST_VERB[d]}</span></button>`).join("")}</div>
    <span class="sp"></span>
    <button type="button" class="cmp-btn ${inCmp ? "on" : ""}" data-act="cmp" aria-pressed="${inCmp}">${ico("i-cmp")}Comparer</button>
  </div>
  <div class="c-more"><div>${open ? detail(f) : ""}</div></div>
</article>`;
}
function detail(f) {
  const s = it(f.id), pr = prio(f.id), k = f.k || 0;
  return `<div class="c-detail">
  <div>
    <section><div class="lbl">Description détaillée</div><p>${esc(f.d)}</p></section>
    ${f.e ? `<section><div class="lbl">Exemple d'utilisation</div><div class="example">${esc(f.e)}</div></section>` : ""}
    ${f.u ? `<section><div class="lbl">Utilité</div><p>${esc(f.u)}</p></section>` : ""}
    <section class="facts">
      <div class="fact"><div class="lbl">Difficulté de développement</div>${diffMeter(f.x || 3)} <b>${DIFF[f.x || 3]}</b><small>Environ ${fmt(DIFF_DAYS[f.x || 3])} jour${DIFF_DAYS[f.x || 3] > 1 ? "s" : ""} de développement</small></div>
      <div class="fact"><div class="lbl">Coût de fonctionnement</div><b>${COST[k]}</b><small>${esc(f.kn || COST_HINT[k])}</small></div>
    </section>
    <section><div class="lbl">Dépendances et API</div><div class="deps">${(f.dp || []).length ? f.dp.map(d => `<span>${esc(d)}</span>`).join("") : `<span>Aucune dépendance particulière</span>`}</div></section>
  </div>
  <div>
    <section><div class="lbl">Aperçu dans Discord</div>${preview(f)}</section>
    <section><div class="lbl">Priorité</div><div class="prio-row"><div class="seg" role="group" aria-label="Priorité">${Object.keys(PRIO).map(p => `<button type="button" class="${pr === p ? "on" : ""}" data-act="prio" data-v="${p}">${PRIO[p]}</button>`).join("")}</div></div></section>
    <section><label class="lbl" for="note-${esc(f.id)}">Mon commentaire</label><textarea id="note-${esc(f.id)}" data-act="note" rows="3" placeholder="Remarques, variantes, questions à trancher…">${esc(s.note || "")}</textarea></section>
    ${f.custom ? `<div class="c-actions"><button type="button" class="btn sm" data-act="edit-idea">${ico("i-edit")}Modifier mon idée</button><button type="button" class="btn danger sm" data-act="del-idea">${ico("i-trash")}Supprimer</button></div>` : ""}
  </div>
</div>`;
}

/* ---------- Filtres ---------- */
function applyFilters(list) {
  let out = list.filter(f => {
    const s = it(f.id).s || "none";
    if (ui.status !== "all" && s !== ui.status) return false;
    const x = f.x || 3;
    if (ui.diff === "easy" && x > 2) return false;
    if (ui.diff === "mid" && x !== 3) return false;
    if (ui.diff === "hard" && x < 4) return false;
    const k = f.k || 0;
    if (ui.cost === "free" && k > 0) return false;
    if (ui.cost === "paid" && k === 0) return false;
    if (ui.orig && !f.o && !f.custom) return false;
    return true;
  });
  const pw = { haute: 0, normale: 1, basse: 2 };
  if (ui.sort === "diff") out.sort((a, b) => (a.x || 3) - (b.x || 3));
  if (ui.sort === "diff-desc") out.sort((a, b) => (b.x || 3) - (a.x || 3));
  if (ui.sort === "cost") out.sort((a, b) => (a.k || 0) - (b.k || 0));
  if (ui.sort === "name") out.sort((a, b) => a.n.localeCompare(b.n, "fr"));
  if (ui.sort === "prio") out.sort((a, b) => pw[prio(a.id)] - pw[prio(b.id)]);
  return out;
}
function filterBar() {
  const opt = (v, l, cur) => `<option value="${v}" ${cur === v ? "selected" : ""}>${l}</option>`;
  return `<div class="toolbar">
    <div class="seg" role="group" aria-label="Statut">${[["all", "Toutes"], ["none", "Non décidées"], ["keep", "Conservées"], ["think", "À réfléchir"], ["reject", "Refusées"]].map(([v, l]) => `<button type="button" class="${ui.status === v ? "on" : ""}" data-act="f-status" data-v="${v}">${l}</button>`).join("")}</div>
    <select class="sel" id="f-diff" aria-label="Difficulté">${opt("all", "Toutes difficultés", ui.diff)}${opt("easy", "Faciles", ui.diff)}${opt("mid", "Moyennes", ui.diff)}${opt("hard", "Difficiles", ui.diff)}</select>
    <select class="sel" id="f-cost" aria-label="Coût">${opt("all", "Tous les coûts", ui.cost)}${opt("free", "Gratuites", ui.cost)}${opt("paid", "Avec coût", ui.cost)}</select>
    <select class="sel" id="f-sort" aria-label="Tri">${opt("default", "Ordre proposé", ui.sort)}${opt("prio", "Par priorité", ui.sort)}${opt("diff", "Plus faciles d'abord", ui.sort)}${opt("diff-desc", "Plus difficiles d'abord", ui.sort)}${opt("cost", "Moins chères d'abord", ui.sort)}${opt("name", "Par nom", ui.sort)}</select>
    <label class="chk"><input type="checkbox" id="f-orig" ${ui.orig ? "checked" : ""}>Idées originales</label>
  </div>`;
}

/* ---------- Vues ---------- */
function route() { return (location.hash || "#accueil").slice(1) || "accueil"; }
function setTitle(iconId, name, sub) {
  $("#top-title").innerHTML = `${ico(iconId)}<span>${esc(name)}</span>${sub ? `<small>${esc(sub)}</small>` : ""}`;
}
function render() {
  const r = query ? "recherche" : route();
  $("#proj-name").value = state.name;
  document.title = (state.name || "Projet") + " · préparation";
  if (r === "recherche") renderSearch();
  else if (r === "recapitulatif") renderRecap();
  else if (CAT[r]) renderCat(CAT[r]);
  else renderHome();
  refreshChrome();
  document.querySelectorAll("[data-route]").forEach(a => a.classList.toggle("on", a.dataset.route === r));
}
function renderCat(c) {
  setTitle(`c-${c.id}`, c.n, c.intro);
  $("#view").innerHTML = `<div class="wrap">
    <div class="cat-hero">
      <div class="cat-ico" style="background:${c.c}">${ico("c-" + c.id)}</div>
      <div><h1>${esc(c.n)}</h1><p>${esc(c.intro)}</p></div>
      <div class="cat-stats" id="cat-stats"></div>
    </div>
    ${filterBar()}
    <div class="bulk"><span>Toute la catégorie :</span>
      <button type="button" class="btn green sm" data-act="bulk" data-v="keep">${ico("i-check")}Tout conserver</button>
      <button type="button" class="btn sm" data-act="bulk" data-v="think">${ico("i-think")}Tout en réflexion</button>
      <button type="button" class="btn sm" data-act="bulk" data-v="reject">${ico("i-no")}Tout refuser</button>
      <button type="button" class="btn ghost sm" data-act="bulk" data-v="">Effacer les choix</button>
      <span style="flex:1"></span>
      <button type="button" class="btn primary sm" data-act="new-idea" data-cat="${c.id}">${ico("i-plus")}Ajouter une idée</button>
    </div>
    <p class="result-n" id="result-n"></p>
    <div class="list" id="list"></div>
  </div>`;
  refreshList();
}
function renderSearch() {
  setTitle("i-search", "Recherche", `« ${query} »`);
  $("#view").innerHTML = `<div class="wrap"><h1>Résultats pour « ${esc(query)} »</h1>${filterBar()}<p class="result-n" id="result-n"></p><div class="list" id="list"></div></div>`;
  refreshList();
}
function currentList() {
  if (query) {
    const q = norm(query).split(/\s+/).filter(Boolean);
    return allFeatures().filter(f => { const hay = norm([f.n, f.c, f.d, f.u, f.e, (f.dp || []).join(" "), CAT[f.cat] ? CAT[f.cat].n : "", it(f.id).note].join(" ")); return q.every(w => hay.includes(w)); });
  }
  const r = route();
  return CAT[r] ? featuresOf(r) : [];
}
function refreshList() {
  const el = $("#list"); if (!el) return;
  const base = currentList(), list = applyFilters(base);
  el.innerHTML = list.length ? list.map(f => card(f, !!query)).join("") : `<div class="empty"><b>Aucune fonctionnalité ne correspond</b>Modifie les filtres${query ? " ou la recherche" : ""} pour en voir davantage.</div>`;
  const rn = $("#result-n");
  if (rn) rn.textContent = list.length === base.length ? plural(base.length, "fonctionnalité") : `${list.length} sur ${plural(base.length, "fonctionnalité")} (filtres actifs)`;
  refreshCatStats();
}
function refreshCatStats() {
  const el = $("#cat-stats"); if (!el) return;
  const c = counts(featuresOf(route()));
  el.innerHTML = `${stackBar(c)}<div class="nums"><span><span class="dot k-keep"></span><b>${c.keep}</b> conservées</span><span><span class="dot k-think"></span><b>${c.think}</b> à réfléchir</span><span><span class="dot k-reject"></span><b>${c.reject}</b> refusées</span><span><b>${c.none}</b> à examiner</span></div>`;
}
function updateCard(id) {
  const el = document.querySelector(`.card[data-id="${CSS.escape(id)}"]`);
  const f = findF(id);
  if (el && f) { const tmp = document.createElement("div"); tmp.innerHTML = card(f, !!query); el.replaceWith(tmp.firstElementChild); }
  refreshCatStats();
}

function renderHome() {
  setTitle("i-home", "Vue d'ensemble", "Préparation du futur bot");
  const all = allFeatures(), c = counts(all);
  const next = CATS.find(k => counts(featuresOf(k.id)).none > 0);
  const nOrig = all.filter(f => f.o).length;
  $("#view").innerHTML = `<div class="wrap">
    <div class="hero">
      <div>
        <h1>Choisissons ensemble ce que fera le bot</h1>
        <p class="lead">${all.length} fonctionnalités réparties en ${CATS.length} catégories, dont ${nOrig} idées originales qu'on voit rarement ailleurs. Pour chacune : description, exemple, aperçu dans Discord, difficulté, coût et dépendances. Rien ne sera développé avant ta validation finale.</p>
        <div class="steps">
          <div class="step">${ico("i-search")}<div><b>Explorer</b>Ouvre une catégorie ou cherche une commande.</div></div>
          <div class="step">${ico("i-check")}<div><b>Décider</b>Conserver, réfléchir ou refuser, avec priorité et commentaire.</div></div>
          <div class="step">${ico("i-down")}<div><b>Exporter</b>Récapitulatif, ordre de développement, PDF, Markdown, JSON.</div></div>
        </div>
      </div>
      <div class="panel">
        <div class="lbl">Avancement des décisions</div>
        <div class="big">${c.decided}<small> / ${c.total} examinées</small></div>
        ${stackBar(c, "progress-lg")}
        <div class="legend"><span><span class="dot k-keep"></span><b>${c.keep}</b> conservées</span><span><span class="dot k-think"></span><b>${c.think}</b> à réfléchir</span><span><span class="dot k-reject"></span><b>${c.reject}</b> refusées</span><span><span class="dot" style="background:#4e5058"></span><b>${c.none}</b> à examiner</span></div>
        <div class="next-up">${next ? `<span>Prochaine catégorie à examiner : <b>${esc(next.n)}</b></span><a class="btn primary sm" href="#${next.id}">Continuer</a>` : `<span>Toutes les fonctionnalités sont examinées.</span><a class="btn green sm" href="#recapitulatif">Voir le récapitulatif</a>`}</div>
      </div>
    </div>
    <div class="sec-head"><h2>Les ${CATS.length} catégories</h2><p>Le cercle de chaque catégorie montre tes décisions.</p></div>
    <div class="tiles">${CATS.map(k => { const cc = counts(featuresOf(k.id)); return `<a class="tile" href="#${k.id}"><div class="tile-top"><span class="ic" style="background:${k.c}">${ico("c-" + k.id)}</span><div><b>${esc(k.n)}</b><br><small>${cc.decided}/${cc.total} examinées · ${cc.keep} conservées</small></div></div>${stackBar(cc)}</a>`; }).join("")}</div>
  </div>`;
}

/* ---------- Estimations ---------- */
function plan() {
  const all = allFeatures(), keep = all.filter(f => it(f.id).s === "keep");
  const pw = { haute: -1, normale: 0, basse: 1 }, po = { haute: 0, normale: 1, basse: 2 };
  const phases = PHASES.map(p => Object.assign({ items: [], days: 0 }, p));
  phases[0].items.push({ n: "Squelette du bot (discord.js + TypeScript)", sub: "Commandes, événements, configuration" }, { n: "Base de données et migrations", sub: "PostgreSQL ou SQLite" }, { n: "Hébergement, journaux et sauvegardes", sub: "Déploiement continu" });
  phases[0].days = 4;
  const hasDash = keep.some(f => f.cat === "tableau-de-bord");
  if (hasDash) { phases[0].items.push({ n: "Socle du site web", sub: "Connexion Discord, API interne du bot" }); phases[0].days += 6; }
  keep.forEach(f => {
    let ph = (BASE_PHASE[f.cat] || 3) + pw[prio(f.id)] + ((f.x || 3) >= 5 ? 1 : 0);
    ph = Math.max(1, Math.min(4, ph));
    phases[ph].items.push(f); phases[ph].days += DIFF_DAYS[f.x || 3];
  });
  phases.slice(1).forEach(p => p.items.sort((a, b) => po[prio(a.id)] - po[prio(b.id)] || (a.x || 3) - (b.x || 3)));
  let lo = keep.length ? 5 : 0, hi = keep.length ? 10 : 0;
  keep.forEach(f => { const r = COST_RANGE[f.k || 0]; lo += r[0]; hi += r[1]; });
  if (hasDash) { lo += 1; hi += 1; }
  const days = phases.reduce((a, p) => a + p.days, 0);
  const level = days === 0 ? 0 : days < 30 ? 1 : days < 80 ? 2 : days < 160 ? 3 : 4;
  return { keep, phases, cost: [lo, hi], days, level, hasDash };
}
const LEVELS = ["Aucune fonctionnalité conservée", "Petit projet", "Projet moyen", "Grand projet", "Très grand projet"];

function renderRecap() {
  setTitle("i-recap", "Récapitulatif", "Synthèse, estimations et exports");
  const all = allFeatures(), c = counts(all), P = plan();
  const paid = P.keep.filter(f => (f.k || 0) > 0).sort((a, b) => (b.k || 0) - (a.k || 0));
  const dcount = [1, 2, 3, 4, 5].map(x => P.keep.filter(f => (f.x || 3) === x).length);
  const dmax = Math.max(1, ...dcount);
  const v = state.validated;
  $("#view").innerHTML = `<div class="wrap">
    <h1>${c.keep ? `${plural(c.keep, "fonctionnalité conservée", "fonctionnalités conservées")}, ${LEVELS[P.level].toLowerCase()}` : "Ton récapitulatif se remplira au fil de tes choix"}</h1>
    <div class="kpis">
      <div class="kpi"><b>${c.total}</b><span>proposées${state.custom.length ? `, dont ${state.custom.length} de toi` : ""}</span></div>
      <div class="kpi" style="--c:var(--green)"><b>${c.keep}</b><span>conservées</span></div>
      <div class="kpi" style="--c:var(--yellow)"><b>${c.think}</b><span>à réfléchir</span></div>
      <div class="kpi" style="--c:var(--red)"><b>${c.reject}</b><span>refusées</span></div>
      <div class="kpi"><b>${c.none}</b><span>pas encore examinées</span></div>
    </div>
    <div class="two">
      <div class="panel"><h2>Répartition par catégorie</h2><div class="rows">${CATS.map(k => { const cc = counts(featuresOf(k.id)); return `<div class="row"><a href="#${k.id}">${ico("c-" + k.id)}<span>${esc(k.n)}</span></a>${stackBar(cc)}<span class="n"><b>${cc.keep}</b> / ${cc.total}</span></div>`; }).join("")}</div>
        <div class="legend"><span><span class="dot k-keep"></span>conservées</span><span><span class="dot k-think"></span>à réfléchir</span><span><span class="dot k-reject"></span>refusées</span></div></div>
      <div style="display:grid;gap:16px">
        <div class="panel"><h2>Coût de fonctionnement estimé</h2>
          <div class="est">${P.cost[0]} à ${P.cost[1]} €<small> par mois</small></div>
          <p class="muted">Hébergement du bot (5 à 10 €/mois)${P.hasDash ? ", nom de domaine" : ""} et services payants à l'usage, pour un serveur d'environ 1 000 membres actifs. ${P.keep.length ? "" : "Conserve des fonctionnalités pour obtenir une estimation."}</p>
          ${paid.length ? `<ul class="cost-list">${paid.slice(0, 8).map(f => `<li><span>${esc(f.n)}</span><span>${COST[f.k]} · ${COST_HINT[f.k]}</span></li>`).join("")}</ul>` : `<p class="muted">Aucune fonctionnalité payante conservée pour l'instant.</p>`}
        </div>
        <div class="panel"><h2>Complexité du projet</h2>
          <div class="est">≈ ${fmt(P.days)} jours<small> de développement</small></div>
          <div class="gauge">${[1, 2, 3, 4].map(i => `<i class="${i <= P.level ? "f" : ""}"></i>`).join("")}</div>
          <p class="muted">${LEVELS[P.level]} · estimation pour un développeur à temps plein, tests compris, hors imprévus.</p>
          <div class="rows diff-rows">${dcount.map((n, i) => `<div class="row"><span>${DIFF[i + 1]}</span><div class="stack-bar"><i style="width:${n / dmax * 100}%;background:#5865f2"></i></div><span class="n"><b>${n}</b></span></div>`).join("")}</div>
        </div>
      </div>
    </div>
    <div class="sec-head"><h2>Ordre de développement proposé</h2><p>Calculé d'après la catégorie, ta priorité et la difficulté. Seules les fonctionnalités conservées y figurent.</p></div>
    <div class="phases">${P.phases.map((p, i) => `<div class="phase" style="--c:${p.c}"><h3>${i === 0 ? "Étape préalable" : "Phase " + i} · ${esc(p.n)}</h3><div class="meta">${plural(p.items.length, "élément")} · ≈ ${fmt(p.days)} j</div><ol>${p.items.length ? p.items.map(f => f.id ? `<li><span class="pd ${prio(f.id)}"></span><span>${esc(f.n)}<small>${esc(CAT[f.cat] ? CAT[f.cat].n : "")} · ${DIFF[f.x || 3].toLowerCase()}</small></span></li>` : `<li><span class="pd"></span><span>${esc(f.n)}<small>${esc(f.sub)}</small></span></li>`).join("") : `<li><span class="pd"></span><span class="muted">Rien pour l'instant</span></li>`}</ol></div>`).join("")}</div>
    <div class="sec-head"><h2>Exporter mes choix</h2><p>Les exports contiennent décisions, priorités, commentaires et ordre de développement.</p></div>
    <div class="exports">
      <div class="exp"><h3>Document PDF</h3><p>Cahier des charges mis en page, à lire ou imprimer.</p><div class="btns"><button type="button" class="btn primary" data-act="exp-pdf">${ico("i-down")}Télécharger le PDF</button></div></div>
      <div class="exp"><h3>Markdown</h3><p>Pour un dépôt GitHub, Notion ou un message.</p><div class="btns"><button type="button" class="btn primary" data-act="exp-md">${ico("i-down")}Télécharger</button><button type="button" class="btn" data-act="copy-md">Copier</button></div></div>
      <div class="exp"><h3>JSON</h3><p>Données complètes, réimportables ici et lisibles par le futur code du bot.</p><div class="btns"><button type="button" class="btn primary" data-act="exp-json">${ico("i-down")}Télécharger</button><label class="btn">Importer<input type="file" accept=".json,application/json" id="imp" hidden></label></div></div>
    </div>
    <div class="validate ${v ? "ok" : ""}">
      <div><h3>${v ? "Cahier des charges validé le " + new Date(v.at).toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" }) : "Validation finale"}</h3><p>${v ? "Le développement du bot peut commencer à partir de cette sélection. Tu peux encore annuler la validation pour revenir sur tes choix." : "Quand ta sélection te convient, valide-la. Tant que ce n'est pas fait, aucun développement du bot ne commence."}</p></div>
      ${v ? `<button type="button" class="btn" data-act="unvalidate">Annuler la validation</button>` : `<button type="button" class="btn green" data-act="validate" ${c.keep ? "" : "disabled"}>${ico("i-check")}Valider ma sélection</button>`}
    </div>
    <p style="margin-top:24px"><button type="button" class="btn danger sm" data-act="reset">${ico("i-trash")}Tout réinitialiser</button></p>
  </div>`;
}

/* ---------- Barre latérale ---------- */
function refreshChrome() {
  const all = allFeatures(), c = counts(all);
  $("#nav-cats").innerHTML = CATS.map(k => { const cc = counts(featuresOf(k.id)); return `<a class="nav-item ${cc.none === 0 ? "done" : ""} ${route() === k.id && !query ? "on" : ""}" href="#${k.id}" data-route="${k.id}" title="${esc(k.n)} : ${cc.decided}/${cc.total} examinées, ${cc.keep} conservées">${ico("c-" + k.id)}<span>${esc(k.n)}</span><span class="cnt">${cc.decided}/${cc.total}</span>${ring(cc)}</a>`; }).join("");
  $("#foot-bar").style.width = (c.decided / (c.total || 1) * 100) + "%";
  $("#foot-txt").textContent = `${c.decided}/${c.total} examinées`;
  $("#nav-recap-n").textContent = c.keep || "";
  const tray = $("#tray");
  tray.hidden = !compare.length;
  $("#tray-txt").textContent = `${plural(compare.length, "fonctionnalité")} à comparer`;
}

/* ---------- Fenêtres ---------- */
function openModal(title, html, wide) {
  $("#modal-title").textContent = title;
  $("#modal-body").innerHTML = html;
  $(".modal-box").classList.toggle("wide", !!wide);
  $("#modal").hidden = false;
  const f = $("#modal-body").querySelector("input,textarea,select,button"); if (f) f.focus();
}
function closeModal() { $("#modal").hidden = true; }
function confirmBox(title, text, okLabel, onOk, danger) {
  openModal(title, `<p>${esc(text)}</p><div class="form-actions"><button type="button" class="btn ghost" data-act="close-modal">Annuler</button><button type="button" class="btn ${danger ? "danger" : "primary"}" id="ok-btn">${esc(okLabel)}</button></div>`);
  $("#ok-btn").onclick = () => { closeModal(); onOk(); };
}
let toastT = 0;
function toast(msg, undo) {
  const t = $("#toast");
  t.innerHTML = `<span>${esc(msg)}</span>${undo ? `<button type="button" id="undo-btn">Annuler</button>` : ""}`;
  t.classList.add("show");
  if (undo) $("#undo-btn").onclick = () => { if (undoSnap) { state = undoSnap; undoSnap = null; save(); render(); toast("Action annulée"); } };
  clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove("show"), undo ? 6000 : 3000);
}
function snapshot() { undoSnap = JSON.parse(JSON.stringify(state)); }

function ideaForm(f, catId) {
  f = f || { cat: catId || route(), x: 3, k: 0 };
  if (!CAT[f.cat]) f.cat = CATS[0].id;
  openModal(f.id ? "Modifier mon idée" : "Ajouter une idée", `<form class="form" id="idea-form">
    <label>Nom de la fonctionnalité *<input class="inp" id="i-n" required maxlength="80" value="${esc(f.n || "")}"></label>
    <div class="two-col">
      <label>Catégorie<select class="sel inp" id="i-cat">${CATS.map(k => `<option value="${k.id}" ${k.id === f.cat ? "selected" : ""}>${esc(k.n)}</option>`).join("")}</select></label>
      <label>Commande ou déclencheur<input class="inp" id="i-c" maxlength="60" placeholder="/ma-commande" value="${esc(f.c || "")}"></label>
    </div>
    <label>Description<textarea id="i-d" rows="3" maxlength="1200">${esc(f.d || "")}</textarea></label>
    <label>Exemple d'utilisation<input class="inp" id="i-e" maxlength="200" value="${esc(f.e || "")}"></label>
    <label>Utilité<input class="inp" id="i-u" maxlength="240" value="${esc(f.u || "")}"></label>
    <div class="two-col">
      <label>Difficulté estimée<select class="sel inp" id="i-x">${[1, 2, 3, 4, 5].map(x => `<option value="${x}" ${x === (f.x || 3) ? "selected" : ""}>${DIFF[x]}</option>`).join("")}</select></label>
      <label>Coût de fonctionnement<select class="sel inp" id="i-k">${[0, 1, 2, 3].map(k => `<option value="${k}" ${k === (f.k || 0) ? "selected" : ""}>${COST[k]} (${COST_HINT[k]})</option>`).join("")}</select></label>
    </div>
    <label>Dépendances et API (séparées par des virgules)<input class="inp" id="i-dp" maxlength="300" value="${esc((f.dp || []).join(", "))}"></label>
    <div class="form-actions"><button type="button" class="btn ghost" data-act="close-modal">Annuler</button><button class="btn primary" type="submit">${f.id ? "Enregistrer" : "Ajouter et conserver"}</button></div>
  </form>`);
  $("#idea-form").onsubmit = e => {
    e.preventDefault();
    const g = id => $(id).value.trim();
    const data = { n: g("#i-n"), cat: g("#i-cat"), c: g("#i-c"), d: g("#i-d"), e: g("#i-e"), u: g("#i-u"), x: +g("#i-x"), k: +g("#i-k"), dp: g("#i-dp").split(",").map(s => s.trim()).filter(Boolean) };
    if (!data.n) return;
    if (f.id) { Object.assign(state.custom.find(x => x.id === f.id), data); toast("Idée modifiée"); }
    else { data.id = "perso-" + Date.now().toString(36); state.custom.push(data); patch(data.id, { s: "keep" }); openSet.add(data.id); toast("Idée ajoutée à " + CAT[data.cat].n); }
    closeModal(); save();
    if (!f.id && route() !== data.cat) location.hash = data.cat; else render();
  };
}
function compareView() {
  const fs = compare.map(findF).filter(Boolean);
  const rowsDef = [["Catégorie", f => esc(CAT[f.cat] ? CAT[f.cat].n : "")], ["Commande", f => `<span class="c-cmd">${esc(f.c || "")}</span>`], ["Description", f => esc(f.d)], ["Utilité", f => esc(f.u || "")], ["Difficulté", f => `${diffMeter(f.x || 3)} ${DIFF[f.x || 3]}`], ["Temps estimé", f => `≈ ${fmt(DIFF_DAYS[f.x || 3])} j`], ["Coût", f => `${COST[f.k || 0]}<br><span class="muted">${esc(f.kn || COST_HINT[f.k || 0])}</span>`], ["Dépendances", f => esc((f.dp || []).join(", "))], ["Ma décision", f => esc(ST[it(f.id).s] || "Non décidée")], ["Priorité", f => PRIO[prio(f.id)]]];
  openModal("Comparaison", `<div class="cmp-wrap"><table class="cmp"><thead><tr><th></th>${fs.map(f => `<th>${esc(f.n)}</th>`).join("")}</tr></thead><tbody>${rowsDef.map(([l, fn]) => `<tr><th>${l}</th>${fs.map(f => `<td>${fn(f)}</td>`).join("")}</tr>`).join("")}<tr><th>Décider</th>${fs.map(f => `<td><div class="decide" data-cmp-id="${esc(f.id)}">${["keep", "think", "reject"].map(d => `<button type="button" class="b-${d} ${it(f.id).s === d ? "on" : ""}" data-act="cmp-decide" data-v="${d}" title="${ST_VERB[d]}">${ico(ST_ICON[d])}</button>`).join("")}</div></td>`).join("")}</tr></tbody></table></div>`, true);
}

/* ---------- Exports ---------- */
function exportRows() {
  return allFeatures().map(f => ({ categorie: CAT[f.cat] ? CAT[f.cat].n : f.cat, id: f.id, nom: f.n, commande: f.c || "", decision: ST[it(f.id).s] || "Non décidée", priorite: PRIO[prio(f.id)], commentaire: it(f.id).note || "", difficulte: DIFF[f.x || 3], jours_estimes: DIFF_DAYS[f.x || 3], cout: COST[f.k || 0], cout_detail: f.kn || COST_HINT[f.k || 0], dependances: f.dp || [], description: f.d || "", exemple: f.e || "", utilite: f.u || "", idee_personnelle: !!f.custom, idee_originale: !!f.o }));
}
function today() { return new Date().toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" }); }
function fileDate() { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; }
function buildJSON() {
  const P = plan(), c = counts(allFeatures());
  return JSON.stringify({ projet: state.name, exporte_le: today(), valide: state.validated ? new Date(state.validated.at).toLocaleDateString("fr-FR") : null, resume: { proposees: c.total, conservees: c.keep, a_reflechir: c.think, refusees: c.reject, non_examinees: c.none, cout_mensuel_estime_eur: P.cost, jours_dev_estimes: P.days, ampleur: LEVELS[P.level] }, ordre_de_developpement: P.phases.map((p, i) => ({ phase: i, nom: p.n, jours: p.days, elements: p.items.map(f => f.id || f.n) })), fonctionnalites: exportRows(), etat: state }, null, 2);
}
function buildMD() {
  const P = plan(), all = allFeatures(), c = counts(all);
  const L = [];
  L.push(`# ${state.name} : cahier des charges`, "", `Exporté le ${today()}${state.validated ? ` · sélection validée le ${new Date(state.validated.at).toLocaleDateString("fr-FR")}` : " · sélection non validée"}`, "");
  L.push("## Synthèse", "", "| Indicateur | Valeur |", "|---|---|", `| Fonctionnalités proposées | ${c.total} |`, `| Conservées | ${c.keep} |`, `| À réfléchir | ${c.think} |`, `| Refusées | ${c.reject} |`, `| Non examinées | ${c.none} |`, `| Coût mensuel estimé | ${P.cost[0]} à ${P.cost[1]} € |`, `| Développement estimé | ≈ ${fmt(P.days)} jours (${LEVELS[P.level].toLowerCase()}) |`, "");
  L.push("## Ordre de développement", "");
  P.phases.forEach((p, i) => { L.push(`### ${i === 0 ? "Étape préalable" : "Phase " + i} · ${p.n} (≈ ${fmt(p.days)} j)`, ""); if (!p.items.length) L.push("_Rien pour l'instant._"); p.items.forEach(f => L.push(f.id ? `- **${f.n}** (${CAT[f.cat] ? CAT[f.cat].n : ""}, priorité ${PRIO[prio(f.id)].toLowerCase()}, ${DIFF[f.x || 3].toLowerCase()})` : `- ${f.n} : ${f.sub}`)); L.push(""); });
  L.push("## Fonctionnalités conservées", "");
  CATS.forEach(k => {
    const list = featuresOf(k.id).filter(f => it(f.id).s === "keep"); if (!list.length) return;
    L.push(`### ${k.n}`, "");
    list.forEach(f => { L.push(`#### ${f.n}${f.c ? ` · \`${f.c}\`` : ""}`, "", f.d || "", ""); if (f.e) L.push(`- Exemple : \`${f.e}\``); if (f.u) L.push(`- Utilité : ${f.u}`); L.push(`- Priorité : ${PRIO[prio(f.id)]}`, `- Difficulté : ${DIFF[f.x || 3]} (≈ ${fmt(DIFF_DAYS[f.x || 3])} j)`, `- Coût : ${COST[f.k || 0]} (${f.kn || COST_HINT[f.k || 0]})`, `- Dépendances : ${(f.dp || []).join(", ") || "aucune"}`); if (f.custom) L.push("- Idée personnelle"); if (it(f.id).note) L.push(`- **Commentaire :** ${it(f.id).note}`); L.push(""); });
  });
  [["think", "À réfléchir"], ["reject", "Refusées"]].forEach(([s, t]) => { const list = all.filter(f => it(f.id).s === s); if (!list.length) return; L.push(`## ${t}`, ""); list.forEach(f => L.push(`- ${f.n} (${CAT[f.cat] ? CAT[f.cat].n : ""})${it(f.id).note ? ` : ${it(f.id).note}` : ""}`)); L.push(""); });
  return L.join("\n");
}
function pdfSafe(s) {
  return String(s || "").replace(/[−–—]/g, "-").replace(/≥/g, ">=").replace(/≤/g, "<=").replace(/→/g, "->").replace(/≈/g, "env.").replace(/[  ]/g, " ").replace(/[^\x00-\xFF€’‘“”…•–—Œœ]/g, "");
}
function loadJsPDF() {
  if (window.jspdf) return Promise.resolve(window.jspdf);
  return new Promise((res, rej) => { const s = document.createElement("script"); s.src = "https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"; s.onload = () => res(window.jspdf); s.onerror = rej; document.head.appendChild(s); });
}
async function buildPDF() {
  const { jsPDF } = await loadJsPDF();
  const doc = new jsPDF({ unit: "mm", format: "a4" });
  const W = 210, M = 16, CW = W - 2 * M; let y = 0;
  const P = plan(), all = allFeatures(), c = counts(all);
  const page = () => { doc.addPage(); y = 18; };
  const need = h => { if (y + h > 284) page(); };
  const text = (s, size, opts = {}) => {
    doc.setFont("helvetica", opts.bold ? "bold" : "normal"); doc.setFontSize(size); doc.setTextColor(...(opts.color || [30, 31, 34]));
    const lines = doc.splitTextToSize(pdfSafe(s), opts.w || CW);
    const lh = size * 0.42;
    lines.forEach(l => { need(lh); doc.text(l, opts.x || M, y); y += lh; });
    y += opts.after == null ? 1.5 : opts.after;
  };
  doc.setFillColor(88, 101, 242); doc.rect(0, 0, W, 44, "F");
  doc.setTextColor(255, 255, 255); doc.setFont("helvetica", "bold"); doc.setFontSize(22); doc.text(pdfSafe(state.name), M, 22);
  doc.setFont("helvetica", "normal"); doc.setFontSize(11); doc.text(pdfSafe(`Cahier des charges du bot Discord · ${today()}${state.validated ? " · sélection validée" : " · sélection non validée"}`), M, 32);
  y = 56;
  const kp = [["Proposées", c.total], ["Conservées", c.keep], ["À réfléchir", c.think], ["Refusées", c.reject], ["Non examinées", c.none]];
  const bw = CW / 5;
  kp.forEach(([l, n], i) => { doc.setFillColor(242, 243, 245); doc.roundedRect(M + i * bw + 1, y, bw - 2, 20, 2, 2, "F"); doc.setTextColor(30, 31, 34); doc.setFont("helvetica", "bold"); doc.setFontSize(16); doc.text(String(n), M + i * bw + 5, y + 10); doc.setFont("helvetica", "normal"); doc.setFontSize(8.5); doc.setTextColor(90, 94, 102); doc.text(pdfSafe(l), M + i * bw + 5, y + 16); });
  y += 30;
  text(`Coût de fonctionnement estimé : ${P.cost[0]} à ${P.cost[1]} € par mois (hébergement inclus).`, 11, { bold: true });
  text(`Développement estimé : environ ${fmt(P.days)} jours pour un développeur (${LEVELS[P.level].toLowerCase()}).`, 11, { bold: true, after: 6 });
  text("Ordre de développement", 15, { bold: true, color: [88, 101, 242], after: 2 });
  P.phases.forEach((p, i) => {
    text(`${i === 0 ? "Étape préalable" : "Phase " + i} · ${p.n} (environ ${fmt(p.days)} j)`, 11, { bold: true, after: 0.5 });
    if (!p.items.length) text("Rien pour l'instant.", 10, { color: [120, 124, 130], x: M + 4 });
    p.items.forEach(f => text(f.id ? `• ${f.n} (${CAT[f.cat] ? CAT[f.cat].n : ""}, priorité ${PRIO[prio(f.id)].toLowerCase()})` : `• ${f.n} : ${f.sub}`, 10, { x: M + 4, w: CW - 4, after: 0.6 }));
    y += 2;
  });
  page();
  text("Fonctionnalités conservées", 15, { bold: true, color: [88, 101, 242], after: 2 });
  if (!c.keep) text("Aucune fonctionnalité conservée pour l'instant.", 10);
  CATS.forEach(k => {
    const list = featuresOf(k.id).filter(f => it(f.id).s === "keep"); if (!list.length) return;
    need(16); y += 2; text(k.n, 13, { bold: true, after: 1 });
    list.forEach(f => {
      need(22);
      text(`${f.n}${f.c ? "  (" + f.c + ")" : ""}`, 11, { bold: true, after: 0.5 });
      text(f.d, 9.5, { color: [60, 63, 70], after: 0.8 });
      if (f.e) text(`Exemple : ${f.e}`, 9, { color: [70, 80, 180], after: 0.5 });
      text(`Priorité ${PRIO[prio(f.id)].toLowerCase()} · ${DIFF[f.x || 3]} (environ ${fmt(DIFF_DAYS[f.x || 3])} j) · coût ${COST[f.k || 0].toLowerCase()} · ${(f.dp || []).join(", ")}`, 8.5, { color: [110, 114, 122], after: 0.5 });
      if (it(f.id).note) text(`Commentaire : ${it(f.id).note}`, 9, { bold: true, color: [30, 31, 34], after: 0.5 });
      y += 2.5;
    });
  });
  [["think", "À réfléchir"], ["reject", "Refusées"]].forEach(([s, t]) => {
    const list = all.filter(f => it(f.id).s === s); if (!list.length) return;
    need(20); y += 4; text(t, 15, { bold: true, color: [88, 101, 242], after: 2 });
    list.forEach(f => text(`• ${f.n} (${CAT[f.cat] ? CAT[f.cat].n : ""})${it(f.id).note ? " : " + it(f.id).note : ""}`, 10, { after: 0.6 }));
  });
  const n = doc.getNumberOfPages();
  for (let i = 1; i <= n; i++) { doc.setPage(i); doc.setFontSize(8); doc.setTextColor(140, 144, 150); doc.text(pdfSafe(`${state.name} · page ${i} sur ${n}`), M, 292); }
  return doc.output("blob");
}
async function saveFile(name, data) {
  const dl = await dlP;
  if (dl) {
    try { await dl.save({ filename: name, data }); toast("Fichier enregistré : " + name); }
    catch (e) { if (e && e.code === "declined") toast("Téléchargement annulé"); else if (e && e.code === "host_unavailable") toast("Ouvre le site sur un ordinateur pour enregistrer le fichier"); else toast("Le téléchargement n'a pas pu se faire"); }
    return;
  }
  const blob = data instanceof Blob ? data : new Blob([data], { type: name.endsWith(".json") ? "application/json" : "text/markdown" });
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  toast("Fichier généré : " + name);
}
const slug = () => norm(state.name).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "projet-bot";

/* ---------- Événements ---------- */
function setDecision(id, v) {
  const cur = it(id).s;
  patch(id, { s: cur === v ? undefined : v });
  save();
}
document.addEventListener("click", async e => {
  const a = e.target.closest("[data-act]"); if (!a) return;
  const act = a.dataset.act, cardEl = a.closest(".card"), id = cardEl && cardEl.dataset.id;
  if (act === "toggle") {
    if (e.target.closest("textarea,button,a,input,select")) return;
    if (openSet.has(id)) { openSet.delete(id); cardEl.classList.remove("open"); cardEl.querySelector(".c-main").setAttribute("aria-expanded", "false"); }
    else { openSet.add(id); cardEl.querySelector(".c-more>div").innerHTML = detail(findF(id)); requestAnimationFrame(() => cardEl.classList.add("open")); cardEl.querySelector(".c-main").setAttribute("aria-expanded", "true"); setTimeout(() => { const v = $("#view"), r = cardEl.getBoundingClientRect(), vr = v.getBoundingClientRect(); if (r.bottom > vr.bottom) v.scrollBy({ top: Math.min(r.bottom - vr.bottom + 16, r.top - vr.top - 8), behavior: "smooth" }); }, 330); }
  }
  if (act === "decide") { setDecision(id, a.dataset.v); updateCard(id); const b = document.querySelector(`.card[data-id="${CSS.escape(id)}"] .b-${a.dataset.v}`); if (b) b.classList.add("pop"); }
  if (act === "cmp-decide") { const cid = a.closest("[data-cmp-id]").dataset.cmpId; setDecision(cid, a.dataset.v); compareView(); refreshList(); }
  if (act === "prio") { patch(id, { p: a.dataset.v }); save(); updateCard(id); }
  if (act === "cmp") {
    const i = compare.indexOf(id);
    if (i >= 0) compare.splice(i, 1); else { if (compare.length >= 4) { toast("4 fonctionnalités au maximum dans la comparaison"); return; } compare.push(id); }
    a.classList.toggle("on", compare.includes(id)); refreshChrome();
  }
  if (act === "open-compare") compareView();
  if (act === "clear-compare") { compare.length = 0; refreshChrome(); document.querySelectorAll(".cmp-btn.on").forEach(b => b.classList.remove("on")); }
  if (act === "f-status") { ui.status = a.dataset.v; saveUi(); a.parentElement.querySelectorAll("button").forEach(b => b.classList.toggle("on", b === a)); refreshList(); }
  if (act === "bulk") {
    const v = a.dataset.v, list = featuresOf(route());
    snapshot(); list.forEach(f => patch(f.id, { s: v || undefined })); save(); refreshList();
    toast(v ? `${plural(list.length, "fonctionnalité")} : ${ST[v].toLowerCase()}${list.length > 1 ? "s" : ""}` : "Choix effacés pour cette catégorie", true);
  }
  if (act === "new-idea") { closeNav(); ideaForm(null, a.dataset.cat); }
  if (act === "edit-idea") ideaForm(state.custom.find(x => x.id === id));
  if (act === "del-idea") confirmBox("Supprimer cette idée ?", "L'idée, sa décision et son commentaire seront supprimés.", "Supprimer", () => { snapshot(); state.custom = state.custom.filter(x => x.id !== id); delete state.items[id]; save(); render(); toast("Idée supprimée", true); }, true);
  if (act === "close-modal") closeModal();
  if (act === "open-nav") { $("#side").classList.add("open"); $("#scrim").classList.add("on"); }
  if (act === "close-nav") closeNav();
  if (act === "exp-json") saveFile(`${slug()}-${fileDate()}.json`, buildJSON());
  if (act === "exp-md") saveFile(`${slug()}-${fileDate()}.md`, buildMD());
  if (act === "copy-md") { try { await navigator.clipboard.writeText(buildMD()); toast("Markdown copié dans le presse-papiers"); } catch (err) { toast("Copie impossible dans ce navigateur"); } }
  if (act === "exp-pdf") { a.disabled = true; const old = a.innerHTML; a.textContent = "Préparation du PDF…"; try { const b = await buildPDF(); await saveFile(`${slug()}-${fileDate()}.pdf`, b); } catch (err) { toast("Le PDF n'a pas pu être généré"); } a.disabled = false; a.innerHTML = old; }
  if (act === "validate") confirmBox("Valider la sélection ?", `Tu confirmes ${plural(counts(allFeatures()).keep, "fonctionnalité conservée", "fonctionnalités conservées")} comme base du développement. Tu pourras annuler cette validation plus tard.`, "Valider", () => { state.validated = { at: Date.now() }; save(); render(); toast("Sélection validée"); });
  if (act === "unvalidate") { state.validated = null; save(); render(); }
  if (act === "reset") confirmBox("Tout réinitialiser ?", "Toutes les décisions, priorités, commentaires et idées personnelles seront effacés.", "Tout effacer", () => { snapshot(); const n = state.name; state = blank(); state.name = n; save(); render(); toast("Tout a été réinitialisé", true); }, true);
});
document.addEventListener("keydown", e => {
  if (e.key === "Escape") { if (!$("#modal").hidden) closeModal(); else closeNav(); }
  if (e.key === "/" && !e.target.closest("input,textarea,select")) { e.preventDefault(); $("#q").focus(); }
  if ((e.key === "Enter" || e.key === " ") && e.target.matches(".c-main")) { e.preventDefault(); e.target.click(); }
});
document.addEventListener("input", e => {
  if (e.target.matches("[data-act=note]")) {
    const id = e.target.closest(".card").dataset.id; patch(id, { note: e.target.value }); save({ quiet: true });
  }
});
document.addEventListener("change", e => {
  const t = e.target;
  if (t.id === "f-diff") { ui.diff = t.value; saveUi(); refreshList(); }
  if (t.id === "f-cost") { ui.cost = t.value; saveUi(); refreshList(); }
  if (t.id === "f-sort") { ui.sort = t.value; saveUi(); refreshList(); }
  if (t.id === "f-orig") { ui.orig = t.checked; saveUi(); refreshList(); }
  if (t.id === "imp" && t.files[0]) {
    const r = new FileReader();
    r.onload = () => { try { const d = JSON.parse(r.result); const s = d.etat || d; if (!s || s.v !== 1 || typeof s.items !== "object") throw 0; snapshot(); state = Object.assign(blank(), s); save(); render(); toast("Choix importés", true); } catch (err) { toast("Ce fichier n'est pas un export valide"); } };
    r.readAsText(t.files[0]);
  }
});
function saveUi() { try { localStorage.setItem(UIKEY, JSON.stringify(ui)); } catch (e) {} }
function closeNav() { $("#side").classList.remove("open"); $("#scrim").classList.remove("on"); }
$("#modal").addEventListener("click", e => { if (e.target.id === "modal") closeModal(); });
$("#proj-name").addEventListener("change", e => { state.name = e.target.value.trim() || "Projet bot Discord"; save(); render(); });
let qT = 0;
$("#q").addEventListener("input", e => { clearTimeout(qT); qT = setTimeout(() => { query = e.target.value.trim(); render(); $("#view").scrollTop = 0; }, 150); });
window.addEventListener("hashchange", () => { query = ""; $("#q").value = ""; closeNav(); render(); $("#view").scrollTop = 0; });

render();
connectStore();
}
