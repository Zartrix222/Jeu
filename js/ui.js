// Outils d'affichage : gabarits échappés, icônes, fenêtres, copie et export de fichiers.

const R = Symbol('html');
const MAP = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
export const esc = s => String(s).replace(/[&<>"']/g, c => MAP[c]);
const out = v => (v == null || v === false || v === true ? '' : Array.isArray(v) ? v.map(out).join('') : v[R] !== undefined ? v[R] : esc(v));
// Toute valeur insérée est échappée, sauf si elle vient elle-même de h``.
export const h = (s, ...v) => ({ [R]: s.reduce((a, x, i) => a + x + (i < v.length ? out(v[i]) : ''), '') });
export const str = x => out(x);
export const $ = (q, el = document) => el.querySelector(q);

const P = {
  home: 'M12 3 4 6v5.5c0 4.7 3.2 7.8 8 9.5 4.8-1.7 8-4.8 8-9.5V6z', user: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4.5 20.5c.8-3.6 3.7-5.5 7.5-5.5s6.7 1.9 7.5 5.5',
  leak: 'M12 3.5c3.2 3.7 5.5 6.7 5.5 9.8a5.5 5.5 0 0 1-11 0c0-3.1 2.3-6.1 5.5-9.8zM12 10v3.5M12 16.3v.1', net: 'M7 14.5a2.7 2.7 0 1 0 0-5.4 2.7 2.7 0 0 0 0 5.4zM17 8.2a2.7 2.7 0 1 0 0-5.4 2.7 2.7 0 0 0 0 5.4zM17 21a2.7 2.7 0 1 0 0-5.4A2.7 2.7 0 0 0 17 21zM9.4 10.5l5.2-3.2M9.4 13.2l5.2 3.5',
  vault: 'M6.5 10.5h11a1.5 1.5 0 0 1 1.5 1.5v7a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 5 19v-7a1.5 1.5 0 0 1 1.5-1.5zM8 10.5V7.5a4 4 0 0 1 8 0v3M12 14.5v2', sos: 'M12 3.5 21 19.5H3zM12 10v4M12 16.7v.1',
  next: 'm9 5 7 7-7 7', back: 'm15 5-7 7 7 7', check: 'm5 12.5 4.5 4.5L19 7.5', copy: 'M9 9h10v11H9zM15 9V4H5v11h4', ext: 'M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5',
  trash: 'M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13M10.5 11v5.5M13.5 11v5.5', plus: 'M12 5v14M5 12h14', search: 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM16 16l4.5 4.5', photo: 'M4 6h16v13H4zM4 16l5-5 4.5 4.5 2.5-2.5 4 4M15.5 9.5v.1',
  text: 'M5 6h14M5 11h14M5 16h8', bell: 'M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 1.5h-15zM10 20.5h4', phone: 'M6 3.5h3.2l1.6 4.3-2 1.6a12 12 0 0 0 5.8 5.8l1.6-2 4.3 1.6V18a2.5 2.5 0 0 1-2.5 2.5C10.6 20.5 3.5 13.4 3.5 6A2.5 2.5 0 0 1 6 3.5z',
  info: 'M12 20.5a8.5 8.5 0 1 0 0-17 8.5 8.5 0 0 0 0 17zM12 11v5M12 8v.1', file: 'M7 3.5h7l4 4V20.5H7zM14 3.5v4h4', flag: 'M6 21V4M6 5c4-2.5 7 2 12 0v8.5c-5 2-8-2.5-12 0', mail: 'M4 6h16v12.5H4zM4 7l8 6.5L20 7', save: 'M12 4v11M7.5 11l4.5 4.5L16.5 11M5 20h14', close: 'M6 6l12 12M18 6 6 18', edit: 'M5 19l1-4L16.5 4.5l3 3L9 18z', key: 'M8 16.5a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM12 12.5h8.5M17.5 12.5v3', list: 'M9 6h11M9 12h11M9 18h11M4.5 6v.1M4.5 12v.1M4.5 18v.1',
};
export const icon = n => h`<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${P[n]}"/></svg>`;
export const ext = (label, url, cls = 'txt') => h`<a class="${cls}" href="${url}" target="_blank" rel="noopener noreferrer">${label} ${icon('ext')}</a>`;

// Espaces insécables avant « ? ! : ; » et dans les guillemets, sans toucher aux textes de l'utilisateur.
export function typo(root) {
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) if (/[«»?!:;]/.test(n.data) && !n.parentElement.closest('textarea,dd,.out,.msg,.val')) n.data = n.data.replace(/« /g, '«\u00a0').replace(/ ([»?!:;])/g, '\u00a0$1');
}

let tt;
export function toast(m) { const t = $('#toast'); t.textContent = m; t.className = 'on'; clearTimeout(tt); tt = setTimeout(() => { t.className = ''; }, 2800); }

// ---------- Fenêtres ----------
const dlg = $('#dlg');
let done = null;
export function modal(content, cls = '') {
  if (dlg.open) { const d = done; done = null; dlg.close(); d?.(''); }
  dlg.className = cls; dlg.returnValue = ''; dlg.innerHTML = str(content); typo(dlg);
  dlg.showModal();
  return new Promise(r => { done = r; });
}
export const closeModal = v => dlg.open && dlg.close(v || '');
// L'événement « close » est différé : s'il arrive après la réouverture d'une fenêtre, il est ignoré.
dlg.addEventListener('close', () => { if (dlg.open) return; const d = done; done = null; dlg.innerHTML = ''; d?.(dlg.returnValue); });
dlg.addEventListener('click', e => { if (e.target === dlg && !dlg.classList.contains('full')) closeModal(); });
export const confirmBox = async (title, body, ok, cls = 'r') => (await modal(h`<h2>${title}</h2><p class="mut">${body}</p><div class="btns f"><button class="btn q" data-act="close">Annuler</button><button class="btn ${cls}" data-act="close" data-v="ok">${ok}</button></div>`)) === 'ok';

// ---------- Copie ----------
export async function copy(text, msg = 'Copié') {
  try { await navigator.clipboard.writeText(text); toast(msg); return; } catch { /* repli ci-dessous */ }
  const t = document.createElement('textarea'); t.value = text; t.readOnly = true; t.style.cssText = 'position:fixed;top:0;opacity:0';
  (dlg.open ? dlg : document.body).append(t); t.select(); t.setSelectionRange(0, text.length);
  let ok = false; try { ok = document.execCommand('copy'); } catch { /* refusé */ }
  t.remove(); toast(ok ? msg : 'Copie refusée : appuie longuement sur le texte pour le copier.');
}

// ---------- Export de fichiers ----------
export const IN_CLAUDE = !!window.claude || (() => { try { return self !== top; } catch { return true; } })();
let dl; // undefined : en attente ; null : indisponible
if (IN_CLAUDE) (async () => { try { dl = await window.claude?.use?.('downloads') ?? null; } catch { dl = null; } })();
export const size = n => (n < 1e3 ? `${n} o` : n < 1e6 ? `${Math.round(n / 1e3)} Ko` : `${(n / 1e6).toLocaleString('fr-FR', { maximumFractionDigits: 1 })} Mo`);

let cur = null;
// Deux temps : le fichier est prêt, puis un appui l'enregistre. Safari exige ce second appui.
export function offerFile(name, blob, note) {
  cur = new File([blob], name, { type: blob.type });
  const share = !IN_CLAUDE && navigator.canShare?.({ files: [cur] });
  return modal(h`<h2>Fichier prêt</h2><p style="overflow-wrap:anywhere"><b>${name}</b> <span class="mut">(${size(blob.size)})</span></p><p class="mut" style="margin-top:8px">${note}</p>
<div class="btns f">${share && h`<button class="btn" data-act="fshare">Enregistrer ou partager</button>`}${!share && h`<button class="btn" data-act="fsave">Enregistrer</button>`}<button class="btn q" data-act="close">Fermer</button></div>
${share && h`<button class="txt" data-act="fsave">Télécharger directement</button>`}<p class="err" id="ferr" role="alert"></p>`);
}
const ferr = m => { const e = $('#ferr'); if (e) e.textContent = m; };
export const fileActs = {
  async fshare() {
    try { await navigator.share({ files: [cur] }); closeModal(); toast('Fichier transmis à iOS'); }
    catch (e) { if (e.name !== 'AbortError') ferr('Le partage a échoué. Essaie « Télécharger directement ».'); }
  },
  async fsave() {
    if (!IN_CLAUDE) {
      const a = document.createElement('a'), u = URL.createObjectURL(cur);
      a.href = u; a.download = cur.name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000);
      closeModal(); return toast('Téléchargement lancé');
    }
    if (dl === undefined) return ferr('Encore un instant, puis réessaie.');
    if (!dl) return ferr('Cette vue ne permet pas d’enregistrer un fichier. Ouvre ShieldMe dans l’app Claude ou utilise la version à installer.');
    try { await dl.save({ filename: cur.name, data: cur }); closeModal(); toast('Fichier enregistré'); }
    catch (e) { ferr(e?.code === 'declined' ? 'Enregistrement annulé.' : e?.code === 'rate_limited' ? 'Une demande est déjà ouverte. Attends un peu, puis réessaie.' : 'Enregistrement impossible dans cette vue.'); }
  },
};
