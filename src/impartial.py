"""IMPARTIAL-Projektseite unter www.thomaspoelzler.com/impartial.

Nachbau der bisherigen Google-Sites-Seite sites.google.com/view/msca-project-impartial (Stand 12/2026).
Kopfleiste, Menü, Umbruchpunkte und Skript wie bei der persönlichen Seite (build.py, css/style.css,
js/site.js); eigene Inhalte (src/impartial/pages/), eigene Fußzeile und Ergänzungen in
src/assets/impartial/css/impartial.css. Wird von build.py (build_site) aufgerufen.

In den Inhaltsdateien wird href="pdf:Dateiname.pdf" zum Link auf die PDF-Datei in
src/assets/files/papers/ der persönlichen Seite.
"""
import json
import os
import re
import subprocess
from urllib.parse import quote

BASE = "/impartial"            # Adresse der Startseite; alle internen Links beginnen damit
SITE_URL = "https://www.thomaspoelzler.com"

# True: Seiten nicht in Suchmaschinen und nicht in der Sitemap. Thomas’ Wunsch (16.12.2026): erst umstellen, wenn die
# Domain geklärt ist; bis dahin bleibt die Google-Sites-Seite die offizielle Projektseite.
NOINDEX = True

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGES_DIR = os.path.join(ROOT, "impartial", "pages")
PAPERS_DIR = os.path.join(ROOT, "assets", "files", "papers")

PROJECT = "MSCA Project Making Morality Impartial: An Experimental Investigation of the Veil of Ignorance"

NAV = [
    ("Start", BASE, []),
    ("Project", BASE + "/project", []),
    ("People", BASE + "/people", []),
    ("Publications", BASE + "/publications", []),
    ("Events", BASE + "/events", []),
]

# Seitentitel wie bei Google Sites („IMPARTIAL - Project“ usw.)
PAGES = [
    {"path": BASE, "src": "start.html", "hero": "IMPARTIAL", "cover": True,
     "sub": "MSCA Project Making Morality Impartial<br>An Experimental Investigation of the Veil of Ignorance",
     "title": "IMPARTIAL",
     "description": "IMPARTIAL (Making Morality Impartial: An Experimental Investigation of the Veil of Ignorance) is a Marie Skłodowska-Curie project at the University of Graz."},
    {"path": BASE + "/project", "src": "project.html", "hero": "Project", "title": "IMPARTIAL - Project",
     "description": "Aims, people, institutions and schedule of the MSCA project IMPARTIAL, an experimental investigation of the veil of ignorance thought experiment."},
    {"path": BASE + "/people", "src": "people.html", "hero": "People", "title": "IMPARTIAL - People",
     "description": "Principal investigator, supervisors and collaborators of the MSCA project IMPARTIAL on the veil of ignorance (University of Graz)."},
    {"path": BASE + "/publications", "src": "publications.html", "hero": "Publications", "title": "IMPARTIAL - Publications",
     "description": "Journal articles, groundwork papers, study registrations and data of the MSCA project IMPARTIAL on the veil of ignorance."},
    {"path": BASE + "/events", "src": "events.html", "hero": "Events", "title": "IMPARTIAL - Events",
     "description": "Workshop, conference, public event and presentations of the MSCA project IMPARTIAL on the veil of ignorance."},
    {"path": BASE + "/imprint", "src": "imprint.html", "hero": "Imprint", "title": "IMPARTIAL - Imprint",
     "description": "Imprint and data protection declaration of the website of the MSCA project IMPARTIAL (University of Graz)."},
]

# Bilder aus dem Original (12/2026 von Thomas geschickt): Logo der Uni Graz (dieselbe Datei wie auf der
# persönlichen Seite), EU-Banner, Favicon (Waage, Vecteezy), Titelbild der Startseite (Justitia, Pixabay/NoName_13,
# in impartial.css); og-image.jpg ist ein Ausschnitt des Titelbilds für geteilte Links.
LOGO = '<img class="logo" src="/img/logo-unigraz.png" width="52" height="44" alt="University of Graz">'
EU_BANNER = '<img src="/impartial/img/funded-by-the-eu.jpg" width="1280" height="260" alt="Funded by the European Union" loading="lazy">'
FAVICON = '<link rel="icon" href="/impartial/img/favicon.png" type="image/png" sizes="32x32">'
OG_IMAGE = ("/impartial/img/og-image.jpg", 1200, 630, "Statue of Lady Justice holding scales")
TITLE_IMAGE = "/impartial/img/title.webp"

# Pfeil nach unten am Titelbild der Startseite (wie bei Google Sites)
CHEVRON = ('<svg viewBox="0 0 24 24" width="48" height="48" aria-hidden="true" focusable="false">'
           '<path d="M7.41 7.84 12 12.42l4.59-4.58L18 9.25l-6 6-6-6z"/></svg>')

# Symbole aus Simple Icons (CC0), schwarz in weißen Kreisen wie im Original; Twitter heißt inzwischen X
SOCIAL = [
    ("X (Twitter)", "https://x.com/msca_impartial",
     "M14.234 10.162 22.977 0h-2.072l-7.591 8.824L7.251 0H.258l9.168 13.343L.258 24H2.33l8.016-9.318L16.749 24h6.993zm-2.837 3.299-.929-1.329L3.076 1.56h3.182l5.965 8.532.929 1.329 7.754 11.09h-3.182z"),
    ("Facebook", "https://www.facebook.com/msca.project.impartial",
     "M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"),
]

FUNDING = ("Funded by the European Union. Views and opinions expressed are however those of the author(s) only and do not "
           "necessarily reflect those of the European Union or European Research Executive Agency (REA). Neither the "
           "European Union nor the granting authority can be held responsible for them.")

SECTION_URL = "https://philosophie-gewi.uni-graz.at/en/sections/moral-and-political-philosophy/"

PERSON_REF = {"@id": SITE_URL + "/#person"}
PROJECT_LD = {
    "@type": "ResearchProject",
    "@id": SITE_URL + BASE + "#project",
    "name": "IMPARTIAL",
    "alternateName": "Making Morality Impartial: An Experimental Investigation of the Veil of Ignorance",
    "url": SITE_URL + BASE,
    "description": "Marie Skłodowska-Curie project investigating the veil of ignorance thought experiment with the methods of experimental philosophy.",
    "funder": {"@type": "Organization", "name": "European Union"},
    "parentOrganization": {"@type": "CollegeOrUniversity", "name": "University of Graz", "url": "https://www.uni-graz.at/en/"},
    "member": [{"@type": "Person", "@id": SITE_URL + "/#person", "name": "Thomas Pölzler", "url": SITE_URL + "/"}],
}


def chrome():
    return {
        "nav": NAV,
        "home": BASE,
        "logo": LOGO or "",
        "brand": "IMPARTIAL",
        "drawer_title": "IMPARTIAL",
        "search_site": "thomaspoelzler.com" + BASE,
    }


def head(b, page, css):
    url = SITE_URL + page["path"]
    og_img = ""
    if OG_IMAGE:
        og_img = ('<meta property="og:image" content="%s%s">\n<meta property="og:image:width" content="%d">\n'
                  '<meta property="og:image:height" content="%d">\n<meta property="og:image:alt" content="%s">\n'
                  % (SITE_URL, OG_IMAGE[0], OG_IMAGE[1], OG_IMAGE[2], b.e(OG_IMAGE[3])))
    if page.get("cover"):  # Titelbild der Startseite früh laden
        css = '<link rel="preload" as="image" href="%s" type="image/webp">\n' % TITLE_IMAGE + css
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        + ('<meta name="robots" content="noindex">\n' if NOINDEX else '')
        + '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>%s</title>\n<meta name="description" content="%s">\n'
        '<meta name="author" content="Thomas Pölzler">\n'
        '%s'
        '<link rel="canonical" href="%s">\n'
        '<meta property="og:site_name" content="IMPARTIAL">\n<meta property="og:locale" content="en_US">\n'
        '<meta property="og:title" content="%s">\n<meta property="og:type" content="website">\n'
        '<meta property="og:url" content="%s">\n<meta property="og:description" content="%s">\n'
        '%s'
        '<meta name="twitter:card" content="%s">\n'
        '%s%s</head>\n'
    ) % (b.e(page["title"]), b.e(page["description"]), (FAVICON + "\n") if FAVICON else "", url,
         b.e(page["title"]), url, b.e(page["description"]), og_img,
         "summary_large_image" if OG_IMAGE else "summary", css, structured_data(page))


def structured_data(page):
    url = SITE_URL + page["path"]
    if page["path"] == BASE:
        graph = [
            {"@type": "WebSite", "@id": SITE_URL + BASE + "#website", "url": url, "name": "IMPARTIAL",
             "inLanguage": "en", "publisher": PERSON_REF},
            {"@type": "WebPage", "@id": url, "url": url, "name": page["title"], "description": page["description"],
             "about": {"@id": PROJECT_LD["@id"]}, "isPartOf": {"@id": SITE_URL + BASE + "#website"}},
            PROJECT_LD,
        ]
    else:
        graph = [
            {"@type": "WebPage", "@id": url, "url": url, "name": page["title"], "description": page["description"],
             "about": {"@id": PROJECT_LD["@id"]}, "isPartOf": {"@id": SITE_URL + BASE + "#website"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "IMPARTIAL", "item": SITE_URL + BASE},
                {"@type": "ListItem", "position": 2, "name": page["hero"], "item": url}]},
        ]
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(
        {"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def footer():
    """Wie im Original: beiger Bereich (Projektname, Links, Kontakt, Symbole), darunter weiß EU-Banner und Hinweis."""
    social = "".join('<a href="%s" aria-label="%s"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false">'
                     '<path d="%s"/></svg></a>' % (href, label, d) for label, href, d in SOCIAL)
    return (
        '<footer class="imp-footer">\n'
        '  <div class="imp-foot-main">\n'
        '    <div class="page">\n'
        '      <p class="name">' + PROJECT + '</p>\n'
        '      <p class="links"><a href="https://www.uni-graz.at/en/">University of Graz</a> | <a href="' + SECTION_URL
        + '">Section Moral and Political Philosophy</a> | <a href="https://www.thomaspoelzler.com/">Thomas Pölzler</a></p>\n'
        '      <p class="links"><a href="' + BASE + '/imprint">Imprint</a> | Contact: <a class="mail" href="mailto:thomas.poelzler@uni-graz.at">'
        'thomas.poelzler(at)uni-graz.at</a>, Hilmgasse 4/I, 8010 Graz, Austria, +43 (0)316 380 – 7307</p>\n'
        '      <p class="social">' + social + '</p>\n'
        '    </div>\n'
        '  </div>\n'
        '  <div class="imp-foot-eu">\n'
        '    <div class="page">\n'
        + ('      <p class="eu">' + EU_BANNER + '</p>\n' if EU_BANNER else '')
        + '      <p class="funding">' + FUNDING + '</p>\n'
        '    </div>\n'
        '  </div>\n'
        '</footer>\n'
    )


def main_block(b, page, body):
    if page.get("cover"):
        # Startseite: Titelbild über die ganze Fensterhöhe, Titel rechts, Pfeil nach unten zum Inhalt
        hero = ('  <section class="hero cover">\n'
                '    <div class="hero-text"><h1>%s</h1><span class="bar"></span><p class="hero-sub">%s</p></div>\n'
                '    <a class="scroll-down" href="#content" aria-label="Scroll to content">%s</a>\n'
                '  </section>\n') % (b.e(page["hero"]), page.get("sub", ""), CHEVRON)
        cid = ' id="content"'
    else:
        hero = '  <section class="hero"><h1>%s</h1><span class="bar"></span></section>\n' % b.e(page["hero"])
        cid = ''
    return (
        '<main id="main">\n'
        '%s'
        '  <div class="page content p-%s"%s>\n%s  </div>\n'
        '</main>\n'
    ) % (hero, b.slug(page["path"]), cid, body)


def pdf_links(body):
    """href="pdf:Datei.pdf" -> Link auf die PDF-Datei der persönlichen Seite (muss vorhanden sein)."""
    def repl(m):
        fn = m.group(1)
        if not os.path.exists(os.path.join(PAPERS_DIR, fn)):
            raise SystemExit("IMPARTIAL: PDF fehlt in src/assets/files/papers/: " + fn)
        return 'href="%s/files/papers/%s"' % (SITE_URL, quote(fn))
    return re.sub(r'href="pdf:([^"]+)"', repl, body)


def build(b):
    """Schreibt die Seiten nach dist/ (b = Modul build). Gibt die Zeilen für _redirects zurück."""
    css = ('<link rel="stylesheet" href="/css/fonts.css">\n<link rel="stylesheet" href="/css/style.css">\n'
           '<link rel="stylesheet" href="/impartial/css/impartial.css">\n')
    body_cls = "imp"
    for page in PAGES:
        body = pdf_links(open(os.path.join(PAGES_DIR, page["src"]), encoding="utf-8").read())
        doc = (head(b, page, css) + '<body class="%s">\n' % body_cls + b.chrome_top(page["path"], chrome())
               + main_block(b, page, body) + footer() + '<script src="/js/site.js" defer></script>\n</body>\n</html>\n')
        dest = os.path.join(b.OUT, b.out_file(page["path"]))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "w", encoding="utf-8").write(doc)
    return [BASE + "/start " + BASE + " 301"]


def lastmod(page):
    """Datum der letzten Änderung der Inhaltsdatei laut Git (wie lastmod in build.py)."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", os.path.join(PAGES_DIR, page["src"])],
                             cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return out or None
    except OSError:
        return None


def sitemap_urls(b):
    if NOINDEX:
        return ""
    out = ""
    for p in PAGES:
        lm = lastmod(p)
        out += "  <url><loc>%s%s</loc>%s</url>\n" % (SITE_URL, p["path"], "<lastmod>%s</lastmod>" % lm if lm else "")
    return out
