# EthnoAtlas UZ — Phase 2 baseline audit (2.1), 2026-12-26

Scope: the local build in `website/` as found at the start of Phase 2
Milestone 1 (184 pages = 46 routes × EN/UZ/RU/KAA; the live site at
https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/ may lag the local build
because pushes are batched with the owner present). Method: static
measurement of every generated page and asset, internal link/fragment
resolution over all pages, and headless Chromium (local HTTP server,
1440×1000 desktop / 390×844 mobile) for render timing, console errors,
overflow, map position and interaction timing. Before screenshots:
`~/workspace/your_files/ethnoatlas-phase2/before/` (home, analysis,
Tajik community profile; desktop + mobile; plus UZ/RU/KAA home desktop).

## Page weights (HTML, uncompressed / gzip-9)

| Measure | Value |
|---|---|
| Pages | 184 (46 routes × 4 languages) |
| Total HTML | 8,161,154 B (gzip 1,992,572 B) |
| Median page EN / UZ / RU / KAA | 48,501 / 50,786 / 60,434 / 52,265 B |
| Home EN | 104,241 B (gzip 31,710 B) |
| Home UZ / RU / KAA | 106,448 / 113,116 / 107,490 B |
| Analysis EN | 30,203 B (gzip 5,076 B) |
| Community profile (Tajiks) EN | 49,101 B (gzip 14,845 B) |
| Largest page | RU trends, 181,872 B (gzip 22,583 B) |

The homepage is the second-heaviest route because the map geometry,
ranked table, embedded map JSON and composition chart/table are all
server-rendered into it. That is the price of the no-JS fallback and is
kept; gzip brings it to ~32 KB.

## Assets

| Asset | Bytes | gzip |
|---|---|---|
| `assets/css/site.css` (single stylesheet, all pages) | 15,987 | 4,761 |
| `assets/js/map.js` (home map) | 20,397 | 6,596 |
| `assets/js/search.js` (lazy index) | 6,075 | 2,563 |
| `assets/js/trends.js` | 7,472 | 2,927 |
| `assets/js/compare.js` | 5,527 | 2,239 |
| `assets/js/districts.js` | 2,156 | 992 |
| `assets/js/site.js` | 1,230 | 612 |
| `assets/search-index.json` (lazy-loaded on first search focus) | 56,279 | 7,762 |
| `assets/favicon.svg` | 236 | 189 |

Zero dependencies, no webfonts, no CDN, no tracking. A homepage visit
loads HTML + CSS + `site.js` + `search.js` + `map.js` ≈ 151 KB
uncompressed (~46 KB gzip-equivalent), search index excluded until used.

## Render and interaction timing (headless, local server)

Local-server timings are a floor, not a network measurement; they show
parse/render cost, which is what the build controls.

| Page | DOMContentLoaded | Load | Map top (px from page top) |
|---|---|---|---|
| Home desktop 1440×1000 | 591 ms (first, cold) | 596 ms | 624 (map height 698) |
| Home mobile 390×844 | 35 ms | 44 ms | 735 (map height 254) |
| Analysis desktop | 48 ms | 103 ms | — |
| Profile (Tajiks) desktop | 28 ms | 69 ms | mini-map at 1,682 |
| Home UZ / RU / KAA desktop | 28 / 92 / 51 ms | 36 / 96 / 54 ms | 624 / 650 / 624 |

Map interactions (synchronous handler cost, home desktop): changing the
ethnic-group select 7.7 ms, switching dataset 1.7 ms, first search input
6.5 ms. All well inside a frame budget; no interaction work needed.

First-viewport finding: on desktop the map starts at 624 px, so roughly
the top third of the map is visible in a 1000 px viewport; on mobile it
starts at 735 px of an 844 px viewport, so only a sliver shows. This is
the benchmarking report's "first viewport" gap
(`reports/atlas_benchmarking_2026-12-26.md`) and the main target of the
2.3 homepage reconstruction: a more compact header/hero must move the
map up despite adding key statistics.

## Links and console

- 11,168 internal links/fragments across 184 pages: **0 broken**.
- Console errors/warnings on home, analysis, profile and UZ/RU/KAA home
  (desktop + mobile): **none**.

## Mobile / accessibility quick audit

Static checks over all 184 pages: exactly one `<h1>` per page, no
heading-level skips, `lang` set, skip link present, no `<img>` without
`alt` (the site is SVG/text), table captions and `th scope` enforced by
`check_site.py`. Current palette contrast (light): text on background
15.72:1, muted 7.44:1, accent 12.23:1, accent-2 4.91:1, focus 4.81:1 —
all pass WCAG AA for text; dark scheme is checker-audited the same way.

Issues found:

1. **Russian homepage horizontal overflow: 41 px** at 1440 px width
   (10-item nav in one nowrap row exceeds the container). EN/UZ/KAA fit.
   The 6-item nav in 2.3 fixes this structurally; the checker gains an
   overflow guard via the after-screenshot metrics.
2. Mobile nav is a horizontally scrolling strip: items past "Regions"
   are off-screen with no affordance. Replaced by a labelled menu
   toggle in 2.3 (no-JS checkbox pattern).
3. Many inline text links are under 24 px tall (25 on home desktop, 89
   on analysis, mostly table/profile links). WCAG 2.5.8 (AA) exempts
   inline links in text/tables; nav, controls and buttons already meet
   44 px-ish targets. Accepted, noted here; card/button links in the
   new homepage meet 44 px.
4. Map controls stay in one row on mobile (owner rule) but labels
   truncate ("Classific…", "A…"). Kept single-row; shorter labels and
   smaller type in the design system reduce truncation.
5. Serif display headings (Georgia) have no guaranteed coverage of
   Karakalpak ǵ (U+01F5) / ń (U+0144) on all platforms, so those
   glyphs fall back to a different face mid-heading. The design system
   moves headings to the verified sans stack (see `DESIGN_SYSTEM.md`).

## Benchmarking decisions carried into Milestone 1

From `reports/atlas_benchmarking_2026-12-26.md`: protect the century
stepper, four-language parity, map-first entry, 1939 district layer and
truncation honesty; most "worse" items (search, national comparator,
compact source line per visual, shareable URL state, per-chart CSV) were
already shipped on 2026-12-26. Remaining for this milestone: first
viewport, design polish (question-led headings, headline figures,
cards), and a compact 6-item navigation. Explicitly not added:
dot-density, ethnic-territory polygons, dominant-group headline map,
annual interpolation.

## Documentation sync (2.1)

Page counts in `README.md`, `website/README.md` and the
`PROJECT_PROGRESS.md` phase table said 180 pages / 45 routes; the build
has 184 / 46 since the Analysis page landed. Corrected in this
milestone. Dated changelog/progress log entries keep their historical
counts.
