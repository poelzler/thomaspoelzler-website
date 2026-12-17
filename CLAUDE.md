# Arbeitsanleitung für Claude: Website thomaspoelzler.com und Lebenslauf

Dieses Repository enthält die Website von Thomas Pölzler und die Word-Hauptdatei seines Lebenslaufs.
Thomas gibt Änderungswünsche im Chat; diese Datei beschreibt, wie sie technisch umgesetzt werden.
Kommunikation mit Thomas: Deutsch, kurz, ohne Fachjargon, ohne typische KI-Floskeln.

## Grundregeln

- Änderungen an der Website sofort umsetzen, bauen, prüfen, committen und auf `main` pushen.
  Nur bei echten Unklarheiten vorher nachfragen.
- Sobald der Lebenslauf geändert wird: Word-Datei **und** PDF als Download schicken (SendUserFile),
  das PDF auf der Website austauschen (siehe „Lebenslauf“).
- Betrifft eine Änderung Inhalte, die in Website und CV doppelt vorkommen (Publikationen, Vorträge,
  Positionen, Preise, Lehre, Projekte), und Thomas nennt nur einen der beiden Orte: den genannten Ort
  sofort ändern und in derselben Antwort fragen, ob der andere nachgezogen werden soll.
- Commits: kurze deutsche Beschreibung, Attributionszeilen laut System-Hinweis anhängen.
- Nach dem Push: in ein, zwei Sätzen sagen, was sich geändert hat, und den Link zur Seite nennen
  (`https://www.thomaspoelzler.com/...`). Cloudflare veröffentlicht nach 1–2 Minuten.
- Geheimnisse (EPP-Code, Passwörter, Zugangsdaten) nie wiederholen, speichern oder irgendwo eintragen.

## Aufbau

- `src/pages/*.html` – Inhalte der Seiten (HTML-Fragmente). Seitenliste, Titel, Beschreibungen,
  Navigation, strukturierte Daten: `src/build.py` (`PAGES`, `NAV`, `PERSON_LD`, `BOOKS_LD`).
- `src/papers_data.json` – alle Einträge der Seite /research/papers. Logik: `src/papers.py`.
  Einzelseiten pro Paper (`/research/papers/<slug>`) gibt es seit 10/2026 nicht mehr (Thomas’ Wunsch);
  alte Adressen leiten per `_redirects` auf /research/papers weiter. `build_paper_pages` in build.py wird nicht aufgerufen.
- `src/assets/` – CSS (`css/style.css`), Schriften, Bilder, Skript, PDFs:
  - `files/papers/` – Publikations-PDFs, Dateiname `Pölzler (Jahr) - Titel.pdf`
    (Doppelpunkte und `?` im Titel weglassen; mehrere Autoren: `Pölzler and Paulo (2024) - …`).
  - `files/books/`, `files/CV_Thomas_Poelzler.pdf`, `files/cv/page-NN.webp` (Seitenbilder des CV-Betrachters).
  - `img/papers/<slug>.jpg` – Vorschaubilder (nur für die abgeschalteten Einzelseiten), erzeugt mit `python3 src/make_thumbs.py`
    (nimmt `src/covers/<slug>.pdf`, falls vorhanden, sonst die erste PDF-Seite).
- `dist/` – fertige Website (wird committet; Cloudflare Pages liefert sie aus, ohne Build-Befehl).
- `dist-impartial/` – fertige IMPARTIAL-Projektseite für msca-impartial.eu (eigenes Cloudflare-Projekt mit `wrangler.impartial.jsonc`, siehe unten).
- `dist/_redirects` (Weiterleitungen alter Adressen) und `dist/_headers` werden in `src/build.py`
  (`build_site`) geschrieben. Die `noindex`-Regeln für `*.pages.dev` müssen bleiben. `SITE_URL` ist `https://www.thomaspoelzler.com`.
- `cv/CV_Thomas_Poelzler.docx` – **Hauptdatei des Lebenslaufs** (immer diese bearbeiten).
- `tools/cv_build.py` – erzeugt aus der Hauptdatei das PDF mit Originalschriften und aktualisiert die Website.
- `tools/paper_pdf/` – Werkzeuge für selbst gesetzte Publikations-PDFs (siehe unten).

## Ablauf bei jeder Website-Änderung

1. Repository klonen (falls noch nicht geschehen) und auf dem neuesten Stand von `main` arbeiten.
   Bei einem flachen Klon (`--depth 1`) danach die Geschichte ohne Dateiinhalte nachladen:
   `git fetch --filter=blob:none --depth=1000 origin main`. Sonst bekommen in `sitemap.xml`
   alle Seiten das Datum des letzten Commits (`lastmod` kommt aus `git log`).
2. Quelle in `src/` ändern (nie direkt in `dist/`).
3. `python3 src/build.py` (schreibt `dist/` und `preview/website-vorschau.html`).
4. Prüfen: geänderte Seite mit Playwright/Chromium aus `dist/` aufrufen (lokaler Server, z. B.
   `python3 -m http.server` in `dist/`) und Screenshots bei 390 px (Handy) und 1440 px (Desktop) ansehen.
   Den Server danach gezielt beenden (nicht mit `pkill -f`, das trifft die eigene Shell).
5. `git add -A && git commit && git push origin main`.

Gestaltung: Überschriften/Fußzeile `--accent #947979`, grauer Text `--grey #6a6a6a`.
Englische Seiten: Anführungszeichen “…”, deutsche Titel „…“.

## IMPARTIAL-Projektseite (msca-impartial.eu, bis zur Umstellung auch /impartial)

Nachbau der Google-Sites-Seite `sites.google.com/view/msca-project-impartial` (MSCA-Projekt IMPARTIAL),
Wunsch von Thomas (12/2026): Inhalt 1:1 mit korrigierten Fehlern, Menü und Umbruchpunkte wie bei thomaspoelzler.com
(„IMPARTIAL“ grau oben links), keine Google-Dienste, Impressum nach dem Muster der persönlichen Seite (Thomas ist
Medieninhaber, Hosting Cloudflare).

Adresse: eigene Domain `msca-impartial.eu` (Thomas, 16.12.2026 bei Spaceship für 10 Jahre registriert; Cloudflare Registrar
kann keine .eu-Domains). Vorgesehene Einrichtung: Domain als Zone in Thomas’ Cloudflare-Konto (Free), Nameserver bei Spaceship
auf Cloudflare umgestellt; zweites Cloudflare-Projekt `msca-impartial` aus diesem Repository (Branch `main`). Im Dashboard
(Stand 12/2026) legt „Create application → From Git repository“ nur noch Workers-Projekte an (Pages nur über den kleinen Link
„legacy Pages workflow“). Deshalb ein Worker mit statischen Dateien: Konfiguration in `wrangler.impartial.jsonc`
(`assets.directory` = `./dist-impartial`, `not_found_handling` = `404-page`, `workers_dev` und `preview_urls` aus; die Datei heißt
absichtlich nicht `wrangler.jsonc`, damit das Pages-Projekt `thomaspoelzler` sie nicht als eigene Konfiguration erkennt).
Formular: Projektname `msca-impartial`, Build-Befehl leer, Deploy-Befehl `npx wrangler deploy -c wrangler.impartial.jsonc`,
Preview-Befehl `npx wrangler versions upload -c wrangler.impartial.jsonc`. Domain danach: Worker → Settings → Domains & Routes →
Add → Custom Domain → `msca-impartial.eu` (DNS-Eintrag und Zertifikat legt Cloudflare selbst an; `www` wäre ein eigener
Eintrag mit Weiterleitung, optional). Beide Projekte (`thomaspoelzler` als Pages, `msca-impartial` als Worker) bauen bei jedem Push;
jedes liefert nur seinen Ordner aus.

`src/impartial.py` baut aus denselben Quellen zwei Fassungen, die sich nur in den Adressen unterscheiden (`TARGETS`):
- `dist-impartial/` – Seiten im Wurzelverzeichnis (`/`, `/project` …), eigene Kopien von CSS, Schriften, Skript und Bildern
  (`/css/impartial.css`, `/img/…`), `404.html`, `_redirects` (`/start`, alte `/impartial/…`-Pfade), `_headers`
  (`noindex` für `*.pages.dev` und `*.workers.dev` immer, für alles solange `NOINDEX = True`), `robots.txt`; Sitemap erst mit `NOINDEX = False`.
- `dist/impartial.html`, `dist/impartial/*.html` – Kopie unter thomaspoelzler.com/impartial, solange `SUBFOLDER = True`
  (immer `noindex`, nicht in der Sitemap der persönlichen Seite).
- Umstellung (am 17.12.2026 erledigt, Google-Sites-Seite am selben Tag von Thomas offline genommen; offen nur noch Thomas’
  Links auf X/Facebook): `SUBFOLDER = False` (dann leiten
  `/impartial` und `/impartial/*` per `dist/_redirects` auf dieselbe Seite der Domain weiter); Links in `src/pages/start.html`
  und `src/pages/projects.html` von Google Sites auf `https://msca-impartial.eu/`; Thomas nimmt die Google-Sites-Seite offline
  und ändert die Links in den Profilen auf X und Facebook.

- `src/impartial.py` – Seitenliste, Menü, Kopf, Fußzeile, Bilder (`LOGO`, `EU_BANNER`, `FAVICON`, `OG_IMAGE`),
  `DOMAIN`, `NOINDEX`, `SUBFOLDER`. `build()` (Kopie in dist/) wird in `build_site` in `src/build.py` aufgerufen,
  `build_domain()` am Ende von `build_site`; Kopfleiste über `chrome_top(cur, site)`, Versionsnummern über `version_assets`.
- `src/impartial/pages/*.html` – Inhalte (start, project, people, publications, events, imprint).
  `href="pdf:Dateiname.pdf"` verlinkt (absolut) auf `src/assets/files/papers/` der persönlichen Seite;
  `@SITE@` (Impressum) wird zum Link auf die Startseite der jeweiligen Fassung.
  Publications, Abschnitt „Science to Public“ (12/2026, Wunsch von Thomas): Einträge im Format der Homepage
  (Titel als Link aufs PDF, darunter Medium kursiv und Jahr), neueste zuerst.
- `src/assets/impartial/css/impartial.css` – Ergänzungen zu `style.css`: Farben (`--accent #938965`, `--beige #e8e5de`),
  Titelbild der Startseite (`.hero.cover`), Überschriften 32 px, Fußzeile (`.imp-foot-main` beige, `.imp-foot-eu` weiß).
- Bilder in `src/assets/impartial/img/`: `title.webp` (Justitia, Pixabay/NoName_13, mit 40 % Weiß überlagert),
  `og-image.jpg` (Ausschnitt 1200 × 630 für geteilte Links), `funded-by-the-eu.jpg` (EU-Banner). Favicon: `favicon.svg`,
  `favicon.ico` (16/32/48 px, beim Bauen auch als `/favicon.ico` im Wurzelverzeichnis) und `apple-touch-icon.png` – Waage in
  Weiß auf der Akzentfarbe, nach dem Titelbild gezeichnet, erzeugt mit `python3 src/make_impartial_icons.py` (braucht
  `rsvg-convert`); ersetzt die Waage von Vecteezy, im Impressum entfällt die Quellenangabe dazu.
  Logo oben links = `/img/logo-unigraz.png` der persönlichen Seite (gleiches Bild).
  Schrift des Untertitels auf dem Titelbild: Oswald Light (`/fonts/oswald-latin-300-normal.woff2`, @fontsource/oswald, OFL).
- Suche: `data-site` am Suchformular (`msca-impartial.eu` bzw. `thomaspoelzler.com/impartial`; `site.js` liest es aus).
- Seit 16.12.2026 fertig; seit 17.12.2026 online unter https://msca-impartial.eu/ und für Suchmaschinen freigegeben
  (`NOINDEX = False`, Sitemap und robots.txt der Domain), `SUBFOLDER = False`, Links in `src/pages/start.html` und
  `src/pages/projects.html` zeigen auf die Domain. Zone aktiv, Nameserver jimmy/olivia.ns.cloudflare.com, eigene Domain
  im Worker `msca-impartial` von Thomas verbunden (Dashboard). `www.msca-impartial.eu` lässt sich im neuen Dialog
  „Connect domain“ nicht verbinden („No zones match …“, bekanntes Problem bei Subdomains, 12/2026). Deshalb leitet seit
  17.12.2026 eine Redirect Rule (301, Pfad bleibt erhalten) `www` auf die Adresse ohne www um. Thomas hat sie im Dashboard
  eingerichtet; der vorhandene `www`-Eintrag unter DNS steht auf „Proxied“ (Inhalt egal, die Regel greift vor dem Zugriff
  auf den Server). Am selben Tag geprüft: Startseite und Unterseiten laden unter www, Links zeigen auf die Adresse ohne www.
- Suchmaschinen (Wunsch von Thomas, 17.12.2026): gefunden werden über die Themen (veil of ignorance, impartiality,
  moral psychology …) und unter den Namen nur über seinen; bei einer Suche nach seinem Namen soll thomaspoelzler.com
  immer vor der Projektseite stehen. Umsetzung: Titel mit Thema („IMPARTIAL - Project: Impartiality and the Veil of
  Ignorance“ usw.; Startseite auf Wunsch von Thomas (17.12.2026) bewusst ohne Thema: „IMPARTIAL - MSCA Project“),
  Beschreibungen möglichst bis 160 Zeichen (Startseite im Wortlaut von Thomas: „Website of the Marie
  Skłodowska-Curie Project IMPARTIAL (…), led by Thomas Pölzler.“), `TOPICS` als keywords der strukturierten Daten; Thomas dort nur mit
  @id/Adresse der persönlichen Seite (keine eigene Personenbeschreibung); People und Imprint `"noindex": True` (auch nicht
  in der Sitemap); Namen anderer Personen auf Project und Publications in `<span data-nosnippet>`. Neue Namen anderer
  Personen auf indexierten Seiten ebenso einpacken.
- Prüfen: beide Fassungen bauen sich mit `python3 src/build.py`; `dist-impartial/` mit eigenem lokalem Server ansehen
  (saubere Adressen wie bei Cloudflare: `/project` → `project.html`).

Gestaltung nach Screenshots des Originals (1440, 1280, 820, 768, 393 und 390 px, meist ganze Seiten; auf ±1–2 px nachgemessen):
Unterseiten mit beigem Titelbereich und schwarzem Titel (Maße wie bei der persönlichen Seite); Startseite mit Titelbild
über die ganze Fensterhöhe, Titel 62 px (Handy 43,33), Untertitel Oswald 24/37 px (Handy 22,67/35) #666, Feld ab 51,3 %
der Textspalte (Handy ganze Spalte), senkrecht mittig unter der Kopfleiste; Pfeil nach unten. Bei 768 px bricht das
Original „IMPARTIA/L“ mitten im Wort um – bewusst nicht übernommen. Überschriften 32 px, Abstand davor 44,9 px; Sonderfälle: People
(`h2.near`, 35,9 px), Project (Abschnitt „People“ mit `p.lh30`, danach `h2.far`, 50,9 px). Fußzeile: Projektname
Open Sans 20 px in Akzentfarbe, Links schwarz, X/Facebook schwarz in weißen Kreisen (40 px), darunter weißer Streifen
mit EU-Banner (31,7 % der Textspalte, Abstand zum Hinweis 2,47 % + 9,25 px) und Förderhinweis (Roboto 13,33 px,
#b7b7b7). Abstand vor der Fußzeile 65 px, bei 768–1279 px 68,8 px. Handy: Überschriften 26,67 px (Abstand danach
17,88 px), Abstand vor der Fußzeile 64 px, Banner über die ganze Spalte, Hinweis darunter.

Korrigiert gegenüber dem Original: Tippfehler (infomation, Toyko, Nobert, so called), „VOI“ eingeführt,
Adresse Hilmgasse 4/I statt Attemsgasse 25/II, tote Links (Sektion, Justin Sytsma, Norbert Paulo – jetzt
KU Eichstätt-Ingolstadt, Affiliation auf Thomas’ Wunsch angepasst), Oxford auf uehiro.ox.ac.uk, Google-Drive-PDFs
und Google-Weiterleitungslinks ersetzt, „Publications“ im Kurzporträt auf /research/papers verlinkt,
Twitter-Link auf x.com, Inquiry-Artikel mit den Daten aus dem CV (statt „forthcoming“), Startseite „The project started
in October 2023“ statt „runs from October 2023 to September 2026“ (beides 12/2026 auf Thomas’ Wunsch).
„Schedule“ auf „Project“: Text von Thomas statt der Stationen; Events „On a date yet to be determined, …“ statt
veralteter Termine (beides 12/2026). Bewusst unverändert: Funktion von
Joanna Demaree-Cotton, Name „Uehiro Centre for Practical Ethics“ (heute Uehiro Oxford Institute), Jeroen Hopster als
Assistant Professor (laut Uni Utrecht, von Thomas 12/2026 bestätigt).

Google-Sites-Seite offline genommen (17.12.2026, durch Thomas: Pfeil neben „Veröffentlichen“ → „Veröffentlichung
aufheben“); die Site bleibt in seinem Drive, die alte Adresse führt seither auf die Google-Anmeldung.

## Publikation hinzufügen

Website (`src/papers_data.json`, Reihenfolge = Reihenfolge im CV, neueste zuerst):

```json
{
  "sec": "Journal Articles",            // Seite Papers: Journal Articles | Chapters | Conference Articles | Edited Volumes |
                                        // Commentaries | Introductions | Book Reviews
                                        // Seite Outreach (/research/outreach):
                                        // Opinion Essays | Review Essays | Research Notes | Interviews and Reflections
  "title": "Titel",
  "pdf": "Pölzler (2026) - Titel.pdf",  // Datei in src/assets/files/papers/; weglassen, wenn kein PDF
  "venue": "<i>Zeitschrift</i> 12 (3), 45-67. 2026.",   // Zeile unter dem Titel; endet mit ". Jahr."
  "with_": "(with Vorname Nachname and Vorname Nachname)",  // nur bei Koautoren
  "cv": "Pölzler, Thomas; Koautor, Vorname (2026): Titel. *Zeitschrift* 12 (3), 45-67.",  // CV-Zitat, *kursiv*
  "authors": ["Pölzler, Thomas", "Koautor, Vorname"],
  "year": 2026,
  "journal": "Zeitschrift", "volume": "12", "issue": "3", "pages": "45-67",
  "doi": "10.xxxx/xxxx",                // oder "url" für Online-Version ohne DOI
  "lang": "de",                         // nur bei deutschen Texten
  "kind": "chapter",                    // chapter | conference | issue | review | oped (sonst Artikel)
  "book": "Buchtitel", "publisher": "Verlag",  // bei Kapiteln
  "abstract": "…"                       // für Metadaten/Bibliografie (Einzelseiten derzeit abgeschaltet)
}
```

Weitere Felder bei Bedarf: `extra` (zusätzliche Zeile in der Liste, z. B. „Republished in …“;
`@PDF:Dateiname` und `@PAGE:Titel` werden zu Links), `cv_extra`, `note`, `href`, `abstract_lang`.
Danach: PDF ablegen, `python3 src/make_thumbs.py`, `python3 src/build.py`, prüfen, pushen.
Die Bücher stehen nicht in der JSON-Datei, sondern in `src/pages/books.html` (und `BOOKS_LD` in build.py).

Lebenslauf: Eintrag in der passenden Rubrik unter „Publications“ ergänzen (Format siehe unten),
neuester Eintrag oben als [1], alle folgenden Nummern der Rubrik um eins erhöhen.
Rubriken im CV: Books, Journal Articles, Chapters, Conference Articles, Edited Volumes, Introductions,
Comments, Book Reviews, Science to Public (auf der Website eigene Seite „Outreach“ mit den Rubriken
Opinion Essays, Review Essays, Research Notes, Interviews and Reflections; der CV bleibt bei einer Rubrik).
Sicherungsstand vor dieser Umstellung: Branch `stand-vor-public-philosophy`.

Selbst gesetzte PDFs (Manuskriptfassungen) in Thomas’ Stil: `tools/paper_pdf/manuscript.py`
(Markdown mit Kopfzeilen → pandoc mit `ref.docx` → LibreOffice). Kopfvermerk grau
(Arial 9 pt, Zeilenabstand 11,4 pt, #777777), Text des Vermerks wie bei den vorhandenen PDFs.
Originalseitenzahlen am linken Rand: `tools/paper_pdf/pagemarks.py` (Beispielaufrufe in
`example_pagemarks_jobs.py`). Kurze Zeitungstexte: `tools/paper_pdf/oped.py`. Verlags-Deckblätter
nicht ins Download-PDF übernehmen; ein Deckblatt mit Cover kann als `src/covers/<slug>.pdf`
für das Vorschaubild dienen.

## Lebenslauf

Hauptdatei: `cv/CV_Thomas_Poelzler.docx`. Bearbeitung direkt im XML (docx-Skill: entpacken,
`word/document.xml` ändern, wieder zippen, validieren). Format nicht verändern:

- Abschnittsüberschrift: eigener Absatz, Verdana, Farbe `E36C0A`, Größe `31` (Halbpunkte),
  `spacing before=480 after=80`, `keepNext`.
- Einträge: Tabulator bei `2126`, hängender Einzug `left=2126 hanging=2126`, `line=288`.
  Linke Spalte (Datum oder Rubrik) + `<w:tab/>` + Text; Folgeeinträge beginnen mit `<w:tab/>`.
  Abstand vor dem ersten Eintrag nach einer Überschrift 0, vor der ersten Zeile einer neuen
  Publikationsrubrik 300, zwischen Einträgen 240, Folgezeilen eines Eintrags 60–120.
  Zusatzzeilen („Republished in …“, „Accompanied by: …“, „Reviewed by:“) mit `<w:br/>` im selben Absatz.
- Zu lange Texte für die linke Spalte auf zwei Absätze verteilen (z. B. „Existential“ / „Philosophy“).
- Kursiv: Zeitschriften- und Buchtitel; Satzzeichen danach aufrecht.
- „Reviewed by“-Absätze unter den Büchern: Farbe `6A6A6A` (wie auf der Website).
- Datumsformat MM/DD/YYYY; englische Anführungszeichen “…”, deutsche „…“.

PDF erzeugen (nur mit Originalschriften Arial und Verdana):

```
python3 tools/cv_build.py --fonts <Ordner mit den Schriftdateien> --out <Ordner für Downloads>
```

Die Schriften (ARIAL.TTF, ARIALI.TTF, ARIALBD.TTF, ARIALBI.TTF, Verdana.ttf, VERDANAI.TTF) liegen in
den Projektdateien bzw. Chat-Anhängen, nicht im Repository (Lizenz, öffentliches Repository).
Sind sie nicht auffindbar: Thomas bitten, sie anzuhängen. Nie mit Ersatzschriften exportieren.
Alternative ohne LibreOffice und Schriftordner (für Thomas’ Notfall-Anleitung): ein in Word exportiertes PDF mit
`python3 tools/cv_build.py --pdf <Datei.pdf>` übernehmen (prüft, dass Arial und Verdana eingebettet sind).
Das Skript ersetzt `src/assets/files/CV_Thomas_Poelzler.pdf`, die Seitenbilder und die Bildliste in
`src/pages/cv.html` und legt `CV_Thomas_Poelzler_<Datum>.docx/.pdf` im Download-Ordner ab.
Danach: PDF-Seiten ansehen (Seitenumbrüche, neue Stellen), `python3 src/build.py`, beide Download-
Dateien schicken, Hauptdatei und Website committen und pushen.

## Werkzeuge in der Arbeitsumgebung

Python 3 mit pymupdf, Pillow, pypdf; pandoc; LibreOffice (`soffice`); Playwright mit Chromium
(`NODE_PATH=$(npm root -g) node …`). Fehlendes mit `pip install --break-system-packages` nachinstallieren.
