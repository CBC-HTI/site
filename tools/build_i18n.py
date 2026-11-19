#!/usr/bin/env python3
"""CBC site · English (/en/) and Kreyol (/ht/) pages (Nov 11, YGB Studios).
Runs inside tools/build_pages_fr.py, after the French pages are written and before tools/seo.py.
Each French page is copied and its text replaced from tools/i18n_text.txt, so the design always follows the French.
To change a translation: edit tools/i18n_text.txt, then run  python3 tools/build_pages_fr.py  from CBC-Website/.
If French text is added or changed, the build prints the lines that have no translation yet."""
import os, re, posixpath, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = seo.SITE
LANGS = ['en', 'ht']
COL = {'en': 1, 'ht': 2}
SLUGS = set(seo.FR_SLUGS)
WS = re.compile(r'\s+')
norm = lambda s: WS.sub(' ', s).strip()

# text that stays the same in every language (names, brands, addresses, units)
KEEP = {'Menu', 'Culligan', 'Brizz', 'Frooty', 'Active', 'CBC', 'IBWA', 'AFAQ ISO 9001', 'ISO 22000', 'Made in Haiti', 'KR', 'FR', 'EN',
        'Caribbean Bottling Company', 'Caribbean Bottling Company.', 'YouTube · Caribbean Bottling Company Haiti', 'International Bottled Water Association',
        'Rafrechi lespriw ak yon te glase Brizz', 'Se Gou Fwi A Menm!', 'Tropical Punch', 'Tangerine', 'Frooty Citrus Punch', 'Active Tropical Punch',
        'Active Tangerine', '20 oz', '15 oz', '1.5 L', 'A', 'B12', 'B1, B3, B6, B12', 'Ans', 'oz',
        'Angle Rue Culligan et Santo 17', '#5, Route de Meyotte, Peguy-Ville', 'Pétion-Ville, Haïti', '· Angle Rue Culligan et Santo 17, Croix-des-Bouquets ·',
        'info@cbc.ht', 'marketing@cbc.ht', 'ressourceshumaines@cbc.ht', 'www.cbc.ht', '© 2026 Caribbean Bottling Company S.A.',
        'Gaetan Barrau', 'Israël Del Orbe', 'Tamara Guérin Barrau', 'Sagine Anglade Rolle', 'Balkiss Menuau', 'Kettelyne Joseph', 'Ann Isabel Scott',
        'Emmanuel Sainvil', 'Daïna Prophète-Docteur', 'Manouchka Dermosier', 'Stéphanie Mathurin', 'Guiliani Di Antonella Bruno',
        'Dieunathan Augustin', 'Marie Emmanuelle Lahens'}


def load():
    T = {}
    blocks = re.split(r'\n\s*\n', open(os.path.join(HERE, 'i18n_text.txt'), encoding='utf-8').read())
    for b in blocks:
        lines = [l for l in b.split('\n') if l.strip() and not l.startswith('# ')]
        if not lines:
            continue
        if len(lines) != 3:
            raise SystemExit(f'i18n_text.txt: a block needs exactly 3 lines (French / English / Kreyol):\n{b[:200]}')
        fr = norm(lines[0])
        T[fr] = [fr] + [fr if norm(x) == '=' else norm(x) for x in lines[1:]]
    return T


PATTERNS = [  # (French pattern, English, Kreyol); {0} = the translated inner part
    (re.compile(r'^(.*) · Caribbean Bottling Company$'), '{0} · Caribbean Bottling Company', '{0} · Caribbean Bottling Company'),
    (re.compile(r'^(.*) : afficher les pages$'), '{0}: show pages', '{0}: montre paj yo'),
    (re.compile(r'^Découvrir (.*)$'), 'Discover {0}', 'Dekouvri {0}'),
    (re.compile(r'^(.*) sur (Facebook|Instagram) \(nouvel onglet\)$'), '{0} on {1} (new tab)', '{0} sou {1} (nouvo onglè)'),
    (re.compile(r"^Lire l'entretien avec (.*)$"), 'Play the interview with {0}', 'Jwe entèvyou ak {0}'),
    (re.compile(r'^Entretien avec (.*)$'), 'Interview with {0}', 'Entèvyou ak {0}'),
]


class Tr:
    def __init__(self, T, lang, slug):
        self.T, self.lang, self.slug, self.c, self.missing = T, lang, slug, COL[lang], []

    def __call__(self, text, report=True):
        k = norm(text)
        if not k:
            return None
        for key in (f'[{self.slug or "home"}] {k}', k):
            if key in self.T:
                return self.T[key][self.c]
        for rx, en, ht in PATTERNS:
            m = rx.match(k)
            if m:
                g = list(m.groups())
                g[0] = self(g[0], report) or g[0]
                return (en if self.lang == 'en' else ht).format(*g)
        if k in KEEP or not re.search(r'[A-Za-zÀ-ÿ]{2,}', k):
            return None
        if report:
            self.missing.append(k)
        return None


ATTR = re.compile(r'\b(alt|aria-label|title|placeholder|data-title)="([^"]*)"')
URLATTR = re.compile(r'\b(href|src|srcset|poster)="([^"]*)"')


def relocate(u, frdir, newdir, lang):
    """A link written for the French page, rewritten for the translated page (one folder deeper, translated page addresses)."""
    if not u or u.startswith(('http:', 'https:', '//', '/', '#', 'mailto:', 'tel:', 'data:', 'javascript:')):
        return u
    m = re.match(r'^([^#?]*)(.*)$', u)
    p, tail = m.group(1), m.group(2)
    full = posixpath.normpath(posixpath.join(frdir, p)) if p else frdir
    full = '' if full == '.' else full
    if full.startswith('..'):
        return u
    if full == 'travailler-a-la-cbc':
        full = 'offre-d-emploi'
    if full in SLUGS:
        target = seo.url(lang, full).strip('/')
        r = posixpath.relpath(target or '.', newdir or '.')
        r = './' if r == '.' else r + '/'
    else:
        r = posixpath.relpath(full, newdir or '.')
    return r + tail


def translate(html, T, lang, s):
    tr = Tr(T, lang, s)
    frdir, newdir = s, seo.url(lang, s).strip('/')
    html = re.sub(r'<!-- seo -->.*?<!-- /seo -->\n?', '', html, flags=re.S)
    html = html.replace('<html lang="fr">', f'<html lang="{lang}">', 1)
    html = html.replace('&amp;hl=fr&amp;', f'&amp;hl={lang}&amp;')
    if lang == 'en':
        html = html.replace("toLocaleString('fr-FR')", "toLocaleString('en-US')")
        # cbc.ht English text ends the Frooty line in English ("it's the taste of real fruit"), not with the Kreyol slogan
        html = html.replace('palais… <span lang="ht">Se Gou Fwi A Menm!</span>', 'palais…')
    toks = re.split(r'(<[^>]+>)', html)
    skip = False
    for i, tok in enumerate(toks):
        if tok.startswith('<'):
            low = tok.lower()
            if low.startswith(('<script', '<style')):
                skip = True
            elif low.startswith(('</script', '</style')):
                skip = False
            if tok.startswith('<!--') or tok.startswith('</'):
                continue

            def a(m):
                v = tr(m.group(2))
                return m.group(0) if v is None else f'{m.group(1)}="{v.replace(chr(34), "&quot;")}"'
            tok = ATTR.sub(a, tok)
            if 'name="description"' in tok:
                tok = re.sub(r'content="([^"]*)"', lambda m: f'content="{(tr(m.group(1)) or m.group(1)).replace(chr(34), "&quot;")}"', tok)
            if low.startswith('<input') and 'value="Haïti"' in tok:
                tok = tok.replace('value="Haïti"', f'value="{tr("Haïti")}"')

            def u(m):
                if m.group(1) == 'srcset':
                    parts = [x.strip().split(' ', 1) for x in m.group(2).split(',')]
                    return 'srcset="' + ', '.join(' '.join([relocate(x[0], frdir, newdir, lang)] + x[1:]) for x in parts) + '"'
                return f'{m.group(1)}="{relocate(m.group(2), frdir, newdir, lang)}"'
            toks[i] = URLATTR.sub(u, tok)
        elif not skip and tok.strip():
            v = tr(tok)
            if v is None:
                continue
            prev = toks[i - 1] if i else ''
            if prev == '<option>':  # the form keeps sending the French value, so HR always receives the same words
                toks[i - 1] = f'<option value="{norm(tok)}">'
            if lang == 'en' and ' lang="ht"' in prev and v != norm(tok):
                toks[i - 1] = prev.replace(' lang="ht"', '')
            lead = tok[:len(tok) - len(tok.lstrip())]
            trail = tok[len(tok.rstrip()):]
            toks[i] = lead + v + trail
    out = re.sub(r'\s*<p>@@DROP@@</p>', '', ''.join(toks))  # Nov 19 (Tamara): paragraph removed in this language only
    out = out.replace('hub-communaute-v2.webp', f'hub-communaute-{lang}.webp')  # Nov 19 (Tamara): card picture in the page's language
    return out, tr.missing


def run():
    T = load()
    missing = {}
    n = 0
    for lang in LANGS:
        for s in seo.FR_SLUGS:
            src = os.path.join(SITE, s, 'index.html')
            html, miss = translate(open(src, encoding='utf-8').read(), T, lang, s)
            out = seo.path(lang, s)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, 'w', encoding='utf-8').write(html)
            n += 1
            for k in miss:
                missing.setdefault(k, set()).add(f'{lang}:{s or "home"}')
    print(f'i18n: {n} pages written ({", ".join(LANGS)})')
    if missing:
        print(f'i18n: {len(missing)} French lines have NO translation yet (left in French). Add them to tools/i18n_text.txt:')
        for k, where in missing.items():
            print('   ', sorted(where)[0], '|', k[:160])
    return missing


if __name__ == '__main__':
    run()
    seo.run()
