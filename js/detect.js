// Détection locale d'informations sensibles. Règles écrites à la main, sans réseau ni IA.
// Une règle peut manquer une information ou en signaler une à tort : l'interface le dit.

const digits = s => s.replace(/\D/g, '');

export function luhn(s) {
  const n = digits(s);
  let sum = 0;
  for (let i = 0; i < n.length; i++) {
    let x = +n[n.length - 1 - i];
    if (i % 2) { x *= 2; if (x > 9) x -= 9; }
    sum += x;
  }
  return n.length > 0 && sum % 10 === 0;
}

const mod97 = s => { let r = 0; for (const c of s) r = (r * 10 + +c) % 97; return r; };

export function ibanOk(s) {
  const c = s.replace(/\s/g, '').toUpperCase();
  if (!/^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$/.test(c)) return false;
  return mod97((c.slice(4) + c.slice(0, 4)).replace(/[A-Z]/g, x => x.charCodeAt(0) - 55)) === 1;
}

export function nirOk(s) {
  const c = s.replace(/\s/g, '').toUpperCase();
  if (!/^[1278]\d{4}(\d{2}|2A|2B)\d{8}$/.test(c)) return false;
  const body = c.slice(0, 13).replace('2A', '19').replace('2B', '18');
  return 97 - mod97(body) === +c.slice(13);
}

const LINK = "(?:(?:de la|de l['’]|de|du|des|la|le|les|d['’]|l['’]|et)\\s?)*";
const NAME = `${LINK}[\\p{L}\\d'’-]+(?:\\s${LINK}\\p{Lu}[\\p{L}'’-]+){0,4}`;
const PROPER = `${LINK}\\p{Lu}[\\p{L}'’-]+(?:\\s${LINK}\\p{Lu}[\\p{L}'’-]+){0,4}`;
const MONTH = 'janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|septembre|octobre|novembre|décembre|decembre';
const ci = w => w.replace(/^(\p{L})/u, c => `[${c.toLowerCase()}${c.toUpperCase()}]`);
const STREET = ['rue', 'avenue', 'av\\.?', 'boulevard', 'bd\\.?', 'chemin', 'allée', 'allee', 'place', 'impasse', 'route', 'quai', 'cours', 'square', 'résidence', 'residence', 'lotissement', 'passage', 'sentier', 'voie', 'hameau'].map(ci).join('|');
const SCHOOL = ['collège', 'college', 'lycée', 'lycee', 'école', 'ecole', 'université', 'universite', 'fac', 'internat', 'campus'].map(ci).join('|') + '|CFA|IUT';

// sev : 3 = élevé, 2 = moyen, 1 = faible. g : groupe capturé à surligner.
export const RULES = [
  { id: 'mdp', sev: 3, label: 'Mot de passe ou code', tip: 'Ne partage jamais un mot de passe. S’il est réel, change-le maintenant.',
    re: /(?:mot de passe|mdp|password|code (?:pin|secret|de carte|du portail|d['’]entr[ée]e))\s*(?:est|c['’]est|:|=)\s*(\S+)/giu, g: 1 },
  { id: 'carte', sev: 3, label: 'Numéro de carte bancaire', tip: 'Retire-le. S’il a déjà été publié, fais opposition auprès de ta banque.',
    re: /(?<![\d+])\d(?:[ -]?\d){12,18}(?!\d)/gu, ok: s => /^[3-6]/.test(s) && luhn(s) },
  { id: 'iban', sev: 3, label: 'IBAN', tip: 'Un IBAN permet des prélèvements frauduleux. Ne l’envoie qu’à un destinataire vérifié.',
    re: /(?<![A-Z0-9])[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,3})?(?![A-Z0-9])/gu, ok: ibanOk },
  { id: 'nir', sev: 3, label: 'Numéro de sécurité sociale', tip: 'Il révèle ton sexe, ton mois et ton lieu de naissance. Ne le publie jamais.',
    re: /(?<!\d)[1278] ?\d{2} ?\d{2} ?(?:\d{2}|2[ABab]) ?\d{3} ?\d{3} ?\d{2}(?!\d)/gu, ok: nirOk },
  { id: 'tel', sev: 3, label: 'Numéro de téléphone', tip: 'Donne ton numéro en message privé, jamais dans un espace public.',
    re: /(?<![\d+])(?:(?:\+|00)33[\s.-]?(?:\(0\)[\s.-]?)?|0)[1-9](?:[\s.-]?\d{2}){4}(?!\d)/gu },
  { id: 'telint', sev: 3, label: 'Numéro de téléphone étranger', tip: 'Donne ton numéro en message privé, jamais dans un espace public.',
    re: /(?<!\d)\+(?!33)\d{1,3}(?:[\s.-]?\d{2,4}){3,5}(?!\d)/gu },
  { id: 'adresse', sev: 3, label: 'Adresse postale', tip: 'Retire la rue et le numéro. La région suffit presque toujours.',
    re: new RegExp(`(?<![\\p{L}\\d])\\d{1,4}\\s?(?:bis|ter|quater)?,?\\s+(?:${STREET})\\s+${NAME}`, 'gu') },
  { id: 'gps', sev: 3, label: 'Coordonnées GPS', tip: 'Elles désignent un point précis. Supprime-les.',
    re: /(?<![\d.])-?\d{1,2}\.\d{4,}\s*[,;]\s*-?\d{1,3}\.\d{4,}(?!\d)/gu, ok: s => { const [a, b] = s.split(/[,;]/).map(Number); return Math.abs(a) <= 90 && Math.abs(b) <= 180; } },
  { id: 'carte-lien', sev: 3, label: 'Lien vers un lieu sur une carte', tip: 'Ce lien ouvre un emplacement exact. Retire-le.',
    re: /https?:\/\/(?:maps\.app\.goo\.gl|goo\.gl\/maps|(?:www\.)?google\.[a-z.]{2,6}\/maps|maps\.google\.[a-z.]{2,6}|maps\.apple(?:\.com)?)\S*/giu },
  { id: 'ecole', sev: 3, label: 'Établissement scolaire', tip: 'Il indique où te trouver à heures fixes. Écris « mon lycée », sans le nom.',
    re: new RegExp(`(?<!\\p{L})(?:${SCHOOL})\\s+${PROPER}`, 'gu') },
  { id: 'seul', sev: 3, label: 'Tu dis être seul', tip: 'Ne l’écris jamais en public ni à un inconnu.',
    re: /(?<!\p{L})(?:(?:toute? )?seule?s? (?:à|a) la maison|(?:toute? )?seule?s? chez moi|mes parents (?:sont|ne sont|sont pas|rentrent)[^.\n!?]{0,40})/giu },
  { id: 'email', sev: 2, label: 'Adresse e-mail', tip: 'Utilise une adresse dédiée ou « Masquer mon adresse e-mail » d’Apple.',
    re: /[\p{L}\d._%+-]+@[\p{L}\d-]+(?:\.[\p{L}\d-]+)*\.\p{L}{2,}/gu },
  { id: 'ville', sev: 2, label: 'Code postal et ville', tip: 'Garde seulement la région, ou rien.',
    re: /(?<!\d)(?:0[1-9]|[1-8]\d|9[0-8])\d{3},?\s+\p{Lu}[\p{L}'’-]+(?:[ -]\p{Lu}[\p{L}'’-]+){0,3}/gu },
  { id: 'habite', sev: 2, label: 'Lieu de vie', tip: 'Une ville combinée à un prénom et un âge suffit parfois à te retrouver.',
    re: /(?<!\p{L})j['’]?\s?(?:habite|vis)\s+(?:à côté de|près de|pres de|à|a|au|aux|en|dans|vers|sur)\s+(?:la |le |les |l['’])?[\p{L}\d'’-]+(?:\s\p{Lu}[\p{L}'’-]+)*/gu },
  { id: 'naissance', sev: 2, label: 'Date de naissance', tip: 'Elle sert à vérifier une identité. Donne au maximum le jour, sans l’année.',
    re: new RegExp(`(?:n[ée]e?|naissance|anniv(?:ersaire)?)[^\\n\\d]{0,20}(\\d{1,2}(?:er)?[\\s/.-](?:\\d{1,2}|${MONTH})(?:[\\s/.-]\\d{2,4})?)`, 'giu'), g: 1 },
  { id: 'date', sev: 1, label: 'Date complète', tip: 'Vérifie que ce n’est pas une date de naissance ou un rendez-vous.',
    re: new RegExp(`(?<!\\d)\\d{1,2}(?:er)?(?:[/.-]\\d{1,2}[/.-]|\\s(?:${MONTH})\\s)(?:19|20)\\d{2}(?!\\d)`, 'giu') },
  { id: 'nom', sev: 2, label: 'Nom ou prénom', tip: 'Un prénom seul reste discret ; prénom et nom ensemble t’identifient.',
    re: /(?:[Jj]e m['’]appelle|[Mm]on nom (?:est|c['’]est)|[Mm]oi c['’]est|[Nn]om\s*:|[Pp]r[ée]nom\s*:)\s*(\p{Lu}[\p{L}'’-]+(?:\s\p{Lu}[\p{L}'’-]+)*)/gu, g: 1 },
  { id: 'travail', sev: 2, label: 'Lieu de travail', tip: 'Cite le métier plutôt que l’entreprise ou l’adresse.',
    re: /(?<!\p{L})(?:[Jj]e (?:travaille|bosse)|[Mm]on (?:boulot|taf|stage) (?:est|c['’]est))\s+(?:à|chez|au|dans|pour)\s+(?:la |le |les |l['’])?[\p{L}\d'’&-]+(?:\s\p{Lu}[\p{L}'’&-]+)*/gu },
  { id: 'plaque', sev: 2, label: 'Plaque d’immatriculation', tip: 'Floute la plaque ou retire-la.',
    re: /(?<![A-Z0-9])[A-HJ-NP-TV-Z]{2}[ -]\d{3}[ -][A-HJ-NP-TV-Z]{2}(?![A-Z0-9])/gu },
  { id: 'ip', sev: 2, label: 'Adresse IP', tip: 'Elle donne ton opérateur et une zone approximative, pas ton adresse exacte.',
    re: /(?<![\d.])\d{1,3}(?:\.\d{1,3}){3}(?![\d.])/gu, ok: s => s.split('.').every(x => +x < 256) && !/^(?:0|10|127|192\.168)\./.test(s) },
  { id: 'absence', sev: 2, label: 'Absence du domicile', tip: 'Raconte tes vacances au retour, pas avant ni pendant.',
    re: /(?<!\p{L})(?:(?:en|je pars en|on part en) (?:vacances|week-?end)|je pars|on part|pas (?:là|chez moi))[^.\n!?]{0,20}(?:jusqu['’](?:au|à)|du \d|dès|demain|ce soir|la semaine prochaine|pendant)[^.\n!?]{0,30}/giu },
  { id: 'routine', sev: 2, label: 'Habitude à heure fixe', tip: 'Un lieu et une heure réguliers permettent de t’attendre. Retire l’un des deux.',
    re: /(?<!\p{L})(?:tous les|toutes les|chaque)\s+(?:jours?|matins?|midis?|soirs?|semaines?|lundis?|mardis?|mercredis?|jeudis?|vendredis?|samedis?|dimanches?|week-?ends?)[^.\n!?]{0,60}?\d{1,2}\s?[h:](?:\s?\d{2})?/giu },
  { id: 'famille', sev: 2, label: 'Information sur un proche', tip: 'Tes proches aussi ont droit à leur vie privée. Retire ce détail.',
    re: /(?<!\p{L})(?:ma m[èe]re|mon p[èe]re|ma s(?:œ|oe)ur|mon fr[èe]re|mes parents|ma copine|mon copain|ma femme|mon mari)\s+(?:s['’]appelle|travaillent?|bossent?|habitent?|vit)[^.\n!?]{0,50}/giu },
  { id: 'age', sev: 1, label: 'Âge', tip: 'Combiné à une ville ou une école, l’âge réduit beaucoup le nombre de personnes possibles.',
    re: /(?<!\p{L})(?:j['’]?ai\s+)?(?<!(?:il y a|depuis|pendant|dans|y a)\s)(?<!\d)[1-9]\d\s?ans(?!\p{L})/giu },
  { id: 'classe', sev: 1, label: 'Classe', tip: 'Avec le nom de ta ville, ta classe suffit à deviner ton établissement.',
    re: /(?<!\p{L})(?:en|classe de|ma classe)\s+(?:de\s+)?(?:[3-6]\s?(?:e|è|ème|eme)|seconde|terminale)(?:\s?[A-H\d](?!\p{L}))?(?!\p{L})/gu },
  { id: 'reseau', sev: 1, label: 'Pseudo sur un autre réseau', tip: 'Relier tes comptes entre eux aide à remonter jusqu’à toi.',
    re: /(?<!\p{L})(?:snap(?:chat)?|insta(?:gram)?|discord|tiktok|steam|psn|twitch|telegram)\s*[:=]\s*(@?[\w.#-]{3,32})/giu, g: 1 },
  { id: 'handle', sev: 1, label: 'Identifiant avec @', tip: 'Vérifie que ce compte ne mène pas à ton identité réelle.',
    re: /(?<![\w@.])@[\w.]{3,30}(?!\w)/gu },
  { id: 'multilien', sev: 1, label: 'Page regroupant tes liens', tip: 'Elle relie tous tes comptes en un seul endroit.',
    re: /(?:https?:\/\/)?(?:linktr\.ee|beacons\.ai|solo\.to|carrd\.co|allmylinks\.com)\/\S+/giu },
];

export function scan(text) {
  const found = [];
  for (const r of RULES) {
    r.re.lastIndex = 0;
    for (const m of text.matchAll(r.re)) {
      const s = (r.g ? m[r.g] : m[0]).replace(/[\s,;:.]+$/u, '');
      if (!s || (r.ok && !r.ok(s))) continue;
      const start = m.index + (r.g ? m[0].lastIndexOf(m[r.g]) : 0);
      found.push({ start, end: start + s.length, text: s, rule: r });
    }
  }
  // En cas de chevauchement, garder l'élément le plus grave, puis le plus long.
  found.sort((a, b) => b.rule.sev - a.rule.sev || (b.end - b.start) - (a.end - a.start));
  const keep = [];
  for (const f of found) if (!keep.some(k => f.start < k.end && k.start < f.end)) keep.push(f);
  return keep.sort((a, b) => a.start - b.start);
}

export const redact = (text, hits) => {
  let out = '', i = 0;
  for (const h of hits) { out += text.slice(i, h.start) + '█'.repeat(Math.min(8, h.end - h.start)); i = h.end; }
  return out + text.slice(i);
};

// ---------- Profils ----------
const flat = s => (s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const core = h => flat(h).replace(/[^a-z]/g, '');

export function checkProfile(p) {
  const out = [];
  const add = (sev, label, tip) => out.push({ sev, label, tip });
  const h = p.pseudo || '';
  const year = h.match(/(?<!\d)(19[5-9]\d|20[0-2]\d)(?!\d)/);
  const two = !year && h.match(/(?<!\d)(\d{2})(?!\d)/);
  if (year) add(2, `Ton pseudo contient ${year[1]}`, 'On y lira une année de naissance. Choisis un nombre sans rapport avec toi.');
  else if (two) add(1, `Ton pseudo contient ${two[1]}`, 'Deux chiffres sont souvent lus comme une année de naissance ou un département. Si c’est le cas, change-les.');
  const parts = flat(p.nom).split(/[^a-z]+/).filter(x => x.length > 2);
  if (parts.length > 1) add(3, 'Le nom affiché ressemble à un nom complet', 'Garde un prénom seul, une initiale ou un surnom.');
  const inside = parts.filter(x => flat(h).includes(x));
  if (inside.length) add(2, 'Ton pseudo reprend ton nom affiché', 'Les deux ensemble facilitent une recherche. Sépare-les.');
  for (const f of scan(p.bio || '')) add(f.rule.sev, `Bio : ${f.rule.label.toLowerCase()} (« ${f.text} »)`, f.rule.tip);
  const flags = {
    public: [2, 'Ce compte est public', 'Passe-le en privé si tu n’as pas besoin d’une audience.'],
    visage: [1, 'Ton visage est sur la photo de profil', 'Une recherche d’image peut relier tes comptes. Utilise une image différente sur chacun.'],
    uniforme: [3, 'Une école, un club ou une entreprise est reconnaissable', 'Retire les images avec uniforme, logo, maillot ou badge.'],
    lieu: [3, 'Ton domicile ou ton quartier est reconnaissable', 'Masque ces publications et évite les vues de fenêtre.'],
    lien: [2, 'Le profil pointe vers d’autres comptes', 'Retire les liens entre comptes public et privé.'],
    abonnes: [2, 'La liste d’abonnements est visible', 'Masque-la : elle révèle tes proches.'],
  };
  for (const k in flags) if (p[k]) add(...flags[k]);
  return out.sort((a, b) => b.sev - a.sev);
}

export function crossProfiles(list) {
  const out = [];
  for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) {
    const a = core(list[i].pseudo), b = core(list[j].pseudo);
    if (a.length < 4 || b.length < 4) continue;
    if (a === b || a.includes(b) || b.includes(a))
      out.push({ sev: 2, label: `${list[i].net} et ${list[j].net} utilisent un pseudo proche`, tip: 'Une seule recherche relie ces deux comptes. Change celui que tu veux garder discret.' });
  }
  return out;
}

// ---------- Photos : lecture des métadonnées ----------
export function readPhoto(buf) {
  const v = new DataView(buf), n = v.byteLength;
  const res = { format: 'inconnu', readable: false, gps: null, device: '', date: '' };
  const str = (o, l) => { let s = ''; for (let i = 0; i < l && o + i < n; i++) { const c = v.getUint8(o + i); if (!c) break; s += String.fromCharCode(c); } return s.trim(); };
  const tiff = base => {
    if (base + 8 > n) return;
    const le = v.getUint16(base) === 0x4949;
    if (!le && v.getUint16(base) !== 0x4d4d) return;
    const u16 = o => v.getUint16(o, le), u32 = o => v.getUint32(o, le);
    const ifd = off => {
      const t = new Map(), p = base + off;
      if (p + 2 > n) return t;
      for (let i = 0, c = u16(p); i < c && p + 14 + i * 12 <= n; i++) { const e = p + 2 + i * 12; t.set(u16(e), e); }
      return t;
    };
    const text = e => { const c = u32(e + 4); return str(c > 4 ? base + u32(e + 8) : e + 8, c); };
    const dms = e => { const o = base + u32(e + 8); const r = i => { const den = u32(o + i * 8 + 4); return den ? u32(o + i * 8) / den : 0; }; return r(0) + r(1) / 60 + r(2) / 3600; };
    const root = ifd(u32(base + 4));
    const make = root.has(0x10f) ? text(root.get(0x10f)) : '', model = root.has(0x110) ? text(root.get(0x110)) : '';
    res.device = model.startsWith(make) ? model : `${make} ${model}`.trim();
    if (root.has(0x8769)) { const x = ifd(u32(root.get(0x8769) + 8)); if (x.has(0x9003)) res.date = text(x.get(0x9003)); }
    if (root.has(0x8825)) {
      const g = ifd(u32(root.get(0x8825) + 8));
      if (g.has(2) && g.has(4)) {
        const lat = dms(g.get(2)) * (g.has(1) && text(g.get(1)) === 'S' ? -1 : 1);
        const lon = dms(g.get(4)) * (g.has(3) && text(g.get(3)) === 'W' ? -1 : 1);
        if (lat || lon) res.gps = { lat, lon };
      }
    }
  };
  try {
    if (n > 4 && v.getUint16(0) === 0xffd8) {
      res.format = 'JPEG'; res.readable = true;
      for (let o = 2; o + 4 < n && v.getUint8(o) === 0xff;) {
        const mark = v.getUint8(o + 1), len = v.getUint16(o + 2);
        if (mark === 0xda || mark === 0xd9) break;
        if (mark === 0xe1 && str(o + 4, 4) === 'Exif') tiff(o + 10);
        o += 2 + len;
      }
    } else if (n > 8 && v.getUint32(0) === 0x89504e47) {
      res.format = 'PNG'; res.readable = true;
      for (let o = 8; o + 12 <= n;) {
        const len = v.getUint32(o), type = str(o + 4, 4);
        if (type === 'eXIf') tiff(o + 8);
        if (type === 'IEND') break;
        o += 12 + len;
      }
    } else if (n > 12 && str(4, 4) === 'ftyp') res.format = 'HEIC ou vidéo';
    else if (n > 12 && str(0, 4) === 'RIFF' && str(8, 4) === 'WEBP') res.format = 'WebP';
  } catch { res.readable = false; }
  return res;
}
