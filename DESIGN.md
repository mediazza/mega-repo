---
surface: gestion/admin (addicto.ca administration)
mode: operate
direction: Expo 67 — light sci-fi lab
seed: none (unavailable; roll ran degraded, user picked "Expo 67" from three cards)
---

# Design: addicto.ca admin

Montreal's Expo 67 futurism, used as type, palette, density and one signature only. Navigation, forms, tables and
buttons stay the standard web controls. Source of truth: `gestion/admin/admin.css` (all tokens are in `:root`).

## Scene
One owner, on a laptop or phone, usually in daylight, editing content and checking traffic. That sets a light
interface: cool sky-white ground, white working surfaces.

## Palette (Restrained, with a tinted shell)
| Role | Token | Value |
|---|---|---|
| Ground | `--bg` | `#f4f8fc` |
| Surface / surface-2 | `--surface`, `--surface-2` | `#fff`, `#f7fafd` |
| Nav rail, segmented controls | `--rail` | `#e9f2fb` |
| Hairlines | `--border`, `--border-2` | `#dbe6f1`, `#c3d4e6` |
| Ink / secondary / tertiary | `--text`, `--dim`, `--faint` | `#0b1d33`, `#465d77`, `#62778f` |
| Expo blue (actions, selection, focus) | `--accent`, `--accent-2`, `--accent-text`, `--accent-soft` | `#0057b8`, `#1a73d9`, `#004797`, `#e4effb` |
| States | `--ok`/`--warn`/`--danger` (+ `-soft`) | `#0b7a52`, `#a84e05`, `#c0262d` |
| Chart series (CVD-checked) | `--s1..--s4`, `--s-other` | `#1f6fd6`, `#f2702e`, `#00a88a`, `#6a4ce2`, `#a7b4c2` |

Blue is only for primary actions, current selection, focus and data. Orange marks unsaved work (nav dot).

## Type
One family: Hanken Grotesk (variable, self-hosted in `gestion/admin/fonts/`, OFL). 15px body, fixed rem scale
(h1 1.6rem/720, h2 1rem/680, labels .74rem uppercase +.06em). Numbers use `tabular-nums`. Article body inside the
rich-text editor keeps Georgia, as a reading preview. Monospace only in code textareas.

## Shape and depth
Radii: 6px controls, 8px inner boxes, 10px cards, pills for counts and deltas. Depth comes from 1px hairlines; shadows
are neutral (`--lift` on cards, `--float` on toasts and tooltips). No nested cards, no one-sided accent bars:
selection is a full tint plus full border.

## Signature
A Biosphère-style geodesic lattice (24px equilateral triangles, hairline `#bcd3ea`), as SVG data URIs:
- top bar: the lattice shows on the right and fades out behind the brand;
- brand mark: a small geodesic sphere before "addicto.ca";
- sign-in card: a lattice dome drawn over the form.
Do not spread it further; data screens stay clean.

## Layout and responsive
Top bar 3.4rem, sticky. Desktop: 15rem nav rail + content (max 96rem). At 900px and below, the rail becomes a sticky
one-line strip that scrolls sideways under the top bar, and the save/publish header sticks below it.

## Motion
150–200ms colour/border transitions, toasts slide in (ease-out). `prefers-reduced-motion` turns it off.

## Constraints
CSP allows styles, fonts and images from `'self'` (plus `data:` images); no external fonts or CDNs.
