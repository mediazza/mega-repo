# Addicto (app)

Installable, offline web app (PWA): bilingual EN/FR withdrawal calculators and scales.

## Install on a phone / computer
1. Open `https://addicto.nurseer.com/app/`.
2. Open it once while online.
   - iPhone/iPad (Safari): Share → **Add to Home Screen**.
   - Android (Chrome): menu → **Install app**.
   - Desktop Chrome/Edge: install icon in the address bar.
3. After that it opens full-screen and works with no internet.

Releasing an update: edit `tools/build_app.py`, run `python3 tools/build_app.py`, then bump `VERSION` in `sw.js`.

Opening `index.html` straight from disk still works, but it can't be installed and isn't cached offline that way.

Supporting guidance only. It never replaces clinical judgment or your facility's protocol.
