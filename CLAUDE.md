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

## IMPARTIAL-Projektseite (/impartial)

Nachbau der Google-Sites-Seite `sites.google.com/view/msca-project-impartial` (MSCA-Projekt IMPARTIAL)
unter `https://www.thomaspoelzler.com/impartial`, Wunsch von Thomas (12/2026): Inhalt 1:1 mit korrigierten
Fehlern, Menü und Umbruchpunkte wie bei thomaspoelzler.com („IMPARTIAL“ grau oben links), keine Google-Dienste,
Impressum nach dem Muster der persönlichen Seite (Thomas ist Medieninhaber, Hosting Cloudflare).

- `src/impartial.py` – Seitenliste, Menü, Kopf, Fußzeile, Bilder (`LOGO`, `EU_BANNER`, `FAVICON`, `OG_IMAGE`),
  `NOINDEX`. Wird am Ende von `build_site` in `src/build.py` aufgerufen; Kopfleiste über `chrome_top(cur, site)`.
- `src/impartial/pages/*.html` – Inhalte (start, project, people, publications, events, imprint).
  `href="pdf:Dateiname.pdf"` verlinkt auf `src/assets/files/papers/` der persönlichen Seite.
- `src/assets/impartial/css/impartial.css` – Ergänzungen zu `style.css` (Untertitel im Titelbild, Fußzeile).
- Ausgabe: `dist/impartial.html`, `dist/impartial/*.html`; `/impartial/start` leitet auf `/impartial` weiter.
- Suche: `data-site="thomaspoelzler.com/impartial"` am Suchformular (`site.js` liest es aus).

Korrigiert gegenüber dem Original: Tippfehler (infomation, Toyko, Nobert, so called), „VOI“ eingeführt,
Adresse Hilmgasse 4/I statt Attemsgasse 25/II, tote Links (Sektion, Justin Sytsma, Norbert Paulo – jetzt
KU Eichstätt-Ingolstadt, Affiliation auf Thomas’ Wunsch angepasst), Oxford auf uehiro.ox.ac.uk, Google-Drive-PDFs
und Google-Weiterleitungslinks ersetzt, „Publications“ im Kurzporträt auf /research/papers verlinkt,
Twitter-Link auf x.com. Bewusst unverändert (Thomas entscheidet später): Laufzeit und Schedule, Events in der
Zukunftsform, „forthcoming“ beim Inquiry-Artikel (erschienen 2024), Funktion von Joanna Demaree-Cotton,
Name „Uehiro Centre for Practical Ethics“ (heute Uehiro Oxford Institute).

**Offen (Stand 16.12.2026; im damaligen Chat waren Google-Server gesperrt):**
1. Von der Google-Sites-Seite herunterladen und in `src/assets/impartial/img/` ablegen: Logo oben links
   (`sitesv-images-rt/APXyLQdWuKszuvc…`, auch og:image), EU-Förderbanner der Fußzeile (`sitesv-images-rt/APXyLQed1w5shH8q…`,
   w1280), Titelbild der Startseite (Pixabay, NoName_13; CSS-Hintergrund des Kopfbereichs), Favicon (Vecteezy).
   Dann `LOGO`, `EU_BANNER`, `FAVICON`, `OG_IMAGE` in `src/impartial.py` setzen; die vorläufigen Regeln in
   `impartial.css` (`.no-logo`, einfarbiges Titelbild `#4f5358`) ersetzen.
2. Original mit Playwright bei 390, 768 und 1440 px aufnehmen und abgleichen: Farben (Akzent, Fußzeile), Schriften,
   Kopfbereich der Unterseiten (Bild oder nur Titel?), Spalten (Schedule, Institutions, Supervisors), Größen in
   der Fußzeile, Social-Symbole (Original: schwarze Google-Symbole; jetzt Simple Icons, CC0).
3. Danach `NOINDEX = False` (Seiten kommen in die Sitemap) und auf der persönlichen Seite die Links zur
   Projektseite (`src/pages/start.html`, `src/pages/projects.html`) auf `/impartial` umstellen.
4. Thomas fragen, ob auf der Google-Sites-Seite ein Hinweis auf die neue Adresse stehen oder sie unveröffentlicht
   werden soll (geht nur im Google-Sites-Editor, also durch ihn).

Bereits geprüft (2. Chat, 16.12.2026), damit niemand dieselben Sackgassen wiederholt: Die Bilder liegen nicht als
eigene Dateien in Thomas’ Google Drive (dort nur die Site „IMPARTIAL“ selbst, nicht exportierbar). Die Bildadressen
stehen jetzt unter `https://sites.google.com/sitesv-images-rt/APXyLQ…` (Kennungen ändern sich); WebFetch lädt sie nicht
(Fehler bzw. Adresse zu lang), die Shell erreicht keine Google-Server, Claude in Chrome war nicht verbunden.
Mögliche Wege: Claude in Chrome am Computer, Freigabe der Domains `sites.google.com`, `*.googleusercontent.com`,
`*.gstatic.com`, `fonts.googleapis.com` in den claude.ai-Einstellungen, oder Thomas schickt die Bilder als Anhang.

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
