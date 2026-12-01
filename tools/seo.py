#!/usr/bin/env python3
"""CBC site · functionality layer (Oct 28, YGB Studios). Runs at the end of tools/build_pages_fr.py (or alone).
Adds to every page: canonical, link previews (og/twitter), favicons, hreflang + working language switcher,
homepage structured data. Writes: 404.html, sitemap.xml, robots.txt, _headers, _redirects.

Two modes:
  review (default)    links/previews point at https://cbc-review-ygb.pages.dev, Google kept out (noindex + robots Disallow)
  CBC_LAUNCH=1        links point at https://www.cbc.ht (DNS stays at HostGator: www CNAME -> pages.dev, cbc.ht 301 -> www), noindex removed, robots allows Google + lists the sitemap
Languages: FR at the root (/histoire/), Kreyol under /ht/ (same slugs), English under /en/ (English slugs, EN below).
A language shows in the switcher only once its page folder exists, so KR/EN appear by themselves when built."""
import os, re, json, datetime

SITE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'))
LAUNCH = os.environ.get('CBC_LAUNCH') == '1'
BASE = 'https://www.cbc.ht' if LAUNCH else 'https://cbc-review-ygb.pages.dev'

FR_SLUGS = ['', 'cbc', 'histoire', 'vision-et-mission', 'monde-de-bien-etre', 'notre-equipe', 'controle-de-qualite', 'communaute',
            'produits', 'culligan', 'brizz', 'frooty', 'active', 'offre-d-emploi', 'temoignages', 'media', 'contact']
EN = {'': '', 'cbc': 'about', 'histoire': 'history', 'vision-et-mission': 'vision-and-mission', 'monde-de-bien-etre': 'world-of-wellness',
      'notre-equipe': 'our-team', 'controle-de-qualite': 'quality-control', 'communaute': 'community', 'produits': 'products',
      'culligan': 'culligan', 'brizz': 'brizz', 'frooty': 'frooty', 'active': 'active', 'offre-d-emploi': 'job-offer',
      'temoignages': 'testimonials', 'media': 'media', 'contact': 'contact'}
LANGS = [('fr', 'FR', 'fr_HT'), ('en', 'EN', 'en_US'), ('ht', 'KR', 'ht_HT')]  # switcher order FR / EN / KR (Yann, Nov 11)


def url(lang, s):
    if lang == 'fr':
        return f'/{s}/' if s else '/'
    if lang == 'en':
        return f'/en/{EN[s]}/' if s else '/en/'
    return f'/ht/{s}/' if s else '/ht/'


def path(lang, s):
    return os.path.join(SITE, url(lang, s).strip('/'), 'index.html')


def exists(lang, s):
    return os.path.isfile(path(lang, s))


def depth(lang, s):
    u = url(lang, s).strip('/')
    return u.count('/') + 1 if u else 0


# old cbc.ht addresses (cbc.ht/wp-sitemap.xml, read Oct 28) -> new page (FR slug). Old English pages lived at the root.
OLD_FR = {
    '/fr/page-daccueil/': '', '/fr/homepage/les-mesures-protectives-de-cbc-contre-le-covid-19/': '',
    '/fr/cbc/': 'cbc', '/fr/cbc/histoire/': 'histoire', '/fr/cbc/vision-et-mission/': 'vision-et-mission',
    '/fr/cbc/monde-de-bien-etre/': 'monde-de-bien-etre', '/fr/cbc/notre-equipe/': 'notre-equipe',
    '/fr/cbc/control-de-qualite/': 'controle-de-qualite', '/fr/cbc/communaute/': 'communaute', '/fr/cbc/offre-demploi/': 'offre-d-emploi',
    '/fr/produits/': 'produits', '/fr/produits/culligan/': 'culligan', '/fr/produits/culligan2/': 'culligan',
    '/fr/produits/brizz/': 'brizz', '/fr/produits/frooty/': 'frooty', '/fr/produits/active/': 'active',
    '/fr/recrutement/': 'offre-d-emploi', '/fr/recrutement/travailler-a-la-cbc/': 'offre-d-emploi', '/fr/recrutement/temoignages/': 'temoignages',
    '/fr/portfolio/candidature-spontanee/': 'offre-d-emploi',
    '/fr/contactez-nous/': 'contact', '/fr/contactez-nous/commentaires/': 'contact', '/fr/contactez-nous/achat-de-produits/': 'contact',
    '/fr/contactez-nous/achat-dequipements-de-filtration/': 'contact',
    # Filtration + its blog are gone (brief, Oct 22): Culligan is the nearest page
    '/fr/systemes-de-filtration/': 'culligan', '/fr/systemes-de-filtration/blog-tout-sur-leau/': 'culligan',
    '/fr/systemes-de-filtration/systemes-de-filtration-culligan-secteur-residentiel/': 'culligan',
    '/fr/systemes-de-filtration/systemes-de-filtration-culligan-industriel-et-commercial/': 'culligan',
    '/fr/systemes-de-filtration/demande-de-quotation/': 'contact', '/fr/systemes-de-filtration/analyse-de-mon-eau/': 'contact',
    '/fr/systemes-de-filtration/rendez-vous-pour-entretien/': 'contact',
    '/fr/comment-ameliorer-la-qualite-de-leau-du-robinet/': 'culligan', '/fr/comment-fonctionne-un-adoucisseur-deau/': 'culligan',
    '/fr/comment-fonctionne-un-osmoseur-deau/': 'culligan', '/fr/quelle-est-lutilite-dun-filtre-sous-evier/': 'culligan',
    '/fr/eliminer-le-calcaire-de-leau/': 'culligan',
}
OLD_EN = {
    '/world-of-wellness/': 'monde-de-bien-etre', '/history/': 'histoire', '/vision-and-mission/': 'vision-et-mission',
    '/our-team/': 'notre-equipe', '/quality-control/': 'controle-de-qualite', '/community/': 'communaute',
    '/culligan-en/': 'culligan', '/brizz-en/': 'brizz', '/frooty-en/': 'frooty', '/active-3/': 'active',
    '/testimonials/': 'temoignages', '/opportunities/': 'offre-d-emploi', '/contact-us/': 'contact',
    '/shop/': 'produits', '/checkout/': 'produits', '/blog/': 'culligan',
    '/culligan-filtration-systems-residential-sector/': 'culligan',
    '/culligan-filtration-systems-commercial-and-industrial-sector/': 'culligan',
}


def pages():
    """(lang, fr_slug) for every built page."""
    return [(l, s) for l, _, _ in LANGS for s in FR_SLUGS if exists(l, s)]


def head_block(lang, s, html):
    R = '../' * depth(lang, s)
    title = re.search(r'<title>(.*?)</title>', html, re.S).group(1).strip()
    m = re.search(r'<meta name="description" content="([^"]*)"', html)
    desc = m.group(1) if m else ''
    loc = {l: c for l, _, c in LANGS}[lang]
    alts = [l for l, _, _ in LANGS if exists(l, s)]
    t = [f'<link rel="canonical" href="{BASE}{url(lang, s)}">']
    if len(alts) > 1:
        t += [f'<link rel="alternate" hreflang="{l}" href="{BASE}{url(l, s)}">' for l in alts]
        t.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}{url("fr", s)}">')
    t += [
        '<meta name="theme-color" content="#014A81">',
        f'<link rel="icon" href="{R}favicon.ico" sizes="32x32">',
        f'<link rel="icon" href="{R}img/icons/icon.svg" type="image/svg+xml">',
        f'<link rel="apple-touch-icon" href="{R}img/icons/apple-touch-icon.png">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Caribbean Bottling Company">',
        f'<meta property="og:title" content="{title}">',
        f'<meta property="og:description" content="{desc}">',
        f'<meta property="og:url" content="{BASE}{url(lang, s)}">',
        f'<meta property="og:image" content="{BASE}/img/og-cbc-v2.jpg">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="Caribbean Bottling Company' + {'fr': ' : Culligan, Brizz, Frooty et Active', 'en': ': Culligan, Brizz, Frooty and Active', 'ht': ': Culligan, Brizz, Frooty ak Active'}[lang] + '">',
        f'<meta property="og:locale" content="{loc}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if s == '':
        ld = {
            '@context': 'https://schema.org', '@type': 'Organization', 'name': 'Caribbean Bottling Company',
            'legalName': 'Caribbean Bottling Company S.A.', 'alternateName': 'CBC', 'url': BASE + '/',
            'logo': BASE + '/img/icons/icon-512.png', 'foundingDate': '1973', 'email': 'info@cbc.ht',
            'telephone': ['+509 3702-1701', '+509 3701-1704'],
            'address': {'@type': 'PostalAddress', 'streetAddress': 'Angle Rue Culligan et Santo 17', 'addressLocality': 'Croix-des-Bouquets', 'addressCountry': 'HT'},
            'brand': [{'@type': 'Brand', 'name': n} for n in ('Culligan', 'Brizz', 'Frooty', 'Active')],
            'sameAs': ['https://www.youtube.com/channel/UCh5tGLdWnLr0PYVb_5qY3xg'],
        }
        t.append('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>')
    return '<!-- seo -->\n' + '\n'.join(t) + '\n<!-- /seo -->\n'


def switcher(lang, s):
    alts = [(l, lab) for l, lab, _ in LANGS if exists(l, s)]
    if len(alts) < 2:
        return ''  # only French exists yet: no switcher (KR/EN show up by themselves once built)
    R = '../' * depth(lang, s)
    a = []
    for l, lab in alts:
        href = (R + url(l, s).lstrip('/')) or './'
        cur = ' aria-current="true"' if l == lang else ''
        a.append(f'<a href="{href}" hreflang="{l}" lang="{l}"{cur}>{lab}</a>')
    return '<span class="lang">' + ''.join(a) + '</span>'


def process(lang, s):
    p = path(lang, s)
    html = open(p, encoding='utf-8').read()
    html = re.sub(r'<!-- seo -->.*?<!-- /seo -->\n?', '', html, flags=re.S)
    html = html.replace('</head>', head_block(lang, s, html) + '</head>', 1)
    sw = switcher(lang, s)
    html = re.sub(r'\s*<span class="lang">.*?</span>', lambda m: ('\n      ' + sw) if sw else '', html, count=1, flags=re.S)
    if LAUNCH:
        html = re.sub(r'<meta name="robots" content="noindex">\n?', '', html)
    elif '<meta name="robots"' not in html:
        html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">', 1)
    open(p, 'w', encoding='utf-8').write(html)


def page_404():
    """404.html from the contact page shell. Root-absolute links: it is served at any depth."""
    h = open(path('fr', 'contact'), encoding='utf-8').read()
    h = re.sub(r'<!-- seo -->.*?<!-- /seo -->\n?', '', h, flags=re.S)
    h = h.replace('href="../', 'href="/').replace('src="../', 'src="/')
    h = re.sub(r'<title>.*?</title>', '<title>Page introuvable · Caribbean Bottling Company</title>', h, flags=re.S)
    h = re.sub(r'<meta name="description"[^>]*>', '<meta name="description" content="Cette page n\'existe pas ou a changé d\'adresse.">', h)
    if '<meta name="robots"' not in h:
        h = h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">', 1)
    h = h.replace('</head>', '<link rel="icon" href="/favicon.ico" sizes="32x32">\n<link rel="icon" href="/img/icons/icon.svg" type="image/svg+xml">\n<meta name="theme-color" content="#014A81">\n</head>', 1)
    h = re.sub(r'\s*<span class="lang">.*?</span>', '', h, count=1, flags=re.S)
    h = re.sub(r' aria-current="(page|true)"', '', h)
    body = '''<main id="main">
<section class="wrap phero e404">
  <h1>Page <span class="g">introuvable</span></h1>
  <p class="lead">Cette page n'existe pas ou a changé d'adresse. Le site de la CBC a été renouvelé : retrouvez nos marques, notre histoire et nos contacts ci-dessous.</p>
  <p class="e404-links"><a class="pill navy" href="/">Accueil</a> <a class="pill line" href="/produits/">Nos produits</a> <a class="pill line" href="/contact/">Contactez-nous</a></p>
</section>
</main>'''
    h = re.sub(r'<main id="main">.*?</main>', lambda m: body, h, count=1, flags=re.S)
    open(os.path.join(SITE, '404.html'), 'w', encoding='utf-8').write(h)


def sitemap():
    today = datetime.date.today().isoformat()
    rows = []
    for lang, s in pages():
        alts = [l for l, _, _ in LANGS if exists(l, s)]
        x = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE}{url(l, s)}"/>' for l in alts) if len(alts) > 1 else ''
        rows.append(f'<url><loc>{BASE}{url(lang, s)}</loc><lastmod>{today}</lastmod>{x}</url>')
    open(os.path.join(SITE, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + '\n'.join(rows) + '\n</urlset>\n')
    open(os.path.join(SITE, 'robots.txt'), 'w').write(
        f'User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {BASE}/sitemap.xml\n' if LAUNCH else
        '# Review link: kept out of Google until launch (a CBC_LAUNCH=1 build switches this)\nUser-agent: *\nDisallow: /\n')


CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' https://challenges.cloudflare.com; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://i.ytimg.com; "
       "font-src 'self'; connect-src 'self'; frame-src https://challenges.cloudflare.com https://www.youtube-nocookie.com https://www.youtube.com https://maps.google.com https://www.google.com; "
       "form-action 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'self'")


def headers_and_redirects():
    h = ['/*']
    if not LAUNCH:
        h.append('  X-Robots-Tag: noindex')
    h += ['  X-Content-Type-Options: nosniff', '  Referrer-Policy: strict-origin-when-cross-origin', '  X-Frame-Options: SAMEORIGIN',
          '  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()',
          '  Strict-Transport-Security: max-age=31536000', f'  Content-Security-Policy: {CSP}',
          '', '/fonts/*', '  Cache-Control: public, max-age=31536000, immutable', '', '/img/*', '  Cache-Control: public, max-age=2592000', '']
    open(os.path.join(SITE, '_headers'), 'w').write('\n'.join(h))
    r = ['# Old cbc.ht addresses -> new pages (301 = permanent, keeps the Google history). Generated by tools/seo.py, do not edit by hand.']
    for old, s in OLD_FR.items():
        r += [f'{old} {url("fr", s)} 301', f'{old.rstrip("/")} {url("fr", s)} 301']
    for old, s in OLD_EN.items():
        to = url('en', s) if exists('en', s) else url('fr', s)
        r += [f'{old} {to} 301', f'{old.rstrip("/")} {to} 301']
    r += ['/fr / 301', '/fr/* / 301']  # anything else under the old French folder (blog posts, portfolio...)
    open(os.path.join(SITE, '_redirects'), 'w').write('\n'.join(r) + '\n')


def run():
    for lang, s in pages():
        process(lang, s)
    page_404()
    sitemap()
    headers_and_redirects()
    print(f'seo: {len(pages())} pages, mode {"LAUNCH" if LAUNCH else "review"} ({BASE}); 404 + sitemap + robots + _headers + _redirects written')


if __name__ == '__main__':
    run()
