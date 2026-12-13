# Addicto.ca

Static bilingual website (French by default, English under `/en/`) served by GitHub Pages at https://addicto.ca.

- Rebuild the site: `python3 _build/build_site.py` (writes every page, `sitemap.xml` and `robots.txt`).
- Content: `_build/data/*.json` (articles, provinces, cities and their resources, Quebec long-term therapy centres, charts, settings) and `_build/content.json` (scales and conversion tables). `_build/qc_outline.py` is the map outline; the map's zoom, popups and filters live in `assets/therapy.js`.
- Admin panel: https://addicto.ca/gestion/admin/ edits those JSON files through the GitHub API and shows visitor statistics. First sign-in on a device uses a fine-grained GitHub token limited to this repository (Contents: read and write; Actions: read-only); you can then set a username and password that encrypt the token on that device (PBKDF2 + AES-GCM). No password is stored in the code. Each save is a commit; `.github/workflows/build.yml` then rebuilds the pages and commits them, and GitHub Pages publishes them in 1–3 minutes.
- Visitor statistics: Cloudflare Web Analytics (no cookies). Put the site token in Admin → Réglages (`cf_beacon`); the build then adds the beacon, allows its hosts in the CSP and updates the privacy page. The dashboard reads the numbers through a small Cloudflare Worker, `gestion/cloudflare-worker.js` (setup steps at the top of that file), whose address goes in `stats_url`. The Worker holds the Cloudflare API key and only answers GitHub tokens that can push to this repository.
- `_build/` is not published (GitHub Pages skips folders starting with `_`).
- `app/` is the original offline app (rebuild with `python3 _build/build_app.py`); the website's own tools live at `/outils/` and `/en/tools/`.
