"""Cloudflare build output: copy the generated site to dist/, leaving out the sources.
Build command: python3 _build/build_site.py && python3 _build/dist.py ; deploy command: npx wrangler deploy (see wrangler.jsonc)"""
import os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
SKIP = {".git", ".github", "_build", "dist", "README.md", "CNAME", ".gitignore", "__pycache__", "wrangler.jsonc",
        ".claude", "design-md", "node_modules", "package.json", "package-lock.json",
        "PRODUCT.md", "DESIGN.md", ".impeccable"}  # dev tooling, never published
HEADERS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: geolocation=(self), camera=(), microphone=(), interest-cohort=()
/sw.js
  Cache-Control: no-cache
/manifest.webmanifest
  Cache-Control: no-cache
/gestion/*
  X-Frame-Options: DENY
  Content-Security-Policy: frame-ancestors 'none'
  X-Robots-Tag: noindex, nofollow
  Cache-Control: no-cache
"""

shutil.rmtree(DIST, ignore_errors=True)
os.makedirs(DIST)
for name in os.listdir(ROOT):
    if name in SKIP:
        continue
    src = os.path.join(ROOT, name)
    if os.path.isdir(src):
        shutil.copytree(src, os.path.join(DIST, name), ignore=shutil.ignore_patterns("__pycache__"))
    else:
        shutil.copy2(src, DIST)
open(os.path.join(DIST, "_headers"), "w").write(HEADERS)
assert os.path.isfile(os.path.join(DIST, "index.html")) and os.path.isfile(os.path.join(DIST, "gestion", "admin", "index.html"))
print("dist ready:", sum(len(f) for _, _, f in os.walk(DIST)), "files")
