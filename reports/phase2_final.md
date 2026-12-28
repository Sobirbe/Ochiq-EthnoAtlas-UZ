# EthnoAtlas UZ — Phase 2 final report (Milestones 1–4)

> **Licence update (2026-12-28):** Demoscope Weekly editor Kirill
> Vladimirovich Reshetnikov confirmed the tables are published
> under an open licence and republication is welcome with links
> to the source pages (no specific licence name stated). Any
> permission-pending wording below records the position at the
> time of writing and is superseded; see
> `reports/demoscope_permission_granted_2026-12-28.md`.

Date: 2026-12-26. State: **built and verified locally, not pushed.**
Commit, push, deploy and live verification are **pending the parent
batching the push with Sobir present** — nothing in this report
claims the live site carries Phase 2. Live site at writing remains
the pre-Phase-2 build. Screenshots:
`~/workspace/your_files/ethnoatlas-phase2/{before,m1,m2,m3,m4}/`.

Integrity rules held throughout: no fabricated data/references;
census vs estimate vs historical tables never mixed; missing =
not separately published, never zero; 2026 seven-named-groups
truncation labelled; no interpolation, district inference,
dot-density, synthetic maps or group colours; Demoscope-derived
tables attributed, not CC BY, permission requested 2026-12-26,
reply pending, permission not claimed; Karakalpak machine-assisted
pending native review, labelled on every KAA page; no DOI/Zenodo
deposit invented.

## Features delivered (2.1–2.16)

- **2.1–2.3** Baseline audit, design system (navy/teal/turquoise,
  AA gold-text, verified system font stack for EN/RU/ÖĞŞÇ/
  Karakalpak), map-first homepage, six-item nav + dropdown, no-JS
  mobile menu, census timeline, provenance footer.
- **2.4–2.6** Advanced map (M01–M08 live, M09–M12 disabled with
  reasons; adaptive/fixed/continuous/quantile/equal
  classifications; zoom/pan/fullscreen; CSV/SVG/PNG download;
  shareable URL state), region panel (side/bottom sheet),
  comparison workspace (2–4 regions, one dataset).
- **2.7–2.9** Analytical dashboard (F/H/effective/HHI/CR, LQ
  heatmap+matrix, dissimilarity D, concentration curves,
  historical indices with k), 22 enriched community profiles,
  historical explorer (1897 documented gap, original/harmonised
  classification, harmonised geography disabled with reason,
  comparability status per observation, boundary register).
- **2.10 Multilingual refinement.** Parity audit: 48 routes × 4
  languages = 192 pages; dictionaries 2,631 strings each, identical
  key sets (checker-asserted); missing key aborts the build, so no
  silent untranslated rendering. Stable ids everywhere (group_id,
  dataset, mode, classification, rank indicators — never translated
  keys; checker + smoke assert). Language switch preserves page +
  compatible filters/selection for map, compare, explorer and
  analysis (analysis gained `rank_nsc2026`/`rank_egov2021` URL
  state in M4; unknown parameters are dropped, not forwarded).
  Numbers localised (space thousands, comma decimals) with values
  checker-verified identical; dates localised through the
  dictionaries. Terminology normalised: Uzbek one term per concept
  (joylashuv koeffitsiyenti, fraksionallaşuv; 13 + 5 drifted
  strings corrected, checker-guarded). Identical-to-English
  dictionary values audited: remaining ones are format names, ids,
  licences and proper names.
- **2.11 Search.** Index 197 → 243 entries: regions, communities
  (source labels + every documented historical published label as
  aliases; non-equated «цыгане» deliberately **not** an alias for
  Lyuli), 11 indicators (M01–M08, D, CR, mother tongue), 141 1939
  districts/cities, 8 census/estimate years, 35 publications from
  the literature catalogue, 12 pages. Ranking exact title/alias >
  title prefix > word prefix > title substring > alias substring,
  grouped by type, keyboard (arrows/Enter/Escape, combobox ARIA),
  lazy-loaded (90,656 B, 13,939 B gzip), spelling/transliteration
  folding (old/new Uzbek, Russian, digraphs). URL parameters
  documented on the Research page (`dataset`, `group`, `mode`,
  `classification`, `region(s)`, `year`, `comparable`,
  `rank_nsc2026/egov2021`, toggles).
- **2.12 Research centre.** Dataset catalogue (formats + licence
  per dataset), dataset metadata/provenance table, data dictionary
  download (`data_dictionary.csv`), classification correspondence
  summary computed from the 1,684-row crosswalk at build time
  (same-label 612; not named in 2026 published-7: 705, inside the
  residual; residual-only 826; candidate-renamed unverified 14;
  unresolved explicit) + `classification_correspondence.csv`,
  boundary documentation (candidate boundaries, undissolved rings,
  register summary on Explorer), revision register + corrections
  register, reproducibility instructions, citation generator
  (APA/BibTeX/RIS, per-dataset, access date, copy/download,
  client-side; no DOI emitted), publications/literature summary
  (35 records, verification status), limitations and licences
  linked to About. Exports: CSV + JSON (canonical; CSV opens
  directly in spreadsheet software — XLSX twins were removed in
  the 2026-12-26 deploy fix, binary files cannot be pushed via
  the UTF-8-only route), GeoJSON boundaries (85 KB, 14 MultiPolygon features,
  ODbL attribution + undissolved-rings note in every feature),
  SVG/PNG from map options, PDF via print stylesheet (controls
  hidden, external URLs expanded). **Parquet not offered**:
  pyarrow is not installed in the build environment; stated on the
  Research page rather than shipping an unverified export.
  `CITATION.cff` + `.zenodo.json` added as ready metadata only —
  no deposit made, no DOI registered or claimed.
- **2.13 Mobile.** Headless Chromium at 320/360/375/390/412/768/
  1024/1440/1920 × home/map-state/compare/analysis/explorer/
  profile/research, plus 844×390 landscape. Found and fixed:
  language-switcher nowrap overflow at 320px (all pages) and
  key-stats overflow at ≤390px. After fix: **zero horizontal
  overflow at every width/page tested**, region panel verified as
  bottom sheet at 390px with a real click, screenshots in m4/.
- **2.14 Performance/accessibility.** Lab metrics only (local
  headless Chromium, 390px, median of 3 cold loads; **not field
  Core Web Vitals, no Lighthouse available in this environment**):
  home load ≈121 ms, DCL ≈119 ms, transfer ≈98 KB; analysis
  ≈118/65 ms, ≈48 KB; research ≈71/70 ms, ≈46 KB; community
  profile ≈113/112 ms, ≈98 KB; CLS 0 on all four; map group-change
  interaction ≈3 ms. Page weights (raw/gzip): home 156,917/41,050;
  analysis 218,055/37,448; research 23,347/7,424 (was 14,222/5,135
  before M4 — the research centre is the growth); CSS 29,500/7,199;
  search index lazy-loaded only on first focus. All scripts
  deferred, zero dependencies, no webfonts, geometry pre-simplified
  (~0.015°). WCAG 2.2 AA audit: contrast pairs checker-asserted in
  both schemes; skip link first tab stop with 3px focus outline;
  svg/img/input labelling 0 violations on sampled pages;
  reduced-motion transitions 0s; dark scheme verified;
  forced-colors rules present; standalone links/checkboxes ≥24px
  (inline prose links use the WCAG inline exception; small map
  shapes have callout/table/search equivalents).
- **2.15 QA.** `check_site.py` **46,725 checks, 192 pages, 0
  failures** (was 46,505 at M3); JS smoke **908 executions, 0
  failures** (was 872); repo tests **32/32**. Console errors: none
  across 9 widths × 7 pages and 16 all-language sampled pages.
  Broken links/fragments: checker-verified on all 192 pages.
  Visual regression set: m4/ screenshots (24 width/page shots +
  panel, search, dark/reduced-motion, landscape, language-switched
  Uzbek home).
- **2.16 Deployment readiness.** See checklist and batches below.
  PROJECT_PROGRESS/CHANGELOG/README/DESIGN_SYSTEM synced.

## Before/after metrics

| Metric | Pre-Phase-2 (baseline) | After M4 (local) |
|---|---|---|
| Pages | 184 (46 routes × 4) | 192 (48 × 4) |
| Dictionary strings/language | 2,065 | 2,630 (after XLSX deploy fix) |
| check_site | 38,112 checks | 46,725 checks, 0 failures |
| JS smoke | 288 executions | 908 executions, 0 failures |
| Search entries/types | 197 / 5 types | 243 / 7 types |
| Horizontal overflow 320px | RU home +41px (baseline) | 0 at 320–1920, 7 pages |
| HTML total | — | 13,468,263 B (192 pages) |
| Research page | 14,222 B | 23,347 B (catalogue/registers/generator) |
| Exports | CSV/JSON + chart CSVs | + GeoJSON, dictionary, correspondence (XLSX removed, deploy fix) |

## Multilingual status

EN/UZ (latest Latin Ö Ğ Ş Ç)/RU complete; KAA machine-assisted,
pending native review, labelled in footer + About + checker-
asserted on every KAA page. Uzbek Cyrillic still deferred
(reviewed transliteration not yet checkable). 105 new strings per
language in M4 (2,526 → 2,631).

## Limitations (unchanged unless noted)

- Demoscope permission reply pending; historical/1939 tables not
  CC BY. 2026 full group list not found (seven named + other).
  2021 estimate not comparable with 2026 as change. No verified
  historical geometry; harmonised geography disabled. Regional
  urban/sex not published (national only). Candidate boundaries,
  not official. Parquet unavailable (no library). No DOI/Zenodo
  deposit. Lab perf only — no field data, no Lighthouse run.
  Karakalpak native review pending. Version stays 0.7.0 until the
  owner bumps it at push/release.

## Deployment checklist (parent + Sobir)

1. Review this report + m4 screenshots; confirm scope.
2. Push in batches below (~2.4 MB each; sizes are local totals —
   the actual diff against remote main must be computed by the
   parent, as this workspace has no git checkout).
3. After push: confirm GitHub Pages deploy run succeeds; open the
   live site in EN/UZ/RU/KAA, desktop + mobile; verify map,
   compare, analysis, explorer, search, research downloads
   (CSV/JSON/GeoJSON), language switch with URL state.
4. Only then report live; update PROJECT_PROGRESS with commit SHA
   and deploy verification. Consider a version bump + GitHub
   release at that point (owner decision).
5. Zenodo deposit / DOI only on Sobir's explicit instruction
   (metadata ready in `.zenodo.json` / `CITATION.cff`).

## Changed-files inventory (local sizes, for batching)

Website total 20,740,893 B. Largest parts: downloads 3,236,170
(59 files after the XLSX deploy fix, incl. GeoJSON 85,207 + dictionary/
correspondence CSVs), ru/ 3,735,492, kaa/ 3,317,819, uz/ 3,253,213,
locales 2,245,277, communities 1,857,218, scripts 683,257,
data 588,469, regions 336,536, tests 245,317, assets 239,226
(incl. new research.js 4,758, search-index 90,656), analysis
218,055, trends 162,170, atlas 151,841, districts-1939 95,438,
explorer 83,989, compare 45,892, research 23,347, about 19,783,
languages 10,553. Repo docs: CITATION.cff, .zenodo.json,
reports/phase2_final.md, PROJECT_PROGRESS.md, CHANGELOG.md,
README.md, DESIGN_SYSTEM.md, website/README.md.

Suggested push batches (~2.4 MB cap, order matters only for
reviewability — Pages serves the final tree):

1. Code + docs: website/scripts, website/tests, website/assets,
   CITATION.cff, .zenodo.json, reports, root docs (~1.3 MB).
2. Locales + EN pages: website/locales, EN route dirs (~2.4 MB;
   split communities/regions if the diff is larger).
3. UZ mirror (~3.25 MB local; split uz/communities from the rest
   if needed to stay under the cap).
4. RU mirror (same split as UZ).
5. KAA mirror (same split).
6. Downloads + data: website/downloads, website/data (~3.8 MB
   local; split chart CSVs from the three main datasets +
   GeoJSON).

## Next milestones

Push + live verification (above); Karakalpak native review;
Demoscope permission reply handling; 2026 district release watch;
Parquet if pyarrow becomes available; field performance data
after deploy; Phase 3+ per ROADMAP (data discovery/harmonisation
continuation).
