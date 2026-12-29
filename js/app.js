// ShieldMe : écrans et actions. Aucun appel réseau dans ce fichier.
import * as D from './data.js';
import * as st from './store.js';
import * as V from './vault.js';
import { scan, redact, checkProfile, crossProfiles, readPhoto } from './detect.js';
import { h, str, $, icon, ext, toast, modal, closeModal, confirmBox, copy, offerFile, fileActs, IN_CLAUDE, size, esc, typo } from './ui.js';

const S = () => st.state();
// Mémoire de session : ce que tu tapes ici disparaît à la fermeture.
const T = { f: { engine: 'google', every: '1', hour: '18:00' }, qi: null, scan: null, profs: [], photo: null, g: null, tpl: null, pt: null, v: { m: 'list' }, ev: null, evFiles: [], urls: [], vq: { q: '', type: '' } };
const ua = navigator.userAgent, IOS = /iPhone|iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
const INSTALLED = navigator.standalone === true || matchMedia('(display-mode: standalone)').matches;

const day = t => new Date(t).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' });
const stamp = t => new Date(t).toLocaleString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });
const iso = (t = new Date()) => `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, '0')}-${String(t.getDate()).padStart(2, '0')}`;
const ago = t => { const n = Math.floor((Date.now() - t) / 864e5); return n < 1 ? 'aujourd’hui' : n === 1 ? 'hier' : `il y a ${n} jours`; };
const pl = (n, w, ws = w + 's') => `${n} ${n > 1 ? ws : w}`;
const yn = x => (x ? 'true' : 'false'); // le gabarit n'affiche pas les booléens
const SEV = { 3: 'Risque élevé', 2: 'Risque moyen', 1: 'Risque faible' };

// ---------- Morceaux communs ----------
const back = (to, label) => h`<a class="back" href="#${to}">${icon('back')}${label}</a>`;
const row = (to, ic, t, d, c = '') => h`<a class="row" href="#${to}"><span class="ic ${c}">${icon(ic)}</span><div><h3>${t}</h3><p>${d}</p></div>${icon('next')}</a>`;
const note = (t, w) => h`<p class="note ${w ? 'w' : ''}">${icon(w ? 'sos' : 'info')}<span>${t}</span></p>`;
const fld = (b, label, o = {}) => h`<label class="fld"><span>${label}</span>${o.area ? h`<textarea id="i-${b.replace('.', '-')}" data-b="${b}" placeholder="${o.ph || ''}" ${o.rows ? h`style="min-height:${o.rows * 24}px"` : ''}>${get(b)}</textarea>` : h`<input id="i-${b.replace('.', '-')}" data-b="${b}" type="${o.type || 'text'}" value="${get(b)}" placeholder="${o.ph || ''}" autocomplete="off" ${o.type ? '' : h`autocapitalize="${o.cap || 'off'}" autocorrect="off" spellcheck="false"`} ${o.max ? h`maxlength="${o.max}"` : ''}>`}${o.hint && h`<small>${o.hint}</small>`}</label>`;
const pick = (b, label, opts) => h`<label class="fld"><span>${label}</span><select id="i-${b.replace('.', '-')}" data-b="${b}">${opts.map(o => { const [v, t] = Array.isArray(o) ? o : [o, o]; return h`<option value="${v}" ${String(get(b)) === v ? h`selected` : ''}>${t}</option>`; })}</select></label>`;
const tick = (b, label) => h`<button type="button" class="tick" role="checkbox" aria-checked="${yn(!!get(b))}" data-act="flip" data-p="${b}"><span class="ck">${icon('check')}</span><span>${label}</span></button>`;
const spot = p => { const k = p.split('.'), l = k.pop(); return [k.reduce((o, x) => o[x], T), l]; };
const get = p => { const [o, k] = spot(p); return o?.[k] ?? ''; };
const set = (p, v) => { const [o, k] = spot(p); if (o) o[k] = v; };
const path = p => h`<ol class="path">${p.split(' › ').map(x => h`<li>${x}</li>`)}</ol>`;

const SHIELD = 'M100 8C126 28 157 37 187 39V108C187 162 150 198 100 218C50 198 13 162 13 108V39C43 37 74 28 100 8Z';
const shield = s => h`<div class="shield"><svg viewBox="0 0 200 226" aria-hidden="true"><defs><linearGradient id="hg" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#fff"/><stop offset=".72" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><g class="halo" stroke="url(#hg)">${[1.2, 1.42, 1.68, 1.98].map((k, i) => h`<path d="${SHIELD}" opacity="${[0.5, 0.34, 0.2, 0.11][i]}" transform="translate(${100 - 100 * k} ${113 - 113 * k}) scale(${k})"/>`)}</g><path d="${SHIELD}" fill="#050709"/><path d="${SHIELD}" fill="none" stroke="#1b2634" stroke-width="11" stroke-linejoin="round"/>${s !== null && s > 0 && h`<path class="prog" d="${SHIELD}" pathLength="100" fill="none" stroke-width="11" stroke-linejoin="round" style="--p:${s}"/>`}</svg>
<div>${s === null ? h`<b aria-hidden="true">–</b><span>score non calculé</span>` : h`<b>${s}</b><span>sur 100</span>`}</div></div>`;

const riskCard = (r, link = true) => h`<li class="box risk"><span class="sev s${r.sev}">${r.todo ? 'Réglage à vérifier' : SEV[r.sev]}</span><h3>${r.title}</h3><p class="mut sm">${r.why}</p><p class="fix sm">${r.fix}</p>
<div class="btns"><button class="btn g s" data-act="fix" data-k="${r.key}">C’est corrigé</button>${link && r.go && h`<a class="btn q s" href="#${r.go}">Ouvrir le guide</a>`}</div></li>`;

const KIND = { bilan: 'home', texte: 'text', photo: 'photo', profils: 'user', recherche: 'search', fuites: 'leak', reseaux: 'net', coffre: 'vault', sos: 'sos', risque: 'check' };
const logRow = e => h`<li class="row"><span class="ic">${icon(KIND[e.k] || 'check')}</span><div><h3>${e.s}</h3><p>${stamp(e.t)}${e.score !== null && ` · score ${e.score}`}</p></div></li>`;

function chart() {
  const pts = S().log.filter(e => e.score !== null).slice(0, 24).reverse();
  if (pts.length < 2) return '';
  const W = 320, H = 132, x = i => 26 + i * (W - 40) / (pts.length - 1), y = v => 12 + (100 - v) * 0.92, last = pts.length - 1;
  return h`<figure class="box"><h3>Évolution du score</h3><svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Score passé de ${pts[0].score} à ${pts[last].score} sur 100 en ${pts.length} vérifications">
${[0, 50, 100].map(v => h`<line class="gl" x1="26" x2="${W - 8}" y1="${y(v)}" y2="${y(v)}"/><text x="0" y="${y(v) + 4}">${v}</text>`)}
<polyline class="ln" points="${pts.map((p, i) => `${x(i).toFixed(1)},${y(p.score)}`).join(' ')}"/>
${pts.map((p, i) => h`<circle cx="${x(i).toFixed(1)}" cy="${y(p.score)}" r="${i === last ? 5 : 3.5}" class="${i === last ? 'on' : ''}" data-i="${i}"/>`)}
<text x="26" y="${H - 4}">${day(pts[0].t)}</text><text x="${W - 8}" y="${H - 4}" text-anchor="end">${day(pts[last].t)}</text></svg>
<p class="mut sm" id="ctip">${pts[last].score} sur 100, ${stamp(pts[last].t)}. Touche la courbe pour lire un point.</p></figure>`;
}

// ---------- Accueil ----------
const views = {
  accueil() {
    const s = st.score(), rk = st.risks(), n = st.answered(), tot = D.QUESTIONS.length;
    const real = rk.filter(r => !r.todo), nets = S().nets.map(st.netScore), leak = Math.max(0, ...S().leaks.map(l => l.t));
    const [l1, l2] = s ? st.level(s.total) : n ? ['Bilan commencé', `${n} réponses sur ${tot}. Termine-le pour obtenir ton score.`] : ['Où en es-tu ?', `${tot} questions, environ 3 minutes. Tes réponses restent sur cet appareil.`];
    return h`<section class="band hero"><div class="brand">${icon('home')}ShieldMe<a href="#limites" aria-label="Confidentialité, limites et données">${icon('info')}</a></div>${shield(s ? s.total : null)}
<div class="say"><h1>${l1}</h1><p>${l2}</p></div>${(!s) && h`<a class="btn k" href="#bilan">${n ? 'Reprendre mon bilan' : 'Faire mon bilan'}</a>`}</section>
${!st.persistent && note('Safari bloque le stockage dans cette fenêtre (navigation privée ?). Tes réponses seront perdues à la fermeture.', 1)}
<div class="stats"><a href="#risques"><b>${n ? real.length : '–'}</b>${n && real.length === 1 ? 'risque identifié' : 'risques identifiés'}</a><a href="#reseaux"><b>${nets.length ? `${nets.reduce((a, x) => a + x.done, 0)}/${nets.reduce((a, x) => a + x.n, 0)}` : '–'}</b>réglages vérifiés</a><a href="#fuites"><b>${leak ? Math.floor((Date.now() - leak) / 864e5) + ' j' : '–'}</b>depuis le contrôle des fuites</a></div>
${rk.length > 0 && h`<h2>À faire en priorité</h2><ul>${rk.slice(0, 3).map(r => riskCard(r))}</ul>${rk.length > 3 && h`<div class="btns"><a class="btn q" href="#risques">Voir les ${rk.length} points</a></div>`}`}
${s && !rk.length && h`<h2>À faire en priorité</h2><div class="box empty">${icon('check')}<h3>Rien d’urgent d’après tes réponses</h3><p>Refais le bilan dans quelques mois ou après un changement de réseau.</p></div>`}
${s && h`<h2>Détail du score</h2><div class="box"><ul class="meters">${[...s.cats, ...s.nets].map(c => h`<li class="${c.pct === 100 ? 'full' : ''}"><span>${c.name}</span><b>${c.pct} %</b><i style="--w:${c.pct}%"></i></li>`)}</ul>
<details class="more" data-k="calc"><summary>Comment ce score est calculé</summary><p class="mut sm">Il mesure tes réponses, pas ton exposition réelle. Questionnaire : ${s.q} %${s.n === null ? '. Ajoute tes réseaux sociaux pour les inclure dans le calcul' : `, compté pour 65 %. Réglages de tes réseaux : ${s.n} %, comptés pour 35 %`}. Chaque information trouvée en ligne ou dans une fuite retire 3 points, 15 au maximum (actuellement ${s.malus}). « Je ne sais pas » vaut la moitié des points.</p></details>
<div class="btns"><a class="btn q s" href="#bilan" data-act="redo">Refaire le bilan</a></div></div>`}
<h2>Historique</h2>${S().log.length ? h`${chart()}<ul class="list" style="margin-top:12px">${S().log.slice(0, 4).map(logRow)}</ul><div class="btns"><a class="btn q" href="#historique">Tout l’historique</a></div>` : h`<div class="box empty">${icon('list')}<h3>Aucune vérification pour l’instant</h3><p>Chaque bilan, analyse ou contrôle apparaîtra ici avec sa date.</p></div>`}
<h2>À savoir</h2><div class="list">${!INSTALLED && !IN_CLAUDE && IOS && row('limites', 'plus', 'Ajouter à l’écran d’accueil', 'Pour garder tes données et utiliser l’app hors ligne', 'g')}${row('limites', 'info', 'Confidentialité et limites', 'Ce que ShieldMe garde, et ce qu’iOS l’empêche de faire')}</div>`;
  },

  bilan() {
    const Q = D.QUESTIONS;
    if (T.qi === null) { const i = Q.findIndex(q => !S().a[q.id]); T.qi = i < 0 ? 0 : i; }
    if (T.qi >= Q.length) return h`${back('accueil', 'Accueil')}<div class="step"><h1>Quels réseaux utilises-tu ?</h1><p class="mut">Leurs réglages compteront dans ton score. Tu peux n’en choisir aucun.</p><div class="chips" style="margin-top:22px">${Object.entries(D.NETS).map(([k, n]) => h`<button class="chip" aria-pressed="${yn(S().nets.includes(k))}" data-act="use" data-k="${k}">${n.name}</button>`)}</div></div>
<div class="btns f"><button class="btn q" data-act="qback">Retour</button><button class="btn g" data-act="qend">Voir mon score</button></div>`;
    const q = Q[T.qi], a = S().a[q.id];
    return h`${back('accueil', 'Accueil')}<div class="bar" role="progressbar" aria-label="Avancement du bilan" aria-valuemin="0" aria-valuemax="${Q.length}" aria-valuenow="${T.qi}" style="--w:${100 * T.qi / Q.length}%"><i></i></div>
<div class="quiz"><p class="mut sm">Question ${T.qi + 1} sur ${Q.length} · ${D.CATS[q.cat]}</p><h1>${q.q}</h1>${[['oui', 'Oui'], ['non', 'Non'], ['nsp', 'Je ne sais pas']].map(([v, t]) => h`<button class="btn q" aria-pressed="${yn(a === v)}" data-act="ans" data-v="${v}">${t}</button>`)}
<div class="btns">${T.qi > 0 && h`<button class="txt" data-act="qback">${icon('back')}Question précédente</button>`}</div></div>`;
  },

  risques() {
    const rk = st.risks(), real = rk.filter(r => !r.todo), todo = rk.filter(r => r.todo);
    return h`${back('accueil', 'Accueil')}<h1>Risques identifiés</h1><p class="lead">Établis à partir de tes réponses et de tes vérifications, du plus important au moins important.</p>
${!rk.length && h`<div class="box empty" style="margin-top:22px">${icon('check')}<h3>${st.bilanDone() ? 'Aucun risque d’après tes réponses' : 'Pas encore d’éléments'}</h3><p>${st.bilanDone() ? 'Cela ne garantit pas l’absence de risque : ShieldMe ne voit que ce que tu lui indiques.' : 'Fais ton bilan pour établir la liste.'}</p>${!st.bilanDone() && h`<a class="btn" style="margin-top:16px" href="#bilan">Faire mon bilan</a>`}</div>`}
${real.length > 0 && h`<h2>${pl(real.length, 'risque')} à traiter</h2><ul>${real.map(r => riskCard(r))}</ul>`}${todo.length > 0 && h`<h2>${pl(todo.length, 'réglage')} à vérifier</h2><ul>${todo.map(r => riskCard(r))}</ul>`}`;
  },

  historique: () => h`${back('accueil', 'Accueil')}<h1>Historique</h1><p class="lead">Dates et résultats seulement. Les textes, noms et photos analysés ne sont jamais enregistrés.</p><div style="height:20px"></div>
${S().log.length ? h`${chart()}<ul class="list" style="margin-top:12px">${S().log.map(logRow)}</ul><div class="btns"><button class="btn q" data-act="clearlog">${icon('trash')}Effacer l’historique</button></div>` : h`<div class="box empty">${icon('list')}<h3>Aucune vérification pour l’instant</h3><p>Commence par ton bilan ou une analyse de texte.</p></div>`}`,

  // ---------- Identité ----------
  identite() {
    const adv = st.risks().filter(r => ['public', 'lieu', 'habitudes'].includes(r.cat)).slice(0, 4), all = [...D.SEARCH, ...D.MANUAL], done = all.filter(x => S().find[x.id]).length;
    return h`<h1>Mon identité</h1><p class="lead">Vois ce que les autres peuvent trouver sur toi, puis réduis-le.</p>
<div class="list" style="margin-top:22px">${row('recherche', 'search', 'Vérification guidée', done ? `${done} étapes sur ${all.length} faites` : 'Cherche tes propres informations publiques, étape par étape')}${row('profils', 'user', 'Analyse de mes profils', 'Pseudo, bio, photo : repère les indices personnels')}${row('texte', 'text', 'Analyse d’un texte', 'Avant de publier ou d’envoyer un message')}${row('photo', 'photo', 'Contrôle d’une photo', 'Position GPS et données cachées')}</div>
<h2>Conseils pour toi</h2>${adv.length ? h`<ul>${adv.map(r => riskCard(r))}</ul>` : h`<div class="box empty">${icon('home')}<h3>${st.bilanDone() ? 'Rien à corriger ici d’après tes réponses' : 'Conseils disponibles après ton bilan'}</h3><p>${st.bilanDone() ? 'Une vérification guidée peut révéler des éléments que tu ignores.' : 'Ils dépendent de tes réponses.'}</p>${!st.bilanDone() && h`<a class="btn" style="margin-top:16px" href="#bilan">Faire mon bilan</a>`}</div>`}
${note('ShieldMe sert à protéger ta propre identité. Il ne propose aucune recherche sur d’autres personnes.')}`;
  },

  recherche() {
    const res = id => { const r = S().find[id]?.r; return h`<div class="seg" style="margin-top:12px"><button class="ok" aria-pressed="${yn(r === 'ok')}" data-act="find" data-id="${id}" data-v="ok">Rien de gênant</button><button class="ko" aria-pressed="${yn(r === 'found')}" data-act="find" data-id="${id}" data-v="found">J’ai trouvé</button></div>${r === 'found' && h`<p class="sm" style="margin-top:10px">${[...D.SEARCH, ...D.MANUAL].find(x => x.id === id).fix} <a href="#messages">Modèles de messages</a></p>`}`; };
    return h`${back('identite', 'Mon identité')}<h1>Vérification guidée</h1><p class="lead">Remplis ce que tu veux vérifier. Ces champs restent en mémoire et s’effacent à la fermeture.</p>
<div class="box" style="margin-top:20px">${fld('f.nom', 'Prénom et nom', { cap: 'words' })}<div class="two">${fld('f.ville', 'Ville', { cap: 'words' })}${fld('f.pseudo', 'Pseudo')}</div><div class="two">${fld('f.tel', 'Téléphone', { type: 'tel' })}${fld('f.mail', 'E-mail', { type: 'email' })}</div>
<div style="margin-top:12px">${tick('f.mine', 'Ces informations sont les miennes')}</div>
<p class="sm mut" style="margin:10px 0 8px">Moteur de recherche</p><div class="seg">${[['google', 'Google'], ['bing', 'Bing'], ['ddg', 'DuckDuckGo']].map(([v, t]) => h`<button aria-pressed="${yn(T.f.engine === v)}" data-act="put" data-p="f.engine" data-v="${v}">${t}</button>`)}</div></div>
${note('Ouvrir une recherche envoie son contenu au moteur choisi. Rien ne part tant que tu n’appuies pas.', 1)}
<h2>Recherches</h2>${D.SEARCH.map(s => h`<div class="box"><h3>${s.t}</h3><p class="mut sm">${s.look}</p><div class="btns"><a class="btn s" data-search="${s.id}" target="_blank" rel="noopener noreferrer">Ouvrir la recherche ${icon('ext')}</a></div><p class="mut sm" data-miss="${s.id}" style="margin-top:8px"></p>${res(s.id)}</div>`)}
<h2>À faire toi-même</h2>${D.MANUAL.map(m => h`<div class="box"><h3>${m.t}</h3><p class="mut sm">${m.how}</p>${m.link && ext(m.link[0], m.link[1])}${res(m.id)}</div>`)}
<div class="btns"><button class="btn g" data-act="findend">Enregistrer cette vérification</button></div>`;
  },

  profils() {
    const cross = crossProfiles(T.profs);
    const li = f => h`<li><span class="sev s${f.sev}">${SEV[f.sev]}</span><h3 style="overflow-wrap:anywhere;margin-top:3px">${f.label}</h3><p>${f.tip}</p></li>`;
    T.pf ||= { net: 'TikTok' };
    return h`${back('identite', 'Mon identité')}<h1>Analyse de mes profils</h1><p class="lead">Recopie ce qui est visible sur ton profil. ShieldMe ne se connecte à aucun réseau : il lit seulement ce que tu écris ici.</p>
${T.profs.length > 0 && h`${cross.length > 0 && h`<h2>Entre tes comptes</h2><ul class="list finds">${cross.map(li)}</ul>`}${T.profs.map((p, i) => h`<h2 style="overflow-wrap:anywhere">${p.net}${p.pseudo && ` · ${p.pseudo}`}</h2><ul class="list finds">${p.res.length ? p.res.map(li) : h`<li><span class="sev ok">Aucun indice repéré</span><p>D’après ce que tu as indiqué. Vérifie aussi tes anciennes publications.</p></li>`}</ul><button class="txt" data-act="profdel" data-i="${i}">${icon('trash')}Retirer ce profil</button>`)}`}
<h2>${T.profs.length ? 'Ajouter un autre profil' : 'Ton profil'}</h2><form class="box" data-form="profadd">${pick('pf.net', 'Réseau', ['TikTok', 'Snapchat', 'Instagram', 'Discord', 'YouTube', 'X', 'Autre'])}${fld('pf.pseudo', 'Pseudo')}${fld('pf.nom', 'Nom affiché', { cap: 'words' })}${fld('pf.bio', 'Bio', { area: 1, rows: 4 })}
<p class="fld"><span>Coche ce qui est vrai</span></p>${[['public', 'Le compte est public'], ['visage', 'Mon visage est sur la photo de profil'], ['uniforme', 'On reconnaît mon école, mon club ou mon entreprise'], ['lieu', 'On reconnaît mon domicile ou mon quartier'], ['lien', 'Il y a un lien vers mes autres comptes'], ['abonnes', 'Ma liste d’abonnements est visible']].map(([k, t]) => tick('pf.' + k, t))}
<button class="btn" style="margin-top:14px">Analyser ce profil</button></form>${note('Les profils analysés ne sont pas enregistrés. Seul le nombre d’éléments repérés va dans l’historique.')}`;
  },

  texte() {
    const r = T.scan;
    const mark = () => { const o = []; let i = 0; for (const x of r.hits) { o.push(r.text.slice(i, x.start), h`<mark class="s${x.rule.sev}">${x.text}</mark>`); i = x.end; } o.push(r.text.slice(i)); return o; };
    const groups = r ? [...new Set(r.hits.map(x => x.rule))].sort((a, b) => b.sev - a.sev) : [];
    return h`${back('identite', 'Mon identité')}<h1>Analyse d’un texte</h1><p class="lead">Colle une bio, un message ou une légende avant de publier.</p>
<form data-form="scan">${fld('f.text', 'Texte à vérifier', { area: 1, rows: 7, ph: 'Exemple : « J’ai 15 ans, je suis au lycée… »' })}<div class="btns f"><button class="btn">Analyser</button>${T.f.text && h`<button type="button" class="btn q" data-act="scanclear">Effacer</button>`}</div></form>
${r && h`<div class="verdict" role="status" id="res" tabindex="-1">${r.hits.length ? h`<b>${r.hits.length}</b><p>${r.hits.length > 1 ? 'éléments sensibles repérés' : 'élément sensible repéré'}. Relis avant de publier.</p>` : h`${icon('check')}<p>Rien repéré par les règles de ShieldMe. Relis quand même : un détail anodin peut suffire à une personne qui te connaît.</p>`}</div>
${r.hits.length > 0 && h`<h2>Ton texte</h2><div class="box out">${mark()}</div><div class="btns"><button class="btn q s" data-act="copyred">${icon('copy')}Copier la version masquée</button></div>
<h2>Ce qui pose problème</h2><ul class="list finds">${groups.map(g => h`<li><span class="sev s${g.sev}">${SEV[g.sev]}</span><h3 style="margin-top:3px">${g.label}</h3><p class="val">${[...new Set(r.hits.filter(x => x.rule === g).map(x => x.text))].join(' · ')}</p><p>${g.tip}</p></li>`)}</ul>`}`}
${note('Analyse faite sur ton téléphone par des règles fixes, sans intelligence artificielle. Elle peut oublier une information ou en signaler une à tort.')}`;
  },

  photo() {
    const p = T.photo;
    return h`${back('identite', 'Mon identité')}<h1>Contrôle d’une photo</h1><p class="lead">Une photo peut contenir le lieu, la date et le modèle de l’appareil.</p>
<label class="drop">${icon('photo')}Choisir une photo<input type="file" accept="image/*" data-in="photo" aria-label="Choisir une photo"></label>
${p && h`<div class="box" style="margin-top:16px" id="res" tabindex="-1"><span class="sev ${p.m.gps ? 's3' : p.m.readable ? 'ok' : 's2'}">${p.m.gps ? 'Position GPS présente' : p.m.readable ? 'Aucune position GPS dans ce fichier' : 'Format non analysé'}</span><h3 style="margin:6px 0 10px;overflow-wrap:anywhere">${p.file.name}</h3>
${p.m.readable ? h`<dl class="kv"><div><dt>Position</dt><dd>${p.m.gps ? `${p.m.gps.lat.toFixed(5)}, ${p.m.gps.lon.toFixed(5)}` : 'absente'}</dd></div><div><dt>Appareil</dt><dd>${p.m.device || 'non indiqué'}</dd></div><div><dt>Prise de vue</dt><dd>${p.m.date ? p.m.date.replace(/^(\d+):(\d+):(\d+)/, '$3/$2/$1') : 'non indiquée'}</dd></div><div><dt>Fichier</dt><dd>${p.m.format}, ${size(p.file.size)}</dd></div></dl>` : h`<p class="mut">Le format « ${p.m.format} » n’est pas lu par ShieldMe. Crée une copie nettoyée si tu veux la publier.</p>`}
<div class="btns"><button class="btn g" data-act="photoclean">Créer une copie sans ces données</button></div></div>`}
<h2>Ce que ce contrôle ne voit pas</h2><div class="list"><div class="row"><div><h3>Le contenu de l’image</h3><p>Relis toi-même : façade, nom de rue, plaque, uniforme, reflet, courrier, écran allumé.</p></div></div><div class="row"><div><h3>La position retirée par iOS</h3><p>Dans la fenêtre de choix, « Options » permet d’inclure ou non la position. Si elle est retirée, ce contrôle ne la trouvera pas alors que l’original la contient.</p></div></div></div>`;
  },

  // ---------- Fuites ----------
  fuites() {
    const L = S().leaks;
    return h`<h1>Fuites de données</h1><p class="lead">Les bases de fuites sont tenues par des services spécialisés. ShieldMe t’y conduit et garde le suivi.</p>
<div class="note w">${icon('key')}<span>Ces services demandent une adresse e-mail, jamais le mot de passe de ta boîte. ShieldMe ne te demandera aucun mot de passe de compte.</span></div>
<h2>1. Vérifie tes adresses</h2><div class="list">
<a class="row" href="https://haveibeenpwned.com/" target="_blank" rel="noopener noreferrer"><span class="ic">${icon('search')}</span><div><h3>Have I Been Pwned</h3><p>La base de référence. Gratuit, en anglais.</p></div>${icon('ext')}</a>
<a class="row" href="https://monitor.mozilla.org/" target="_blank" rel="noopener noreferrer"><span class="ic">${icon('search')}</span><div><h3>Mozilla Monitor</h3><p>Mêmes données, présentées simplement. Un compte Mozilla gratuit est nécessaire pour les alertes.</p></div>${icon('ext')}</a>
<a class="row" href="https://support.apple.com/fr-fr/guide/personal-safety/ipsec74bc4cf/web" target="_blank" rel="noopener noreferrer"><span class="ic">${icon('key')}</span><div><h3>Mots de passe compromis sur iPhone</h3><p>App Mots de passe › Sécurité. Vérification faite par Apple, sans rien recopier.</p></div>${icon('ext')}</a></div>
<h2>2. Note le résultat</h2><p class="mut sm" style="margin-bottom:12px">Donne un simple nom à chaque adresse (« perso », « jeux »). N’écris pas l’adresse elle-même.</p>
${L.map(l => h`<div class="box"><div style="display:flex;justify-content:space-between;gap:10px;align-items:center"><h3 style="overflow-wrap:anywhere">${l.name}</h3><button class="txt" data-act="leakdel" data-id="${l.id}" aria-label="Retirer ${l.name}">${icon('trash')}</button></div><p class="mut sm">${l.t ? `Vérifiée ${ago(l.t)}` : 'Pas encore vérifiée'}</p>
<div class="seg" style="margin-top:10px"><button class="ok" aria-pressed="${yn(l.hit === false)}" data-act="leakset" data-id="${l.id}" data-v="0">Aucune fuite</button><button class="ko" aria-pressed="${yn(l.hit === true)}" data-act="leakset" data-id="${l.id}" data-v="1">Fuite trouvée</button></div>
${l.hit && h`<p class="sm" style="margin:14px 0 8px;font-weight:600">Quelles données sont citées ?</p><div class="chips">${D.LEAK_DATA.map(([k, t]) => h`<button class="chip" aria-pressed="${yn(l.kinds.includes(k))}" data-act="leakkind" data-id="${l.id}" data-v="${k}">${t}</button>`)}</div>
${l.kinds.length > 0 && h`<ul style="margin-top:12px">${D.LEAK_DATA.filter(x => l.kinds.includes(x[0])).map(([k, , , fix]) => h`<li><button type="button" class="tick" role="checkbox" aria-checked="${yn(l.done.includes(k))}" data-act="leakdone" data-id="${l.id}" data-v="${k}"><span class="ck">${icon('check')}</span><span class="sm">${fix}</span></button></li>`)}</ul>`}`}</div>`)}
<form class="box" data-form="leakadd">${fld('f.leak', 'Ajouter une adresse à suivre', { ph: 'perso', max: 30 })}<button class="btn q" style="margin-top:12px">${icon('plus')}Ajouter</button></form>
<h2>3. Active les alertes gratuites</h2><div class="list"><a class="row" href="https://haveibeenpwned.com/NotifyMe" target="_blank" rel="noopener noreferrer"><span class="ic g">${icon('bell')}</span><div><h3>Alerte par e-mail</h3><p>Have I Been Pwned t’écrit si ton adresse apparaît dans une nouvelle fuite.</p></div>${icon('ext')}</a></div>
<form class="box" data-form="ics" style="margin-top:12px"><h3>Rappel dans ton calendrier</h3><p class="mut sm">ShieldMe ne peut pas t’envoyer de notification. Il crée un rappel que le Calendrier de l’iPhone gère seul.</p><div class="two">${pick('f.every', 'Tous les', [['1', '1 mois'], ['3', '3 mois'], ['6', '6 mois']])}${fld('f.hour', 'Heure', { type: 'time' })}</div><button class="btn q" style="margin-top:12px">${icon('bell')}Créer le rappel</button></form>
${note('Une vérification sans résultat ne prouve pas l’absence de fuite : seules les fuites connues et ajoutées à ces bases apparaissent.')}`;
  },

  // ---------- Réseaux ----------
  reseaux: () => h`<h1>Mes réseaux</h1><p class="lead">Les réglages à vérifier, du plus protecteur au moins important.</p><div style="height:20px"></div>
${Object.entries(D.NETS).map(([k, n]) => { const s = st.netScore(k), on = S().nets.includes(k); return h`<div class="box"><a href="#${k}" style="display:flex;justify-content:space-between;align-items:center;color:inherit;text-decoration:none;min-height:44px"><div><h2 style="margin:0">${n.name}</h2><p class="mut sm">${s.done} réglages vérifiés sur ${s.n}</p></div>${icon('next')}</a><div class="bar" style="--w:${s.pct}%;margin:12px 0 4px"><i></i></div><button type="button" class="tick" role="checkbox" aria-checked="${yn(on)}" data-act="use" data-k="${k}"><span class="ck">${icon('check')}</span><span>J’utilise ${n.name}</span></button></div>`; })}
${note('ShieldMe ne peut ni lire ni modifier les réglages de ces applications. Tu coches ce que tu as vérifié toi-même.')}`,

  net(k) {
    const n = D.NETS[k], s = st.netScore(k);
    return h`${back('reseaux', 'Mes réseaux')}<h1>${n.name}</h1><p class="lead">${n.intro}</p><div class="bar" style="--w:${s.pct}%"><i></i></div><p class="mut sm">${s.done} réglages vérifiés sur ${s.n}</p>
<div class="btns f"><button class="btn" data-act="guide" data-k="${k}">${s.done === s.n ? 'Refaire le guide' : 'Démarrer le guide pas à pas'}</button></div>
<h2>Réglages à vérifier</h2><ul class="list">${n.items.map(i => { const id = `${k}.${i.id}`, v = S().set[id]; return h`<li class="item ${v || ''}"><button role="checkbox" aria-checked="${v === 'ok' ? 'true' : v === 'na' ? 'mixed' : 'false'}" aria-label="${i.t}" data-act="chk" data-id="${id}"><span class="ck">${icon('check')}</span></button><details data-k="${id}"><summary>${i.t}${v === 'na' && ' (pas chez moi)'}</summary><div class="in">${path(i.p)}<p>${i.y}</p><button class="txt" data-act="na" data-id="${id}">${v === 'na' ? 'Remettre dans la liste' : 'Ce réglage n’existe pas chez moi'}</button></div></details></li>`; })}</ul>
<div class="btns"><button class="btn q" data-act="netlog" data-k="${k}">Enregistrer cette vérification</button></div>
<h2>Signaler un contenu</h2><div class="box"><p>${n.report}</p></div><h2>Pages officielles</h2><div class="list">${n.links.map(([t, u]) => h`<a class="row" href="${u}" target="_blank" rel="noopener noreferrer"><div><h3>${t}</h3></div>${icon('ext')}</a>`)}</div>
${note('Les noms et l’emplacement des réglages changent selon la version de l’application et ton âge. En cas de doute, utilise la recherche dans ses paramètres.')}`;
  },

  guide() {
    if (!T.g) { location.replace('#reseaux'); return ''; }
    const { k, i } = T.g, n = D.NETS[k], x = n.items[i], v = S().set[`${k}.${x.id}`];
    return h`${back(k, n.name)}<div class="bar" role="progressbar" aria-label="Avancement du guide" aria-valuemin="0" aria-valuemax="${n.items.length}" aria-valuenow="${i}" style="--w:${100 * i / n.items.length}%"><i></i></div><div class="step"><p class="mut sm">Étape ${i + 1} sur ${n.items.length}${v === 'ok' && ' · déjà vérifié'}</p><h1>${x.t}</h1>${path(x.p)}<p class="mut">${x.y}</p></div>
<button class="btn g" data-act="gstep" data-v="ok">C’est fait</button><div class="btns f"><button class="btn q" data-act="gstep" data-v="">Plus tard</button><button class="btn q" data-act="gstep" data-v="na">Pas chez moi</button></div>${i > 0 && h`<button class="txt" data-act="gback">${icon('back')}Étape précédente</button>`}
${note(`Passe dans ${n.name}, fais le réglage, puis reviens ici : ta progression est gardée.`)}`;
  },

  // ---------- Coffre ----------
  async coffre() {
    freeUrls();
    let has;
    try { has = await V.exists(); } catch { return h`<h1>Coffre-fort</h1><div class="box empty" style="margin-top:20px">${icon('vault')}<h3>Stockage indisponible</h3><p>Safari refuse le stockage local dans cette fenêtre. Quitte la navigation privée ou installe ShieldMe sur l’écran d’accueil.</p></div>`; }
    const door = h`<div class="door"><svg viewBox="0 0 170 170" aria-hidden="true"><rect x="5" y="5" width="160" height="160" rx="34" fill="#1f5bff"/><rect x="18" y="18" width="134" height="134" rx="24" fill="#0b2f94"/><circle cx="85" cy="85" r="52" fill="#050709"/><circle cx="85" cy="85" r="52" fill="none" stroke="#8ab6ff" stroke-width="3"/><g class="w" stroke="#2ee59d" stroke-width="8" stroke-linecap="round"><path d="M85 51v68M51 85h68"/><circle cx="85" cy="85" r="15" fill="#050709"/></g><path d="M5 52h-4v18h4M5 100h-4v18h4" fill="#8ab6ff"/></svg></div>`;
    if (!has) return h`<h1>Coffre-fort de preuves</h1><p class="lead">Range captures, dates et pseudos dans un espace chiffré, gardé sur ce téléphone.</p>${door}
<form class="box" data-form="vcreate"><h2 style="margin:0">Choisis une phrase secrète</h2><p class="mut sm" style="margin-top:6px">Elle sert uniquement à chiffrer ce coffre. N’utilise pas le mot de passe d’un de tes comptes.</p><input class="vh" type="text" autocomplete="username" value="Coffre ShieldMe" tabindex="-1" aria-hidden="true" readonly>
${pwd('p1', 'Phrase secrète', 'new-password', 'Au moins 12 caractères. Plusieurs mots au hasard font très bien l’affaire.')}<button type="button" class="txt" data-act="genpass">Proposer une phrase</button>${pwd('p2', 'Répète la phrase', 'new-password')}
<div style="margin-top:12px">${tick('f.nolost', 'J’ai compris : si je perds cette phrase, personne ne pourra ouvrir le coffre')}</div><p class="err" id="verr" role="alert"></p><button class="btn g">Créer le coffre</button></form>
<div class="btns"><button class="btn q" data-act="restore">Restaurer une sauvegarde</button></div>${warnStore()}`;
    if (!V.isOpen()) return h`<h1>Coffre-fort de preuves</h1><p class="lead">Verrouillé. Rien n’est lisible sans ta phrase secrète.</p>${door}
<form class="box" data-form="vopen"><input class="vh" type="text" autocomplete="username" value="Coffre ShieldMe" tabindex="-1" aria-hidden="true" readonly>${pwd('p1', 'Phrase secrète', 'current-password')}<p class="err" id="verr" role="alert"></p><button class="btn g">Ouvrir le coffre</button></form><button class="txt" data-act="forgot">Phrase oubliée ?</button>`;
    if (T.v.m === 'edit') return evForm();
    const all = await V.list();
    if (T.v.m === 'show') { const e = all.find(x => x.id === T.v.id); if (e) return evShow(e); T.v = { m: 'list' }; }
    const nf = all.reduce((a, e) => a + e.files.length, 0);
    return h`<h1>Coffre-fort</h1><p class="lead">${pl(all.length, 'preuve')}, ${pl(nf, 'pièce jointe', 'pièces jointes')}. Se verrouille après 5 minutes sans activité.</p>
<div class="btns f"><button class="btn g" data-act="evnew">${icon('plus')}Nouvelle preuve</button><button class="btn q" data-act="vlock">${icon('vault')}Verrouiller</button></div>
${all.length > 3 && h`<label class="fld"><span class="vh">Chercher</span><input id="vq" data-b="vq.q" data-live="vfilter" type="search" placeholder="Pseudo, plateforme, mot…" value="${T.vq.q}"></label>`}
<ul class="list" id="vlist" style="margin-top:18px">${vrows(all)}</ul>
${!all.length && h`<div class="box empty">${icon('file')}<h3>Aucune preuve enregistrée</h3><p>Ajoute une capture où l’on voit le pseudo, la date et l’adresse du contenu.</p></div>`}
<h2>Exporter et sauvegarder</h2><div class="list"><button class="row" data-act="vzip"><span class="ic">${icon('file')}</span><div><h3>Dossier pour la police ou le 3018</h3><p>Archive ZIP lisible : rapport, captures d’origine, empreintes. Non chiffrée.</p></div>${icon('next')}</button><button class="row" data-act="vbackup"><span class="ic g">${icon('save')}</span><div><h3>Sauvegarde chiffrée</h3><p>Pour restaurer le coffre sur un autre appareil</p></div>${icon('next')}</button><button class="row" data-act="restore"><span class="ic">${icon('back')}</span><div><h3>Importer une sauvegarde</h3><p>Ajoute son contenu à ce coffre</p></div>${icon('next')}</button><button class="row" data-act="vpass"><span class="ic">${icon('key')}</span><div><h3>Changer la phrase secrète</h3><p>Les anciennes sauvegardes gardent l’ancienne phrase</p></div>${icon('next')}</button></div>
${warnStore()}${note('Les empreintes SHA-256 montrent qu’un fichier n’a pas changé depuis son import. Elles n’ont pas la valeur d’un constat de commissaire de justice.')}`;
  },

  // ---------- Urgence ----------
  sos() {
    const n = D.SOS_STEPS.filter(s => S().sos[s.id]).length;
    return h`<section class="band alert"><h1>Menace de doxxing</h1><p class="lead">Tu n’y es pour rien, et tu n’es pas seul. Commence par ta sécurité.</p>
<div class="calls"><a href="tel:17"><b>17</b>Danger immédiat, police</a><a href="sms:114"><b>114</b>Par SMS, si tu ne peux pas parler</a><a href="tel:3018"><b>3018</b>Aide aux victimes, 9 h à 23 h</a><a href="tel:112"><b>112</b>Urgences, partout en Europe</a></div></section>
<h2>Procédure, étape par étape</h2><p class="mut sm" style="margin-bottom:12px">${n ? `${n} étapes faites sur ${D.SOS_STEPS.length}${S().sosStart ? `, commencé ${ago(S().sosStart)}` : ''}.` : 'Suis l’ordre : les preuves avant les signalements.'}</p>
<ol class="list steps">${D.SOS_STEPS.map(s => h`<li class="${S().sos[s.id] ? 'done' : ''}"><button role="checkbox" aria-checked="${yn(!!S().sos[s.id])}" aria-label="${s.t}" data-act="sos" data-id="${s.id}" style="min-height:44px;margin-top:-8px"><span class="ck">${icon('check')}</span></button><div><h3>${s.t}</h3><p>${s.d}</p>${s.go && h`<a class="txt" href="#${s.go[0]}">${s.go[1]} ${icon('next')}</a>`}</div></li>`)}</ol>
${n > 0 && h`<div class="btns"><button class="btn q" data-act="sosreset">Recommencer la procédure</button></div>`}
<h2>Accès directs</h2><div class="list">${row('signaler', 'flag', 'Liens de signalement', 'Plateformes, PHAROS, moteurs de recherche', 'r')}${row('messages', 'mail', 'Modèles de messages', 'Suppression, déréférencement, plainte')}${row('contacts', 'phone', 'Numéros d’aide', '3018, police, France Victimes, 3114')}${row('coffre', 'vault', 'Coffre-fort de preuves', 'Ajouter une capture maintenant', 'g')}</div>
${note('ShieldMe n’alerte personne à ta place et ne surveille rien en direct. En cas de danger, appelle.', 1)}`;
  },
  signaler: () => h`${back('sos', 'Urgence')}<h1>Liens de signalement</h1><p class="lead">Garde une capture de chaque contenu avant de le signaler.</p>${D.REPORTS.map(g => h`<h2>${g.h}</h2><div class="list">${g.l.map(([t, s, u]) => h`<a class="row" href="${u}" target="_blank" rel="noopener noreferrer"><div><h3>${t}</h3><p>${s}</p></div>${icon('ext')}</a>`)}</div>`)}
${note('Ces liens ouvrent des sites officiels qui ont leurs propres règles de confidentialité. Vérifie l’adresse affichée avant de remplir un formulaire.')}`,
  contacts: () => h`${back('sos', 'Urgence')}<h1>Numéros d’aide</h1><p class="lead">Tous ces numéros sont gratuits en France.</p><div class="list" style="margin-top:20px">${D.CONTACTS.map(c => h`<div class="tel"><a class="num" href="${c.sms ? 'sms' : 'tel'}:${c.n.replace(/ /g, '')}">${c.n}</a><span class="tag">${c.tag}</span><h3 style="grid-column:1/-1">${c.t}</h3><p>${c.d}</p><div class="btns"><a class="btn s ${c.main ? 'g' : ''}" href="${c.sms ? 'sms' : 'tel'}:${c.n.replace(/ /g, '')}">${icon(c.sms ? 'mail' : 'phone')}${c.sms ? 'Écrire un SMS' : 'Appeler'}</a><button class="btn q s" data-act="copynum" data-v="${c.n}">Copier</button>${c.url && ext('Site', c.url, 'btn q s')}</div></div>`)}</div>
${IN_CLAUDE && note('Dans cette version, le bouton d’appel peut être bloqué. Dans ce cas, copie le numéro et compose-le dans l’app Téléphone.', 1)}`,

  messages() {
    if (!T.tpl) return h`${back('sos', 'Urgence')}<h1>Modèles de messages</h1><p class="lead">Choisis le destinataire. Tu relis et tu envoies toi-même.</p><div class="list" style="margin-top:20px">${D.TEMPLATES.map(t => h`<button class="row" data-act="tpl" data-v="${t.id}"><span class="ic">${icon(t.id === 'faits' ? 'file' : 'mail')}</span><div><h3>${t.t}</h3><p>${t.s}</p></div>${icon('next')}</button>`)}</div>`;
    const t = D.TEMPLATES.find(x => x.id === T.tpl);
    T.m ||= { kinds: [] };
    return h`<button class="back" data-act="tpl" data-v="">${icon('back')}Modèles</button><h1>${t.t}</h1><p class="lead">${t.s}. Ces champs ne sont pas enregistrés.</p>
<div class="box" style="margin-top:18px">${fld('m.url', 'Lien du contenu', { type: 'url', ph: 'https://' })}${fld('m.auteur', 'Pseudo de l’auteur')}<div class="two">${fld('m.date', 'Constaté le', { type: 'date' })}${fld('m.nom', 'Ton nom ou pseudo', { cap: 'words' })}</div>${fld('m.mail', 'E-mail de contact', { type: 'email', hint: 'Utilise une adresse qui ne révèle pas d’information nouvelle.' })}
<p class="fld"><span>Informations concernées</span></p><div class="chips">${D.INFO_KINDS.map(k => h`<button class="chip" aria-pressed="${yn(T.m.kinds.includes(k))}" data-act="kind" data-v="${k}">${k}</button>`)}</div><div style="margin-top:12px">${tick('m.minor', 'J’ai moins de 18 ans')}</div></div>
<h2>Message</h2><div class="box msg" id="msg">${t.body(T.m)}</div><div class="btns f"><button class="btn g" data-act="copymsg">${icon('copy')}Copier</button>${!['moteur', 'faits'].includes(t.id) && h`<a class="btn q" id="mailto">${icon('mail')}Ouvrir dans Mail</a>`}</div>
<p class="note">${icon('info')}<span>Complète les passages entre crochets. Ce modèle aide à rédiger ; il ne remplace pas l’avis d’un avocat ou du 3018.</span></p>`;
  },

  // ---------- Limites ----------
  limites() {
    const li = (t, d) => h`<div class="row"><div><h3>${t}</h3><p>${d}</p></div></div>`;
    return h`${back('accueil', 'Accueil')}<h1>Confidentialité et limites</h1><p class="lead">Ce que ShieldMe garde, et ce qu’il ne peut pas faire.</p>
<h2>Installer sur l’iPhone</h2>${IN_CLAUDE ? h`<div class="box"><p>Tu utilises la version hébergée dans Claude. Elle fonctionne entièrement, mais elle ne peut pas s’installer comme une app ni marcher hors ligne. Pour cela, il faut la version PWA fournie avec le code, publiée sur une adresse web à toi.</p></div>` : INSTALLED ? h`<div class="box"><p>ShieldMe est installé sur cet appareil et fonctionne hors ligne.</p></div>` : h`<ol class="list"><li class="row"><div><h3>1. Ouvre cette page dans Safari</h3></div></li><li class="row"><div><h3>2. Touche Partager</h3><p>Avec l’affichage compact, il se trouve derrière le bouton •••</p></div></li><li class="row"><div><h3>3. Choisis « Sur l’écran d’accueil »</h3><p>Laisse « Ouvrir comme app web » activé</p></div></li><li class="row"><div><h3>4. Crée ton coffre depuis l’icône</h3><p>L’app installée et l’onglet Safari ont chacun leur propre stockage</p></div></li></ol>`}
<h2>Tes données</h2><div class="list">${li('Aucun serveur, aucun traceur', 'Pas de compte, de publicité, de statistiques ni de police téléchargée ailleurs. L’app n’envoie rien ; seuls les liens que tu ouvres te font quitter ShieldMe.')}${li('Réponses, cases et historique', 'Gardés sur cet appareil, sans nom ni texte. Ils ne sont pas chiffrés.')}${li('Coffre-fort', 'Chiffré avec AES-GCM 256 bits. La clé vient de ta phrase secrète (PBKDF2, 600 000 itérations) et n’est jamais enregistrée en clair.')}${li('Textes, profils, noms et photos analysés', 'Gardés en mémoire le temps de l’analyse, puis oubliés.')}</div>
<h2>Limites d’iOS</h2><div class="list">${li('Pas de détection en temps réel', 'Aucune app web ne peut surveiller Internet ou tes applications en arrière-plan. ShieldMe ne prétend jamais détecter un doxxing en direct.')}${li('Pas d’accès aux autres apps', 'iOS isole chaque application. ShieldMe ne voit ni tes messages, ni tes réglages TikTok, ni tes photos, sauf le fichier que tu choisis.')}${li('Stockage effaçable', 'Safari peut effacer les données d’un site après 7 jours d’utilisation sans visite de ce site. Une app ajoutée à l’écran d’accueil y échappe en pratique, mais seule une sauvegarde exportée est sûre.')}${li('Pas de Face ID', 'Le coffre s’ouvre avec ta phrase secrète. Ton gestionnaire de mots de passe peut la remplir après Face ID.')}${li('Aperçu des apps ouvertes', 'ShieldMe masque son contenu quand tu le quittes, mais iOS peut parfois garder l’image précédente. Verrouille le coffre avant.')}</div>
<h2>Ce qui demanderait un serveur ou une API</h2><div class="list">${li('Vérifier une fuite dans ShieldMe', 'L’API de Have I Been Pwned est payante pour les adresses e-mail et sa clé ne doit pas être placée dans une app web. ShieldMe ouvre donc le site officiel.')}${li('Recevoir des notifications', 'Il faudrait un serveur d’envoi. Le rappel dans le Calendrier et l’alerte par e-mail le remplacent gratuitement.')}${li('Analyser un profil automatiquement', 'Il faudrait l’accord et l’API de chaque réseau. Tu recopies toi-même ce qui est visible.')}${li('Synchroniser plusieurs appareils', 'Utilise la sauvegarde chiffrée pour passer d’un appareil à l’autre.')}</div>
<h2>Gérer mes données</h2><div class="list">${row('coffre', 'save', 'Sauvegarder ou restaurer', 'Depuis le coffre-fort')}<button class="row" data-act="wipe"><span class="ic r">${icon('trash')}</span><div><h3>Tout effacer</h3><p>Réponses, historique et coffre-fort, sans retour possible</p></div></button></div>
<p class="mut sm" style="margin-top:22px">ShieldMe ${D.VERSION}. Numéros, liens et textes de loi relevés en décembre 2026 : ils peuvent changer.</p>`;
  },
};

// ---------- Coffre : écrans ----------
const pwd = (n, label, ac, hint) => h`<label class="fld pw"><span>${label}</span><input id="${n}" type="password" autocomplete="${ac}" autocapitalize="off" autocorrect="off" spellcheck="false"><button type="button" data-act="eye" data-v="${n}">Afficher</button></label>${hint && h`<p class="mut sm" style="margin-top:5px">${hint}</p>`}`;
const warnStore = () => note(IN_CLAUDE ? 'Dans cette version, tes preuves dépendent du stockage de la page Claude, que Safari peut effacer. Exporte une sauvegarde chiffrée après chaque ajout important.' : INSTALLED ? 'Tes preuves n’existent que sur cet appareil. Exporte une sauvegarde chiffrée après chaque ajout important.' : 'Safari peut effacer ce stockage après 7 jours sans visite. Installe ShieldMe sur l’écran d’accueil et exporte des sauvegardes.', 1);
const whenTxt = e => (e.when ? stamp(e.when) : `ajoutée le ${stamp(e.created)}`);
const vmatch = e => { const q = T.vq.q.trim().toLowerCase(); return !q || [e.title, e.type, e.net, e.pseudos, e.desc, e.url].join(' ').toLowerCase().includes(q); };
const vrows = all => { const r = all.filter(vmatch); return r.length ? r.map(e => h`<li><button class="row" data-act="evshow" data-id="${e.id}"><span class="ic ${e.type === 'Menace' || e.type === 'Doxxing' ? 'r' : ''}">${icon(e.files.length ? 'photo' : 'file')}</span><div><h3 style="overflow-wrap:anywhere">${e.title || e.type}</h3><p style="overflow-wrap:anywhere">${[e.type, e.net, e.pseudos].filter(Boolean).join(' · ')}<br>${whenTxt(e)}</p></div>${icon('next')}</button></li>`) : all.length ? h`<li class="row mut">Aucun résultat</li>` : ''; };
const isImg = f => /^image\/(png|jpe?g|webp|gif|heic|heif)$/.test(f.type);
const link = u => { try { return /^https?:$/.test(new URL(u).protocol); } catch { return false; } };

function evForm() {
  const e = T.ev;
  return h`<button class="back" data-act="evcancel">${icon('back')}Coffre-fort</button><h1>${e.id ? 'Modifier la preuve' : 'Nouvelle preuve'}</h1>
<form class="box" data-form="evsave" style="margin-top:18px"><label class="drop" style="margin-top:0">${icon('photo')}Ajouter des captures<input type="file" accept="image/*,application/pdf,video/*,audio/*" multiple data-in="ev" aria-label="Ajouter des captures"></label>
${(e.files.length > 0 || T.evFiles.length > 0) && h`<div class="thumbs">${e.files.map(f => h`<div>${isImg(f) ? h`<img data-file="${f.id}" data-type="${f.type}" alt="${f.name}">` : f.name}<button type="button" class="x" data-act="evrm" data-id="${f.id}" aria-label="Retirer ${f.name}">${icon('close')}</button></div>`)}${T.evFiles.map((f, i) => h`<div>${isImg(f) ? h`<img src="${url(f)}" alt="${f.name}">` : f.name}<button type="button" class="x" data-act="evrmnew" data-i="${i}" aria-label="Retirer ${f.name}">${icon('close')}</button></div>`)}</div>`}
${fld('ev.title', 'Titre', { cap: 'sentences', ph: 'Menace en commentaire', max: 120 })}<div class="two">${pick('ev.type', 'Type', D.EV_TYPES)}${pick('ev.net', 'Où', D.EV_NETS)}</div>${fld('ev.pseudos', 'Pseudos concernés', { hint: 'Sépare-les par des virgules.' })}${fld('ev.when', 'Date et heure des faits', { type: 'datetime-local', hint: 'Laisse vide si tu ne la connais pas : la date d’ajout sera affichée.' })}${fld('ev.url', 'Adresse du contenu', { type: 'url', ph: 'https://' })}${fld('ev.desc', 'Ce qui s’est passé', { area: 1, rows: 5 })}
<p class="err" id="verr" role="alert"></p><button class="btn g">Enregistrer dans le coffre</button></form>`;
}
const evShow = e => h`<button class="back" data-act="evcancel">${icon('back')}Coffre-fort</button><h1 style="overflow-wrap:anywhere">${e.title || e.type}</h1><p class="lead">${[e.type, e.net].join(' · ')}</p>
${e.files.length > 0 && h`<div class="thumbs" style="margin-top:18px">${e.files.map(f => h`<button data-act="evfile" data-id="${f.id}" aria-label="Ouvrir ${f.name}">${isImg(f) ? h`<img data-file="${f.id}" data-type="${f.type}" alt="${f.name}">` : h`${icon('file')}${f.name}`}</button>`)}</div>`}
<div class="box" style="margin-top:16px"><dl class="kv">${[['Date des faits', e.when && stamp(e.when)], ['Pseudos', e.pseudos], ['Adresse', e.url && (link(e.url) ? h`<a href="${e.url}" target="_blank" rel="noopener noreferrer">${e.url}</a>` : e.url)], ['Description', e.desc], ['Ajoutée au coffre', stamp(e.created)], e.updated - e.created > 2000 && ['Modifiée', stamp(e.updated)]].filter(x => x && x[1]).map(([t, d]) => h`<div><dt>${t}</dt><dd>${d}</dd></div>`)}</dl>
${e.files.length > 0 && h`<details class="more" data-k="hash"><summary>Empreintes des fichiers</summary>${e.files.map(f => h`<p class="sm" style="overflow-wrap:anywhere;margin-top:6px"><b>${f.name}</b> (${size(f.size)})</p><p class="hash">${f.sha256}</p>`)}</details>`}</div>
<div class="btns f"><button class="btn" data-act="evedit" data-id="${e.id}">${icon('edit')}Modifier</button><button class="btn q" data-act="vzip" data-id="${e.id}">${icon('save')}Exporter</button><button class="btn q" data-act="evdel" data-id="${e.id}">${icon('trash')}Supprimer</button></div>`;

const url = b => { const u = URL.createObjectURL(b); T.urls.push(u); return u; };
const freeUrls = () => { T.urls.forEach(u => URL.revokeObjectURL(u)); T.urls = []; };
async function thumbs() {
  for (const i of document.querySelectorAll('img[data-file]')) {
    try { i.src = url(new Blob([await V.file(i.dataset.file)], { type: i.dataset.type })); } catch { i.alt = 'Pièce illisible'; }
  }
}
const findEv = async id => (await V.list()).find(e => e.id === id);
const verr = m => { const e = $('#verr'); if (e) e.textContent = m; };

function report(list, names) {
  const kv = (k, v) => (v ? `<tr><th>${k}</th><td>${esc(v).replace(/\n/g, '<br>')}</td></tr>` : '');
  return `<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Dossier de preuves</title><style>body{font:15px/1.5 -apple-system,Arial,sans-serif;max-width:800px;margin:24px auto;padding:0 16px;color:#111}table{border-collapse:collapse;width:100%}th{text-align:left;width:150px;vertical-align:top}td,th{padding:6px 8px;border-bottom:1px solid #ddd;overflow-wrap:anywhere}img{max-width:100%;max-height:900px;border:1px solid #ccc;margin:10px 0}section{margin:32px 0;break-inside:avoid-page}code{font-size:12px;overflow-wrap:anywhere}</style><h1>Dossier de preuves</h1><p>Exporté le ${esc(stamp(Date.now()))}. ${list.length} élément(s).</p><p>Les descriptions sont déclaratives. L’empreinte SHA-256 de chaque fichier a été calculée à son import et permet de vérifier qu’il n’a pas été modifié depuis.</p>${list.map((e, i) => `<section><h2>${i + 1}. ${esc(e.title || e.type)}</h2><table>${kv('Type', e.type)}${kv('Plateforme', e.net)}${kv('Date des faits', e.when && stamp(e.when))}${kv('Pseudos', e.pseudos)}${kv('Adresse', e.url)}${kv('Description', e.desc)}${kv('Ajoutée le', stamp(e.created))}${kv('Modifiée le', e.updated - e.created > 2000 && stamp(e.updated))}</table>${e.files.map(f => `<p><b>${esc(f.name)}</b><br><code>SHA-256 ${f.sha256}</code></p>${isImg(f) ? `<img src="${esc(encodeURI(names.get(f.id)))}" alt="">` : `<p>Fichier : ${esc(names.get(f.id))}</p>`}`).join('')}</section>`).join('')}</html>`;
}

// ---------- Actions ----------
const go = to => { if (location.hash === '#' + to) render(true); else location.hash = to; };
const acts = {
  ...fileActs,
  close: d => closeModal(d.v),
  flip: (d, b) => { const v = !get(d.p); set(d.p, v); b.setAttribute('aria-checked', v); sync(); }, // sans nouveau rendu, pour garder les champs déjà remplis
  put: d => { set(d.p, d.v); render(); },
  async fix(d) { const r = st.risks().find(x => x.key === d.k); st.fixRisk(d.k); st.log('risque', `Corrigé : ${r.title.replace(/ \?$/, '')}`); toast('Marqué comme corrigé'); render(); },

  redo() { T.qi = 0; },
  ans(d) { S().a[D.QUESTIONS[T.qi].id] = d.v; st.save(); T.qi++; render(true); },
  qback() { T.qi = Math.max(0, T.qi - 1); render(true); },
  qend() { S().bilan = Date.now(); st.log('bilan', 'Bilan de confidentialité'); T.qi = null; go('accueil'); },
  use(d) { const n = S().nets, i = n.indexOf(d.k); i < 0 ? n.push(d.k) : n.splice(i, 1); st.save(); render(); },
  async clearlog() { if (await confirmBox('Effacer l’historique ?', 'La courbe et la liste des vérifications seront supprimées. Tes réponses et ton coffre ne changent pas.', 'Effacer')) { S().log = []; st.save(); render(); } },

  find(d) { const c = S().find[d.id]; if (c?.r === d.v) delete S().find[d.id]; else S().find[d.id] = { r: d.v, t: Date.now() }; st.save(); render(); },
  findend() { const v = Object.values(S().find); if (!v.length) return toast('Indique d’abord un résultat'); st.log('recherche', `Vérification guidée : ${pl(v.filter(x => x.r === 'found').length, 'point')} à traiter`); toast('Vérification enregistrée'); go('identite'); },
  profadd() { const p = { ...T.pf }; if (!p.pseudo?.trim() && !p.nom?.trim() && !p.bio?.trim()) return toast('Remplis au moins un champ'); p.res = checkProfile(p); T.profs.push(p); T.pf = { net: 'TikTok' }; st.log('profils', `Profil ${p.net} : ${pl(p.res.length, 'élément repéré', 'éléments repérés')}`); render(true); },
  profdel(d) { T.profs.splice(+d.i, 1); render(); },
  scan() { const text = T.f.text || ''; if (!text.trim()) return toast('Colle d’abord un texte'); T.scan = { text, hits: scan(text) }; st.log('texte', `Analyse de texte : ${pl(T.scan.hits.length, 'élément repéré', 'éléments repérés')}`); render().then(() => $('#res')?.scrollIntoView({ block: 'start', behavior: 'smooth' })); },
  scanclear() { T.f.text = ''; T.scan = null; render(); },
  copyred: () => copy(redact(T.scan.text, T.scan.hits), 'Version masquée copiée'),
  async photoclean(d, b) {
    b.disabled = true; b.textContent = 'Création en cours…';
    const { file } = T.photo, u = URL.createObjectURL(file);
    try {
      const im = new Image(); im.src = u; await im.decode();
      const k = Math.min(1, Math.sqrt(16e6 / (im.naturalWidth * im.naturalHeight))), c = document.createElement('canvas');
      c.width = Math.round(im.naturalWidth * k); c.height = Math.round(im.naturalHeight * k); c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
      const png = file.type === 'image/png', blob = await new Promise(r => c.toBlob(r, png ? 'image/png' : 'image/jpeg', 0.93));
      if (!blob) throw new Error();
      const m = readPhoto(await blob.arrayBuffer());
      if (m.gps || m.device) throw new Error();
      offerFile(`photo-nettoyee.${png ? 'png' : 'jpg'}`, blob, `Copie redessinée, sans position, appareil ni date${k < 1 ? '. Image réduite à 16 mégapixels' : ''}. L’original n’est pas modifié.`);
    } catch { toast('Cette image ne peut pas être convertie ici'); }
    URL.revokeObjectURL(u); render();
  },

  leakadd() { const name = (T.f.leak || '').trim(); if (!name) return toast('Donne un nom à cette adresse'); if (name.includes('@')) return toast('Écris un simple nom, pas l’adresse'); S().leaks.push({ id: V.uid(), name, t: 0, hit: null, kinds: [], done: [] }); T.f.leak = ''; st.save(); render(); },
  async leakdel(d) { const l = S().leaks.find(x => x.id === d.id); if (await confirmBox(`Retirer « ${l.name} » ?`, 'Le suivi de cette adresse sera supprimé.', 'Retirer')) { S().leaks = S().leaks.filter(x => x !== l); st.save(); render(); } },
  leakset(d) { const l = S().leaks.find(x => x.id === d.id); l.hit = d.v === '1'; l.t = Date.now(); if (!l.hit) { l.kinds = []; l.done = []; } S().a.fuite6 = 'oui'; st.log('fuites', `Fuites, « ${l.name} » : ${l.hit ? 'fuite trouvée' : 'aucune fuite connue'}`); render(); },
  leakkind(d) { const l = S().leaks.find(x => x.id === d.id), i = l.kinds.indexOf(d.v); if (i < 0) l.kinds.push(d.v); else { l.kinds.splice(i, 1); l.done = l.done.filter(x => x !== d.v); } st.save(); render(); },
  leakdone(d) { const l = S().leaks.find(x => x.id === d.id), i = l.done.indexOf(d.v); i < 0 ? l.done.push(d.v) : l.done.splice(i, 1); st.save(); render(); },
  ics() {
    const t = new Date(); t.setDate(t.getDate() + 1);
    const [hh, mm] = (T.f.hour || '18:00').split(':'), z = iso(t).replace(/-/g, ''), utc = new Date().toISOString().replace(/[-:]|\.\d+/g, '');
    const L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//ShieldMe//FR', 'BEGIN:VEVENT', `UID:${V.uid()}@shieldme`, `DTSTAMP:${utc}`, `DTSTART:${z}T${hh}${mm}00`, 'DURATION:PT15M', `RRULE:FREQ=MONTHLY;INTERVAL=${T.f.every}`, 'SUMMARY:Contrôle ShieldMe', 'DESCRIPTION:Vérifier mes adresses et mes réglages.', 'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:Contrôle ShieldMe', 'TRIGGER:PT0M', 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR', ''];
    offerFile('rappel-shieldme.ics', new Blob([L.join('\r\n')], { type: 'text/calendar' }), `Premier rappel demain à ${hh} h ${mm}, puis ${T.f.every === '1' ? 'tous les mois' : `tous les ${T.f.every} mois`}. Ouvre le fichier et touche « Ajouter ». S’il s’enregistre dans Fichiers, ouvre-le depuis là.`);
  },

  chk(d) { const s = S().set; if (s[d.id] === 'ok') delete s[d.id]; else s[d.id] = 'ok'; adopt(d.id); render(); },
  na(d) { const s = S().set; if (s[d.id] === 'na') delete s[d.id]; else s[d.id] = 'na'; st.save(); render(); },
  netlog(d) { const s = st.netScore(d.k); st.log('reseaux', `${D.NETS[d.k].name} : ${s.done} réglages vérifiés sur ${s.n}`); toast('Vérification enregistrée'); },
  guide(d) { const i = D.NETS[d.k].items.findIndex(x => !S().set[`${d.k}.${x.id}`]); T.g = { k: d.k, i: Math.max(0, i) }; go('guide'); },
  gstep(d) {
    const { k, i } = T.g, n = D.NETS[k], id = `${k}.${n.items[i].id}`;
    if (d.v) S().set[id] = d.v; adopt(id);
    if (++T.g.i < n.items.length) return render(true);
    T.g = null; acts.netlog({ k }); go(k);
  },
  gback() { T.g.i--; render(true); },

  sos(d) { const s = S().sos; if (!Object.keys(s).length) { S().sosStart = Date.now(); st.log('sos', 'Procédure d’urgence commencée'); } if (s[d.id]) delete s[d.id]; else s[d.id] = Date.now(); st.save(); render(); },
  async sosreset() { if (await confirmBox('Recommencer la procédure ?', 'Les étapes cochées seront remises à zéro. Ton coffre ne change pas.', 'Recommencer')) { S().sos = {}; S().sosStart = 0; st.save(); render(); } },
  copynum: d => copy(d.v, 'Numéro copié'),
  tpl(d) { T.tpl = d.v || null; render(true); },
  kind(d) { const k = T.m.kinds, i = k.indexOf(d.v); i < 0 ? k.push(d.v) : k.splice(i, 1); render(); },
  copymsg: () => copy($('#msg').textContent, 'Message copié'),

  eye(d, b) { const i = $('#' + d.v), on = i.type === 'password'; i.type = on ? 'text' : 'password'; b.textContent = on ? 'Masquer' : 'Afficher'; },
  genpass() { const r = crypto.getRandomValues(new Uint8Array(7)), p = [...r].map(x => D.WORDS[x & 127]).join('-'); for (const q of ['#p1', '#p2']) { const i = $(q); if (i) { i.value = p; i.type = 'text'; } } document.querySelectorAll('[data-act=eye]').forEach(b => { b.textContent = 'Masquer'; }); toast('Note cette phrase sur papier avant de continuer'); },
  async vcreate(d, f) {
    const p = $('#p1').value;
    if (p.length < 12) return verr('Au moins 12 caractères.');
    if (new Set(p).size < 6) return verr('Cette phrase est trop répétitive.');
    if (p !== $('#p2').value) return verr('Les deux phrases sont différentes.');
    if (!T.f.nolost) return verr('Coche la case pour confirmer.');
    await busy(f, 'Création…', () => V.create(p)); navigator.storage?.persist?.().catch(() => {});
    st.log('coffre', 'Coffre-fort créé'); T.v = { m: 'list' }; render(true);
  },
  async vopen(d, f) { const p = $('#p1').value; if (!p) return verr('Écris ta phrase secrète.'); await busy(f, 'Ouverture…', () => V.unlock(p)); $('.door .w')?.setAttribute('style', 'transform:rotate(135deg)'); setTimeout(() => render(true), 380); },
  vlock() { lockNow(true); toast('Coffre verrouillé'); },
  async forgot() { if (await confirmBox('Phrase oubliée', 'Personne ne peut la retrouver, pas même ShieldMe. Tu peux seulement effacer ce coffre, puis en créer un nouveau ou restaurer une sauvegarde dont tu connais la phrase.', 'Effacer le coffre') && await confirmBox('Effacer définitivement les preuves ?', 'Toutes les captures et notes de ce coffre seront perdues.', 'Oui, effacer')) { await V.destroy(); T.v = { m: 'list' }; T.ev = null; T.evFiles = []; render(true); } },
  evnew() { T.ev = { title: '', type: 'Menace', net: 'TikTok', pseudos: '', when: '', url: '', desc: '', files: [] }; T.evFiles = []; T.v = { m: 'edit' }; render(true); },
  async evedit(d) { const e = await findEv(d.id); T.ev = { ...e, files: [...e.files] }; T.evFiles = []; T.v = { m: 'edit', id: e.id }; render(true); },
  async evcancel() {
    if (T.v.m === 'edit' && (T.evFiles.length || T.dirty) && !await confirmBox('Quitter sans enregistrer ?', 'Ce que tu viens d’ajouter sera perdu.', 'Quitter')) return;
    const id = T.v.m === 'edit' && T.v.id; T.v = id ? { m: 'show', id } : { m: 'list' }; T.ev = null; T.evFiles = []; T.dirty = false; render(true);
  },
  evshow(d) { T.v = { m: 'show', id: d.id }; render(true); },
  evrm(d) { T.ev.files = T.ev.files.filter(f => f.id !== d.id); T.dirty = true; render(); },
  evrmnew(d) { T.evFiles.splice(+d.i, 1); render(); },
  async evsave(d, f) {
    const e = T.ev;
    if (!e.title.trim() && !e.desc.trim() && !e.url.trim() && !e.pseudos.trim() && !e.files.length && !T.evFiles.length) return verr('Ajoute une capture ou remplis au moins un champ.');
    const neu = !e.id, r = await busy(f, 'Chiffrement…', () => V.save(e, T.evFiles));
    if (neu) st.log('coffre', 'Preuve ajoutée au coffre');
    T.ev = null; T.evFiles = []; T.dirty = false; T.v = { m: 'show', id: r.id }; toast('Enregistré et chiffré'); render(true);
  },
  async evdel(d) { const e = await findEv(d.id); if (await confirmBox('Supprimer cette preuve ?', 'Les captures et les notes seront effacées de cet appareil. Exporte-les avant si tu comptes porter plainte.', 'Supprimer')) { await V.remove(e); T.v = { m: 'list' }; toast('Preuve supprimée'); render(true); } },
  async evfile(d) {
    const f = (await findEv(T.v.id)).files.find(x => x.id === d.id), b = new Blob([await V.file(f.id)], { type: f.type });
    T.pt = { f, b };
    modal(h`<div class="btns" style="margin:0;justify-content:space-between"><button class="btn q s" data-act="close">${icon('close')}Fermer</button><button class="btn q s" data-act="evorig">${icon('save')}Exporter</button></div>${isImg(f) ? h`<img src="${url(b)}" alt="${f.name}">` : h`<div class="empty">${icon('file')}<h3>${f.name}</h3><p>Exporte ce fichier pour l’ouvrir.</p></div>`}`, 'full');
  },
  evorig() { const { f, b } = T.pt; offerFile(f.name, b, 'Copie identique à l’original importé, non chiffrée.'); },

  async vzip(d, b) {
    const list = d.id ? [await findEv(d.id)] : (await V.list()).slice().reverse();
    if (!list.length) return toast('Le coffre est vide');
    b.disabled = true;
    try {
      const names = new Map(), out = []; let n = 0;
      for (const e of list) for (const f of e.files) names.set(f.id, `pieces/${String(++n).padStart(3, '0')}-${f.name.normalize('NFC').replace(/[^\p{L}\p{N}._-]+/gu, '_').slice(-60)}`);
      out.push(['rapport.html', report(list, names)]);
      out.push(['empreintes-sha256.txt', list.flatMap(e => e.files.map(f => `${f.sha256}  ${names.get(f.id)}`)).join('\n') + '\n']);
      for (const e of list) for (const f of e.files) out.push([names.get(f.id), await V.file(f.id)]);
      const z = V.zip(out);
      st.log('coffre', `Dossier exporté : ${pl(list.length, 'preuve')}`);
      offerFile(`dossier-preuves-${iso()}.zip`, z, 'Attention : ce dossier n’est pas chiffré. Remets-le seulement à la police, au 3018, à un avocat ou à une personne de confiance.');
    } finally { b.disabled = false; }
  },
  async vbackup(d, b) { b.disabled = true; try { const x = await V.backup(S()); st.log('coffre', 'Sauvegarde chiffrée créée'); offerFile(`shieldme-sauvegarde-${iso()}.json`, x, 'Chiffrée avec ta phrase secrète actuelle. Range-la dans Fichiers ou iCloud Drive.'); } finally { b.disabled = false; } },
  restore: () => { T.bk = null; modal(h`<h2>Restaurer une sauvegarde</h2><form data-form="dorestore"><label class="drop">${icon('file')}<span id="bkname">Choisir le fichier .json</span><input type="file" accept=".json,application/json" data-in="bk" aria-label="Choisir la sauvegarde"></label>${pwd('bp', 'Phrase secrète de cette sauvegarde', 'off')}<p class="err" id="verr" role="alert"></p><div class="btns f"><button type="button" class="btn q" data-act="close">Annuler</button><button class="btn g">Restaurer</button></div></form>`); },
  async dorestore(d, f) {
    if (!T.bk) return verr('Choisis d’abord le fichier.');
    const text = await T.bk.text(), p = $('#bp').value;
    const r = await busy(f, 'Restauration…', () => V.restore(text, p));
    if (r.state && !S().bilan) st.replaceState(r.state);
    st.log('coffre', `Sauvegarde restaurée : ${pl(r.count, 'preuve')}`); T.bk = null; T.v = { m: 'list' }; closeModal(); toast(r.count ? `${pl(r.count, 'preuve')} restaurée${r.count > 1 ? 's' : ''}` : 'Rien de nouveau dans cette sauvegarde'); render(true);
  },
  vpass: () => { modal(h`<h2>Changer la phrase secrète</h2><form data-form="dopass">${pwd('o1', 'Phrase actuelle', 'current-password')}${pwd('n1', 'Nouvelle phrase', 'new-password', 'Au moins 12 caractères.')}${pwd('n2', 'Répète la nouvelle phrase', 'new-password')}<p class="err" id="verr" role="alert"></p><div class="btns f"><button type="button" class="btn q" data-act="close">Annuler</button><button class="btn g">Changer</button></div></form>`); },
  async dopass(d, f) { const n = $('#n1').value; if (n.length < 12 || new Set(n).size < 6) return verr('Nouvelle phrase trop courte ou trop répétitive.'); if (n !== $('#n2').value) return verr('Les deux nouvelles phrases sont différentes.'); await busy(f, 'Changement…', () => V.changePass($('#o1').value, n)); closeModal(); toast('Phrase secrète changée'); },

  async wipe() { if (await confirmBox('Tout effacer ?', 'Tes réponses, ton historique et ton coffre-fort de preuves seront supprimés de cet appareil. Exporte une sauvegarde avant si tu en as besoin.', 'Continuer') && await confirmBox('Dernière confirmation', 'Cette action est définitive.', 'Tout effacer')) { await V.destroy().catch(() => {}); st.wipe(); location.hash = 'accueil'; location.reload(); } },
};
const adopt = id => { const k = id.split('.')[0]; if (!S().nets.includes(k)) S().nets.push(k); st.save(); };
async function busy(f, label, fn) {
  const b = f.querySelector('.btn.g'), old = b.innerHTML; b.disabled = true; b.textContent = label; verr('');
  try { return await fn(); } catch (e) { verr(e.name === 'QuotaExceededError' ? 'Plus assez de place sur l’appareil.' : e.message || 'Échec.'); throw SILENT; } finally { b.disabled = false; b.innerHTML = old; }
}
const SILENT = { silent: true };
const run = (n, ...a) => Promise.resolve().then(() => acts[n]?.(...a)).catch(e => { if (e !== SILENT) { console.error(e); toast(e?.message || 'Une erreur est survenue'); } });

// ---------- Champs ----------
const ENG = { google: 'https://www.google.com/search?q=', bing: 'https://www.bing.com/search?q=', ddg: 'https://duckduckgo.com/?q=' };
const LBL = { nom: 'ton prénom et nom', ville: 'ta ville', pseudo: 'ton pseudo', tel: 'ton numéro', mail: 'ton e-mail' };
function sync() {
  for (const a of document.querySelectorAll('[data-search]')) {
    const s = D.SEARCH.find(x => x.id === a.dataset.search), miss = s.need.filter(k => !(T.f[k] || '').trim()), ok = !miss.length && T.f.mine;
    if (ok) { a.href = ENG[T.f.engine] + encodeURIComponent(s.q(Object.fromEntries(s.need.map(k => [k, T.f[k].trim()])))); a.removeAttribute('aria-disabled'); } else { a.removeAttribute('href'); a.setAttribute('aria-disabled', 'true'); }
    $(`[data-miss="${s.id}"]`).textContent = ok ? '' : miss.length ? `Indique ${miss.map(k => LBL[k]).join(' et ')} pour activer cette recherche.` : 'Confirme que ces informations sont les tiennes.';
  }
  if (T.tpl && $('#msg')) {
    const t = D.TEMPLATES.find(x => x.id === T.tpl), b = t.body(T.m); $('#msg').textContent = b;
    const m = $('#mailto'); if (m) m.href = `mailto:?subject=${encodeURIComponent(t.subject)}&body=${encodeURIComponent(b.replace(/\n/g, '\r\n'))}`;
  }
}
document.addEventListener('input', e => {
  const t = e.target; if (!t.dataset?.b) return;
  set(t.dataset.b, t.value); if (t.dataset.b.startsWith('ev.')) T.dirty = true;
  sync();
  if (t.dataset.live === 'vfilter') V.list().then(a => { const l = $('#vlist'); if (l) l.innerHTML = str(vrows(a)); }).catch(() => {});
});
document.addEventListener('change', async e => {
  const t = e.target, k = t.dataset?.in; if (!k || !t.files.length) return;
  const files = [...t.files];
  if (k === 'photo') { const f = files[0]; T.photo = { file: f, m: readPhoto(await f.arrayBuffer()) }; st.log('photo', `Photo contrôlée : ${T.photo.m.gps ? 'position GPS présente' : T.photo.m.readable ? 'pas de position' : 'format non analysé'}`); render(); }
  if (k === 'ev') { const big = files.filter(f => f.size > 60e6); T.evFiles.push(...files.filter(f => f.size <= 60e6)); if (big.length) toast('Fichier de plus de 60 Mo ignoré'); render(); }
  if (k === 'bk') { T.bk = files[0]; $('#bkname').textContent = files[0].name; }
});
document.addEventListener('submit', e => { e.preventDefault(); const f = e.target; if (f.dataset.form && !f.querySelector('.btn.g:disabled')) run(f.dataset.form, f.dataset, f); });
document.addEventListener('click', e => { const b = e.target.closest?.('[data-act]'); if (b && !b.disabled) run(b.dataset.act, b.dataset, b); });
document.addEventListener('pointerdown', e => {
  const c = e.target.closest?.('.chart'); if (!c) return;
  const pts = S().log.filter(x => x.score !== null).slice(0, 24).reverse(), cs = [...c.querySelectorAll('circle')];
  const near = cs.reduce((a, x) => { const r = x.getBoundingClientRect(), dx = Math.abs(r.left + r.width / 2 - e.clientX); return dx < a[0] ? [dx, x] : a; }, [1e9])[1];
  cs.forEach(x => x.classList.toggle('on', x === near)); const p = pts[near.dataset.i]; c.parentElement.querySelector('#ctip').textContent = `${p.score} sur 100, ${stamp(p.t)}. ${p.s}`;
});

// ---------- Navigation ----------
const TABS = [['accueil', 'home', 'Accueil'], ['identite', 'user', 'Identité'], ['fuites', 'leak', 'Fuites'], ['reseaux', 'net', 'Réseaux'], ['coffre', 'vault', 'Coffre'], ['sos', 'sos', 'SOS']];
const UNDER = { bilan: 'accueil', risques: 'accueil', historique: 'accueil', limites: 'accueil', recherche: 'identite', profils: 'identite', texte: 'identite', photo: 'identite', guide: 'reseaux', signaler: 'sos', messages: 'sos', contacts: 'sos' };
$('#tabs').innerHTML = str(TABS.map(([k, i, t]) => h`<a href="#${k}" class="${k}">${icon(i)}<span>${t}</span></a>`));
const view = $('#view');
let seq = 0;
const route = () => { const r = location.hash.slice(1); return D.NETS[r] || (views[r] && r !== 'net') ? r : 'accueil'; };
async function render(enter) {
  const my = ++seq, r = route(), net = D.NETS[r];
  const body = str(await (net ? views.net(r) : views[r]()));
  if (my !== seq) return;
  const act = document.activeElement, key = view.contains(act) ? act.id ? '#' + act.id : act.dataset.act && JSON.stringify(act.dataset) : null;
  const open = new Set([...view.querySelectorAll('details[open][data-k]')].map(d => d.dataset.k));
  view.innerHTML = body; typo(view);
  view.querySelectorAll('details[data-k]').forEach(d => { if (!enter && open.has(d.dataset.k)) d.open = true; });
  view.classList.remove('enter');
  const tab = net ? 'reseaux' : UNDER[r] || r;
  document.querySelectorAll('#tabs a').forEach(a => (a.className === tab ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')));
  document.body.dataset.top = r === 'accueil' ? 'blue' : r === 'sos' ? 'red' : '';
  sync();
  if (r === 'coffre' && V.isOpen()) thumbs();
  if (enter) { scrollTo(0, 0); void view.offsetWidth; view.classList.add('enter'); view.focus({ preventScroll: true }); } else if (key) (key[0] === '#' ? $(key) : [...view.querySelectorAll('[data-act]')].find(x => JSON.stringify(x.dataset) === key))?.focus({ preventScroll: true });
}
let prev = '';
addEventListener('hashchange', () => { const r = route(); if (prev === 'messages' && r !== 'messages') T.tpl = null; if (prev === 'bilan' && r !== 'bilan') T.qi = null; prev = r; if (r === 'coffre' && T.v.m === 'show') T.v = { m: 'list' }; closeModal(); render(true); });

// ---------- Verrouillage ----------
let last = Date.now(), hiddenAt = 0;
const lockNow = drop => { V.lock(); freeUrls(); T.pt = null; if (drop) { T.v = { m: 'list' }; T.ev = null; T.evFiles = []; T.dirty = false; } closeModal(); if (route() === 'coffre') render(true); };
for (const n of ['pointerdown', 'keydown', 'input']) addEventListener(n, () => { last = Date.now(); }, { passive: true });
setInterval(() => { if (V.isOpen() && Date.now() - last > 3e5) lockNow(); }, 15e3);
document.addEventListener('visibilitychange', () => {
  const off = document.visibilityState === 'hidden'; document.body.classList.toggle('hide', off);
  if (off) hiddenAt = Date.now(); else if (V.isOpen() && Date.now() - hiddenAt > (T.v.m === 'edit' ? 3e5 : 6e4)) lockNow();
});

// ---------- Démarrage ----------
st.load(); prev = route(); render(true);
if (!IN_CLAUDE && 'serviceWorker' in navigator && isSecureContext) {
  const had = !!navigator.serviceWorker.controller;
  navigator.serviceWorker.register('sw.js').catch(() => {});
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (had) toast('Mise à jour prête : ferme puis rouvre ShieldMe'); });
}
