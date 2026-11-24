#!/usr/bin/env python3
"""CBC site, French pages. Run from CBC-Website/:  python3 tools/build_pages_fr.py
Builds site/<page>/index.html for every inner page, in the approved homepage style.
Text in the page bodies is the cbc.ht text (research/Current_Site_Text_FR.md), verbatim
except: new phones/emails (Daina, Oct 22), juices 15 oz only, spelling/accents fixed."""
import os, re
SITE = os.path.join(os.path.dirname(__file__), '..', 'site')
YT = 'https://www.youtube.com/channel/UCh5tGLdWnLr0PYVb_5qY3xg'

CBC_PAGES = [('histoire', 'Histoire'), ('vision-et-mission', 'Vision et mission'), ('monde-de-bien-etre', 'Monde de bien-être'),
             ('notre-equipe', 'Notre équipe'), ('controle-de-qualite', 'Contrôle de qualité'), ('communaute', 'Communauté')]
PRODUCTS = [('culligan', 'Culligan', 'var(--cul)'), ('brizz', 'Brizz', 'var(--brizz)'), ('frooty', 'Frooty', 'var(--frooty)'), ('active', 'Active', 'var(--active)')]
WORK = [('temoignages', 'Témoignages'), ('offre-d-emploi', "Offre d'emploi")]


# Yann, Oct 23: no dropdowns. Plain top links; each section opens an overview page (cbc/, produits/, travailler-a-la-cbc/).
GROUPS = [('cbc', 'CBC', CBC_PAGES), ('produits', 'Produits', [(k, n) for k, n, _ in PRODUCTS]), ('travailler-a-la-cbc', 'Travailler à la CBC', WORK)]
# Oct 23 (v5, Yann): all links in the top menu. CBC = one page (5 parts), Notre équipe its own tab, Produits = the 4 brands on one page,
# each brand still has its own page (click the brand), Travailler à la CBC = one page (témoignages + offre). No second row of links.
# v5.2 (Yann, Oct 23 18:10): dropdowns after all, clean and small. CBC picker row removed again; Notre équipe goes inside CBC.
# v6 (Yann, Oct 23 evening): "CBC" becomes "À propos" (opens the cbc/ hub), Média moves inside it, "Travailler à la CBC" becomes "Carrières".
MENU = [('cbc', 'À propos', [('histoire', 'Histoire'), ('vision-et-mission', 'Vision et mission'), ('monde-de-bien-etre', 'Monde de bien-être'),
                             ('notre-equipe', 'Notre équipe'), ('controle-de-qualite', 'Contrôle de qualité'), ('communaute', 'Communauté')]),
        ('produits', 'Produits', [('produits', 'Tous les produits'), ('culligan', 'Culligan'), ('brizz', 'Brizz'), ('frooty', 'Frooty'), ('active', 'Active')]),
        ('offre-d-emploi', 'Carrières', [('offre-d-emploi', "Offre d'emploi"), ('temoignages', 'Témoignages')]),
        ('media', 'Média', [])]
# v7 (Yann, Oct 26): Média is its own tab; Témoignages and Offre d'emploi are two pages again (Carrières opens Offre d'emploi);
# no pictures in the À propos and Carrières dropdowns (Produits keeps its bottles).
TOP = [('histoire', 'CBC'), ('notre-equipe', 'Notre équipe'), ('produits', 'Produits'), ('travailler-a-la-cbc', 'Travailler à la CBC'), ('media', 'Média')]
CBC5 = [('histoire', 'Histoire'), ('vision-et-mission', 'Vision et mission'), ('monde-de-bien-etre', 'Monde de bien-être'), ('controle-de-qualite', 'Contrôle de qualité'), ('communaute', 'Communauté')]
PARENT = {**{k: 'cbc' for k, _ in CBC5}, 'notre-equipe': 'cbc', 'temoignages': 'offre-d-emploi', 'culligan': 'produits', 'brizz': 'produits', 'frooty': 'produits', 'active': 'produits'}
SECTION = {k: g for g, _, items in GROUPS for k, _ in items}


def header(R, cur):
    sec = SECTION.get(cur, cur)
    m = lambda k: ' aria-current="page"' if k == cur else (' aria-current="true"' if k == sec else '')
    sec = PARENT.get(cur, cur)
    m = lambda k: ' aria-current="page"' if k == cur else (' aria-current="true"' if k == sec else '')
    href = lambda k: f'{R}{k}' if '#' in k else f'{R}{k}/'
    chev = '<svg viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    tops = ''
    BRAND = {'culligan': 'var(--cul)', 'brizz': 'var(--brizz)', 'frooty': 'var(--frooty)', 'active': 'var(--active)'}
    for g, label, items in MENU:
        if not items:
            tops += f'<a href="{href(g)}"{m(g)}>{label}</a>'
            continue
        # v5.3 (Yann, Oct 23): a small picture per page in the dropdown (img/menu/ thumbnails)
        cards = [(k, n) for k, n in items if k != 'produits']
        sub = ''
        if g != 'produits':  # Yann, Oct 26: text-only dropdowns, no pictures
            sub = ''.join(f'<a href="{href(k)}"' + (' aria-current="page"' if k == cur else '') + f'>{n}</a>' for k, n in cards)
            tops += (f'<div class="dd"><a class="top" href="{href(g)}"{m(g)}>{label}</a>'
                     f'<button class="dd-t" type="button" aria-expanded="false" aria-label="{label} : afficher les pages">{chev}</button>'
                     f'<div class="dd-p">{sub}</div></div>')
            continue
        for k, n in cards:
            slug = k.split('#')[-1].strip('/')
            c = BRAND.get(slug)
            th = (f'<span class="th b" style="--c:{c}"><img src="{R}img/menu/{slug}.webp" alt="" width="84" height="300" loading="lazy"></span>' if c
                  else f'<span class="th"><img src="{R}img/menu/{slug}.webp" alt="" width="320" height="240" loading="lazy"></span>')
            sub += f'<a href="{href(k)}"' + (' aria-current="page"' if k == cur else '') + f'>{th}<span class="lb">{n}</span></a>'
        more = f'<a class="all" href="{href(g)}">Voir tous les produits</a>' if g == 'produits' else ''
        tops += (f'<div class="dd"><a class="top" href="{href(g)}"{m(g)}>{label}</a>'
                 f'<button class="dd-t" type="button" aria-expanded="false" aria-label="{label} : afficher les pages">{chev}</button>'
                 f'<div class="dd-p pics" style="--n:{4 if len(cards) == 7 else len(cards)}">{sub}{more}</div></div>')
    return f'''<header>
  <div class="wrap hd">
    <a class="logo" href="{R or './'}" aria-label="Caribbean Bottling Company, accueil"><img src="{R}img/cbc-logo.svg" alt="Caribbean Bottling Company" width="84" height="50"></a>
    <a class="tel-m" href="tel:+50937021701" aria-label="Appeler la CBC : +509 3702-1701"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.6a1 1 0 0 1-.25 1z" fill="currentColor"/></svg></a>
    <button class="burger" aria-label="Menu" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
    <nav class="main" id="nav" aria-label="Menu principal">
      {tops}
      <span class="lang"><a href="#" lang="ht">KR</a><a href="#" aria-current="true">FR</a><a href="#" lang="en">EN</a></span>
      <a href="{R}contact/" class="pill navy">Contactez-nous</a>
    </nav>
  </div>
</header>'''


def footer(R):
    return f'''<footer>
  <div class="stripe" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
  <div class="wrap ft">
    <div><img class="logo" src="{R}img/cbc-logo-white.svg" alt="Caribbean Bottling Company" width="108" height="64" loading="lazy"><p class="big">Un «&nbsp;Monde de bien-être&nbsp;».</p>
      <div class="ft-soc">{''.join(f'<div><span>{t}</span>' + ''.join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{t} sur {n} (nouvel onglet)">{SOC_SVG[n]}</a>' for n, u in SOCIAL[k]) + '</div>' for k, t in [('cbc','CBC'),('culligan','Culligan'),('brizz','Brizz'),('frooty','Frooty'),('active','Active')])}</div></div>
    <div><h4>Adresses</h4><p>Angle Rue Culligan et Santo 17<br>Croix-des-Bouquets, Haïti</p><p style="margin-top:12px">#5, Route de Meyotte, Peguy-Ville<br>Pétion-Ville, Haïti<br>(à côté de l'Église Divine Miséricorde)</p></div>
    <div><h4>Téléphones</h4><ul><li><a href="tel:+50937021701">+509 3702-1701</a></li><li><a href="tel:+50937011704">+509 3701-1704</a></li></ul>
      <h4 style="margin-top:26px">Courriel</h4><ul><li><a href="mailto:info@cbc.ht">info@cbc.ht</a></li><li><a href="mailto:marketing@cbc.ht">marketing@cbc.ht</a></li><li><a href="mailto:ressourceshumaines@cbc.ht">ressourceshumaines@cbc.ht</a></li></ul></div>
    <div><h4><a href="{R}cbc/">À propos</a></h4><ul><li><a href="{R}histoire/">Histoire</a></li><li><a href="{R}vision-et-mission/">Vision et mission</a></li><li><a href="{R}monde-de-bien-etre/">Monde de bien-être</a></li><li><a href="{R}notre-equipe/">Notre équipe</a></li><li><a href="{R}controle-de-qualite/">Contrôle de qualité</a></li><li><a href="{R}communaute/">Communauté</a></li></ul>
      <h4 style="margin-top:26px"><a href="{R}media/">Média</a></h4></div>
    <div><h4><a href="{R}produits/">Produits</a></h4><ul><li><a href="{R}culligan/">Culligan</a></li><li><a href="{R}brizz/">Brizz</a></li><li><a href="{R}frooty/">Frooty</a></li><li><a href="{R}active/">Active</a></li></ul>
      <h4 style="margin-top:26px"><a href="{R}offre-d-emploi/">Carrières</a></h4><ul><li><a href="{R}offre-d-emploi/">Offre d'emploi</a></li><li><a href="{R}temoignages/">Témoignages</a></li></ul>
      <p style="margin-top:26px"><a class="ft-cta" href="{R}contact/">Contactez-nous</a></p></div>
  </div>
  <div class="wrap legal"><span>© 2026 Caribbean Bottling Company S.A.</span></div>
</footer>'''


def page(slug, title, desc, body, R='../'):
    bodycls = ' class="corp"' if slug in dict(CBC_PAGES) or slug == 'cbc' else ''
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Caribbean Bottling Company</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex">
<link rel="preload" href="{R}fonts/libertinus-serif-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{R}css/cbc.css">
</head>
<body{bodycls}>
<a class="skip" href="#main">Aller au contenu</a>
{header(R, slug)}
<main id="main">
{subnav(slug, R)}
{body}
</main>
{footer(R)}
<script src="{R}js/cbc.js" defer></script>
</body>
</html>
'''


def subnav(slug, R='../'):
    """Quiet row of plain links to the other pages of the same section (no dropdown)."""
    if True:  # v5.2: dropdowns replace the picker row
        return ''
    g, label, items = 'histoire', 'CBC', CBC5
    links = ''.join(f'<a href="{R}{k}/"' + (' aria-current="page"' if k == slug else '') + f'>{n}</a>' for k, n in items)
    return f'<nav class="wrap sub" aria-label="{label}"><a class="up" href="{R}{g}/">{label}</a><div>{links}</div></nav>'


def crumb(group, href, name):
    return ''  # Oct 23: the section link row (subnav) replaces breadcrumbs


def nxt(href, label, c='var(--navy)', ink='#fff', img=''):
    im = f'<img src="../img/{img}" alt="" loading="lazy">' if img else ''
    # Oct 26 (Yann picked option A): plain link with a hairline above, no coloured block
    return f'<div class="wrap"><a class="next" href="../{href}/"><div><span class="k">Page suivante</span><b>{label}</b></div><em>Lire la suite</em></a></div>'



# Oct 23 (v5 test, Yann): pages felt text heavy. Same words, but each block shows its lead paragraph,
# 1-2 facts from that text as big figures, and folds the rest behind "Lire la suite". Pages in LIGHT only, for now.
LIGHT = {'culligan', 'histoire'}
FACTS = {
    ('culligan', 0): [('1<sup>re</sup>', "société hors des États-Unis à embouteiller l'eau Culligan"), ('50+ ans', "la meilleure eau. Pure et Simple.")],
    ('culligan', 1): [('IBWA', "International Bottled Water Association"), ('OMS', "Organisation Mondiale de la Santé")],
    ('communaute', 1): [('300 000', "livres de plastique déchiquetées chaque année"), ('35&nbsp;%', "moins de plastique")],
}
_PRE = re.compile(r'<p[ >].*?</p>', re.S)


def lighten(body, facts=None):
    """Lead paragraph visible, a fully bold closing line as a pull quote, the rest folded. No word removed."""
    ps = _PRE.findall(body)
    if len(ps) < 2 and not facts:
        return body
    lead, rest = ps[0], ps[1:]
    extra = _PRE.sub('', body).strip()  # e.g. the quality chips: stay visible
    pull = ''
    if rest and re.fullmatch(r'<p><b>.*</b></p>', rest[-1], re.S):
        pull = rest.pop().replace('<p><b>', '<p class="pull">').replace('</b></p>', '</p>')
    note = ''
    rest = [r for r in rest if not (r.startswith('<p class="note">') and (note := r))]
    fx = ('<div class="facts">' + ''.join(f'<div><b>{a}</b><span>{c}</span></div>' for a, c in facts) + '</div>') if facts else ''
    fold = (f'<details class="more"><summary><span class="o">Lire la suite</span><span class="c">Réduire</span></summary>'
            + ''.join(rest) + note + '</details>') if (rest or note) else ''
    return fx + lead + extra + fold + pull  # keeps the original paragraph order


_BLK = {}


def tp(kicker, title, body, a, alt_a, b='', alt_b='', rev=False, hid='', pg=None):
    """Text next to photos (like cbc.ht): one big photo, a smaller one overlapping its corner."""
    pb = ''  # Yann, Oct 23: no small overlapping bottle photos
    if True:  # Yann, Oct 23: lighter text on every block
        n = _BLK.get(pg, 0); _BLK[pg] = n + 1
        body = lighten(body, FACTS.get((pg, n)))
    if not a:
        idattr = f' id="{hid}"' if hid else ''
        return f'<section class="wrap sec tps"><div class="ed"><div><div class="k" style="color:var(--green)">{kicker}</div><h2 class="h2"{idattr}>{title}</h2></div><div class="prose tp-b">{body}</div></div></section>'
    tall = a.startswith(('band-', 'shelf-', 'team/', 'belo', 'active-pair'))
    idattr = f' id="{hid}"' if hid else ''
    return f'''<section class="wrap sec tps"><div class="tp{' rev' if rev else ''}">
  <div class="tp-t"><div class="k" style="color:var(--green)">{kicker}</div><h2 class="h2"{idattr}>{title}</h2><div class="prose tp-b">{body}</div></div>
  <div class="tp-ph{' tall' if tall else ''}"><img class="a" src="../img/{a}" alt="{alt_a}" loading="lazy">{pb}</div>
</div></section>'''


P = {}

# ---------------------------------------------------------------- HISTOIRE
P['histoire'] = ('Histoire', "Petite histoire de la Caribbean Bottling Company, antérieurement Sada et Debrosse, depuis 1973.", f'''
<section class="wrap phero">
  {crumb('CBC', 'histoire', 'Histoire')}
  <h1>Petite histoire de la <span class="g">Caribbean Bottling Company.</span></h1>
</section>

{tp('Depuis 1973', 'Une réputation solide en Haïti.', """<p>La Caribbean Bottling Company S.A. (CBC), antérieurement Sada et Debrosse, existe depuis 1973. La CBC s'est forgé une réputation solide en Haïti grâce à l'embouteillage de l'eau sous la marque mondiale Culligan.</p>
<p>Nous sommes fiers d'être reconnus pour un produit ayant capté la confiance et la fidélité du consommateur Haïtien. En 2015, nous lançons notre projet de diversification de portefeuille de produits en introduisant le jus Frooty. En 2018, le thé glacé Brizz et 2022, l'isotonique Active.</p>""", 'band-culligan-5gal-full.webp', 'Bonbonne Culligan de 5 gallons', pg='histoire')}

<section class="wrap" aria-label="Nos marques depuis 1973">
  <div class="stag" style="margin-top:0">
    <div class="st"><div class="tx"><div class="y">1973</div><div class="w">Culligan</div></div><div class="pic"><img src="../img/culligan-04367.webp" alt="Bonbonne Culligan de 5 gallons" loading="lazy"></div></div>
    <div class="st"><div class="tx"><div class="y">2015</div><div class="w">Frooty</div></div><div class="pic"><img src="../img/frooty-04323.webp" alt="Jus Frooty" loading="lazy"></div></div>
    <div class="st"><div class="tx"><div class="y">2018</div><div class="w">Brizz</div></div><div class="pic"><img src="../img/brizz-04319.webp" alt="Thé glacé Brizz" loading="lazy"></div></div>
    <div class="st"><div class="tx"><div class="y">2022</div><div class="w">Active</div></div><div class="pic"><img src="../img/active-09382.webp" alt="Active" loading="lazy"></div></div>
    <div class="st"><div class="tx"><div class="y">2026</div><div class="w">Culligan</div></div><div class="pic"><img src="../img/culligan-04299.webp" alt="Bouteille Culligan 20 oz transparente" loading="lazy"></div></div>
  </div>
</section>

{tp('Notre futur', 'Et le meilleur reste à venir', """<p>Nos projets d'avenir dans notre « Monde de Bien-Être » prennent en compte la satisfaction continue de nos consommateurs, nos collaborateurs, nos parties prenantes et notre communauté. Notre vision est d'aspirer à un monde de bien-être.</p>
<p>Nos plans d'expansion prévoient de passer d'une énergie 100 % fossile à un mix énergétique composé de 80 % d'énergie solaire et de 20 % d'énergie fossile. Nous comptons également accroître notre capacité de production et diversifier nos marques, tout en explorant des moyens innovants de desservir les marchés à l'étranger. Cette expansion est conçue de manière holistique : les membres de notre équipe sont pleinement impliqués dans la croissance de l'entreprise et se voient offrir des opportunités de grandir avec la CBC.</p>
<p>Toutes les parties prenantes continueront à bénéficier de marques solides et d'un système de distribution fiable.</p>
<p><b>Nous sommes reconnaissants envers nos consommateurs, clients et partenaires pour leur confiance, leur soutien et collaboration continus. Nous sommes très fiers du travail que nous avons accompli. Et le meilleur reste à venir.</b></p>""", 'team-courtyard.webp', "L'équipe de direction de la CBC", 'line-production-2.webp', 'Ligne de production de jus Frooty', rev=True, pg='histoire')}
{nxt('vision-et-mission', 'Vision et mission', 'var(--green)')}
''')

# ---------------------------------------------------------------- VISION
P['vision-et-mission'] = ('Vision et mission', "La vision et la mission de la Caribbean Bottling Company : nous aspirons à un monde de bien-être.", f'''
<section class="wrap phero">
  <h1>Vision et mission</h1>
</section>
<!-- Oct 26 (Yann): kept simple like the cbc.ht page: headings and text in one reading column, cbc.ht text verbatim -->
<section class="wrap simple" aria-label="Vision et mission">
  <h2 id="h-vis">Notre vision</h2>
  <p>« Nous aspirons à un monde de bien-être ».</p>

  <h2 id="h-mis">Notre mission</h2>
  <p>« La mission de la CBC est d'améliorer la qualité de vie des populations en répondant aux besoins de chaque style de vie de s'hydrater, se nourrir, se rafraîchir et se détendre. Nous nous efforçons chaque jour d'être un modèle dans l'industrie et un partenaire de choix pour toutes les parties prenantes ».</p>

  <!-- Nov 13: Daina on WhatsApp: "On garde les valeurs" -->
  <h2 id="h-val">Nos valeurs</h2>
  <p>Cet engagement repose sur des piliers fondamentaux :</p>
  <ul>
    <li>La satisfaction des clients</li>
    <li>La qualité du produit et du service</li>
    <li>L'intégrité</li>
    <li>La responsabilité (une entreprise citoyenne)</li>
    <li>L'amélioration continue et l'innovation</li>
  </ul>

  <h2 id="h-pdg">Mot du PDG</h2>
  <p>En tant que Président Directeur Général de CBC, je m'engage à fournir les ressources nécessaires pour la mise en place du Système de Management de la Qualité et de la Sécurité des Denrées Alimentaires.</p>
  <p>J'ai mis en place un département d'Assurance Qualité et Sécurité des Denrées Alimentaires qui est responsable de la mise en œuvre du système et qui me rend compte régulièrement de son état et de tout besoin d'amélioration.</p>
  <p>J'appelle l'ensemble de l'équipe à s'impliquer pour la réalisation de cette démarche afin que toutes nos parties intéressées soient satisfaites et que nous conservions notre image de marque en faisant preuve de proactivité, de fiabilité, de rapidité et d'écoute fidèle.</p>
  <p>J'attends aussi de chacun qu'il s'engage à améliorer durablement le niveau de qualité au sein de l'organisation et qu'il s'acquitte de ses responsabilités vis-à-vis de la sécurité des denrées alimentaires. Je demande à chaque responsable de décliner cette politique conformément aux axes cités ci-dessus et à l'ensemble de nos collaborateurs de suivre cette voie.</p>
  <p class="sign"><b>Gaetan Barrau</b><br>Président Directeur Général · 22/09/2026</p>
</section>
{nxt('monde-de-bien-etre', 'Monde de bien-être', 'var(--navy)')}
''')

# ---------------------------------------------------------------- MONDE DE BIEN-ETRE
P['monde-de-bien-etre'] = ('Monde de bien-être', "À la CBC, nous nous engageons à promouvoir un « Monde de Bien-Être ».", f'''
<!-- Oct 27 (Yann picked option 3): real photo hero. Photo: unsplash.com/photos/RBYF6nWI_qU (was iPcacKRmMGM) (Unsplash License, free commercial use), see assets/stock/SOURCES.md -->
<section class="phi" aria-labelledby="h1">
  <picture><source media="(max-width:700px)" srcset="../img/bien-etre-bananier-900.webp"><img src="../img/bien-etre-bananier.webp" alt="Feuilles de bananier au soleil sous un ciel bleu" width="2000" height="1125" fetchpriority="high"></picture>
  <div class="wrap"><div class="tx">
    <div class="k">À propos</div>
    <h1 id="h1">Un <span class="nw">«&nbsp;Monde&nbsp;de</span> <span class="nw">Bien&#8209;Être&nbsp;»</span></h1>
    <p class="lead">Une mentalité qui se reflète dans notre culture d'entreprise et dans nos produits sains.</p>
  </div></div>
</section>

{tp('Notre engagement', 'Une mentalité, une culture.', """<p>À la CBC, nous nous engageons à promouvoir un « Monde de Bien-Être ». Cette mentalité se reflète dans notre culture d'entreprise ainsi que dans la conception de nos produits sains.</p>
<p>Dans notre « Monde de Bien-Être » nous respectons des pratiques écologiques et durables, telles que le recyclage et notre projet solaire.</p>
<p><b>Avec assurance, nous affirmons que « Monde de Bien-Être » assoit notre conviction que nous faisons la différence et contribuons au développement du pays.</b></p>""", 'team-garden.webp', "L'équipe de direction de la CBC", 'band-brizz.webp', 'Bouteille de thé glacé Brizz')}



<section class="prio" aria-labelledby="h-prio">
  <div class="wrap grid">
    <div><div class="k" style="color:var(--green)">Nos priorités</div>
      <h2 id="h-prio">Dans notre <span class="g">«&nbsp;Monde de <span style="white-space:nowrap">bien&#8209;être</span>&nbsp;»</span>, nous priorisons</h2></div>
    <ol>
      <li>La satisfaction continue de nos consommateurs.</li>
      <li>Les boissons de qualité.</li>
      <li>Un système de distribution fiable.</li>
      <li>Une chaîne d'approvisionnement durable utilisant 35&nbsp;% moins de plastique, et une énergie qui viendra en majorité du solaire.</li>
      <li>Le développement de la communauté.</li>
    </ol>
  </div>
</section>

<section class="wrap" style="padding-bottom:var(--sec)" aria-label="Pour aller plus loin">
  <div class="links">
    <a href="../controle-de-qualite/" style="--c:var(--cul)"><div><b>Contrôle de qualité</b><span>Les plus hauts standards de qualité.</span></div><em aria-hidden="true">→</em></a>
    <a href="../communaute/" style="--c:var(--green)"><div><b>Communauté</b><span>Création d'emploi et responsabilité sociale.</span></div><em aria-hidden="true">→</em></a>
    <a href="../vision-et-mission/" style="--c:var(--frooty)"><div><b>Vision et mission</b><span>Nous aspirons à un monde de bien-être.</span></div><em aria-hidden="true">→</em></a>
  </div>
</section>
''')

# ---------------------------------------------------------------- EQUIPE
TEAM = [  # (photo, name as on cbc.ht, title, interview video id, colour)
    ('gaetan-barrau-v10', 'Gaetan Barrau', 'Président Directeur Général', 'NqqEG5CwD9s', 'var(--navy)'),  # Oct 26: layout 2 (Yann), all 9 together, PDG first
    ('ann-isabel-scott-v10', 'Ann Isabel Scott', 'Vice-Présidente Assurance Qualité, Recherche et Développement', 'SaiRd-8rRdw', 'var(--cul)'),
    ('tamara-guerin-barrau-v10', 'Tamara Guérin Barrau', 'Vice-Présidente Administration et Finances', 'LFdMkEyK0fQ', 'var(--frooty)'),
    ('sagine-anglade-rolle-v10', 'Sagine Anglade Rolle', 'Directrice des Ventes et Distribution', '', 'var(--brizz)'),
    ('balkiss-menuau-v10', 'Balkiss Menuau', 'Vice-Présidente Ressources Humaines', '', 'var(--active)'),
    ('kettelyne-joseph-v10', 'Kettelyne Joseph', 'Directrice Comptable', '', 'var(--green)'),
    ('israel-del-orbe-v10', 'Israël Del Orbe', 'Directeur Technique', '', 'var(--cul)'),
    ('emmanuel-sainvil-v10', 'Emmanuel Sainvil', 'Directeur des Opérations', '', 'var(--frooty)'),
    ('daina-prophete-docteur-v10', 'Daïna Prophète-Docteur', 'Directrice Marketing et Communication', 'jsGvWphvFXo', 'var(--brizz)'),
]
team_html = ''.join(
    f'<figure style="--c:{c}"><div class="ph"><img src="../img/team/{p}.webp" alt="{n}" width="720" height="900" loading="lazy"></div>'
    f'<figcaption><b>{n}</b><span>{t}</span>' +
    # Nov 18 (Tamara): no interview links on the team page (not everyone has one)
    '</figcaption></figure>' for p, n, t, v, c in TEAM)
P['notre-equipe'] = ('Notre équipe', "La direction de la Caribbean Bottling Company.", f'''
<section class="wrap phero">
  {crumb('CBC', 'histoire', 'Notre équipe')}
  <h1>Équipe de direction</h1>
</section>

<section class="wrap sec tight" aria-label="La direction de la CBC">
  <div class="team team9">{team_html}</div>
</section>

<a class="yt" href="../media/" style="margin-top:0">
  <div><div class="k" style="color:#7FD3A3">Média</div><b style="margin-top:12px">Rencontrez notre équipe en vidéo.</b></div>
  <span class="pill">Voir les vidéos</span>
</a>
''')

# ---------------------------------------------------------------- QUALITE
P['controle-de-qualite'] = ('Contrôle de qualité', "Les plus hauts standards de qualité : IBWA, AFAQ ISO 9001.", f'''
<section class="fb" style="margin-top:clamp(16px,2vw,28px)">
  <img src="../img/line-production-2.webp" alt="Bouteilles de jus Frooty sur la ligne de production de la CBC" width="1012" height="570">
  <div class="in">
    
    <h1>Les plus hauts standards de qualité.</h1>
  </div>
</section>

{tp('Notre laboratoire', 'Rigoureusement et régulièrement testés.', """<p>Ancrés dans notre désir de maintenir un « Monde de Bien-Être », nous nous efforçons d'avoir les plus hauts standards de qualité. Nos produits sont rigoureusement et régulièrement testés dans notre laboratoire pour assurer la sûreté.</p>
<p>De plus, notre eau Culligan respecte les critères de qualité de la IBWA (International Bottled Water Association). Nos produits en formats 15 et 20 oz sont conçus et fabriqués sous système de management de la qualité certifié AFAQ ISO 9001.</p>
<div class="chips"><span>IBWA</span><span>AFAQ ISO 9001</span></div>""", 'lab-technicienne.webp', 'Une technicienne au laboratoire de contrôle de qualité de la CBC')}

<section class="made-band"><p>Nous travaillons à ce que le concept «&nbsp;<span>Made in Haiti</span>&nbsp;» devienne symbole de qualité dans l'esprit des Haïtiens et à travers le monde.</p></section>

{tp('Notre politique', 'Politique Qualité et Sécurité des Denrées Alimentaires', """<p>Caribbean Bottling Company (CBC) S.A. est une entreprise haïtienne qui fabrique et commercialise de l'eau traitée et des boissons aromatisées depuis plus de 50 ans. Soucieux de satisfaire et de dépasser les attentes de nos clients et parties intéressées, nous restons à l'écoute de leurs besoins et leur offrons des boissons saines, en intégrant le management de la qualité et de la sécurité alimentaire au cœur de notre stratégie. La CBC est certifiée ISO 9001 et travaille à obtenir la certification ISO 22000, dont 60&nbsp;% des exigences sont déjà remplies.</p>
<p>Nous nous engageons donc à la bonne mise en œuvre et à l'amélioration continue de notre Système de Management de la Qualité et de la Sécurité des Denrées Alimentaires qui est constamment monitoré et évalué sur la base d'indicateurs de performance afin d'en assurer l'efficacité.</p>""", '', '', hid='h-pol')}
{nxt('communaute', 'Communauté', 'var(--green)')}
''')

# ---------------------------------------------------------------- COMMUNAUTE
P['communaute'] = ('Communauté', "CBC emploie plus de 600 personnes et génère plus de 3 000 emplois indirects.", f'''
<section class="wrap phero">
  {crumb('CBC', 'histoire', 'Communauté')}
  <h1>Gagner sa vie de manière <span class="g">durable et digne.</span></h1>
</section>

<section class="inset panel green" aria-labelledby="h-emp">
  <div class="ed">
    <div><div class="k" style="color:#C9F0D8">Création d'emploi</div><h2 class="h2" id="h-emp" style="font-size:clamp(34px,3.4vw,52px)">L'impact positif de notre entreprise.</h2></div>
    <p class="muted" style="font-size:19px">À la CBC, nous sommes témoins de l'impact positif de notre entreprise sur la communauté. La compagnie permet à beaucoup de gens de gagner leur vie de manière durable et digne. CBC emploie plus de 600 personnes et génère plus de 3 000 emplois indirects grâce à son réseau de distribution.</p>
  </div>
  <div class="figs2">
    <div><b data-n="600" data-s="+">600+</b><span>personnes employées par la CBC</span></div>
    <div><b data-n="3000" data-s="+">3 000+</b><span>emplois indirects grâce à notre réseau de distribution</span></div>
  </div>
</section>

{tp('Responsabilité sociale', 'Conscients des besoins de notre communauté.', """<p>Conscients des besoins environnementaux de notre communauté, nous avons développé des programmes de responsabilité sociale en partenariat avec les municipalités ainsi que des organisations locales. Nous facilitons l'accès à l'eau dans les communautés défavorisées en creusant des puits. Nous investissons dans plusieurs activités écologiques, notamment dans divers programmes d'agroforesterie et de reboisement.</p>""", 'communaute-distribution-2021.webp', "Distribution d'eau Culligan par l'équipe de la CBC", hid='h-rs', pg='communaute')}

{tp('Environnement', 'Moins de plastique, plus de durabilité.', """<p>Notre unité de recyclage sur place déchiquète 300 000 livres de plastique chaque année que nous exportons. Nos investissements en appareils de pointe réduisent la pollution sonore, notre empreinte carbone et utilisent 35% moins de plastique. En parallèle, nous développons un projet solaire qui s'inscrit dans notre engagement à long terme pour une production plus responsable et durable.</p>""", '', '', pg='communaute')}
{nxt('temoignages', 'Carrières', 'var(--navy)')}
''')

# ---------------------------------------------------------------- PRODUCTS
def bottles(lst):
    return ''.join(f'<img src="../img/{f}.webp" alt="{a}" style="--h:{h};--r:{r}" width="{w}" height="900"' + (' fetchpriority="high"' if i == 0 else '') + '>'
                   for i, (f, a, h, r, w) in enumerate(lst))


def others(cur):
    data = {'culligan': ('Eau purifiée', 'var(--cul)', '#fff', 'culligan-04299'), 'brizz': ('Thé glacé', 'var(--brizz)', 'var(--brizz-ink)', 'brizz-04319'),
            'frooty': ('Jus', 'var(--frooty)', '#fff', 'frooty-04302'), 'active': ('Isotonique', 'var(--active)', '#fff', 'active-09461')}
    names = dict((k, n) for k, n, _ in PRODUCTS)
    cards = ''.join(f'<a href="../{k}/" style="--c:{c};--ink:{ink}"><b><small>{cat}</small>{names[k]}</b><img src="../img/{img}.webp" alt="" loading="lazy"></a>'
                    for k, (cat, c, ink, img) in data.items() if k != cur)
    return f'''<section class="wrap sec" aria-labelledby="h-oth"><div class="k" style="color:var(--green)">Nos produits</div><h2 class="h2" id="h-oth" style="margin-bottom:clamp(30px,4vw,56px)">Les autres marques.</h2><div class="others">{cards}</div></section>'''


def ask():
    """v6 (Yann, Oct 23): closing block on every product page."""
    return ('<section class="wrap ask" aria-labelledby="h-ask"><div class="ask-in">'
            '<h2 class="h2" id="h-ask">Une question ou une commande&nbsp;?</h2>'
            '<div class="ask-a"><a class="pill navy" href="../contact/">Contactez-nous</a>'
            '<a class="ask-tel" href="tel:+50937021701"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.6a1 1 0 0 1-.25 1z" fill="currentColor"/></svg>+509 3702-1701</a></div>'
            '</div></section>')


PHOTOS = {'culligan': ('plant-line.webp', "Bouteilles Culligan sur la ligne d'embouteillage de la CBC", 'band-culligan-5gal.webp', 'Bonbonne Culligan de 5 gallons'),
          'brizz': ('shelf-brizz.webp', 'Bouteille de thé glacé Brizz', 'shelf-brizz.webp', 'Bouteille de Brizz'),
          'frooty': ('line-production-1-v2.webp', 'Ligne de production de jus Frooty', 'shelf-frooty.webp', 'Bouteille de Frooty'),
          'active': ('shelf-active.webp', 'Bouteille Active', '', '')}


PHERO = {}

# Oct 26 (Yann): brand socials like cbc.ht (same accounts cbc.ht links on each product page)
FB_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.5 21v-7.5h2.5l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.5V4.4c-.3 0-1.2-.1-2.2-.1-2.2 0-3.7 1.3-3.7 3.8v2.4H8v3h2.6V21h2.9z"/></svg>'
IG_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 7.3A4.7 4.7 0 1 0 12 16.7 4.7 4.7 0 0 0 12 7.3zm0 7.7a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm6-7.9a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0zM21 8.1c-.1-1.5-.4-2.8-1.5-3.9S17.1 2.8 15.6 2.7C14.1 2.6 9.9 2.6 8.4 2.7 6.9 2.8 5.6 3.1 4.5 4.2S3.1 6.6 3 8.1c-.1 1.5-.1 5.7 0 7.2.1 1.5.4 2.8 1.5 3.9s2.4 1.4 3.9 1.5c1.5.1 5.7.1 7.2 0 1.5-.1 2.8-.4 3.9-1.5s1.4-2.4 1.5-3.9c.1-1.5.1-5.7 0-7.2zm-2 9.1a3 3 0 0 1-1.7 1.7c-1.2.5-4 .4-5.3.4s-4.1.1-5.3-.4a3 3 0 0 1-1.7-1.7c-.5-1.2-.4-4-.4-5.3s-.1-4.1.4-5.3A3 3 0 0 1 6.7 4.9c1.2-.5 4-.4 5.3-.4s4.1-.1 5.3.4a3 3 0 0 1 1.7 1.7c.5 1.2.4 4 .4 5.3s.1 4.1-.4 5.3z"/></svg>'
SOCIAL = {'culligan': [('Facebook', 'https://www.facebook.com/cbcculligan/'), ('Instagram', 'https://www.instagram.com/culligan_cbc/')],
          'brizz': [('Instagram', 'https://www.instagram.com/brizz_cbc/')],
          'frooty': [('Facebook', 'https://www.facebook.com/frooty.cbc/'), ('Instagram', 'https://www.instagram.com/frooty.cbc/'), ('TikTok', 'https://www.tiktok.com/@frooty.cbc')],
          'cbc': [('LinkedIn', 'https://www.linkedin.com/company/caribbean-bottling-company-s-a/')],  # Nov 11 (Daina): Frooty TikTok + CBC LinkedIn
          'active': [('Instagram', 'https://www.instagram.com/active.cbc/')]}


TT_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.6 3c.3 2.2 1.6 3.6 3.9 3.8v2.6c-1.4.1-2.6-.3-3.9-1.1v5.6c0 6.8-7.4 9-10.4 4.1-1.9-3.1-.7-8.6 5.5-8.8v2.7c-.5.1-1 .2-1.4.4-1.4.5-2.2 1.4-2 3 .4 3 6 3.9 5.5-2V3h2.8z"/></svg>'
LI_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.9 8.8H3.6V20h3.3V8.8zM5.2 3.5a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 0 0 0-3.8zM20.4 13.6c0-3-.6-5.1-4.1-5.1-1.7 0-2.8.9-3.2 1.8h-.1V8.8H9.9V20h3.3v-5.5c0-1.5.3-2.9 2.1-2.9s1.8 1.7 1.8 3V20h3.3v-6.4z"/></svg>'
SOC_SVG = {'Facebook': FB_SVG, 'Instagram': IG_SVG, 'TikTok': TT_SVG, 'LinkedIn': LI_SVG}

def soc(key, title):
    return '<div class="soc">' + ''.join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{title} sur {n} (nouvel onglet)">{SOC_SVG[n]}</a>' for n, u in SOCIAL[key]) + '</div>'


def product(key, cls, logo, lw, lh, kicker, h1, h1lang, lead, meta, btl, specs, story_h, story, feature, title, desc, more=None):
    """more = (kicker, title, text, photo, alt): a second text+photo block (Oct 23: less text per block). Storage line goes to the last block."""
    storage = dict(specs).get('Conservation', '')
    photos = PHOTOS[key]
    st = f'<p class="note">{storage}</p>' if storage else ''
    lang = f' lang="{h1lang}"' if h1lang else ''
    PHERO[key] = f'''<section class="pp {cls}" style="margin-top:clamp(16px,2vw,28px)">
  <div class="t">
    <img class="bl" src="../img/{logo}" alt="{title}" width="{lw}" height="{lh}">
    <div class="k">{kicker}</div>
    <h2 data-h1{lang} style="margin-top:16px">{h1}</h2>
    <p class="lead">{lead}</p>
    <div class="meta">{''.join(f'<span>{m}</span>' for m in meta)}</div>
    <a class="pill go" href="../{key}/">Découvrir {title}</a>
  </div>
  <a class="ph" href="../{key}/" tabindex="-1" aria-hidden="true"><div class="disc"></div><div class="bottles">{bottles(btl)}</div></a>
</section>'''
    P[key] = (title, desc, f'''
<section class="pp {cls}" style="margin-top:clamp(16px,2vw,28px)">
  <div class="t">
    
    <img class="bl" src="../img/{logo}" alt="{title}" width="{lw}" height="{lh}">
    <div class="k">{kicker}</div>
    <h1{lang} style="margin-top:16px">{h1}</h1>
    <p class="lead">{lead}</p>
    <div class="meta">{''.join(f'<span>{m}</span>' for m in meta)}</div>
    {soc(key, title)}
  </div>
  <div class="ph"><div class="disc"></div><div class="bottles">{bottles(btl)}</div></div>
</section>

{tp('À propos', story_h, story + ('' if more else st), photos[0], photos[1], hid='h-spec', pg=key)}
{tp(more[0], more[1], more[2] + st, more[3], more[4], rev=True, pg=key) if more else ''}
{feature}
{ask()}
{others(key)}
''')


CUL_P1 = """<p>En 1973, Sada et Debrosse, devenue plus tard Caribbean Bottling Company S.A. (CBC), est la première société en dehors des États-Unis ayant reçu la licence pour embouteiller de l'eau sous le label Culligan, leader mondial dans le traitement de l'eau.</p>
<p>Depuis plus de 50 ans, Culligan est et demeure la meilleure eau. Pure et Simple. Nous embouteillons l'eau Culligan pour toutes occasions de consommations : en format 20 oz., 1.5 L et 5 gallons.</p>
<p>Notre bouteille de 20 oz est maintenant transparente&nbsp;: plus facile à recycler et plus respectueuse de l'environnement.</p>"""
CUL_P2 = """<p>L'eau Culligan est une eau purifiée qui provient de la nappe phréatique profonde et qui subit un traitement par osmose inverse. Ce traitement est effectué par des systèmes de filtration Culligan de haute qualité qui permettent d'enlever 99% des matières en suspension et ozonée pour prévenir tout risque de contamination microbienne.</p>
<p>L'eau Culligan suit les règlements et standards de IBWA (International Bottled Water Association) et de l'OMS (Organisation Mondiale de la Santé).</p>"""
product('culligan', 'p-cul', 'logo-culligan-white.webp', 530, 160, 'Eau purifiée · depuis 1973', 'Pure et Simple.', '',
        "Depuis plus de 50 ans, Culligan est et demeure la meilleure eau.", ['20 oz', '1.5 L', '5 gallons'],
        [('culligan-04367', 'Bonbonne Culligan de 5 gallons', '640px', '-3deg', 463), ('culligan-04208', 'Bouteille Culligan de 1.5 L', '430px', '0deg', 262), ('culligan-04299', 'Bouteille Culligan de 20 oz', '310px', '6deg', 263)],
        [('Conservation', "Gardez dans un endroit sec à l'abri du soleil. À consommer de préférence dans les 12 mois suivant la date de production inscrite sur la bouteille.")],
        'La meilleure eau, depuis 1973.', CUL_P1,
        '''<section class="inset panel navy" aria-labelledby="h-steps">
  <div class="k" style="color:#8FC3FF">Du sous-sol à la bouteille</div><h2 class="h2" id="h-steps">Comment l'eau Culligan est purifiée.</h2>
  <div class="steps s7">
    <div><b>Nappe phréatique</b><span>L'eau Culligan provient de la nappe phréatique profonde.</span></div>
    <div><b>Filtres à sable</b><span>Retiennent les particules et les impuretés.</span></div>
    <div><b>Filtres à charbon</b><span>Retirent le chlore, les odeurs et les goûts indésirables.</span></div>
    <div><b>Injection antiscalant</b><span>Empêche le calcaire de se déposer sur les membranes.</span></div>
    <div><b>Osmose inverse</b><span>Enlève 99&nbsp;% des matières en suspension.</span></div>
    <div><b>Ultra violet</b><span>La lumière UV élimine les bactéries et les virus.</span></div>
    <div><b>Ozonation</b><span>Pour prévenir tout risque de contamination microbienne.</span></div>
  </div>
</section>''',
        'Culligan', "L'eau Culligan, embouteillée en Haïti par la CBC depuis 1973. Pure et Simple. 20 oz, 1.5 L et 5 gallons.",
        more=('Purification', 'Une eau purifiée qui respecte les standards de qualité.', CUL_P2, 'band-culligan.webp', 'Bouteille Culligan de 1.5 L'))

product('brizz', 'p-brizz', 'logo-brizz.webp', 372, 200, 'Thé glacé · depuis 2018', 'Rafrechi lespriw ak yon te glase Brizz.', 'ht',
        "La détente dont vous avez besoin dans votre journée.", ['Mangue', 'Vitamine C', '15 oz'],
        [('brizz-04319', 'Bouteille de thé glacé Brizz à la mangue', '680px', '8deg', 252)],
        [('Conservation', "Gardez dans un endroit sec à l'abri du soleil. À consommer de préférence dans les 6 mois suivant la date de production inscrite sur la bouteille.")],
        'Paix et sérénité.',
        '''<p>En 2018, nous avons lancé un thé glacé, une catégorie de boisson relativement nouvelle sur le marché haïtien à l'époque.</p>
<p>Un thé glacé léger à la saveur de «&nbsp;mango batis&nbsp;» du Cap&#8209;Haïtien, avec un extrait de thé naturel et de la vitamine C. La détente dont vous avez besoin dans votre journée.</p>
<p><span lang="ht">Rafrechi lespriw ak yon te glase Brizz.</span></p>''',
        '',
        'Brizz', "Brizz, le thé glacé léger à la mangue de la CBC, avec de la vitamine C. Rafrechi lespriw ak yon te glase Brizz.")  # Nov 11 (Daina): Belo removed, no longer ambassador

product('frooty', 'p-frooty', 'logo-frooty.webp', 422, 160, 'Jus · depuis 2015', 'Se Gou Fwi A Menm!', 'ht',
        "Frooty est une boisson qui excite le palais.", ['5 saveurs', 'Vitamines A et B12', '15 oz'],
        [('frooty-04332', 'Frooty Citrus Punch', '470px', '-8deg', 261), ('frooty-04323', 'Frooty Punch Tropical', '600px', '-2deg', 255), ('frooty-04302', 'Frooty Raisin', '560px', '4deg', 252), ('frooty-04309', 'Frooty Goyave Ananas', '460px', '9deg', 250)],
        [('Conservation', "Gardez dans un endroit sec à l'abri du soleil. À consommer de préférence dans les 6 mois suivant la date de production inscrite sur la bouteille.")],
        'Le goût des fruits.',
        '''<p>Dans le souci d'élargir notre portefeuille de produits, nous avons entrepris depuis 2014 des recherches de marché qui ont permis d'aboutir au lancement en 2015 du jus Frooty.</p>
<p>Frooty est une boisson à saveur de fruits avec une faible teneur en sucre auxquelles des vitamines ont été ajoutées.</p>''',
        '''<section class="inset panel" style="background:var(--cream-d)" aria-labelledby="h-vit">
  <div class="k" style="color:var(--green)">Vitamines ajoutées</div><h2 class="h2" id="h-vit" style="margin-bottom:clamp(24px,3vw,40px)">Ce que contient Frooty.</h2>
  <div class="vit">
    <div><b>A</b><p>La vitamine A, contenue dans le Jus Frooty, est essentielle à la vision, à la croissance des bronches, des intestins ou encore de la peau. Elle intervient également dans la croissance osseuse et dans les mécanismes immunitaires.</p></div>
    <div><b>B12</b><p>La vitamine B12 est une vitamine hydrosoluble essentielle au fonctionnement normal du cerveau, du système nerveux et à la formation du sang.</p></div>
  </div>
</section>''',
        'Frooty', "Frooty, la boisson à saveur de fruits de la CBC, avec des vitamines ajoutées. Cinq saveurs. Se Gou Fwi A Menm!",
        more=('Cinq saveurs', "Préparé selon les plus hauts standards de qualité.", '''<p>Le jus Frooty est préparé selon les normes de qualité les plus rigoureuses, avec une eau traitée, purifiée et exempte de toute bactérie grâce à un traitement par ultraviolets.</p>
<p>Disponible en cinq saveurs (Citrus Punch, Goyave Ananas, Pomme Rouge, Punch Tropical, Raisin) en format 15 oz. Frooty est une boisson qui excite le palais… <span lang="ht">Se Gou Fwi A Menm!</span></p>''',
              'shelf-frooty.webp', 'Bouteille de Frooty'))

product('active', 'p-active', 'logo-active-white.webp', 396, 120, 'Isotonique · depuis 2022', 'Hydraté, en santé et actif&nbsp;!', '',
        "Pour les sportifs comme pour les non sportifs : le boost nécessaire pour une journée productive.", ['Tropical Punch', 'Tangerine', '15 oz'],
        [('active-09461', 'Active Tropical Punch', '560px', '-7deg', 251), ('active-09382', 'Active Tangerine', '640px', '6deg', 251)],
        [],
        'Le boost pour une journée productive.',
        '''<p>En 2022, la Caribbean Bottling Company a fièrement lancé une nouvelle boisson, fruit de recherches approfondies menées auprès de ses fidèles clients et consommateurs.</p>
<p>ACTIVE est une boisson isotonique, un remontant qui contient des propriétés hydratantes et qui est fortifiée avec les vitamines et minéraux ci-dessous.</p>''',
        '''<section class="inset panel navy" aria-labelledby="h-min">
  <div class="k" style="color:#FFB25C">Vitamines et minéraux</div><h2 class="h2" id="h-min">Fortifiée pour l'effort.</h2>
  <div class="minis">
    <div><b>Potassium</b><p>Il contribue notamment au fonctionnement normal du système nerveux, à une fonction musculaire normale et au maintien d'une pression sanguine normale.</p></div>
    <div><b>B1, B3, B6, B12</b><p>Les vitamines B1, B3 (niacine), B6 et B12 qui aident à lutter contre la fatigue et facilitent la transformation des nutriments en énergie.</p></div>
    <div><b>Magnésium</b><p>Le magnésium est un minéral essentiel à la formation d'une bonne structure osseuse en facilitant l'absorption du calcium dans le corps. Il aide aussi à améliorer la performance sportive et à réduire la fatigue.</p></div>
    <div><b>Calcium</b><p>Le calcium intervient principalement dans la formation et la solidité des os et des dents en association avec la vitamine D.</p></div>
  </div>
</section>''',
        'Active', "Active, la boisson isotonique de la CBC, fortifiée en vitamines et minéraux. Tropical Punch et Tangerine.",
        more=('Pour tous', 'Hydraté, en santé et actif.', '''<p>Active a pour but, de favoriser l'apport d'eau, de minéraux et de nutriments pour faciliter le remplacement de ce que l'organisme utilise pendant l'effort. Elle facilite la réhydratation tout en contribuant à une bonne assimilation des particules nécessaires pour soutenir l'effort.</p>
<p>Disponible en deux saveurs (Tropical Punch et Tangerine) en format 15 oz. C'est un produit destiné aux sportifs comme aux non sportifs et tout un chacun y trouvera le boost nécessaire pour une journée productive.</p>
<p><b>ACTIVE vous garde hydraté, en santé et actif !</b></p>''',
              'active-pair.webp', 'Bouteilles Active Tropical Punch et Tangerine'))

# ---------------------------------------------------------------- TEMOIGNAGES
Q = [
    ("<span lang=\"ht\">Tout bagay ap bien mache. M renmen CBC anpil. Li pèmèt mwen pran swen fanmi'm. Tout moun CBC respekte moun. Mwen la depi 2005 pèson poko fè'm anyen ki deranje'm.</span>", 'Manouchka Dermosier', '21 ans à la CBC', 'var(--green)', 'testi-manouchka-dermosier'),
    ("La CBC se distingue par l'importance qu'elle accorde à la famille et à l'équilibre entre la vie professionnelle et la vie personnelle. Je suis à la CBC depuis 7 ans ; je m'y sens motivée et valorisée. La culture conviviale crée un climat de confiance où l'on se sent engagé à donner le meilleur de nous-mêmes pour avancer ensemble. La CBC me permet ainsi de m'épanouir pleinement, tant sur le plan professionnel que personnel.", 'Daïna Prophète-Docteur', 'Directrice Marketing et Communication', 'var(--cul)', 'daina-prophete-docteur'),
    ("À la CBC j'ai eu l'opportunité de pousser mes limites professionnelles, d'apprendre de nouvelles choses sous la supervision de mes supérieurs hiérarchiques chevronnés et qualifiés, avec l'accompagnement des collègues géniaux. Comme nous le disons souvent, la CBC n'est pas seulement une compagnie mais une belle et grande famille dont je suis fière de faire partie.", 'Stéphanie Mathurin', '7 ans à la CBC', 'var(--frooty)', 'testi-stephanie-mathurin'),
    ("Bientôt un an déjà que j'ai rejoint la Caribbean Bottling Company, et je suis ravie de faire partie de cette grande famille. Dès mes débuts, j'ai été accueillie dans un environnement de travail positif, motivant et collaboratif, où l'esprit d'équipe et le respect sont des valeurs vécues au quotidien.", 'Guiliani Di Antonella Bruno', 'Coordonnatrice Marketing et Communication', 'var(--active)', 'testi-antonella-bruno-v2'),
    ("En tenant compte de mes expériences à la CBC, je peux dire que la CBC est une compagnie innovatrice qui améliore ses processus et ses produits pour mieux servir les clients.", 'Dieunathan Augustin', '16 ans à la CBC', 'var(--green)', 'testi-dieunathan-augustin'),
]
# Nov 11 (Daina): her testimonial uses her photo from the team page; others get photos when she sends them
tq = ''.join(f'<figure style="--c:{c}"><div class="qm" aria-hidden="true">«</div><blockquote>{t}</blockquote><figcaption>' + (f'<img class="av" src="../img/team/{ph}.webp" alt="" width="64" height="64" loading="lazy">' if ph else '<i></i>') + f'<div><b>{n}</b><span>{r}</span></div></figcaption></figure>' for t, n, r, c, ph in Q)
P['temoignages'] = ('Témoignages', "Ce que nos collaborateurs disent de leur travail à la Caribbean Bottling Company.", f'''
<section class="wrap phero">
  {crumb('Travailler à la CBC', 'temoignages', 'Témoignages')}
  <h1>Une belle et <span class="g">grande famille.</span></h1>
  <p class="lead">Nos collaborateurs racontent leur CBC.</p>
</section>


<section class="wrap sec" aria-label="Témoignages">
  <div class="tq">{tq}</div>
</section>

<a class="yt" href="../offre-d-emploi/" style="background:var(--green)">
  <div><div class="k" style="color:#C9F0D8">Offre d'emploi</div><b style="margin-top:12px">Envie de nous rejoindre&nbsp;?</b></div>
  <span class="pill" style="background:#fff;color:var(--green)">Voir les offres</span>
</a>
''')

# ---------------------------------------------------------------- OFFRE D'EMPLOI
# Nov 24 (security review M1): Cloudflare Turnstile on both forms. Paste the PUBLIC site key here (Cloudflare > Turnstile, hostnames
# cbc-review-ygb.pages.dev, cbc.ht, www.cbc.ht). The secret key goes in Cloudflare Pages as TURNSTILE_SECRET. Empty = no widget, forms do not send.
TURNSTILE_SITEKEY = ''
TS_DIV = f'<div class="cf-turnstile" data-sitekey="{TURNSTILE_SITEKEY}" data-language="auto" style="margin:14px 0"></div>' if TURNSTILE_SITEKEY else ''

P['offre-d-emploi'] = ("Offre d'emploi", "Les offres d'emploi de la Caribbean Bottling Company. Candidature spontanée.", f'''
<section class="wrap phero">
  {crumb('Travailler à la CBC', 'temoignages', "Offre d'emploi")}
  <h1>Grandir <span class="g">à la CBC.</span></h1>
  <p class="lead">Nos plans d'expansion visent à développer chez nos employés de nouvelles capacités qui leur permettront de grandir à la CBC.</p>
</section>

<!-- Oct 26 (Yann): "Offres ouvertes" row removed; the page goes straight to the application form -->

<section class="wrap sec" id="formulaire" aria-labelledby="h-form">
  <div class="apply">
    <div class="apply-t">
      <div class="k" style="color:var(--green)">Candidature spontanée</div>
      <h2 class="h2" id="h-form">Formulaire de dépôt de candidature</h2>
      <div class="prose" style="margin-top:20px">
        <p>Rejoignez CBC, leader dans la distribution de boissons en Haïti, et contribuez à notre mission d'offrir des produits de qualité tout en respectant l'environnement. Nous recherchons des talents passionnés pour divers postes dans des domaines tels que la production, la distribution, la gestion de la qualité et le développement durable.</p>
        <p>Si vous souhaitez participer à des projets innovants et faire partie d'une équipe dynamique, envoyez-nous votre candidature spontanée avec votre CV et lettre de motivation. Ensemble, nous ferons une différence !</p>
        <p>Veuillez remplir le formulaire pour postuler. Nous avons hâte de découvrir votre profil et d'échanger sur les opportunités qui s'offrent à vous.</p>
      </div>
    </div>
    <div class="form job-form">
      <form action="/api/candidature" method="post" enctype="multipart/form-data" novalidate>
        <fieldset><legend>Nom complet *</legend>
          <div class="row2"><div><label for="c-p">Prénom *</label><input id="c-p" name="prenom" required autocomplete="given-name"></div><div><label for="c-n">Nom *</label><input id="c-n" name="nom" required autocomplete="family-name"></div></div>
        </fieldset>
        <div class="row2"><div><label for="c-e">Courriel *</label><input id="c-e" name="courriel" type="email" required autocomplete="email"></div><div><label for="c-t">Numéro de contact *</label><input id="c-t" name="telephone" type="tel" required autocomplete="tel"></div></div>
        <fieldset><legend>Adresse</legend>
          <label for="c-a1">Adresse 1</label><input id="c-a1" name="adresse" autocomplete="address-line1">
          <div class="row2"><div><label for="c-v">Ville</label><input id="c-v" name="ville" autocomplete="address-level2"></div><div><label for="c-r">État / Province / Région</label><input id="c-r" name="region" autocomplete="address-level1"></div></div>
          <div class="row2"><div><label for="c-cp">Code postal</label><input id="c-cp" name="code_postal" autocomplete="postal-code"></div><div><label for="c-py">Pays</label><input id="c-py" name="pays" autocomplete="country-name" value="Haïti"></div></div>
        </fieldset>
        <div class="row2"><div><label for="c-d">Domaine d'études *</label><select id="c-d" name="domaine" required><option value="">Choisir…</option><option>Services de comptabilité/finance et d'audit</option><option>Soutien administratif/de bureau</option><option>Chimie / Laboratoire</option><option>Informatique / IT</option><option>Services techniques/d'ingénierie</option><option>Services électriques / plomberie</option><option>Ressources humaines</option><option>Achat</option><option>Marketing et communication</option><option>Gestion</option><option>Ventes et distribution</option><option>Contrôle qualité/Services environnementaux</option><option>Mécanicien (industriel et automobile)</option><option>Autre</option></select></div>
        <div><label for="c-dt">Date de début disponible</label><input id="c-dt" name="date_debut" type="date"></div></div>
        <fieldset class="rds"><legend>Quelle est votre situation d'emploi actuelle *</legend><label class="rd"><input type="radio" name="situation" value="Employé" required> Employé</label><label class="rd"><input type="radio" name="situation" value="Sans emploi" required> Sans emploi</label><label class="rd"><input type="radio" name="situation" value="Travailleur indépendant" required> Travailleur indépendant</label><label class="rd"><input type="radio" name="situation" value="Autre" required> Autre</label></fieldset>
        <div class="row2">
          <div><label for="c-cv">Télécharger votre CV *</label><input id="c-cv" name="cv" type="file" required accept=".pdf,.doc,.docx,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document"></div>
          <div><label for="c-lm">Télécharger votre lettre de motivation</label><input id="c-lm" name="lettre" type="file" accept=".pdf,.doc,.docx,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document"></div>
        </div>
        <p class="note">PDF ou Word, 5 Mo maximum par fichier.</p>
        <label for="c-i">Informations complémentaires</label><textarea id="c-i" name="infos"></textarea>
        <div class="hp" aria-hidden="true"><label for="c-w">Site web</label><input id="c-w" name="site_web" tabindex="-1" autocomplete="off"></div>
        {TS_DIV}
        <p class="note">Vos informations et votre CV sont envoyés par courriel au service des ressources humaines de la CBC, uniquement pour étudier votre candidature. Ils ne sont pas conservés sur ce site.</p>
        <button class="pill navy" type="submit">Soumettre</button>
        <p class="msg" role="status" aria-live="polite"></p>
      </form>
    </div>
  </div>
</section>

<section class="wrap sec" aria-labelledby="h-team">
  <div class="split">
    <div class="rph" style="aspect-ratio:16/10"><img src="../img/line-production-2.webp" alt="Ligne de production de jus Frooty à la CBC" width="1012" height="570" loading="lazy"></div>
    <div><div class="k" style="color:var(--green)">Rejoindre l'équipe</div>
      <h2 class="h2" id="h-team"><span data-n="600" data-s="+">600+</span> personnes.</h2>
      <p class="muted" style="margin-top:22px;font-size:18px">CBC emploie plus de 600 personnes et génère plus de 3 000 emplois indirects grâce à son réseau de distribution.</p></div>
  </div>
</section>
{nxt('temoignages', 'Témoignages', 'var(--brizz)', 'var(--brizz-ink)')}
''')

# ---------------------------------------------------------------- MEDIA
IV = [('gaetan-barrau', 'Gaetan Barrau', 'Président Directeur Général', 'NqqEG5CwD9s'),
      ('tamara-guerin-barrau-v4', 'Tamara Guérin Barrau', 'Vice-Présidente Administration et Finances', 'LFdMkEyK0fQ'),
      ('ann-isabel-scott', 'Ann Isabel Scott', 'Vice-Présidente Assurance Qualité, Recherche et Développement', 'SaiRd-8rRdw'),
      ('daina-prophete-docteur', 'Daïna Prophète-Docteur', 'Directrice Marketing et Communication', 'jsGvWphvFXo')]
ivs = ''.join(f'<figure class="ivv"><div class="vid" data-embed="https://www.youtube-nocookie.com/embed/{v}?autoplay=1&amp;rel=0" data-title="Entretien avec {n}"><img class="poster" src="../img/team/{p}.webp" alt="" width="720" height="900" loading="lazy"><button class="play" type="button" aria-label="Lire l\'entretien avec {n}"><span></span></button></div><figcaption><b>{n}</b><span>{t}</span></figcaption></figure>' for p, n, t, v in IV)
# Nov 24 (Tamara): + Culligan Expert episodes 1-4 after Ti Koze sou Mango
# Nov 11 (Daina + Yann): more videos from the CBC YouTube channel (filtration and Covid videos left out) + Instagram accounts
VIDS = [('ZSG9N8RkeEI', 'Misyon, Vizyon, Valè', 'CBC · Jingle 2026'),
        ('90Pc1HyMrTc', 'La Danse de la Mangue', 'Brizz · Pascale Durosier'),
        ('vA1oMncE13w', 'Ti Koze sou Mango', 'Brizz · Rose Pascale Durosier et Ama Makeda'),
        ('1BMSVrIywfc', 'Culligan Expert · Épisode 1', 'Culligan'),
        ('UKjp-fZc5QM', 'Culligan Expert · Épisode 2', 'Culligan'),
        ('kLMWfVdA-as', 'Culligan Expert · Épisode 3', 'Culligan'),
        ('IPjgX0zkIzw', 'Culligan Expert · Épisode 4', 'Culligan'),
        ('rX1CbMv-Mok', 'Une expertise et une expérience fiables', 'Culligan'),
        ('eVfrmpKY9Qs', 'Mission humanitaire, août 2021', 'CBC · Communauté'),
        ('HJJEJTTPgdc', 'Introduction', 'Caribbean Bottling Company')]
vids = ''.join(f'<div class="vid vsm" data-embed="https://www.youtube-nocookie.com/embed/{v}?autoplay=1&amp;rel=0" data-title="{t}"><img class="poster" src="../img/yt/{v}.webp" alt="" width="960" height="540" loading="lazy"><button class="play" type="button" aria-label="Lire la vidéo : {t}"><span></span></button><div class="cap"><b>{t}</b><span>{c}</span></div></div>' for v, t, c in VIDS)
# Nov 23 (Tamara): 4 well-being videos (YouTube playlist 'Un monde de bien-etre', uploaded by Thierry Prinston), her order + intro text
WB = [('m4lsvqLES2U', 'Respire ak bon dispozisyon mantal'), ('o5OWWQWtFSw', 'Kohérans aktif'),
      ('hvHdU6jkjag', 'Respiration konsantre sou kè nou'), ('SKV9Jy7VmVg', 'Meditasyon gide')]
wbv = ''.join(f'<div class="vid vsm" data-embed="https://www.youtube-nocookie.com/embed/{v}?autoplay=1&amp;rel=0" data-title="{t}"><img class="poster" src="../img/yt/{v}.webp" alt="" width="960" height="540" loading="lazy"><button class="play" type="button" aria-label="Lire la vidéo : {t}"><span></span></button><div class="cap"><b>{t}</b><span>Un monde de bien-être</span></div></div>' for v, t in WB)
IGS = [('Culligan', 'culligan_cbc', 'var(--cul)', '#fff'), ('Brizz', 'brizz_cbc', 'var(--brizz)', 'var(--brizz-ink)'),
       ('Frooty', 'frooty.cbc', 'var(--frooty)', '#fff'), ('Active', 'active.cbc', 'var(--active)', 'var(--active-ink)')]
igs = ''.join(f'<a class="ig" href="https://www.instagram.com/{h}/" target="_blank" rel="noopener" style="--c:{c};--ink:{ink}" aria-label="{n} sur Instagram (nouvel onglet)">{IG_SVG}<b>{n}</b><span>@{h}</span></a>' for n, h, c, ink in IGS)
P['media'] = ('Média', "Les vidéos de la Caribbean Bottling Company : qui nous sommes, entretiens avec notre équipe.", f'''
<section class="wrap phero" style="padding-bottom:clamp(40px,5vw,72px)">
  {crumb('CBC', 'histoire', 'Média')}
  <h1>Média.</h1>
  <p class="lead">La Caribbean Bottling Company en vidéo.</p>
</section>

<section class="wrap" aria-labelledby="h-who">
  <h2 class="sr" id="h-who" style="position:absolute;left:-9999px">Qui nous sommes ?</h2>
  <div class="vid" data-embed="https://www.youtube-nocookie.com/embed/xxM6IDSEXr0?autoplay=1&amp;rel=0" data-title="Qui nous sommes ? · Caribbean Bottling Company">
    <img class="poster" src="../img/line-production-1-v2.webp" alt="" loading="lazy">
    <img class="mark" src="../img/cbc-logo-white.svg" alt="" width="108" height="64">
    <button class="play" type="button" aria-label="Lire la vidéo : Qui nous sommes ?"><span></span></button>
    <div class="cap"><b>Qui nous sommes&nbsp;?</b><span>Vidéo · YouTube</span></div>
  </div>
</section>

<section class="wrap sec" aria-labelledby="h-iv">
  <div class="mhead"><div><div class="k" style="color:var(--green)">Entretiens</div><h2 class="h2" id="h-iv">Rencontrez notre équipe.</h2></div><p class="muted">Appuyez sur une vidéo pour la lancer.</p></div>
  <div class="ivs ivs2">{ivs}</div>
</section>

<section class="wrap sec" aria-labelledby="h-wb" style="padding-top:0">
  <div class="mhead"><div><div class="k" style="color:var(--green)">Bien-être</div><h2 class="h2" id="h-wb">Un monde de bien-être.</h2></div><p class="muted">Avec le soutien de professionnels locaux, CBC a développé des outils pour aider sa grande famille à réduire le stress du quotidien. Nous sommes heureux de partager ces outils avec vous, dans l'espoir qu'ils contribueront à bâtir notre monde de bien-être.</p></div>
  <div class="vgrid">{wbv}</div>
</section>

<section class="wrap sec" aria-labelledby="h-vids" style="padding-top:0">
  <div class="mhead"><div><div class="k" style="color:var(--green)">Vidéos</div><h2 class="h2" id="h-vids">Nos marques en vidéo.</h2></div></div>
  <div class="vgrid">{vids}</div>
</section>

<section class="wrap sec" aria-labelledby="h-ig" style="padding-top:0">
  <div class="mhead"><div><div class="k" style="color:var(--green)">Instagram</div><h2 class="h2" id="h-ig">Suivez nos marques.</h2></div></div>
  <div class="igs">{igs}</div>
</section>

<a class="yt" href="{YT}" target="_blank" rel="noopener">
  <div><div class="k" style="color:#7FD3A3">YouTube · Caribbean Bottling Company Haiti</div><b style="margin-top:12px">Toutes nos vidéos sur notre chaîne YouTube.</b></div>
  <span class="pill">Ouvrir YouTube</span>
</a>
''')

# ---------------------------------------------------------------- CONTACT
P['contact'] = ('Contactez-nous', "Contactez la Caribbean Bottling Company : adresses, téléphones et courriel.", f'''
<section class="wrap phero ct-hero">
  <h1>Contactez-nous</h1>
</section>

<section class="wrap ct-sec">
  <div class="cgrid">
    <div class="dense ct">
      <div class="full tel"><h2>Téléphones</h2><ul><li><a href="tel:+50937021701">+509 3702-1701</a></li><li><a href="tel:+50937011704">+509 3701-1704</a></li></ul></div>
      <div class="full adr"><h2>Adresses</h2><div class="adr2"><div><p class="a">Angle Rue Culligan et Santo 17<br>Croix-des-Bouquets, Haïti</p><p class="it"><a href="https://www.google.com/maps/dir/?api=1&amp;destination=18.5994389,-72.2555957" target="_blank" rel="noopener">Itinéraire</a></p></div><div><p class="a">#5, Route de Meyotte, Peguy-Ville<br>Pétion-Ville, Haïti</p><p class="sm">(à côté de l'Église Divine Miséricorde)</p></div></div></div>
      <div><h2>Courriel</h2><ul><li><a href="mailto:info@cbc.ht">info@cbc.ht</a></li><li><a href="mailto:marketing@cbc.ht">marketing@cbc.ht</a></li><li><a href="mailto:ressourceshumaines@cbc.ht">ressourceshumaines@cbc.ht</a></li></ul></div>
      <div><h2>Site internet</h2><p>www.cbc.ht</p></div>
    </div>
    <div class="form">
      <h2>Écrivez-nous.</h2>
      <form action="/api/contact" method="post" novalidate>
        <div class="row2"><div><label for="f-p">Prénom *</label><input id="f-p" name="prenom" required autocomplete="given-name"></div><div><label for="f-n">Nom *</label><input id="f-n" name="nom" required autocomplete="family-name"></div></div>
        <label for="f-e">Courriel *</label><input id="f-e" name="courriel" type="email" required autocomplete="email">
        <label for="f-t">Téléphone</label><input id="f-t" name="telephone" type="tel" autocomplete="tel">
        <label for="f-s">Sujet *</label><select id="f-s" name="sujet" required><option value="general">Information générale</option><option value="marketing">Marketing et communication</option><option value="rh">Ressources humaines</option></select>
        <label for="f-m">Commentaire ou message *</label><textarea id="f-m" name="message" required></textarea>
        <div class="hp" aria-hidden="true"><label for="f-w">Site web</label><input id="f-w" name="site_web" tabindex="-1" autocomplete="off"></div>
        {TS_DIV}
        <p class="note">Vos informations sont envoyées par courriel à la CBC, uniquement pour répondre à votre message. Elles ne sont pas conservées sur ce site.</p>
        <button class="pill navy" type="submit">Envoyer</button>
        <p class="msg" role="status" aria-live="polite"></p>
      </form>
    </div>
  </div>
</section>

<!-- Oct 27 (Yann): map with a pin on the main site (Santo 17). Coordinates from Google Places "Caribbean Bottling Company", Santo 17, Croix-des-Bouquets -->
<section class="wrap ct-map" aria-label="Carte">
  <div class="mapbox"><iframe src="https://maps.google.com/maps?q=18.5994389,-72.2555957&amp;z=15&amp;hl=fr&amp;output=embed" title="Carte : Caribbean Bottling Company, Angle Rue Culligan et Santo 17, Croix-des-Bouquets" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
  <p class="mapcap"><b>Caribbean Bottling Company</b> · Angle Rue Culligan et Santo 17, Croix-des-Bouquets · <a href="https://www.google.com/maps/dir/?api=1&amp;destination=18.5994389,-72.2555957" target="_blank" rel="noopener">Itinéraire</a></p>
</section>
''')

# ---------------------------------------------------------------- OVERVIEW PAGES (Oct 23: top links open these, no dropdowns)
def ov_cards(items):
    return '<div class="ov">' + ''.join(
        f'<a href="../{k}/"><div class="ph"><img src="../img/{img}" alt="" loading="lazy"></div><div class="t"><b>{n}</b><span>{line}</span></div></a>'
        for k, n, img, line in items) + '</div>'


P['cbc'] = ('La CBC', "La Caribbean Bottling Company : histoire, vision et mission, équipe, qualité et communauté.", f'''
<section class="wrap phero">
  <h1>À propos de la CBC</h1>
  <p class="lead">La Caribbean Bottling Company S.A. (CBC), antérieurement Sada et Debrosse, existe depuis 1973.</p>
</section>
<section class="wrap" style="padding-bottom:var(--sec)" aria-label="Pages">
{ov_cards([
    ('histoire', 'Histoire', 'hub-histoire.webp', 'De Sada et Debrosse à la CBC, depuis 1973.'),
    ('vision-et-mission', 'Vision et mission', 'hub-vision.webp', 'Nous aspirons à un monde de bien-être.'),
    ('monde-de-bien-etre', 'Monde de bien-être', 'hub-bien-etre.webp', 'Une mentalité qui se reflète dans notre culture et nos produits.'),
    ('notre-equipe', 'Notre équipe', 'hub-equipe.webp', 'Équipe de direction.'),
    ('controle-de-qualite', 'Contrôle de qualité', 'hub-qualite.webp', 'IBWA et AFAQ ISO 9001.'),
    ('communaute', 'Communauté', 'hub-communaute-v2.webp', 'Plus de 600 employés et 3 000 emplois indirects.'),
])}
</section>
''')

PCARDS = [('culligan', 'Culligan', 'Eau purifiée · depuis 1973', 'var(--cul)', '#fff', 'culligan-04299'),
          ('brizz', 'Brizz', 'Thé glacé · depuis 2018', 'var(--brizz)', 'var(--brizz-ink)', 'brizz-04319'),
          ('frooty', 'Frooty', 'Jus · depuis 2015', 'var(--frooty)', '#fff', 'frooty-04302'),
          ('active', 'Active', 'Isotonique · depuis 2022', 'var(--active)', '#fff', 'active-09461')]
pcards = ''.join(f'<a href="../{k}/" style="--c:{c};--ink:{ink}"><b><small>{cat}</small>{n}</b><img src="../img/{img}.webp" alt="" loading="lazy"></a>' for k, n, cat, c, ink, img in PCARDS)
P['produits'] = ('Nos produits', "Les marques de la Caribbean Bottling Company : Culligan, Brizz, Frooty et Active.", f'''
<section class="wrap phero">
  <h1>Nos <span class="g">produits.</span></h1>
  <p class="lead">Culligan, Brizz, Frooty et Active : quatre marques embouteillées en Haïti par la CBC.</p>
</section>
<section class="wrap" style="padding-bottom:var(--sec)" aria-label="Nos marques"><div class="others four">{pcards}</div></section>
''')

P['travailler-a-la-cbc'] = ('Travailler à la CBC', "Travailler à la Caribbean Bottling Company : témoignages et offres d'emploi.", f'''
<section class="wrap phero">
  <h1>Travailler <span class="g">à la CBC.</span></h1>
  <p class="lead">CBC emploie plus de 600 personnes et génère plus de 3 000 emplois indirects grâce à son réseau de distribution.</p>
</section>
<section class="wrap" style="padding-bottom:var(--sec)" aria-label="Pages">
{ov_cards([
    ('temoignages', 'Témoignages', 'team-courtyard.webp', 'Une belle et grande famille.'),
    ('offre-d-emploi', "Offre d'emploi", 'line-production-2.webp', 'Candidature spontanée.'),
])}
</section>
''')

# ---------------------------------------------------------------- v5: COMBINED PAGES (Yann, Oct 23)
MOVED = {}  # Oct 26: Témoignages and Offre d'emploi are separate pages again


def part(slug, body, keep_h1=False):
    body = re.sub(r'<a class="next".*?</a>', '', body, flags=re.S)                     # "Page suivante" cards
    body = re.sub(r'<section class="wrap" style="padding-bottom:var\(--sec\)" aria-label="Pour aller plus loin">.*?</section>', '', body, flags=re.S)
    body = re.sub(r'<a class="yt" href="\.\./offre-d-emploi/".*?</a>', '', body, flags=re.S)  # next part is right below
    body = re.sub(r'<section class="wrap phero">\s*</section>', '', body)
    body = re.sub(r'(id|aria-labelledby)="(h[-\w]*)"', lambda m: f'{m.group(1)}="{slug}-{m.group(2)}"', body)
    if not keep_h1:
        body = body.replace('<h1', '<h2 data-h1').replace('</h1>', '</h2>')
    return f'<div class="part" id="{slug}">{body}</div>'


# v5.1 (Yann, Oct 23): the single CBC page was too long. CBC is 5 pages again, joined by the picker row.

P['produits'] = ('Nos produits', "Les marques de la Caribbean Bottling Company : Culligan, Brizz, Frooty et Active.", f'''
<section class="wrap phero" style="padding-bottom:clamp(8px,1vw,16px)">
  <h1>Nos <span class="g">produits.</span></h1>
  <p class="lead">Culligan, Brizz, Frooty et Active : quatre marques embouteillées en Haïti par la CBC.</p>
</section>
<div class="plist">{''.join(f'<div class="part" id="{k}">{PHERO[k]}</div>' for k, _, _ in PRODUCTS)}</div>
''')



ORDER = ['cbc', 'histoire', 'vision-et-mission', 'monde-de-bien-etre', 'controle-de-qualite', 'communaute', 'notre-equipe', 'produits', 'culligan', 'brizz', 'frooty', 'active', 'offre-d-emploi', 'temoignages', 'media', 'contact']


_TITLE_DOT = re.compile(r'\.((?:</span>)*)(</h[123]>)')


def no_title_dots(h):
    h = _TITLE_DOT.sub(r'\1\2', h)
    # big band headlines and "next page" labels are titles too
    h = re.sub(r'(<a class="(?:yt|next)"[^>]*>(?:(?!</a>).)*?<b[^>]*>[^<]*?)\.(</b>)', r'\1\2', h, flags=re.S)
    return h


def relink(h, R):
    for old, new in MOVED.items():
        h = h.replace(f'href="{R}{old}/"', f'href="{R}{new}"')
    return h


for slug in ORDER:
    title, desc, body = P[slug]
    os.makedirs(os.path.join(SITE, slug), exist_ok=True)
    open(os.path.join(SITE, slug, 'index.html'), 'w').write(no_title_dots(relink(page(slug, title, desc, body), '../')))
# old combined page (Oct 23) forwards to Offre d'emploi, keeps the #temoignages anchor working
os.makedirs(os.path.join(SITE, 'travailler-a-la-cbc'), exist_ok=True)
open(os.path.join(SITE, 'travailler-a-la-cbc', 'index.html'), 'w').write('''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>Carrières · Caribbean Bottling Company</title>
<link rel="canonical" href="../offre-d-emploi/"><meta http-equiv="refresh" content="0;url=../offre-d-emploi/">
<script>location.replace(location.hash==='#temoignages'?'../temoignages/':'../offre-d-emploi/')</script></head>
<body><a href="../offre-d-emploi/">Offre d'emploi</a> · <a href="../temoignages/">Témoignages</a></body></html>''')
import shutil
for old in MOVED:  # merged into cbc/ and travailler-a-la-cbc/
    shutil.rmtree(os.path.join(SITE, old), ignore_errors=True)
print('built', len(ORDER), 'pages')
css = os.path.join(SITE, 'css')
_all = open(os.path.join(css, 'home.css')).read() + open(os.path.join(css, 'inner.css')).read()
_all = re.sub(r'(?<![\w#.:-])h1(?![\w-])', ':is(h1,h2[data-h1])', _all)
open(os.path.join(css, 'cbc.css'), 'w').write('/* CBC site styles. home.css = approved homepage (Oct 22), inner.css = menus + inner pages. Generated: edit those two. */\n' + _all)

# homepage: shared stylesheet + real links (design unchanged)
hp = os.path.join(SITE, 'index.html')
h = open(hp).read()
h = re.sub(r'<header>.*?</header>', lambda m: header('', 'home'), h, count=1, flags=re.S)
h = re.sub(r'<footer[^>]*>.*?</footer>', lambda m: footer(''), h, count=1, flags=re.S)
for a, b in [('href="#culligan"', 'href="culligan/"'), ('href="#brizz"', 'href="brizz/"'), ('href="#frooty"', 'href="frooty/"'), ('href="#active"', 'href="active/"'),
             ('<a class="txt" href="#histoire">', '<a class="txt" href="histoire/">'),
             ('<a class="pill" href="#">Découvrir Culligan', '<a class="pill" href="culligan/">Découvrir Culligan'),
             ('<a class="pill" href="#">Découvrir Brizz', '<a class="pill" href="brizz/">Découvrir Brizz'),
             ('<a class="pill" href="#">Découvrir Frooty', '<a class="pill" href="frooty/">Découvrir Frooty'),
             ('<a class="pill" href="#">Découvrir Active', '<a class="pill" href="active/">Découvrir Active'),
             ('<a class="pill navy" href="#">Lire les témoignages', '<a class="pill navy" href="temoignages/">Lire les témoignages'),
             ('href="travailler-a-la-cbc/#temoignages"', 'href="temoignages/"'), ('href="travailler-a-la-cbc/#offre-d-emploi"', 'href="offre-d-emploi/"'),
             ('href="travailler-a-la-cbc/"', 'href="offre-d-emploi/"'),
             ('<a class="pill line" href="mailto:ressourceshumaines@cbc.ht">Candidature spontanée</a>', '<a class="pill line" href="offre-d-emploi/#formulaire">Candidature spontanée</a>')]:
    h = h.replace(a, b)
h = relink(h, '')
h = no_title_dots(h)
# v5.2: the homepage has its own inline script, so it gets the dropdown script too (same 3 lines as the end of js/cbc.js)
DD_JS = open(os.path.join(SITE, 'js', 'cbc.js')).read().split('/* v5.2 dropdowns')[1].split('*/', 1)[1].strip()
h = re.sub(r'<script id="dd-js">.*?</script>\n?', '', h, flags=re.S)
h = h.replace('</body>', f'<script id="dd-js">{DD_JS}</script>\n</body>', 1)
open(hp, 'w').write(h)

# Oct 28: functionality layer (canonical, previews, favicons, language switcher, 404, sitemap, robots, _headers, _redirects)
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_i18n  # Nov 11: English (/en/) and Kreyol (/ht/) pages, from tools/i18n_text.txt
build_i18n.run()
import seo
seo.run()
