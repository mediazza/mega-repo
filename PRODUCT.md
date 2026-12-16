# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
One person: the site's owner, who signs in alone to the admin panel (`/gestion/admin/`) to edit content and watch visitor numbers. Uses it on desktop and phone about equally.

## Product Purpose
Addicto.ca is a free bilingual (French by default, English under `/en/`) website about addiction in Canada: articles, provincial and city resources, Quebec long-term therapy centres, national help lines, charts, screening scales and calculators. The admin panel lets the owner edit every piece of that content without touching code, publish it, and see how the site is being used. Success: an edit goes from idea to published page in minutes, with no broken data and a clear picture of traffic.

## Positioning
The admin is not a hosted CMS: it edits the site's JSON source files directly through the GitHub API (each save is a commit) and Cloudflare rebuilds the static site in 1–3 minutes. Statistics come from cookie-free Cloudflare Web Analytics through the owner's own Worker.

## Operating Context
Sections: Tableau de bord (dashboard), Audience, Page d’accueil, Articles, Ressources par ville, Thérapie longue durée, Provinces et territoires, Lignes nationales, Graphiques, Types de ressources, Contenu clinique, Réglages. Workflows: sign in (GitHub token, optionally locked on the device with a username and password), edit lists and forms, write articles in a rich editor with image upload, publish (commit), watch the build/deploy status, read traffic charts (views, visits, pages, referrers, countries, devices, hours). Interface language is French (fr-CA).

## Capabilities and Constraints
- Static files only: `gestion/admin/index.html`, `admin.css`, `admin.js`, `charts.js`, `editor.js`, `cover.js`; DOM built in plain JavaScript.
- Strict CSP: `default-src 'none'`, scripts and styles from `'self'` only, no inline styles in markup, no third-party fonts or CDNs; connections only to api.github.com and *.workers.dev.
- Charts are drawn by `charts.js` and take their colours from CSS custom properties.
- Admin pages are `noindex` and must never be framed.
- Article title-card artwork (`cover.js`) is published site content, not admin chrome.

## Brand Commitments
Name "addicto.ca", lowercase in the admin header. Logo at `/assets/logo.svg`. The public site uses greens. The owner asked for the admin to look futuristic in a "light sci-fi lab" sense: bright, clean, precise, thin lines, technical labels.

## Evidence on Hand
Real content in `_build/data/*.json` and `_build/content.json`. Real traffic only arrives through the stats Worker with the owner's token; no sample analytics exist in the repo, so any demo data must be labelled synthetic.

## Product Principles
1. Never lose an edit: drafts, dirty markers and save status stay obvious.
2. Publishing is a commit; status of the build must be visible.
3. Fast to scan on a phone as well as a desktop.
4. Health content: accuracy and calm over spectacle.

## Accessibility & Inclusion
Keyboard focus visible everywhere; text contrast to WCAG AA; works at phone widths.
