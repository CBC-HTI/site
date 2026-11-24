// CBC site · job applications (Oct 26, YGB Studios)
// Only /api/* reaches this file (see _routes.json); every other page is served as a normal static file.
// POST /api/candidature: checks the form, then e-mails it with the CV (and cover letter) attached, through Resend.
// Settings (Cloudflare Pages > cbc site > Settings > Variables and Secrets), never in this file:
//   RESEND_API_KEY  secret, from resend.com (sending-only key)
//   FROM_EMAIL      e.g.  CBC Candidatures <candidatures@VERIFIED-DOMAIN>
//   TO_EMAIL        review link: Yann's address. At launch: ressourceshumaines@cbc.ht (comma-separate for several)
//   CONTACT_TO      optional, Contact page messages (falls back to TO_EMAIL). At launch: the address Daina picks (e.g. info@cbc.ht)
//   MARKETING_TO    optional, contact messages with topic Marketing (Daina: marketing@cbc.ht). Falls back to CONTACT_TO.
//   HR_TO           optional, contact messages with topic Ressources humaines (ressourceshumaines@cbc.ht). Falls back to TO_EMAIL.
//   TURNSTILE_SECRET secret, Cloudflare Turnstile (Nov 24, security review M1). Without it the forms do NOT send (fail closed).
// No application is stored on the site: it only passes through to the e-mail.

const MAX_FILE = 5 * 1024 * 1024;
const OK_EXT = /\.(pdf|doc|docx)$/i;
const REQUIRED = ['prenom', 'nom', 'courriel', 'telephone', 'domaine', 'situation'];
const LABELS = [
  ['prenom', 'Prénom'], ['nom', 'Nom'], ['courriel', 'Courriel'], ['telephone', 'Numéro de contact'],
  ['adresse', 'Adresse'], ['ville', 'Ville'], ['region', 'État / Province / Région'], ['code_postal', 'Code postal'], ['pays', 'Pays'],
  ['domaine', "Domaine d'études"], ['date_debut', 'Date de début disponible'], ['situation', "Situation d'emploi actuelle"],
  ['infos', 'Informations complémentaires'],
];

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const clean = (v, max = 2000) => (typeof v === 'string' ? v.trim().slice(0, max) : '');
// Origin check that never crashes ('Origin: null' used to give a 500)
function badOrigin(request) {
  const o = request.headers.get('origin');
  if (!o) return false;
  try { return new URL(o).host !== new URL(request.url).host; } catch { return true; }
}
// Nov 24 (security review M1): Cloudflare Turnstile, checked here on the server. Token field: cf-turnstile-response.
async function humanOk(form, request, env) {
  const token = clean(form.get('cf-turnstile-response'), 2048);
  if (!token) return false;
  const body = new FormData();
  body.append('secret', env.TURNSTILE_SECRET);
  body.append('response', token);
  const ip = request.headers.get('cf-connecting-ip');
  if (ip) body.append('remoteip', ip);
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body });
    const j = await r.json();
    return j.success === true;
  } catch { return false; }
}
// Nov 24 (security review M2): check what the file really is, not only its name
function realType(buf, ext) {
  const b = new Uint8Array(buf.slice(0, 8));
  const pdf = b[0] === 0x25 && b[1] === 0x50 && b[2] === 0x44 && b[3] === 0x46; // %PDF
  const zip = b[0] === 0x50 && b[1] === 0x4b && b[2] === 0x03 && b[3] === 0x04; // PK.. (docx)
  const ole = b[0] === 0xd0 && b[1] === 0xcf && b[2] === 0x11 && b[3] === 0xe0; // old .doc
  return (ext === 'pdf' && pdf) || (ext === 'docx' && zip) || (ext === 'doc' && ole);
}

function b64(buf) {
  const bytes = new Uint8Array(buf);
  let bin = '';
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}

async function candidature(request, env) {
  if (badOrigin(request)) return json({ ok: false, error: 'Requête refusée.' }, 403);
  if (!(request.headers.get('content-type') || '').includes('multipart/form-data')) return json({ ok: false, error: 'Formulaire invalide.' }, 400);
  if (Number(request.headers.get('content-length') || 0) > 12 * 1024 * 1024) return json({ ok: false, error: 'Les fichiers sont trop lourds (5 Mo maximum chacun).' }, 413);

  let form;
  try { form = await request.formData(); } catch { return json({ ok: false, error: 'Formulaire invalide.' }, 400); }

  // spam traps: hidden field filled, or sent in under 3 seconds -> pretend it worked, send nothing
  if (clean(form.get('site_web')) || Number(form.get('ms') || 0) < 3000) return json({ ok: true });

  const v = Object.fromEntries(LABELS.map(([k]) => [k, clean(form.get(k), k === 'infos' ? 5000 : 300)]));
  for (const k of REQUIRED) if (!v[k]) return json({ ok: false, error: 'Merci de remplir tous les champs marqués *.' }, 400);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.courriel)) return json({ ok: false, error: 'Adresse courriel invalide.' }, 400);

  const attachments = [];
  for (const [key, label, required] of [['cv', 'CV', true], ['lettre', 'Lettre de motivation', false]]) {
    const file = form.get(key);
    if (!file || typeof file === 'string' || !file.size) {
      if (required) return json({ ok: false, error: 'Merci de joindre votre CV.' }, 400);
      continue;
    }
    if (!OK_EXT.test(file.name)) return json({ ok: false, error: `${label} : envoyez un fichier PDF ou Word.` }, 400);
    if (file.size > MAX_FILE) return json({ ok: false, error: `${label} : 5 Mo maximum.` }, 400);
    const ext = file.name.split('.').pop().toLowerCase();
    const buf = await file.arrayBuffer();
    if (!realType(buf, ext)) return json({ ok: false, error: `${label} : envoyez un fichier PDF ou Word.` }, 400);
    const who = `${v.prenom}-${v.nom}`.normalize('NFD').replace(/[^\w-]+/g, '').slice(0, 60);
    attachments.push({ filename: `${key === 'cv' ? 'CV' : 'Lettre'}_${who}.${ext}`, content: b64(buf) });
  }

  if (!env.RESEND_API_KEY || !env.FROM_EMAIL || !env.TO_EMAIL || !env.TURNSTILE_SECRET) {
    return json({ ok: false, error: "L'envoi en ligne n'est pas encore activé. Écrivez à ressourceshumaines@cbc.ht avec votre CV." }, 503);
  }
  if (!(await humanOk(form, request, env))) return json({ ok: false, error: 'La vérification anti-robot a échoué. Rechargez la page et réessayez.' }, 400);

  const rows = LABELS.filter(([k]) => v[k]).map(([k, l]) =>
    `<tr><td style="padding:6px 14px 6px 0;color:#555;vertical-align:top;white-space:nowrap">${esc(l)}</td><td style="padding:6px 0">${esc(v[k]).replace(/\n/g, '<br>')}</td></tr>`).join('');
  const html = `<div style="font-family:Arial,sans-serif;font-size:15px;color:#013462">
<h2 style="margin:0 0 6px">Nouvelle candidature spontanée</h2>
<p style="margin:0 0 16px;color:#555">Reçue depuis le formulaire « Offre d'emploi » du site CBC. Répondez directement à ce courriel pour écrire au candidat.</p>
<table style="border-collapse:collapse">${rows}</table>
<p style="margin-top:16px;color:#555">Pièces jointes : ${attachments.map((a) => esc(a.filename)).join(', ')}</p></div>`;

  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, 'content-type': 'application/json' },
    body: JSON.stringify({
      from: env.FROM_EMAIL,
      to: env.TO_EMAIL.split(',').map((s) => s.trim()).filter(Boolean),
      reply_to: v.courriel,
      subject: `Candidature spontanée : ${v.prenom} ${v.nom} (${v.domaine})`.slice(0, 200),
      html,
      attachments,
    }),
  });
  if (!r.ok) {
    console.log('resend error', r.status, (await r.text()).slice(0, 300));
    return json({ ok: false, error: "L'envoi n'a pas fonctionné. Réessayez plus tard ou écrivez à ressourceshumaines@cbc.ht." }, 502);
  }
  return json({ ok: true });
}

// POST /api/contact (Oct 28): the Contact page form. Same Resend settings as the job form.
// Goes to CONTACT_TO if set (at launch: the address Daina picks, e.g. info@cbc.ht), otherwise TO_EMAIL.
const C_LABELS = [['prenom', 'Prénom'], ['nom', 'Nom'], ['courriel', 'Courriel'], ['telephone', 'Téléphone'], ['sujet', 'Sujet'], ['message', 'Message']];
// Nov 24 (Daina's routing): topic chosen on the form -> fixed address from the settings, never from the request
const TOPICS = { general: 'Information générale', marketing: 'Marketing et communication', rh: 'Ressources humaines' };
const C_REQUIRED = ['prenom', 'nom', 'courriel', 'message'];

async function contact(request, env) {
  if (badOrigin(request)) return json({ ok: false, error: 'Requête refusée.' }, 403);
  if (Number(request.headers.get('content-length') || 0) > 64 * 1024) return json({ ok: false, error: 'Message trop long.' }, 413);

  let form;
  try { form = await request.formData(); } catch { return json({ ok: false, error: 'Formulaire invalide.' }, 400); }

  // spam traps: hidden field filled, or sent in under 3 seconds -> pretend it worked, send nothing
  if (clean(form.get('site_web')) || Number(form.get('ms') || 0) < 3000) return json({ ok: true });

  const v = Object.fromEntries(C_LABELS.map(([k]) => [k, clean(form.get(k), k === 'message' ? 5000 : 200)]));
  const topic = TOPICS[v.sujet] ? v.sujet : 'general';
  v.sujet = TOPICS[topic];
  for (const k of C_REQUIRED) if (!v[k]) return json({ ok: false, error: 'Merci de remplir tous les champs marqués *.' }, 400);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.courriel)) return json({ ok: false, error: 'Adresse courriel invalide.' }, 400);

  const to = topic === 'marketing' ? (env.MARKETING_TO || env.CONTACT_TO || env.TO_EMAIL)
    : topic === 'rh' ? (env.HR_TO || env.TO_EMAIL)
    : (env.CONTACT_TO || env.TO_EMAIL);
  if (!env.RESEND_API_KEY || !env.FROM_EMAIL || !to || !env.TURNSTILE_SECRET) {
    return json({ ok: false, error: "L'envoi en ligne n'est pas encore activé. Écrivez-nous à info@cbc.ht ou appelez le +509 3702-1701." }, 503);
  }
  if (!(await humanOk(form, request, env))) return json({ ok: false, error: 'La vérification anti-robot a échoué. Rechargez la page et réessayez.' }, 400);

  const rows = C_LABELS.filter(([k]) => v[k]).map(([k, l]) =>
    `<tr><td style="padding:6px 14px 6px 0;color:#555;vertical-align:top;white-space:nowrap">${esc(l)}</td><td style="padding:6px 0">${esc(v[k]).replace(/\n/g, '<br>')}</td></tr>`).join('');
  const html = `<div style="font-family:Arial,sans-serif;font-size:15px;color:#013462">
<h2 style="margin:0 0 6px">Nouveau message du site</h2>
<p style="margin:0 0 16px;color:#555">Reçu depuis la page « Contactez-nous » du site CBC. Répondez directement à ce courriel pour écrire à la personne.</p>
<table style="border-collapse:collapse">${rows}</table></div>`;

  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, 'content-type': 'application/json' },
    body: JSON.stringify({
      from: env.FROM_EMAIL,
      to: to.split(',').map((s) => s.trim()).filter(Boolean),
      reply_to: v.courriel,
      subject: `Message du site (${v.sujet}) : ${v.prenom} ${v.nom}`.slice(0, 200),
      html,
    }),
  });
  if (!r.ok) {
    console.log('resend error (contact)', r.status, (await r.text()).slice(0, 300));
    return json({ ok: false, error: "L'envoi n'a pas fonctionné. Réessayez plus tard ou écrivez à info@cbc.ht." }, 502);
  }
  return json({ ok: true });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/candidature') {
      if (request.method !== 'POST') return json({ ok: false, error: 'Méthode non autorisée.' }, 405);
      try { return await candidature(request, env); } catch (e) {
        console.log('candidature crash', e && e.message);
        return json({ ok: false, error: "L'envoi n'a pas fonctionné. Écrivez à ressourceshumaines@cbc.ht." }, 500);
      }
    }
    if (url.pathname === '/api/contact') {
      if (request.method !== 'POST') return json({ ok: false, error: 'Méthode non autorisée.' }, 405);
      try { return await contact(request, env); } catch (e) {
        console.log('contact crash', e && e.message);
        return json({ ok: false, error: "L'envoi n'a pas fonctionné. Écrivez à info@cbc.ht." }, 500);
      }
    }
    if (url.pathname.startsWith('/api/')) return json({ ok: false, error: 'Introuvable.' }, 404);
    return env.ASSETS.fetch(request);
  },
};
