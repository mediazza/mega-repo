# Addicto.ca

Static bilingual website (French by default, English under `/en/`) served by GitHub Pages at https://addicto.ca.

- Rebuild the site: `python3 _build/build_site.py` (writes every page, `sitemap.xml` and `robots.txt`).
- Content: `_build/content_provinces*.py`, `_build/content_cities.py` (local resources, with verified phones and addresses in `CONTACTS`), `_build/content_therapy.py` (Quebec long-term therapy directory) and `_build/qc_outline.py` (map outline; zoom, popups and filters live in `assets/therapy.js`), `_build/content_articles*.py`, `_build/content.json` (scales and conversion tables).
- `_build/` is not published (GitHub Pages skips folders starting with `_`).
- `app/` is the original offline app (rebuild with `python3 _build/build_app.py`); the website's own tools live at `/outils/` and `/en/tools/`.
