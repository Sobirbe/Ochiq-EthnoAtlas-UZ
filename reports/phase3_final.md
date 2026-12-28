# EthnoAtlas UZ 3.0 — final report (Milestones 1–5, P1–P15)

Date: 2026-12-28. State: **built and verified locally, not
pushed.** Commit, push, deploy and live verification are pending
the parent batching the push with Sobir present. The live site
does **not** yet carry 3.0 (or Phase 2, or the Uzbek Cyrillic
mirror, or the Demoscope licence wording — all local since
2026-12-26/28).

## What 3.0 delivered

- **M1 (P1–P3)** Benchmarking matrix (`reports/benchmarking_3_0.md`);
  eight-item single-row nav (Home / Interactive Atlas /
  Communities / History / Compare / Analysis / Research & Data /
  About, dropdowns only where routes would orphan, all legacy
  URLs kept); compact hero, map 68% + always-visible national
  summary panel 32%, four generated stats, three Discover
  pathways, four generated evidence-linked findings; plain
  indicator names (no M-codes), classification in expandable Map
  settings, full map keyboard navigation.
- **M2 (P7)** Analysis as an eight-tab workspace (Overview /
  Diversity / Concentration / Composition / Similarity /
  Urbanisation / Gender / Historical), generated main finding per
  tab, Simpson shown as the identity Simpson = F, regional
  similarity matrix + Jensen–Shannon divergence, 1989→2026
  percentage-point change for groups named in both censuses.
  Validation F=0.198868, H=0.525154, effective=1.690719,
  HHI=0.801132 asserted at build, in check_site and in JS smoke.
- **M3 (P4–P6)** Communities: evidence-only profiles, discrete
  unconnected history markers (missing = dash, no series for
  residual/Lyuli), top-5 bars with national benchmark, related
  communities by one transparent overlap criterion, alias
  search/sort/filters. History: timeline 1897 gap + 1926–2026,
  discrete play/pause, count/% toggle, compare-observations with
  comparability status. Compare: region-vs-Uzbekistan panel,
  similarity matrix, pp differences, labelled 2021-vs-2026
  arithmetic-difference table.
- **M4 (P8–P12)** About as eleven-section accordion (citations
  once, essential labels only elsewhere); navy/teal/turquoise/
  blue/gold palette, persisted light/dark toggle; compact
  language dropdown, remembered language redirects only from
  English root; typo-tolerant categorized search; integrity
  layer (`docs/data_integrity.md`, generated source registry +
  SHA-256 manifest, checker-guarded).
- **M5 (P13–P15, this pass)** Mobile/performance/accessibility
  QA, three defects found and fixed, scored critical review
  (`reports/critical_review_3_0.md`, **84/100**), this report.

Five languages throughout: EN, UZ-Latn (Ö Ğ Ş Ç), UZ-Cyrl
(transliteration of the Latin text), RU, KAA (machine-assisted,
pending native review, labelled). 240 pages, 2,907 dictionary
strings per language, identical key sets.

## M5 QA results (2026-12-28, headless Chromium, localhost)

- **Matrix:** 94 loads — 18 pages × 360/1440px, 8 pages ×
  320/360/390/412/768/1024/1440/1920px, dark scheme 4×2,
  landscape 844×390. Horizontal overflow 0px everywhere;
  console errors/warnings 0; failed requests 0; CLS 0 in 91
  loads, max 0.0128 (Communities 768px).
- **Defects fixed:** (1) mobile menu label overlapping
  language/theme controls ≤52rem → in flow below masthead;
  (2) language dropdown clipping off-screen at 844px → anchored
  to header tools; (3) classification select 19px → 44px.
  Each has a new check_site guard.
- **Accessibility:** all text/background token pairs ≥4.5:1 in
  both schemes (computed); 0 unlabelled controls / empty
  buttons / broken aria refs / duplicate ids / heading skips
  on 8 audited pages; keyboard walk + focus outline verified;
  map regions labelled links. No screen-reader test — AA is
  audited, not certified.
- **Performance (lab only, no Lighthouse, no field data):**
  home 151,985 B HTML (40.5 KB gzip) + CSS 39,692 (9.5) +
  map.js 69,790 (18.8); Analysis 260,981 B (43.8 gzip), the
  largest page; JS total 166,068 B/10 files, per-page subset;
  search index 108,578 B lazy. Localhost medians indicative
  only (home ~0.6s, Analysis ~1.1s, high variance).
- **Downloads:** 475 HTML references, 0 missing; manifest 63
  rows, all SHA-256 match; 64 files, 3.22 MB.
- **Suites:** check_site 99,906 checks / 240 pages / 0 failures
  (JS smoke 1,365/0 inside); repo tests 32/32.

## Screenshots (before → after)

- Before 3.0: `~/workspace/your_files/ethnoatlas-3-0/m1/before/`
  (home desktop/mobile)
- M1 after: `…/m1/after/` (7) · M2: `…/m2/` (6) · M3: `…/m3/`
  (8) · M4: `…/m4/` (6, incl. dark + search typo)
- M5 final: `…/m5/` — home-desktop, home-mobile,
  home-dark-desktop, home-kaa-mobile, home-uzcyrl-desktop,
  analysis-desktop/mobile, compare-desktop, history-desktop,
  communities-mobile, about-desktop, districts1939-mobile (12)

## Changed-files inventory for the parent batched push

No local git repository exists in `~/workspace/ethnoatlas-uz/`,
so the push is a file-tree upload, not a diff. Pushable tree
(website + docs + reports + tests + pipelines + root files,
excluding `__pycache__`, gitignored raw data and `sources/`):
**407 files, 27.38 MB**. Suggested ~2.4 MB batches (path order,
greedy fill; regenerate mechanically at push time — the split
below is a size plan, not a manifest):

| Batch | Size | Files | From → to |
|---|---:|---:|---|
| 1 | 2.37 MB | 94 | .gitignore → website/communities/kyrgyz/index.html |
| 2 | 2.18 MB | 75 | website/communities/latvian/ → website/downloads/data_dictionary.csv |
| 3 | 1.52 MB | 1 | website/downloads/districts_1939.csv (single large file) |
| 4 | 2.38 MB | 14 | website/downloads/historical_national.csv → website/kaa/communities/estonian/ |
| 5 | 2.40 MB | 32 | website/kaa/communities/georgian/ → website/kaa/regions/namangan-region/ |
| 6 | 2.08 MB | 15 | website/kaa/regions/navoi-region/ → website/locales/strings_ru.json |
| 7 | 2.35 MB | 23 | website/locales/strings_uz-cyrl.json → website/ru/analysis/ |
| 8 | 2.39 MB | 22 | website/ru/atlas/ → website/ru/communities/turkmen/ |
| 9 | 2.17 MB | 36 | website/ru/communities/ukrainian/ → website/uz-cyrl/about/ |
| 10 | 2.32 MB | 20 | website/uz-cyrl/analysis/ → website/uz-cyrl/communities/russian/ |
| 11 | 2.31 MB | 32 | website/uz-cyrl/communities/tajik/ → website/uz/communities/azerbaijani/ |
| 12 | 2.38 MB | 27 | website/uz/communities/belarusian/ → website/uz/regions/andijan-region/ |
| 13 | 0.53 MB | 16 | website/uz/regions/bukhara-region/ → website/uz/trends/ |

M5-only changes (if a smaller final batch is preferred after
M1–M4 land): `website/assets/css/site.css`,
`website/tests/check_site.py`, `reports/critical_review_3_0.md`,
`reports/phase3_final.md`, `PROJECT_PROGRESS.md`, `CHANGELOG.md`.
No HTML was regenerated in M5 (CSS-only fixes), so no page
churn. Binary files: none in the pushable tree (XLSX twins were
removed 2026-12-26; screenshots live outside the repo).

Deployment checklist for the parent: push batches with Sobir
present → confirm Pages workflow green (check_site runs in CI)
→ open live home/analysis/compare in EN + one of UZ/RU/KAA at
mobile width, run one search, open the language dropdown, check
dark toggle → only then report live. Dataset version stays
0.7.0 (data unchanged in 3.0); no DOI claimed.

## Known limitations carried forward

Karakalpak unreviewed; UZ-Cyrl transliteration; 2026 seven-group
truncation (diversity = lower bound); no modern district data;
candidate boundaries not official; Demoscope open licence by
editor's confirmation, unnamed; Fergana label collisions on
mobile; Analysis/home HTML weight; no field performance or
screen-reader verification. Full list + backlog:
`reports/critical_review_3_0.md`.
