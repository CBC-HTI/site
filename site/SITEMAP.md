# CBC homepage v2 · section plan (2026-10-22)
Direction (Yann, Oct 22 22:24): B "Kanaval" colours and look + C's sideways history strip (bottles + launch years), redone in B colours. Ribbon marquee kept.
Font: Bricolage Grotesque only (self-hosted). Bottles: Daina's product shots cut out (rembg isnet), img/<brand>-<shot>.webp.
1. Hero: big headline + 4 bottles on pack-colour discs, bobbing, jump on hover ....... A2 split
2. Green ribbon marquee with the brands' real lines ................................. A10 band (moving)
3. Nous priorisons, numbered brand-colour dots ...................................... A4 list
4. 4 rounded brand blocks, bottles rise in and break out of the top .................. custom "brand block"
5. Depuis 1973: pinned, slides sideways on scroll, years light up (swipe on phone) .... A8 timeline
6. Contrôle de qualité: rounded line photo + IBWA / ISO chips ........................ A2 split
7. Communauté: green panel, figures count up ......................................... A6 figures
8. Manouchka Dermosier quote (cbc.ht) ................................................ A7 quote
9. YouTube band (red pill) ........................................................... A10 band
10. Footer: addresses, new phones + emails ........................................... A12 dense
Old rejected v1 (boxy) is in _v1_rejected/.

# Inner pages FR (2026-10-22, "CBC · pages" chat). Built by tools/build_pages_fr.py (edit it, re-run from CBC-Website/). Styles: css/cbc.css = css/home.css (homepage, unchanged) + css/inner.css. Homepage now links css/cbc.css and the real pages (design unchanged).
Text: cbc.ht verbatim. Changes: new phones/emails, juices 15 oz (Frooty, Brizz, Active, Quality page), spelling/accents only (à l'abri, de préférence, Une chaîne, offrons, conçus et fabriqués).
Histoire ......... phero A1 · editorial 2-col A3 · staggered timeline A8 · Notre futur navy panel A3 · next band A10
Vision et mission  vision statement A1 (green) · mission A2 · 7 axes A4 · SDA objectives navy A4 · values pills (custom) · PDG statement + photo A7 · next A10
Monde de bien-être hero split + 4 bottles A2 · text · ribbon A10 · priorities A4 · link index (custom)
Notre équipe ..... PDG split A2 · 8 directors staggered grid A9 (only grid on site) · video band A10
Contrôle qualité . full-bleed photo A1 · lab text A3 · norms table A6 · Made in Haiti band A10 · policy A3 · next A10
Communauté ....... phero A1 · jobs figures green A6 · social responsibility A3 · actions list A4 · next A10
Culligan/Brizz/Frooty/Active: brand hero (bottles rise) · spec table A6 · story 3 columns A3 · feature (Culligan steps A8, Brizz Belo A2, Frooty flavours A4 + vitamins, Active minerals A4) · other brands (custom)
Témoignages ...... phero · Manouchka quote A7 · 5 quotes staggered · band A10
Offre d'emploi ... phero · job row A4 · 500+ split A2 · next A10
Média ............ phero · video plays on page · 4 director interviews (open YouTube) · channel band A10
Contact .......... phero · dense info A12 + form (not connected yet)

UPDATE 2026-10-23 (v3, supersedes the section plans above for inner pages): company pages calmer (navy/green/cream, body.corp); text blocks sit next to ONE photo (tp() in the generator, sides alternate); removed: product 'En bref' tables, Frooty flavour list, Communauté actions list, Quality norms table (now 3 chips), Belo section (merged into Brizz text, Belo photo beside it). Active 'À propos' has no photo (none available that is not a bottle).

UPDATE 2026-10-23 (v4, 'CBC · pages edits'): no dropdowns. Top links CBC / Produits / Travailler à la CBC / Média + Contactez-nous; the first 3 open overview pages cbc/, produits/, travailler-a-la-cbc/. Sibling-page link row under the header on inner pages (subnav() in the generator), no breadcrumbs. Site-wide calmer scale (v4 block at end of css/inner.css). Product pages: hero, 2 text+photo blocks, feature panel, other brands.

UPDATE 2026-10-23 (v6, chat 'CBC · structure, looks, copy'): menu = À propos (cbc/ hub with 6 cards; dropdown also holds Média) / Produits / Carrières (= travailler-a-la-cbc/) / Contactez-nous. Phone button next to the burger on phones. Footer mirrors the menu. Homepage: conveyor-belt hero (CSS, plays once), priorities as one flowing line (no numbers, no label), phones get 2x2 product cards instead of the 4 colour blocks, timeline is a plain row (bottle under its year, no pinned scroll), lab photo in Quality, full-width team photo (cbc.ht team page photo FAS06180) + centred quote. Product pages: closing "Une question ou une commande ?" block; bottles lost the bottle-shaped drop shadow (flat floor shadow). Bottling-line photo (plant-line) used once: Culligan page. No periods at the end of titles; two-colour headline only in the homepage hero + homepage priorities. All v6 CSS is the last block of css/inner.css.

UPDATE 2026-10-26 (v7, 'CBC · more professional'): Instrument Sans, white page, small corners, no tilts, no quote marks, bottles fit their blocks (homepage blocks: small 36-52px pop-out at the top), Active pair photo = active-pair.webp (labelled cut-outs). Homepage timeline back to pinned sideways scroll on desktop (phones: swipe row). All v7 CSS = last blocks of css/inner.css.
UPDATE 2026-10-26 (b): menu = À propos (text dropdown) / Produits (bottle dropdown) / Carrières (text dropdown: Offre d'emploi, Témoignages; top link opens offre-d-emploi/) / Média. Témoignages + Offre d'emploi separate pages; travailler-a-la-cbc/ only forwards. Job form on offre-d-emploi/ -> /api/candidature (site/_worker.js, see FORM_SETUP.md).
