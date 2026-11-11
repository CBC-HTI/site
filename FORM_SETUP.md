# CBC forms: turning on e-mail sending (job form Oct 26, contact form Oct 28)

Oct 28: the Contact page form now uses the same setup (site/_worker.js, /api/contact). One Resend key covers both. Optional extra setting:
- CONTACT_TO   where Contact page messages go (review link: Yann; at launch: the address Daina picks, e.g. info@cbc.ht). If not set, they go to TO_EMAIL.
Until the key exists, the Contact form shows: "L'envoi en ligne n'est pas encore activé. Écrivez-nous à info@cbc.ht ou appelez le +509 3702-1701."

The Offre d'emploi form (site/offre-d-emploi/) is built and live on the review link. Until the 3 settings below exist,
anyone who submits sees: "L'envoi en ligne n'est pas encore activé. Écrivez à ressourceshumaines@cbc.ht avec votre CV."
Nothing is stored on the site: each application only passes through to an e-mail (CV + cover letter attached).

Code: site/_worker.js (only /api/* runs it, see site/_routes.json). Checks: required fields, valid e-mail, CV PDF/Word max 5 MB,
spam traps (hidden field + 3-second minimum). Tested Oct 26 (10 cases, all pass).

## Settings (Cloudflare > Workers & Pages > cbc-ygb-review (the GitHub-connected project, since Nov 11) > Settings > Variables and Secrets > Production)
- RESEND_API_KEY  type Secret. Yann pastes it himself (Claude never handles keys).
- FROM_EMAIL      e.g. CBC Candidatures <candidatures@DOMAIN> where DOMAIN is verified in Resend.
- TO_EMAIL        review link: ybarrau9@gmail.com (tests never reach CBC). At launch: ressourceshumaines@cbc.ht.
After adding them, redeploy once (upload the same zip again) so they apply.

## Decisions open (Yann)
- Sending domain: cbc.ht (best, needs CBC's DNS person to add 3 records) or ygbstudios.com (Yann can do it now; e-mails come from a YGB address).
- Resend account: Chef Sébastien's staff login codes use Yann's free Resend account (100 e-mails/day shared across all domains).
  CBC on the same account shares that cap. Safer: a separate free Resend account for CBC (ideally CBC's own).
- /security-review in a fresh chat before launch (rule: after any form change).
