"""Baut die Website aus Vorlage + Inhaltsdateien.

Ausgabe:
  dist/                  fertige Website (für GitHub + Cloudflare Pages)
  preview/vorschau.html  eine einzige Datei mit allen Seiten zum Durchklicken
"""
import base64
import html
import json
import subprocess
import os
import re
import shutil
import sys

import papers

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "..", "dist")
PREVIEW = os.path.join(ROOT, "..", "preview")
SITE_URL = "https://www.thomaspoelzler.com"

# Navigation wie auf der bisherigen Seite
NAV = [
    ("Start", "/", []),
    ("About", "/about", [
        ("Education", "/about/education"),
        ("Positions", "/about/positions"),
        ("Grants & Awards", "/about/grants-awards"),
        ("Contact", "/about/contact"),
    ]),
    ("Research", "/research", [
        ("Interests", "/research/interests"),
        ("Books", "/research/books"),
        ("Papers", "/research/papers"),
        ("Presentations", "/research/presentations"),
        ("Projects", "/research/projects"),
        ("Outreach", "/research/outreach"),
    ]),
    ("Teaching", "/teaching", [
        ("Courses", "/teaching/courses"),
        ("Materials", "/teaching/materials"),
    ]),
    ("CV", "/cv", []),
]

# Fertig nachgebaute Seiten: Pfad, Inhaltsdatei, Seitentitel im Titelbild, Beschreibung
PAGES = [
    {"path": "/", "src": "start.html", "hero": "Welcome!", "title": "Thomas Pölzler, University of Graz",
     "description": "I am a researcher at the University of Graz and in the Marie Skłodowska-Curie Project IMPARTIAL. My main areas of specialization are ethics and moral psychology."},
    {"path": "/about", "src": "about.html", "hero": "About", "title": "Thomas Pölzler - About",
     "description": "About Thomas Pölzler, researcher at the University of Graz, Austria: education, academic positions, grants and awards, and contact details."},
    {"path": "/about/education", "src": "education.html", "hero": "Education", "title": "Thomas Pölzler - Education",
     "description": "Education of researcher Thomas Pölzler: Dr. phil. in Philosophy, MA in Political, Economic and Legal Philosophy and Mag. phil. in Philosophy (University of Graz)."},
    {"path": "/about/positions", "src": "positions.html", "hero": "Positions", "title": "Thomas Pölzler - Positions",
     "description": "Academic positions of Thomas Pölzler, currently researcher and Marie Skłodowska-Curie Fellow at the University of Graz."},
    {"path": "/about/grants-awards", "src": "grants-awards.html", "hero": "Grants & Awards", "title": "Thomas Pölzler - Grants & Awards",
     "description": "Grants and awards of Thomas Pölzler, including a Marie Skłodowska-Curie Global Fellowship, the Wolfgang Stegmüller Award and a JSPS Postdoctoral Fellowship."},
    {"path": "/about/contact", "src": "contact.html", "hero": "Contact", "title": "Thomas Pölzler - Contact",
     "description": "Contact Thomas Pölzler, Department of Philosophy, University of Graz: e-mail, phone, postal address and profiles on Google Scholar, PhilPeople, ORCID and ResearchGate."},
    {"path": "/research", "src": "research.html", "hero": "Research", "title": "Thomas Pölzler - Research",
     "description": "Research by Thomas Pölzler on metaethics, moral psychology, experimental philosophy, distributive justice and basic needs: books, papers, presentations and projects."},
    {"path": "/research/interests", "src": "interests.html", "hero": "Interests", "title": "Thomas Pölzler - Interests",
     "description": "Research interests of Thomas Pölzler: metaethics, empirical research on morality, experimental philosophy, political philosophy, basic needs and Albert Camus."},
    {"path": "/research/books", "src": "books.html", "hero": "Books", "title": "Thomas Pölzler - Books",
     "description": "Books by Thomas Pölzler: A Philosophical Perspective on Folk Moral Objectivism (Routledge 2022) and Moral Reality and the Empirical Sciences (Routledge 2018)."},
    {"path": "/research/papers", "src": "../papers_data.json", "gen": "papers", "hero": "Papers", "title": "Thomas Pölzler - Papers",
     "description": "Papers by Thomas Pölzler, including journal articles, chapters, conference articles, edited volumes and book reviews."},
    {"path": "/research/presentations", "src": "presentations.html", "hero": "Presentations", "title": "Thomas Pölzler - Presentations",
     "description": "Presentations by Thomas Pölzler at universities, conferences and workshops worldwide."},
    {"path": "/research/projects", "src": "projects.html", "hero": "Projects", "title": "Thomas Pölzler - Projects",
     "description": "Research projects of Thomas Pölzler on the veil of ignorance, basic needs, climate justice and moral realism."},
    {"path": "/research/outreach", "src": "../papers_data.json", "gen": "public", "hero": "Outreach", "title": "Thomas Pölzler - Outreach",
     "description": "Outreach by Thomas Pölzler: opinion essays, review essays and interviews in newspapers, magazines and blogs, plus selected media coverage."},
    {"path": "/teaching", "src": "teaching.html", "hero": "Teaching", "title": "Thomas Pölzler - Teaching",
     "description": "Teaching of Thomas Pölzler at the University of Graz and elsewhere: courses in ethics, political philosophy and experimental philosophy, and teaching materials."},
    {"path": "/teaching/courses", "src": "courses.html", "hero": "Courses", "title": "Thomas Pölzler - Courses",
     "description": "Courses taught by Thomas Pölzler at the University of Graz and elsewhere, on metaethics, moral psychology, political philosophy, climate ethics and experimental philosophy."},
    {"path": "/teaching/materials", "src": "materials.html", "hero": "Materials", "title": "Thomas Pölzler - Materials",
     "description": "Free teaching materials (Lehrmaterialien) by Thomas Pölzler: academic writing (wissenschaftliches Arbeiten), critical thinking (kritisches Denken), ethics and political philosophy (Ethik und politische Philosophie), IB Theory of Knowledge (Erkenntnistheorie), quizzes."},
    {"path": "/cv", "src": "cv.html", "hero": "CV", "title": "Thomas Pölzler - CV",
     "description": "Curriculum vitae of Thomas Pölzler, researcher at the University of Graz: education, positions, grants and awards, publications, talks and teaching (PDF)."},
    {"path": "/pictures", "src": "pictures.html", "hero": "Pictures", "title": "Thomas Pölzler - Pictures",
     "description": "Pictures by Thomas Pölzler from his travels around the world."},
    {"path": "/imprint", "src": "imprint.html", "hero": "Imprint", "title": "Thomas Pölzler - Imprint",
     "description": "Imprint and data protection declaration of thomaspoelzler.com, the website of researcher Thomas Pölzler (University of Graz)."},
]


def slug(path):
    return "start" if path == "/" else path.strip("/").replace("/", "-")


ICON = {
    "menu": '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 18h18v-2H3v2zm0-5h18v-2H3v2zm0-7v2h18V6H3z"/></svg>',
    "close": '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 6.41 17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg>',
    "search": '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M15.5 14h-.79l-.28-.27A6.471 6.471 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg>',
    "back": '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/></svg>',
    "chev": '<svg width="12.6" height="8.4" viewBox="6 8 12 8" aria-hidden="true"><path d="M16.59 8.59L12 13.17 7.41 8.59 6 10l6 6 6-6z"/></svg>',
    "expand": '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M16.59 8.59 12 13.17 7.41 8.59 6 10l6 6 6-6z"/></svg>',
}

e = lambda s: html.escape(s, quote=True)


def desktop_nav(cur, nav=None):
    out = ['<nav class="main-nav" aria-label="Main"><ul>']
    for label, href, subs in (nav or NAV):
        cls = ' class="current"' if href == cur else ""
        aria = ' aria-current="page"' if href == cur else ""
        if not subs:
            out.append('<li%s><a href="%s"%s>%s</a></li>' % (cls, href, aria, e(label)))
            continue
        # Der Oberpunkt öffnet nur das Untermenü; ohne JavaScript führt er zur ersten Unterseite
        out.append('<li class="has-sub"><a class="parent" href="%s" role="button" aria-haspopup="true" aria-expanded="false">%s</a><button class="chev" type="button" aria-label="%s submenu" aria-expanded="false" tabindex="-1">%s</button><ul class="sub">'
                   % (subs[0][1], e(label), e(label), ICON["chev"]))
        for sl, sh in subs:
            c = ' class="current"' if sh == cur else ""
            a = ' aria-current="page"' if sh == cur else ""
            out.append('<li%s><a href="%s"%s>%s</a></li>' % (c, sh, a, e(sl)))
        out.append("</ul></li>")
    out.append("</ul></nav>")
    return "".join(out)


# Name „THOMAS PÖLZLER“ oben im ausklappbaren Handy-Menü (False = ausblenden)
DRAWER_TITLE = True


def drawer_nav(cur, nav=None):
    out = ['<ul class="drawer-nav">']
    for label, href, subs in (nav or NAV):
        if not subs:
            c = ' class="current"' if href == cur else ""
            a = ' aria-current="page"' if href == cur else ""
            out.append('<li%s><a href="%s"%s>%s</a></li>' % (c, href, a, e(label)))
            continue
        inside = cur == href or any(sh == cur for _, sh in subs)
        cls = ["group"] + (["open"] if inside else []) + (["current"] if href == cur else [])
        out.append('<li class="%s"><button class="toggle" type="button" aria-expanded="%s" aria-label="%s %s">%s</button>'
                   % (" ".join(cls), "true" if inside else "false", "Collapse" if inside else "Expand", e(label), ICON["expand"]))
        out.append('<a class="parent" href="%s" role="button" aria-expanded="%s">%s</a><ul class="sub">' % (subs[0][1], "true" if inside else "false", e(label)))
        for sl, sh in subs:
            c = ' class="current"' if sh == cur else ""
            a = ' aria-current="page"' if sh == cur else ""
            out.append('<li%s><a href="%s"%s>%s</a></li>' % (c, sh, a, e(sl)))
        out.append("</ul></li>")
    out.append("</ul>")
    return "".join(out)


# Kopfleiste der persönlichen Seite; die IMPARTIAL-Seite (src/impartial.py) übergibt eigene Werte
MAIN_CHROME = {
    "nav": None,  # None = NAV
    "home": "/",
    "logo": '<img class="logo" src="/img/logo-unigraz.png" width="52" height="44" alt="University of Graz">',
    "brand": "Thomas Pölzler",
    "drawer_title": "Thomas Pölzler",
    "search_site": None,  # None = ganze Domain (site.js)
}


def chrome_top(cur, site=None):
    s = dict(MAIN_CHROME, **(site or {}))
    return (
        '<a class="skip" href="#main">Skip to main content</a>\n'
        '<header class="site-header">\n'
        '  <button class="menu-btn" type="button" aria-label="Open navigation" aria-expanded="false" aria-controls="drawer">%(menu)s</button>\n'
        '  <a class="brand" href="%(home)s">%(logo)s<span class="brand-name">%(brand)s</span></a>\n'
        '  %(nav)s\n'
        '  <button class="search-btn" type="button" aria-label="Search this site" aria-expanded="false" aria-controls="search-panel">%(search)s</button>\n'
        '</header>\n'
        '<div class="search-panel" id="search-panel">\n'
        '  <form class="search-card" role="search" action="https://www.google.com/search" target="_blank"%(sdata)s>\n'
        '    <button class="search-back" type="button" aria-label="Close search">%(back)s</button>\n'
        '    <span class="search-icon">%(search)s</span>\n'
        '    <input class="search-input" type="search" name="q" placeholder="Search this site" aria-label="Search this site" autocomplete="off">\n'
        '  </form>\n'
        '</div>\n'
        '<div class="scrim" aria-hidden="true"></div>\n'
        '<aside class="drawer" id="drawer" aria-label="Site navigation">\n'
        '  <button class="drawer-close" type="button" aria-label="Close navigation">%(close)s</button>\n'
        '%(dtitle)s'
        '  %(drawer)s\n'
        '</aside>\n'
    ) % dict(ICON, nav=desktop_nav(cur, s["nav"]), drawer=drawer_nav(cur, s["nav"]),
           home=s["home"], logo=s["logo"], brand=e(s["brand"]),
           sdata=' data-site="%s"' % e(s["search_site"]) if s["search_site"] else '',
           dtitle='  <span class="drawer-title" aria-hidden="true">%s</span>\n' % e(s["drawer_title"]) if DRAWER_TITLE else '')


FOOTER = (
    '<footer class="site-footer">\n'
    '  <div class="page">\n'
    '    <p class="name">Thomas Pölzler</p>\n'
    '    <p class="links"><a href="https://philosophie-gewi.uni-graz.at/en/sections/moral-and-political-philosophy/">Section Moral and Political Philosophy</a> | <a href="https://www.uni-graz.at/en/">University of Graz</a> | <a href="/imprint">Imprint</a></p>\n'
    '    <p class="links"><a href="mailto:thomas.poelzler@uni-graz.at">thomas.poelzler(at)uni-graz.at</a></p>\n'
    '  </div>\n'
    '</footer>\n'
)


def main_block(page, body):
    return (
        '<main id="main">\n'
        '  <section class="hero"><h1>%s</h1><span class="bar"></span></section>\n'
        '  <div class="page content p-%s">\n%s  </div>\n'
        '</main>\n'
    ) % (e(page["hero"]), slug(page["path"]), body)


def head(page, css, extra=""):
    url = SITE_URL + (page["path"] if page["path"] != "/" else "/")
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>%s</title>\n<meta name="description" content="%s">\n'
        '<meta name="author" content="Thomas Pölzler">\n'
        '<link rel="icon" href="/favicon.ico" sizes="48x48">\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
        '<link rel="canonical" href="%s">\n'
        '<meta property="og:site_name" content="Thomas Pölzler">\n<meta property="og:locale" content="en_US">\n'
        '<meta property="og:title" content="%s">\n<meta property="og:type" content="%s">\n'
        '<meta property="og:url" content="%s">\n<meta property="og:description" content="%s">\n'
        '<meta property="og:image" content="%s/img/portrait.jpg">\n<meta property="og:image:width" content="1154">\n'
        '<meta property="og:image:height" content="633">\n'
        '<meta property="og:image:alt" content="Thomas Pölzler in front of the main building of the University of Graz">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '%s%s</head>\n'
    ) % (e(page["title"]), e(page["description"]), url, e(page["title"]),
         "profile" if page["path"] == "/" else "website", url, e(page["description"]), SITE_URL, css, extra)


PERSON_LD = {
    "@type": "Person",
    "@id": SITE_URL + "/#person",
    "name": "Thomas Pölzler",
    "alternateName": ["Thomas Poelzler", "Thomas Polzler"],
    "givenName": "Thomas",
    "familyName": "Pölzler",
    "url": SITE_URL + "/",
    "image": SITE_URL + "/img/portrait.jpg",
    "jobTitle": "Researcher",
    "description": "Researcher at the University of Graz, Austria, working on metaethics, moral psychology, experimental philosophy, distributive justice and basic needs.",
    "email": "mailto:thomas.poelzler@uni-graz.at",
    "worksFor": {"@type": "CollegeOrUniversity", "name": "University of Graz", "url": "https://www.uni-graz.at/en/"},
    "affiliation": {"@type": "CollegeOrUniversity", "name": "University of Graz", "url": "https://www.uni-graz.at/en/"},
    "alumniOf": [{"@type": "CollegeOrUniversity", "name": "University of Graz"},
                 {"@type": "CollegeOrUniversity", "name": "University of New Brunswick"}],
    "knowsAbout": ["Philosophy", "Metaethics", "Moral psychology", "Experimental philosophy", "Folk moral objectivism",
                   "Moral realism", "Basic needs", "Distributive justice", "Environmental ethics", "Political philosophy", "Albert Camus"],
    "award": ["Promotion Award for Science and Research of the Province of Styria 2023",
              "Marie Skłodowska-Curie Global Postdoctoral Fellowship", "Wolfgang Stegmüller Award 2022",
              "JSPS Postdoctoral Fellowship", "ASciNA Young Scientist Award 2020"],
    "sameAs": [
        "https://scholar.google.at/citations?user=pPmGiWUAAAAJ",
        "https://philpeople.org/profiles/thomas-polzler",
        "https://orcid.org/0000-0002-4311-0897",
        "https://www.researchgate.net/profile/Thomas_Poelzler/",
    ],
}
PERSON_REF = {"@id": SITE_URL + "/#person"}

BOOKS_LD = [
    {"@type": "Book", "name": "A Philosophical Perspective on Folk Moral Objectivism", "author": PERSON_REF,
     "publisher": {"@type": "Organization", "name": "Routledge"}, "datePublished": "2022-12-16", "numberOfPages": 236,
     "isbn": "9780367539740", "inLanguage": "en", "image": SITE_URL + "/img/books/folk-moral-objectivism.jpg",
     "url": "https://www.routledge.com/A-Philosophical-Perspective-on-Folk-Moral-Objectivism/Polzler/p/book/9780367539740"},
    {"@type": "Book", "name": "Moral Reality and the Empirical Sciences", "author": PERSON_REF,
     "publisher": {"@type": "Organization", "name": "Routledge"}, "datePublished": "2018", "numberOfPages": 248,
     "isbn": "9781138503090", "inLanguage": "en", "image": SITE_URL + "/img/books/moral-reality.jpg",
     "isPartOf": {"@type": "BookSeries", "name": "Routledge Studies in Ethics and Moral Theory"},
     "url": "https://www.routledge.com/Moral-Reality-and-the-Empirical-Sciences/Polzler/p/book/9781138503090"},
]


def structured_data(page):
    """Strukturierte Daten für Suchmaschinen (schema.org als JSON-LD)."""
    url = SITE_URL + page["path"] if page["path"] != "/" else SITE_URL + "/"
    graph = []
    if page["path"] == "/":
        graph.append({"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/", "name": "Thomas Pölzler",
                      "inLanguage": "en", "publisher": PERSON_REF})
        graph.append({"@type": "ProfilePage", "@id": url, "url": url, "name": page["title"], "mainEntity": PERSON_REF,
                      "isPartOf": {"@id": SITE_URL + "/#website"}})
        graph.append(PERSON_LD)
    else:
        graph.append({"@type": "WebPage", "@id": url, "url": url, "name": page["title"], "description": page["description"],
                      "about": PERSON_REF, "isPartOf": {"@id": SITE_URL + "/#website"}})
        crumbs = [("Thomas Pölzler", SITE_URL + "/")]
        parts = page["path"].strip("/").split("/")
        if len(parts) == 2:
            parent = next(l for l, h, subs in NAV if h == "/" + parts[0])
            crumbs.append((parent, SITE_URL + "/" + parts[0]))
        crumbs.append((page["hero"], url))
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
        if page["path"] == "/research/books":
            graph.extend(BOOKS_LD)
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(
        {"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def lastmod(page):
    """Datum der letzten Änderung der Inhaltsdatei laut Git (für die Sitemap)."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", os.path.join(ROOT, "pages", page["src"])],
                             cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return out or None
    except OSError:
        return None


def out_file(path):
    if path == "/":
        return "index.html"
    return path.strip("/") + ".html"


def page_body(page):
    if page.get("gen") == "papers":
        return papers.list_html()
    if page.get("gen") == "public":
        return papers.list_html(papers.PUBLIC_SECTIONS)
    return open(os.path.join(ROOT, "pages", page["src"]), encoding="utf-8").read()


def build_paper_pages(css):
    """Eine Seite pro Eintrag der Papers-Seite; nur über die Sitemap auffindbar, nicht verlinkt."""
    E = papers.load()
    by_title = {papers.plain(e["title"]): e for e in E}
    for e in E:
        desc = papers.describe(e)
        pg = {"path": e["path"], "hero": "Papers", "title": papers.plain(e["title"]), "description": desc}  # ohne Namen: Einzelseiten sollen über ihr Thema gefunden werden, nicht über den Namen
        extra = papers.meta_tags(e, SITE_URL) + papers.json_ld(e, SITE_URL, PERSON_REF, desc)
        doc = (head(pg, css, extra) + "<body>\n" + chrome_top("/research/papers")
               + main_block(dict(pg, path="/research/paper"), papers.page_html(e, by_title))
               + FOOTER + '<script src="/js/site.js" defer></script>\n</body>\n</html>\n')
        doc = doc.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">', 1)
        img, size = papers.thumb(e)
        if img:  # Vorschaubild der ersten Seite auch für geteilte Links
            doc = re.sub(r'<meta property="og:image" content="[^"]*">\n<meta property="og:image:width" content="\d+">\n<meta property="og:image:height" content="\d+">\n<meta property="og:image:alt" content="[^"]*">\n<meta name="twitter:card" content="summary_large_image">',
                         '<meta property="og:image" content="%s%s">\n<meta property="og:image:width" content="%d">\n<meta property="og:image:height" content="%d">\n<meta property="og:image:alt" content="First page of the PDF">\n<meta name="twitter:card" content="summary">'
                         % (SITE_URL, img, size[0], size[1]), doc, count=1)
        if e.get("noindex"):  # nicht in Google aufnehmen
            doc = doc.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n<meta name="robots" content="noindex">\n', 1)
        dest = os.path.join(OUT, out_file(e["path"]))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "w", encoding="utf-8").write(doc)
    return E


def build_site():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), OUT)
    css = '<link rel="stylesheet" href="/css/fonts.css">\n<link rel="stylesheet" href="/css/style.css">\n'
    for page in PAGES:
        body = page_body(page)
        extra = structured_data(page)
        doc = (head(page, css, extra) + "<body>\n" + chrome_top(page["path"]) + main_block(page, body)
               + FOOTER + '<script src="/js/site.js" defer></script>\n</body>\n</html>\n')
        dest = os.path.join(OUT, out_file(page["path"]))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "w", encoding="utf-8").write(doc)
    # Einzelseiten der Papers werden seit 10/2026 nicht mehr erzeugt (build_paper_pages bleibt für später erhalten);
    # alte Adressen /research/papers/<slug> leiten auf die Papers-Seite weiter (siehe _redirects)
    # Fehlerseite: ohne sie würde Cloudflare Pages bei unbekannten Adressen die Startseite ausliefern
    nf = {"path": "/404", "hero": "Page not found", "title": "Thomas Pölzler - Page not found",
          "description": "This page could not be found."}
    body = ('    <p>Sorry, the page you requested could not be found.</p>\n'
            '    <p>&gt; <a href="/">Back to the start page</a></p>\n')
    doc = (head(nf, css) + "<body>\n" + chrome_top("") + main_block(nf, body)
           + FOOTER + '<script src="/js/site.js" defer></script>\n</body>\n</html>\n')
    doc = re.sub(r'<link rel="canonical"[^>]*>\n', '<meta name="robots" content="noindex">\n', doc)
    doc = re.sub(r'<meta property="og:url"[^>]*>\n', "", doc)
    open(os.path.join(OUT, "404.html"), "w", encoding="utf-8").write(doc)
    # Projektseite IMPARTIAL: Kopie unter /impartial (bis zur Umstellung) bzw. Weiterleitungen auf msca-impartial.eu;
    # die Fassung für die eigene Domain entsteht am Ende in dist-impartial/ (src/impartial.py)
    import impartial
    imp_redirects = impartial.build(sys.modules[__name__])
    version_assets(OUT, ["css/style.css", "css/fonts.css", "js/site.js", "impartial/css/impartial.css"])
    # Weiterleitungen und Sitemap für Cloudflare Pages
    open(os.path.join(OUT, "_redirects"), "w").write("/start / 301\n/research/publications /research/papers 301\n/research/publications.html /research/papers 301\n/research/papers/* /research/papers 301\n/research/public-philosophy /research/outreach 301\n/files/papers/P%C3%B6lzler%20(2026)%20-%20War%20es%20falsch%20miteinander%20zu%20schlafen%20Jonathan%20Haidt%20hat%20%C3%BCber%20die%20Macht%20der%20Moral%20geschrieben.pdf /files/papers/P%C3%B6lzler%20(2026)%20-%20War%20es%20falsch,%20miteinander%20zu%20schlafen%20Jonathan%20Haidt%20hat%20%C3%BCber%20die%20Macht%20der%20Moral%20geschrieben.pdf 301\n/files/Poelzler_Moral_Reality_Sample_Chapter.pdf /files/books/P%C3%B6lzler%20(2018)%20-%20Moral%20Reality%20and%20the%20Empirical%20Sciences.pdf 301\n")
    open(os.path.join(OUT, "_redirects"), "a").write("".join(r + "\n" for r in imp_redirects))
    urls = "".join("  <url><loc>%s%s</loc>%s</url>\n" % (SITE_URL, p["path"], "<lastmod>%s</lastmod>" % lastmod(p) if lastmod(p) else "")
                   for p in PAGES)
    # Alte Adressen der Kurs-PDFs (früher mit „Syllabus “ am Anfang des Dateinamens) weiterleiten
    from urllib.parse import quote
    red = ""
    for f in sorted(os.listdir(os.path.join(OUT, "files", "courses"))):
        for safe in ("()", ""):
            red += "/files/courses/%s /files/courses/%s 301\n" % (quote("Syllabus " + f, safe=safe), quote(f, safe=safe))
    open(os.path.join(OUT, "_redirects"), "a").write(red)
    # Umbenannte Lehrmaterialien (Tippfehler im Dateinamen korrigiert, 11/2026)
    renamed = {
        "Definitions-Übung Intergenerationelle Gerechtigkeit (Text Clarke Wolf - Intergenerational Justice, Human Needs, and Climate Policy).pdf":
            "Definitions-Übung Intergenerationelle Gerechtigkeit (Text Clark Wolf - Intergenerational Justice, Human Needs, and Climate Policy).pdf",
        "Quiz Regina Rini - Epoch Relativism and Our Moral Hopeless.pdf": "Quiz Regina Rini - Epoch Relativism and Our Moral Hopelessness.pdf",
        "Tipps zum Verfassen des ToK Aufsatzes.pdf": "Tipps zum Verfassen des ToK-Aufsatzes.pdf",
        "Vorlage zur Planung des ToK Aufsatzes.pdf": "Vorlage zur Planung des ToK-Aufsatzes.pdf",
    }
    red = ""
    for a, b in renamed.items():
        for safe in ("()", ""):
            red += "/files/materials/%s /files/materials/%s 301\n" % (quote(a, safe=safe), quote(b, safe=safe))
    open(os.path.join(OUT, "_redirects"), "a").write(red)
    # Die Vorschau-Adressen bei Cloudflare (pages.dev) sollen nicht in Google erscheinen, nur die eigene Domain
    open(os.path.join(OUT, "_headers"), "w").write(
        "https://thomaspoelzler.pages.dev/*\n  X-Robots-Tag: noindex\n"
        "https://:version.thomaspoelzler.pages.dev/*\n  X-Robots-Tag: noindex\n"
        + ("/impartial\n  X-Robots-Tag: noindex\n/impartial/*\n  X-Robots-Tag: noindex\n" if impartial.SUBFOLDER else ""))
    open(os.path.join(OUT, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
    open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % SITE_URL)
    impartial.build_domain(sys.modules[__name__])


def version_assets(out, rels):
    """Hängt an CSS/JS eine Versionsnummer an (?v=…), damit Browser nach Änderungen sofort die neue Datei laden."""
    import hashlib
    ver = {}
    for rel in rels:
        fp = os.path.join(out, rel)
        if os.path.exists(fp):
            ver["/" + rel] = hashlib.md5(open(fp, "rb").read()).hexdigest()[:8]
    for dp, _, fs in os.walk(out):
        for f in fs:
            if f.endswith(".html"):
                fp = os.path.join(dp, f)
                t = open(fp, encoding="utf-8").read()
                t2 = t
                for url, v in ver.items():
                    t2 = t2.replace('"' + url + '"', '"' + url + "?v=" + v + '"')
                if t2 != t:
                    open(fp, "w", encoding="utf-8").write(t2)


def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


def build_preview():
    """Eine Datei mit allen Seiten; interne Links schalten per #/pfad zwischen den Seiten um."""
    os.makedirs(PREVIEW, exist_ok=True)
    A = os.path.join(ROOT, "assets")
    fonts = open(os.path.join(A, "css", "fonts.css"), encoding="utf-8").read()
    fonts = re.sub(r"url\(\.\./fonts/([^)]+)\)", lambda m: "url(data:font/woff2;base64,%s)" % b64(os.path.join(A, "fonts", m.group(1))), fonts)
    style = open(os.path.join(A, "css", "style.css"), encoding="utf-8").read()
    style = style.replace("url(../img/header.svg)", "url(data:image/svg+xml;base64,%s)" % b64(os.path.join(A, "img", "header.svg")))
    img = {"/img/portrait.jpg": "data:image/jpeg;base64," + b64(os.path.join(A, "img", "portrait.jpg")),
           "/img/logo-unigraz.png": "data:image/png;base64," + b64(os.path.join(A, "img", "logo-unigraz.png"))}
    for f in sorted(os.listdir(os.path.join(A, "files", "cv"))):
        img["/files/cv/" + f] = "data:image/webp;base64," + b64(os.path.join(A, "files", "cv", f))
    for f in sorted(os.listdir(os.path.join(A, "img", "books"))):
        img["/img/books/" + f] = "data:image/jpeg;base64," + b64(os.path.join(A, "img", "books", f))
    pics = os.path.join(A, "img", "pictures")
    for f in sorted(os.listdir(pics)) if os.path.isdir(pics) else []:  # fehlt in der Sicherung ohne Reisefotos
        if f.endswith("-800.webp"):
            img["/img/pictures/" + f] = "data:image/webp;base64," + b64(os.path.join(pics, f))

    def localize(s):
        # Vorschau: nur die kleinen Fotos einbetten (srcset würde die Daten verdoppeln)
        s = re.sub(r' srcset="[^"]*" sizes="[^"]*"', "", s)
        for k, v in img.items():
            s = s.replace('src="%s"' % k, 'src="%s"' % v)
        return re.sub(r'href="/(?!files/)([^"]*)"', lambda m: 'href="#/%s"' % m.group(1), s)

    built = {}
    for page in PAGES:
        body = page_body(page)
        built[page["path"]] = {"title": page["title"], "hero": page["hero"], "html": localize(body), "cls": slug(page["path"])}
    first = PAGES[0]
    templates = "".join(
        '<template data-path="%s" data-title="%s" data-hero="%s" data-cls="%s">%s</template>\n' % (p, e(v["title"]), e(v["hero"]), v["cls"], v["html"])
        for p, v in built.items())
    names = {href: label for label, href, subs in NAV for _ in [0]}
    names.update({sh: sl for _, _, subs in NAV for sl, sh in subs})
    names["/imprint"] = "Imprint"
    site_js = open(os.path.join(A, "js", "site.js"), encoding="utf-8").read()
    router = ROUTER % json.dumps(names, ensure_ascii=False)
    pdf64 = b64(os.path.join(A, "files", "CV_Thomas_Poelzler.pdf"))
    router += PDFJS % pdf64
    doc = (head(first, "<style>\n%s\n%s</style>\n" % (fonts, style))
           + "<body>\n" + localize(chrome_top(first["path"])) + localize(main_block(first, built["/"]["html"]))
           + localize(FOOTER) + templates + "<script>\n%s\n%s</script>\n</body>\n</html>\n" % (site_js, router))
    dest = os.path.join(PREVIEW, "website-vorschau.html")
    open(dest, "w", encoding="utf-8").write(doc)
    return dest, len(doc.encode("utf-8"))


ROUTER = r"""
/* Nur fuer die Vorschau: Seitenwechsel innerhalb einer Datei */
(function () {
  var NAMES = %s;
  var main = document.querySelector('main .content');
  var h1 = document.querySelector('.hero h1');
  function render() {
    var path = (location.hash || '#/').slice(1) || '/';
    if (path.length > 1 && path.charAt(path.length - 1) === '/') path = path.slice(0, -1);
    var t = document.querySelector('template[data-path="' + path + '"]');
    if (t) {
      main.innerHTML = t.innerHTML;
      main.className = 'page content p-' + t.getAttribute('data-cls');
      h1.textContent = t.getAttribute('data-hero');
      document.title = t.getAttribute('data-title');
    } else {
      var name = NAMES[path] || path;
      main.className = 'page content';
      main.innerHTML = '<p style="padding:40px 8px;color:#6a6a6a">Vorschau: Die Seite „' + name + '“ ist noch nicht nachgebaut.</p>';
      h1.textContent = name;
      document.title = 'Thomas Pölzler - ' + name;
    }
    var href = '#' + path;
    document.querySelectorAll('.main-nav li, .drawer-nav li').forEach(function (li) { li.classList.remove('current'); });
    document.querySelectorAll('.main-nav a:not(.parent), .drawer-nav a:not(.parent)').forEach(function (a) {
      a.removeAttribute('aria-current');
      if (a.getAttribute('href') === href) {
        a.setAttribute('aria-current', 'page');
        a.parentNode.classList.add('current');
      }
    });
    document.querySelectorAll('.drawer-nav .group').forEach(function (g) {
      var inside = !!g.querySelector('a[href="' + href + '"]');
      g.classList.toggle('open', inside);
      var b = g.querySelector('.toggle');
      b.setAttribute('aria-expanded', inside ? 'true' : 'false');
    });
    document.body.classList.remove('menu-open', 'lock', 'search-open');
    window.scrollTo(0, 0);
  }
  window.addEventListener('hashchange', render);
  if (location.hash && location.hash !== '#/') render();
})();
"""

PDFJS = r"""
/* Nur fuer die Vorschau: Lebenslauf-PDF aus der Datei selbst oeffnen */
(function () {
  var data = "%s";
  var url = null;
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href="/files/CV_Thomas_Poelzler.pdf"]');
    if (!a) return;
    e.preventDefault();
    if (!url) {
      var bin = atob(data), arr = new Uint8Array(bin.length);
      for (var i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
      url = URL.createObjectURL(new Blob([arr], {type: 'application/pdf'}));
    }
    window.open(url, '_blank');
  });
})();
"""

if __name__ == "__main__":
    build_site()
    dest, size = build_preview()
    print("dist und Vorschau gebaut:", dest, size, "Bytes")
