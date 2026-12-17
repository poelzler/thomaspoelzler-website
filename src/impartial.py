"""IMPARTIAL-Projektseite: eigene Domain msca-impartial.eu, bis zur Umstellung zusätzlich unter
www.thomaspoelzler.com/impartial.

Nachbau der bisherigen Google-Sites-Seite sites.google.com/view/msca-project-impartial (Stand 12/2026).
Kopfleiste, Menü, Umbruchpunkte und Skript wie bei der persönlichen Seite (build.py, css/style.css,
js/site.js); eigene Inhalte (src/impartial/pages/), eigene Fußzeile und Ergänzungen in
src/assets/impartial/css/impartial.css. Wird von build.py (build_site) aufgerufen.

Aus denselben Quellen entstehen zwei Fassungen, die sich nur in den Adressen unterscheiden:
- dist-impartial/  für die eigene Domain (Cloudflare-Projekt msca-impartial, Konfiguration wrangler.impartial.jsonc),
- dist/impartial*  Kopie unter thomaspoelzler.com/impartial (SUBFOLDER = True, immer noindex);
                   mit SUBFOLDER = False leiten diese Adressen stattdessen auf die Domain weiter.

In den Inhaltsdateien wird href="pdf:Dateiname.pdf" zum Link auf die PDF-Datei in
src/assets/files/papers/ der persönlichen Seite und @SITE@ zum Link auf die Startseite (Impressum).

Suchmaschinen (Thomas’ Wunsch, 17.12.2026): Die Seite soll über die Themen gefunden werden, über Namen nur über
seinen eigenen, und bei einer Suche nach seinem Namen nie vor thomaspoelzler.com stehen. Deshalb: Themen in Titeln,
Beschreibungen und strukturierten Daten; in den Metadaten kein Name außer seinem, als Person mit der @id der
persönlichen Seite; People (Betreuer, Kooperationspartner, sein Kurzporträt) und Imprint mit noindex und nicht in der
Sitemap; Namen anderer Personen auf den übrigen Seiten in <span data-nosnippet> (nicht in Googles Textauszug).
"""
import json
import os
import re
import shutil
import subprocess
from urllib.parse import quote

PERSONAL_URL = "https://www.thomaspoelzler.com"   # persönliche Seite: PDFs, Person in den strukturierten Daten
DOMAIN = "msca-impartial.eu"                       # eigene Domain (Thomas, 12/2026 bei Spaceship registriert)

# True: Seiten der Domain nicht in Suchmaschinen und nicht in der Sitemap. Am 16.12.2026 auf Thomas’ Wunsch True,
# seit 17.12.2026 False (Domain eingerichtet, Seite für Suchmaschinen freigegeben).
NOINDEX = False
# True: zusätzlich Kopie unter thomaspoelzler.com/impartial (immer noindex). False (nach der Umstellung, seit 17.12.2026):
# die alten Adressen thomaspoelzler.com/impartial/... leiten auf dieselbe Seite der Domain weiter.
SUBFOLDER = False

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
PAGES_DIR = os.path.join(ROOT, "impartial", "pages")
PAPERS_DIR = os.path.join(ASSETS, "files", "papers")
OUT_DOMAIN = os.path.join(ROOT, "..", "dist-impartial")

# base: Adresse der Startseite ohne „/“ am Ende (alle internen Links beginnen damit);
# assets: Ordner von impartial.css und den eigenen Bildern; host: Adresse ohne https:// (Suche, Impressum)
TARGETS = {
    "domain": {"base": "", "site_url": "https://" + DOMAIN, "assets": "", "host": DOMAIN},
    "sub": {"base": "/impartial", "site_url": PERSONAL_URL, "assets": "/impartial", "host": "thomaspoelzler.com/impartial"},
}
T = TARGETS["domain"]   # Fassung, die gerade gebaut wird (use)


def use(name):
    global T
    T = TARGETS[name]


def path(rel):
    """Adresse einer Seite in der aktuellen Fassung; rel "" = Startseite, sonst z. B. "/project"."""
    return (T["base"] + rel) or "/"


def home_url():
    return T["site_url"] + path("")


def noindex():
    return NOINDEX or T is TARGETS["sub"]


PROJECT = "MSCA Project Making Morality Impartial: An Experimental Investigation of the Veil of Ignorance"

NAV = [("Start", ""), ("Project", "/project"), ("People", "/people"), ("Publications", "/publications"), ("Events", "/events")]

# Seitentitel nach dem Muster von Google Sites („IMPARTIAL - Project“), seit 17.12.2026 mit Thema (Suchmaschinen);
# Startseite: „IMPARTIAL - MSCA Project“ (Wunsch von Thomas, 17.12.2026), das Thema steht dort in Beschreibung und Untertitel;
# Beschreibungen möglichst bis 160 Zeichen (Textauszug bei Google); Startseite: Wortlaut von Thomas (17.12.2026, 163 Zeichen).
# noindex: nicht in Suchmaschinen, nicht in der Sitemap.
PAGES = [
    {"rel": "", "src": "start.html", "hero": "IMPARTIAL", "cover": True,
     "sub": "MSCA Project Making Morality Impartial<br>An Experimental Investigation of the Veil of Ignorance",
     "title": "IMPARTIAL - MSCA Project",
     "description": "Website of the Marie Skłodowska-Curie Project IMPARTIAL (Making Morality Impartial: An Experimental Investigation of the Veil of Ignorance), led by Thomas Pölzler."},
    {"rel": "/project", "src": "project.html", "hero": "Project", "title": "IMPARTIAL - Project: Impartiality and the Veil of Ignorance",
     "description": "How robust and how effective is the veil of ignorance as a tool for impartial moral reasoning? Aims, supervisors and institutions of the MSCA project IMPARTIAL."},
    {"rel": "/people", "src": "people.html", "hero": "People", "title": "IMPARTIAL - People", "noindex": True,
     "description": "Principal investigator, supervisors and collaborators of the MSCA project IMPARTIAL on the veil of ignorance (University of Graz)."},
    {"rel": "/publications", "src": "publications.html", "hero": "Publications", "title": "IMPARTIAL - Publications on the Veil of Ignorance",
     "description": "Journal articles, public essays, groundwork papers, study registrations and data of the MSCA project IMPARTIAL on the veil of ignorance and impartiality."},
    {"rel": "/events", "src": "events.html", "hero": "Events", "title": "IMPARTIAL - Events",
     "description": "Workshop, conference, public event and presentations of the MSCA project IMPARTIAL on the veil of ignorance and impartial moral reasoning."},
    {"rel": "/imprint", "src": "imprint.html", "hero": "Imprint", "title": "IMPARTIAL - Imprint", "noindex": True,
     "description": "Imprint and data protection declaration of the website of the MSCA project IMPARTIAL (University of Graz)."},
]

# Themen für die strukturierten Daten (keywords); bewusst ohne Personennamen
TOPICS = ["veil of ignorance", "impartiality", "impartial moral reasoning", "original position", "experimental philosophy",
          "moral psychology", "moral judgment", "thought experiments", "ethics", "justice"]

# Bilder aus dem Original (12/2026 von Thomas geschickt): Logo der Uni Graz (dieselbe Datei wie auf der
# persönlichen Seite), EU-Banner, Titelbild der Startseite (Justitia, Pixabay/NoName_13, in impartial.css);
# og-image.jpg ist ein Ausschnitt des Titelbilds für geteilte Links. Favicon (Waage nach dem Titelbild, weiß auf der
# Akzentfarbe) und iPhone-Symbol erzeugt src/make_impartial_icons.py (12/2026, ersetzt die Waage von Vecteezy).
# Pfade der eigenen Bilder relativ zum Ordner T["assets"]; @A@ wird zu T["assets"].
LOGO = '<img class="logo" src="/img/logo-unigraz.png" width="52" height="44" alt="University of Graz">'
EU_BANNER = '<img src="%s/img/funded-by-the-eu.jpg" width="1280" height="260" alt="Funded by the European Union" loading="lazy">'
FAVICON = ('<link rel="icon" href="@A@/img/favicon.ico" sizes="48x48">\n'
           '<link rel="icon" href="@A@/img/favicon.svg" type="image/svg+xml" sizes="any">\n'
           '<link rel="apple-touch-icon" href="@A@/img/apple-touch-icon.png">')
OG_IMAGE = ("/img/og-image.jpg", 1200, 630, "Statue of Lady Justice holding scales")
TITLE_IMAGE = "/img/title.webp"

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

PERSON_REF = {"@id": PERSONAL_URL + "/#person"}


def project_ld():
    return {
        "@type": "ResearchProject",
        "@id": home_url() + "#project",
        "name": "IMPARTIAL",
        "alternateName": "Making Morality Impartial: An Experimental Investigation of the Veil of Ignorance",
        "url": home_url(),
        "description": "Marie Skłodowska-Curie project that investigates the veil of ignorance thought experiment, a tool for "
                       "impartial moral reasoning, with the methods of experimental philosophy and moral psychology.",
        "keywords": ", ".join(TOPICS),
        "foundingDate": "2023-10",
        "funder": {"@type": "Organization", "name": "European Union"},
        "parentOrganization": {"@type": "CollegeOrUniversity", "name": "University of Graz", "url": "https://www.uni-graz.at/en/"},
        # nur Thomas, mit der @id und Adresse der persönlichen Seite (dort steht die vollständige Person)
        "member": [{"@type": "Person", "@id": PERSONAL_URL + "/#person", "name": "Thomas Pölzler", "url": PERSONAL_URL + "/"}],
        "sameAs": [href for _, href, _ in SOCIAL],
    }


def chrome():
    return {
        "nav": [(label, path(rel), []) for label, rel in NAV],
        "home": path(""),
        "logo": LOGO,
        "brand": "IMPARTIAL",
        "drawer_title": "IMPARTIAL",
        "search_site": T["host"],
    }


def css_links():
    return ('<link rel="stylesheet" href="/css/fonts.css">\n<link rel="stylesheet" href="/css/style.css">\n'
            '<link rel="stylesheet" href="%s/css/impartial.css">\n' % T["assets"])


def head(b, page, css, ld=True):
    url = T["site_url"] + path(page["rel"])
    og_img = ('<meta property="og:image" content="%s%s%s">\n<meta property="og:image:width" content="%d">\n'
              '<meta property="og:image:height" content="%d">\n<meta property="og:image:alt" content="%s">\n'
              % (T["site_url"], T["assets"], OG_IMAGE[0], OG_IMAGE[1], OG_IMAGE[2], b.e(OG_IMAGE[3])))
    if page.get("cover"):  # Titelbild der Startseite früh laden
        css = '<link rel="preload" as="image" href="%s%s" type="image/webp">\n' % (T["assets"], TITLE_IMAGE) + css
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        + ('<meta name="robots" content="noindex">\n' if noindex() or page.get("noindex") else '')
        + '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>%s</title>\n<meta name="description" content="%s">\n'
        '<meta name="author" content="Thomas Pölzler">\n'
        '%s\n'
        '<link rel="canonical" href="%s">\n'
        '<meta property="og:site_name" content="IMPARTIAL">\n<meta property="og:locale" content="en_US">\n'
        '<meta property="og:title" content="%s">\n<meta property="og:type" content="website">\n'
        '<meta property="og:url" content="%s">\n<meta property="og:description" content="%s">\n'
        '%s'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '%s%s</head>\n'
    ) % (b.e(page["title"]), b.e(page["description"]), FAVICON.replace("@A@", T["assets"]), url,
         b.e(page["title"]), url, b.e(page["description"]), og_img, css, structured_data(page) if ld else "")


def structured_data(page):
    url = T["site_url"] + path(page["rel"])
    website = home_url() + "#website"
    project = project_ld()
    if page["rel"] == "":
        graph = [
            {"@type": "WebSite", "@id": website, "url": url, "name": "IMPARTIAL",
             "inLanguage": "en", "publisher": PERSON_REF},
            {"@type": "WebPage", "@id": url, "url": url, "name": page["title"], "description": page["description"],
             "about": {"@id": project["@id"]}, "isPartOf": {"@id": website}},
            project,
        ]
    else:
        graph = [
            {"@type": "WebPage", "@id": url, "url": url, "name": page["title"], "description": page["description"],
             "about": {"@id": project["@id"]}, "isPartOf": {"@id": website}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "IMPARTIAL", "item": home_url()},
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
        '      <p class="links"><a href="' + path("/imprint") + '">Imprint</a> | Contact: <a class="mail" href="mailto:thomas.poelzler@uni-graz.at">'
        'thomas.poelzler(at)uni-graz.at</a>, Hilmgasse 4/I, 8010 Graz, Austria, +43 (0)316 380 – 7307</p>\n'
        '      <p class="social">' + social + '</p>\n'
        '    </div>\n'
        '  </div>\n'
        '  <div class="imp-foot-eu">\n'
        '    <div class="page">\n'
        '      <p class="eu">' + EU_BANNER % T["assets"] + '</p>\n'
        '      <p class="funding">' + FUNDING + '</p>\n'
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
    # Klassennamen in beiden Fassungen gleich (p-impartial, p-impartial-project …), damit impartial.css überall greift
    cls = "impartial" + page["rel"].replace("/", "-")
    return (
        '<main id="main">\n'
        '%s'
        '  <div class="page content p-%s"%s>\n%s  </div>\n'
        '</main>\n'
    ) % (hero, cls, cid, body)


def fill(body):
    """href="pdf:Datei.pdf" -> Link auf die PDF-Datei der persönlichen Seite (muss vorhanden sein);
    @SITE@ -> Link auf die Startseite der aktuellen Fassung."""
    def repl(m):
        fn = m.group(1)
        if not os.path.exists(os.path.join(PAPERS_DIR, fn)):
            raise SystemExit("IMPARTIAL: PDF fehlt in src/assets/files/papers/: " + fn)
        return 'href="%s/files/papers/%s"' % (PERSONAL_URL, quote(fn))
    body = re.sub(r'href="pdf:([^"]+)"', repl, body)
    return body.replace("@SITE@", '<a href="%s">%s</a>' % (home_url(), T["host"]))


def page_doc(b, page, body, ld=True):
    return (head(b, page, css_links(), ld) + '<body class="imp">\n' + b.chrome_top(path(page["rel"]), chrome())
            + main_block(b, page, body) + footer() + '<script src="/js/site.js" defer></script>\n</body>\n</html>\n')


def write_pages(b, out):
    for page in PAGES:
        body = fill(open(os.path.join(PAGES_DIR, page["src"]), encoding="utf-8").read())
        dest = os.path.join(out, b.out_file(path(page["rel"])))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "w", encoding="utf-8").write(page_doc(b, page, body))


def build(b):
    """Fassung unter thomaspoelzler.com/impartial (in dist/, b = Modul build). Gibt die Zeilen für dist/_redirects zurück."""
    use("sub")
    if not SUBFOLDER:
        # nach der Umstellung: nur noch Weiterleitungen; CSS und Bilder (von build.py aus src/assets kopiert) entfernen
        shutil.rmtree(os.path.join(b.OUT, "impartial"), ignore_errors=True)
        return ["/impartial https://%s/ 301" % DOMAIN, "/impartial/* https://%s/:splat 301" % DOMAIN]
    write_pages(b, b.OUT)
    return [path("/start") + " " + path("") + " 301"]


def build_domain(b):
    """Fassung für die eigene Domain: vollständige Seite in dist-impartial/ (eigenes Cloudflare-Pages-Projekt)."""
    use("domain")
    out = OUT_DOMAIN
    if os.path.exists(out):
        shutil.rmtree(out)
    # Schriften, Grund-CSS, Skript und Uni-Logo der persönlichen Seite; eigene CSS-Datei und Bilder
    shutil.copytree(os.path.join(ASSETS, "fonts"), os.path.join(out, "fonts"))
    shutil.copytree(os.path.join(ASSETS, "impartial", "img"), os.path.join(out, "img"))
    # /favicon.ico ist die Standardadresse, die Browser und Suchmaschinen ohne Hinweis im Seitenkopf abfragen
    shutil.copy2(os.path.join(ASSETS, "impartial", "img", "favicon.ico"), os.path.join(out, "favicon.ico"))
    for src, dst in (("css/fonts.css", "css/fonts.css"), ("css/style.css", "css/style.css"),
                     ("impartial/css/impartial.css", "css/impartial.css"), ("js/site.js", "js/site.js"),
                     ("img/logo-unigraz.png", "img/logo-unigraz.png"), ("img/header.svg", "img/header.svg")):
        os.makedirs(os.path.dirname(os.path.join(out, dst)), exist_ok=True)
        shutil.copy2(os.path.join(ASSETS, src), os.path.join(out, dst))
    write_pages(b, out)
    # Fehlerseite: ohne sie würde Cloudflare Pages bei unbekannten Adressen die Startseite ausliefern
    nf = {"rel": "/404", "hero": "Page not found", "title": "IMPARTIAL - Page not found",
          "description": "This page could not be found."}
    body = ('    <p>Sorry, the page you requested could not be found.</p>\n'
            '    <p>&gt; <a href="/">Back to the start page</a></p>\n')
    doc = page_doc(b, nf, body, ld=False)
    doc = re.sub(r'<link rel="canonical"[^>]*>\n', '' if noindex() else '<meta name="robots" content="noindex">\n', doc)
    doc = re.sub(r'<meta property="og:url"[^>]*>\n', "", doc)
    doc = doc.replace(' aria-current="page"', "").replace(' class="current"', "")
    open(os.path.join(out, "404.html"), "w", encoding="utf-8").write(doc)
    # Weiterleitungen (auch falls jemand die Pfade der alten Fassung /impartial/... an die Domain hängt)
    open(os.path.join(out, "_redirects"), "w").write("/start / 301\n/impartial / 301\n/impartial/* /:splat 301\n")
    # pages.dev- und workers.dev-Adressen nie in Suchmaschinen; bis zur Umstellung die ganze Seite nicht
    open(os.path.join(out, "_headers"), "w").write(
        "https://:project.pages.dev/*\n  X-Robots-Tag: noindex\n"
        "https://:version.:project.pages.dev/*\n  X-Robots-Tag: noindex\n"
        "https://:version.:subdomain.workers.dev/*\n  X-Robots-Tag: noindex\n"
        + ("/*\n  X-Robots-Tag: noindex\n" if NOINDEX else ""))
    robots = "User-agent: *\nAllow: /\n"
    if not NOINDEX:
        urls = ""
        for p in PAGES:
            if p.get("noindex"):
                continue
            lm = lastmod(p)
            urls += "  <url><loc>%s%s</loc>%s</url>\n" % (T["site_url"], path(p["rel"]), "<lastmod>%s</lastmod>" % lm if lm else "")
        open(os.path.join(out, "sitemap.xml"), "w").write(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
        robots += "Sitemap: %s/sitemap.xml\n" % T["site_url"]
    open(os.path.join(out, "robots.txt"), "w").write(robots)
    b.version_assets(out, ["css/style.css", "css/fonts.css", "js/site.js", "css/impartial.css"])


def lastmod(page):
    """Datum der letzten Änderung der Inhaltsdatei laut Git (wie lastmod in build.py)."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", os.path.join(PAGES_DIR, page["src"])],
                             cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return out or None
    except OSError:
        return None
