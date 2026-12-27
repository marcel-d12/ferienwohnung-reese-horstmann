# Ferienwohnung Reese-Horstmann

Website der Ferienwohnung in Bad Harzburg: https://harz-zu-jeder-jahreszeit.de (ferienwohnungreesehorstmann.de leitet weiter)

Statische Seite, gehostet über GitHub Pages (Branch `main`, Ordner `/`). Was auf `main` landet, ist live.

- `build.py` – erzeugt die Startseite in drei Sprachen (`index.html`, `en/index.html`, `ru/index.html`). Texte und Fotolisten nur dort ändern, dann `python3 build.py`
- `bilder.py` – erzeugt kleine WebP-Fassungen in `fotos/klein/`. Nach jedem neuen Foto ausführen, danach `build.py` (braucht Pillow)
- `site.js` – Jahreszeiten im Titelbild, Anfrage-Helfer mit Nebenkosten, Fotoansicht. Kontaktdaten oben; die Beträge (60 €, 3 €, 20 €) müssen zu „Gut zu wissen“ in `build.py` passen
- `impressum.html`, `datenschutz.html` – Rechtstexte
- `style.css` – Gestaltung
- `schriften/` – Vollkorn und Source Sans 3 (SIL Open Font License), selbst gehostet, damit nichts von Google geladen wird
- `fotos/` – Originale, sie dienen auch der Großansicht
- `CNAME` – eigene Domain

## Vor dem Livegang

- [x] Fotos der Wohnung (31.10.)
- [x] Fotos von Hallenbad, Bad, Grundriss und Ausflügen aus dem Booking-Inserat (31.10.)
- [x] Telefon, Mobil/WhatsApp und Mail (31.10.)
- [x] Anschrift und E-Mail (31.10.)
- [ ] Falls es eine USt-IdNr. gibt: ins Impressum
- [x] Entwurfs-Hinweis und `noindex` entfernt (31.10.)
