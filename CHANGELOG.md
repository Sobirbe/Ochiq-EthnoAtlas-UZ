# Changelog

## 2026-12-31 — Shorter pages, one citation per page

- Per-figure source lines replaced by one line at the foot of each page linking
  to About; checks updated to match (denominator captions no longer required).
- Featured findings shortened; non-repeating ones shown first.
- Formula, limitation and territory notes folded on Analysis and Trends.
- New short strings need human review in Uzbek, Russian and Karakalpak.

## 2026-12-31 — Plain wording, panel labels, Home headline figures

- Region panel: the share of a group living in the region now reads as label
  then value.
- Diversity shown as the chance that two residents differ in ethnicity; F, H,
  effective number and k are folded behind an info button.
- "Jenks" and formula notes replaced with plain wording in all five languages
  (new strings need human review).
- Home: three headline figures above the map, linked to their evidence.

## 2026-12-31 — How ethnicity was recorded (English and Russian only)

- About page note on recording rules in 1926, 1939–1989, 2021 and 2026, with
  sources. Left out of the Uzbek and Karakalpak editions on owner instruction.

## 2026-12-31 — Phone map and page width (published, commit 60444cc)

- Phones: ranked bars under the map replace on-map values; the national
  summary moves below them; a tapped region's summary stays by the map.
- Page width raised from 68rem to 90rem; map section headings visually
  hidden on wide screens (kept for screen readers).
- Unpublished groups and unmapped indicators removed from menus where the
  browser supports it (options remain disabled).

## 2026-12-31 — Priority 1 usability fixes (published, commit 07ee222)

- Tashkent/Fergana inset moved below the main map (covered Khorezm).
- Largest / second-largest views name the group on each region
  (no group colours); phone width shows names for fewer units.
- Legend note names the real "Fixed" menu option.
- Compare: 2021-2026 difference column removed (page and CSV);
  signed zeros print as 0.0.
- Localised F/H decimals and Compare source line.
- Uzbek title of Historical explorer: "Tarixiy maʼlumotlar".

## 2026-12-28 — Task C content (built locally, not pushed)

- Home: discrete-marker small multiples of national shares
  1926-2026 for the seven 2026-named groups below the map (no
  connectors across the 1926 territory break / 2021 estimate /
  2026 truncation; ring, hollow square and double-ring markers;
  1dp labels; Trends seven-groups CSV; compact source label).
  Fifth featured finding: mother tongue table 2.10, Tajiks
  752,839/1,276,941 = 59.0% and Kyrgyz 75,426/219,091 = 34.4%
  displayed (exact 58.96%/34.43%), generated and checker-recomputed.
- 1939 names: clean display name + source-spelling second column
  on the districts page; display/source/centre/former/basis/
  uncertain fields in districts_1939.json and CSV; both forms in
  search-index aliases and district search. Rules in
  website/scripts/district_names_1939.py + METHODOLOGY.md
  (17 uncertain stems flagged, 30 attested-form exceptions,
  Kattaqörğon/Jizzax in latest Uzbek orthography).
- og:image + twitter card on all 240 pages: text-free map preview
  website/assets/og-map.svg (1200x630, from dissolved geometry,
  scripts/make_og_image.py), referenced by absolute live URL.
  SVG is text and deploys via the UTF-8 push route; the earlier
  binary og-map.png crashed CI check_site (FileNotFound) and was
  removed — PNG generation is now optional (--png, local only,
  unreferenced, never required by CI).
- History narrative: observations vs documented explanations
  separated, only from literature already verified in the repo
  (Abramson 2001, Ferrando 2008, Vareikis & Zelensky 1924,
  Tursunov 1957, Saipova 2025, Fedorko 2020, Bedrina &
  Tukhtarova 2016, boundary register); migration/deportation
  evidence stated thin (only documented item: 1937 Korean
  deportation note). Full references in About
  #history-references.
- Five languages, dictionaries 2,983 strings each (UZ latest
  ş/ç, UZ-Cyrl regenerated via make_uz_cyrl.py, RU, KAA
  machine-assisted labelled). check_site 104,218/0, JS smoke
  1,365/0, repo tests 32/32; screenshots
  ~/workspace/your_files/ethnoatlas-taskc-20261228/. Not pushed.

## 2026-12-28 — Uzbek orthography + one-decimal percentages (built locally, not pushed)

- Uzbek (Latin) fully converted to the latest orthography
  (ş/ç, Ş/Ç initial): no sh/ch digraphs remain in the UI
  dictionary, embedded JS strings or generated Uzbek pages
  outside documented exceptions (Shukurov as published — the
  Şukurov citation variants normalised to it — Ochiq Tuman
  brand, SHA/OCHA, English, Google Sheets, Qaraqalpaqsha,
  URL-parameter names share/shannon, source label latish,
  URLs/file names/identifiers). Generic ochiq -> oçiq; place
  names already latest (Toşkent, Qaşqadaryo). Search folding
  still accepts old sh/ch, o'/g' and Cyrillic spellings.
  Uzbek (Cyrillic) dictionary regenerated from the corrected
  Latin via make_uz_cyrl.py (ş->ш, ç->ч).
- Displayed shares/percentages rounded to one decimal place
  site-wide (89.4%, 3.3%, 65.9, 18.4): build.py share(),
  percentage-point differences, legend edges and fixed bins
  (2.0/10.0/50.0%), map/compare/trends/explorer/analysis JS
  (incl. CR shares), chart labels/axes/tooltips, findings.
  Floor rule: nonzero below 0.05% reads <0.1% (localised
  <0,1%), 0.0% is a true zero only; documented in Research
  methodology in all five languages. Counts unchanged; CSV
  downloads and methodology/validation formulas keep full
  precision (the 0.05% threshold itself is the checker's sole
  allowlisted 2-decimal %). Dictionaries re-keyed
  2,907 -> 2,807 strings/language (1-decimal keys; duplicate
  precision variants merged).
- Research boundary text corrected: the GeoJSON export now
  carries the same dissolved, topology-preserving candidate
  region geometry (internal district edges not retained, not
  for cadastral area analysis) — EN + UZ + UZ-Cyrl (regen) +
  RU + KAA (machine-assisted, labelled as such).
- check_site.py guards: no sh/ch in generated Uzbek pages,
  dictionary values or search-index Uzbek titles outside the
  exception list; no displayed % with 2+ decimals or integer %
  in any language (allowlist above); findings recomputed at
  one decimal; floor-rule and stale-sentence checks.
  Verified: build.py (5 languages, 240 pages), check_site
  103,613/0, JS smoke 1,365/0, repo tests 32/32; screenshots
  ~/workspace/your_files/ethnoatlas-taskb-20261228/. Not pushed.

## 2026-12-28 — External review: map geometry + display fixes (built locally, not pushed)

- Geometry: districts now dissolved to the 14 regions before
  simplification and shared boundary arcs simplified once
  (`website/scripts/extract_boundaries.py`, stdlib), fixing stray
  interior line fragments from per-district-ring simplification.
  `region_boundaries.json` 82,624 -> 28,637 B (211 district rings /
  4,766 pts -> 18 region rings / 1,344 pts; 0 interior segments,
  0 proper crossings); GeoJSON download regenerated with holes
  grouped into outer polygons (85,207 -> 33,211 B).
  `check_site.py` guards: no interior/exterior stray segment
  (winding test), no repeated segment, shared borders identical,
  rendered outline segment count equals ring + inset segments.
- Display: exposed Aral bed faded; Tashkent/Fergana callout now
  carries an eastern inset (same dissolved geometry, cropped
  viewBox, tracks shading and count circles, clickable; no new
  locale strings); label points spread, count-mode labels lift
  above proportional circles, colliding eastern main-map labels
  hidden on mobile (carried by the inset); mobile zoom is a
  top-left row and the inset a top-right overlay, neither covering
  Andijan/Fergana; single-row dropdowns fit full English text at
  390px (compact chevron, rebalanced flex) and carry the full
  option text as `title` for longer options/languages.
  Adaptive (Jenks) default, slogan, five languages and single-row
  controls preserved; no locale dictionaries edited.
- Verified: build.py + build_i18n.py, check_site 100,197 checks /
  240 pages / 0 failures, JS smoke 1,365/0, repo tests 32/32;
  count + share screenshots desktop/mobile in
  `~/workspace/your_files/ethnoatlas-review20261228/`.
  Not pushed.

## 2026-12-28 — EthnoAtlas 3.0 Milestone 5 (P13–P15, final QA)

- P13 Mobile/performance: 94 headless-Chromium loads (18 pages
  at 360/1440px; 8 pages at 320/360/390/412/768/1024/1440/
  1920px; dark scheme; landscape 844×390) — horizontal overflow
  0px and console errors 0 everywhere; CLS 0 in 91 loads, max
  0.0128. Lab page weights recorded honestly (home HTML
  151,985 B, Analysis 260,981 B, CSS 39,692 B, map.js 69,790 B;
  no Lighthouse run, no field CWV claim).
- P14 Accessibility: computed WCAG AA contrast for all
  text/background token pairs in light and dark schemes (all
  ≥4.5:1); keyboard walk, labels, aria references, heading
  order and target sizes audited in-browser. Three defects
  found and fixed (CSS only, checker-guarded): mobile menu
  label overlapping the language/theme controls ≤52rem;
  language dropdown clipping off-screen at 844px landscape;
  classification select 19px tall (now 44px).
- P15 Critical review: `reports/critical_review_3_0.md` scored
  **84/100** (UX 16.5/20, cartography 12/15, credibility
  13.5/15, integrity 14/15, design 8/10, analytics 8.5/10,
  mobile 4/5, performance 3.5/5, accessibility 4/5) with
  evidence, honest weaknesses and backlog. Final report
  `reports/phase3_final.md` (features, QA, screenshots list,
  407-file / 27.38 MB push inventory in ~2.4 MB batches).
- Downloads verified: 475 references, 0 missing; manifest
  SHA-256 all match. Five languages, 240 pages. check_site
  99,906/0, JS smoke 1,365/0, repo tests 32/32. Screenshots
  `~/workspace/your_files/ethnoatlas-3-0/m5/`. Built locally,
  **not pushed** — EthnoAtlas 3.0 complete locally.

## 2026-12-28 — EthnoAtlas 3.0 Milestone 4 (P8–P12)

- P8 Citations: About is an eleven-section accordion (project
  and objectives; researcher and independence with ORCID;
  sources and archive with the Demoscope Weekly open-licence
  per-census source links; methodology; correspondence and
  comparability; limitations; ethics; licensing; citation with
  APA/BibTeX/RIS generator; revision history; contact and
  corrections). Data pages keep only essential labels —
  2026 Census (final) · 15 Jan 2026, 2021 Administrative
  Estimate (not a census), year Census · Historical
  boundaries — plus denominators. Export attribution preserved.
- P9 Visual/dark: navy/teal/turquoise/blue/gold palette with
  AA blue in both schemes; persisted light/dark toggle
  (system preference by default); more whitespace/hierarchy.
- P10 Multilingual: compact language dropdown; remembered
  language redirects only from the English root home page,
  never from deep links; page and URL state preserved.
- P11 Search: typo tolerance by bounded edit distance
  (exact matches first, categorized results, five
  scripts/transliteration/partial; years never fuzzy).
- P12 Integrity: `docs/data_integrity.md`; generated
  `downloads/source_registry.csv` and SHA-256
  `downloads/manifest.csv`; checker guards registry,
  manifest hashes, duplicate keys/rows and attribution
  headers in every export. Dataset version stays 0.7.0
  (data unchanged).
- Five languages (2,907 strings/dictionary; UZ-Cyrl derived).
  check_site 99,903/0, JS smoke 1,365/0, repo tests 32/32.
  Built locally, **not pushed**.

## 2026-12-28 — EthnoAtlas 3.0 Milestone 2 (P7 Analysis tab workspace)

- Analysis rebuilt as an eight-tab workspace (Overview /
  Diversity / Concentration / Composition / Similarity /
  Urbanisation / Gender / Historical) replacing the long page:
  every panel server-rendered, JS tab switching with URL hash
  state and arrow-key navigation, legacy `#matrix` /
  `#urban-rural` anchors mapped to their tabs, no-JS fallback
  shows all panels with anchor tab links. Each tab opens with
  a generated plain-language main finding; method/formula in
  expandable notes; citations once in About, compact source
  label per visual.
- Indicators: F, Shannon H, effective number, HHI, CR1/3/5,
  LQ, dissimilarity D, plus Simpson diversity shown as the
  identity it is (Simpson = F exactly, never independent
  evidence), regional composition similarity matrix with
  most/least similar pairs and Jensen–Shannon divergence
  (nats), region-vs-national similarity/JSD, and 1989→2026
  percentage-point change for groups named in both censuses.
  Category treatment, denominators and the 2026 truncation
  lower bound stated per tab; 2021 vs 2026 diversity never
  compared directly. Validation 2026 F = 0.198868,
  H = 0.525154, effective = 1.690719, HHI = 0.801132 asserted
  at build, in check_site and in the JS smoke test.
- New CSVs: analysis-similarity-2026 (91 pairs),
  analysis-similarity-national-2026,
  analysis-pp-change-1989-2026; Simpson column added to the
  diversity/historical CSVs. Search indicators deep-link to
  tabs. Five languages (2,777 strings/dictionary; UZ-Cyrl via
  `make_uz_cyrl.py`, Jensen exception Йенсен). Built locally,
  **not pushed**.

## 2026-12-28 — EthnoAtlas 3.0 Milestone 1 (benchmarking, IA, homepage, cartography)

- Benchmarking matrix: `reports/benchmarking_3_0.md` (focused
  update of the 2026-12-26 report; OWID/ONS/US Census/Pantheon/
  Data Commons/PopulationPyramid/Pudding/IPUMS/ABS/MacroMicro).
- P1 IA: eight-item single-row nav (Home / Interactive Atlas /
  Communities / History / Compare / Analysis / Research & Data /
  About); dropdowns only where routes would orphan (Regions +
  Languages under Interactive Atlas; Trends + 1939 districts
  under History, landing = historical explorer). All URLs kept.
- P2 Homepage: compact hero (title, explore-since-1926 subtitle,
  slogan secondary), map 68% + always-visible national summary
  panel 32% (region summary on selection; close/Esc returns to
  national), map in first mobile viewport, four generated stats
  below the map, three Discover pathways, four generated
  evidence-linked findings (diversity leader, concentration
  extreme, largest 1989–2026 share change among groups named in
  both censuses, most similar regions by composition similarity).
  Duplicated composition chart and census timeline removed from
  home (data remain in Analysis/History/downloads).
- P3 Cartography: plain indicator names, no M-codes in dropdowns
  or captions (codes kept only as hidden search aliases);
  classification and secondary controls in expandable Map
  settings; keyboard navigation (arrows move between regions,
  Space/Enter opens, Esc returns to national); zoom/pan/
  fullscreen/download/share preserved.
- Five languages (2,678 strings/dictionary; UZ-Cyrl derived via
  `make_uz_cyrl.py`). Built locally, **not pushed**.

## 2026-12-28 — Uzbek (Cyrillic) version; switcher label removed

- Owner instruction: remove the "Til:"/"Language:" label before the
  language links, and add an Uzbek Cyrillic option. Switcher now
  reads English · Özbek · Ўзбек · Русский · Qaraqalpaqsha on every
  page (current language bold, not a link).
- Full Uzbek (Cyrillic) mirror at `/uz-cyrl/` (hreflang `uz-Cyrl`;
  Latin stays `/uz/`, `uz-Latn`): all 48 routes, 240 pages total.
  The Cyrillic dictionary (`locales/strings_uz-cyrl.json`, 2,629
  strings, identical keys) is a transliteration of the Uzbek
  (Latin) dictionary derived by `scripts/make_uz_cyrl.py`
  (Ö->Ў, Ğ->Ғ, Ş->Ш, Ç->Ч, tutuq->ъ, ya/yo/yu/ye->я/ё/ю/е,
  initial e->э, old-orthography sh/ch/ts->ш/ч/ц, loanword
  -siya->-ция; brands, URLs, file names, documented parameter
  names and source labels as published kept verbatim; manual
  exceptions for proper names/loanwords). Same wording as the
  Latin version in Cyrillic script; About/Research language
  wording updated in all languages (dated changelog entries
  unchanged).
- JS strings localised for Cyrillic (map/compare/search/trends/
  site/districts); search titles and aliases carry Cyrillic forms
  and Cyrillic<->Latin query folding is tested. Sitemap (240 URLs),
  hreflang and 404 updated. check_site extended to five languages
  (switcher-label guard, no Latin-Uzbek leakage on Cyrillic
  pages): 94,309 checks, 240 pages, 0 failures; JS smoke 1,145
  executions, 0 failures. Built locally, **not pushed**.

## 2026-12-28 — Demoscope Weekly open licence confirmed

- Editor Kirill Vladimirovich Reshetnikov replied to the 2026-12-26
  permission request: the historical tables are published under an
  open licence and republication is welcome, with links to the
  source pages requested. Record:
  `reports/demoscope_permission_granted_2026-12-28.md`.
- No specific licence name was stated, so the position is recorded
  everywhere as "open licence (editor's confirmation,
  28 December 2026)"; no named Creative Commons licence is claimed
  for the Demoscope tables, which remain outside the site-content
  CC BY 4.0 licence and are not relicensed by this project.
- Replaced the earlier requested/reply-outstanding wording in
  About (#sources, #demoscope-reference), Research metadata,
  catalogue, corrections and revision registers, download CSV
  headers/README and per-row licence_status, DATA_SOURCES.md,
  LICENSE §3c, README.md, RESEARCH_ETHICS.md, website/README.md,
  CITATION.cff and the boundary research register, in all four
  languages. Per-census Demoscope source links retained in About;
  RGAE fond 1562, opis 336 attribution unchanged. Checker guards
  updated to forbid the superseded pending wording.

## 2026-12-26
- Deploy fix (Phase 2 Pages workflow failed in "Run site checks"): the three XLSX download twins are binary and cannot be pushed through the UTF-8-only push_files route, so the repo lacked them and check_site's broken-link guard failed in CI (locally the generated files masked it). Removed XLSX links from the dataset catalogue, the openpyxl generation from build.py (build now deletes stale downloads/*.xlsx), and every XLSX promise in Research text (EN/UZ/RU/KAA; CSV stated to open directly in Excel/LibreOffice Calc/Google Sheets) and downloads README.txt. check_site guard strengthened, not weakened: no .xlsx linked or present under downloads/, and every internal href target must be UTF-8-decodable text. Exports are CSV/JSON/GeoJSON/SVG/PNG/print-PDF. Fix built locally, **not pushed**.
- Phase 2 Milestone 4, final (2.10 multilingual refinement + 2.11 search + 2.12 research centre + 2.13 mobile + 2.14 performance/accessibility + 2.15 QA + 2.16 deployment readiness; built locally, **not pushed** — parent batches with Sobir present): i18n parity audit (192 pages, dictionaries 2,631 strings/language with identical key sets, missing key aborts build), stable ids verified (no translated keys/URL values), language switch preserves page + compatible map/compare/explorer/analysis selection (analysis gains rank_nsc2026/rank_egov2021 URL state; unknown params dropped), localised numbers/dates, Uzbek terminology normalised (joylashuv koeffitsiyenti, fraksionallaşuv). Search index 197→243 entries (indicators M01–M08/D/CR/mother tongue, 35 publications, documented historical published labels as community aliases — non-equated «цыгане» not aliased to Lyuli), exact-before-partial ranking, grouped, keyboard, lazy-loaded; URL parameters documented on Research. Research centre: dataset catalogue, data dictionary download, classification correspondence summary from the 1,684-row crosswalk (unresolved explicit) + CSV, boundary documentation, revision + corrections registers, reproducibility, citation generator (APA/BibTeX/RIS client-side, no DOI invented), publications summary, limitations/licences; exports CSV/JSON/XLSX (openpyxl twins with README attribution sheets)/GeoJSON boundaries (ODbL attribution per feature, undissolved rings stated)/SVG/PNG/PDF print stylesheet; Parquet documented unavailable (no pyarrow in build env); CITATION.cff + Zenodo-ready .zenodo.json, no deposit/DOI claimed. Mobile audit 320–1920px + landscape: language-switcher and key-stats overflow fixed, zero horizontal overflow after; lab perf (headless, not field CWV; no Lighthouse available) home load ~121ms/CLS 0, interaction ~3ms; WCAG 2.2 AA audit (contrast, focus, keyboard, labels, reduced motion, dark). check_site 46,725 checks 0 failures, JS smoke 908/0, repo tests 32/32, console clean all languages sampled; screenshots ~/workspace/your_files/ethnoatlas-phase2/m4/; final report reports/phase2_final.md with deployment checklist + ~2.4MB push batches (commit/live verification pending parent push).
- Phase 2 Milestone 3 (2.7 analytical dashboard + 2.8 community profiles + 2.9 historical explorer; built locally, **not pushed** — parent batches with Sobir present): Analysis page becomes a workspace — national indices per dataset separately (k, F, Shannon H, effective number, HHI = 1 − F, CR1/CR3/CR5, denominator; mandatory 2026 8-category validation F = 0.198868, H = 0.525154, effective = 1.690719, HHI = 0.801132 from unrounded counts, checker-asserted), interactive regional rankings for F/H/effective/HHI/CR1/CR3/CR5 (browser recomputes from embedded unrounded counts, sortable tables, 2026 and 2021 never mixed), embedded 2026 fractionalisation choropleth (fixed breaks, candidate-boundary note, link to interactive map mode), region × community share heatmap and location-quotient matrix (exact values as cell text, 2021 collapsed), strongest-20 LQ table, concentration and dissimilarity D by group (distributional across the 14 regions, explicitly not neighbourhood segregation), concentration curves for the seven named 2026 groups (residual excluded as an aggregate), urban/rural stacked bars and women-per-100-men charts (national only, tables 2.4/2.3), historical-observation F/H charts 1926–1989 + 2021 estimate (square marker) + 2026 with k under every point and no interpolation; every visual has plain interpretation, formula, one source line with denominator/year, limitations and CSV. All 22 community profiles enriched: key-stats summary (latest separately published population with year/source — 2021-only groups such as Koreans 174,210 shown as 2021 inside the 2026 residual, never zero; national share, peak LQ, dissimilarity D), documented names/labels only as published (historical original labels; Lyuli «цыгане» not merged), concentration section (CR1/CR3/CR5, D, peak LQ, leading regions by count and by within-region share), sex/urban/mother-tongue where published with honest not-published sections otherwise (mother tongue ≠ ethnicity), references; community CSVs gain LQ/share-of-group/status and six historical rows (36 rows). New Historical explorer `/explorer/` (48 routes × 4 = 192 pages; nav under Explore Atlas, linked from Trends stepper): years 1897 (documented gap, no verified data, mother tongue kept separate), 1926/1939/1959/1970/1979/1989/2021 estimate/2026; modes Original observations (as published, original labels), Harmonised classification (22 groups, exact-label alignment only, documented special cases), Harmonised geography disabled with reason (no verified historical geometry, 1939 table-only, never on modern polygons); comparability status per observation (direct/partial/incompatible/insufficient), comparable-only filter, original-label search, year stepper, URL state; boundary research register `reports/boundary_research_register.md` + site summary (unit/names/hierarchy/year/source/scale/georeferencing/confidence/licence/verification), no unverified geometry published. Eight new chart CSVs (heatmaps, concentration, 2021 LQ, curves, historical indices, explorer harmonised 198 rows with blank 1897). 340 new strings/language (dictionaries 2,526 each; Uzbek latest Latin Ö Ğ Ş Ç, Karakalpak machine-assisted pending native review as labelled). check_site 46,505 checks 0 failures (validation constants, analytics/heatmap/LQ/curves/historical indices recomputed independently, all 22 profiles, explorer modes/statuses/1897 gap, boundary register, 4 languages), JS smoke 872/0 (analysis rankings/sort/validation and explorer modes/stepper/filters/search/URL in EN/UZ/RU/KAA), repo tests 32/32; screenshots ~/workspace/your_files/ethnoatlas-phase2/m3/.
- Phase 2 Milestone 2 (2.4 advanced cartography + 2.5 region panel + 2.6 comparison engine; built locally, **not pushed** — parent batches with Sobir present): home + Explore Atlas maps gain indicator modes M01 share, M02 count proportional circles (label-point, area-encoded, explicitly not dot density), M03/M04 largest/second-largest published group (residual labelled "Other ethnic groups (aggregated)"), M05 fractionalisation, M06 Shannon, M07 effective number (k stated, 2026 truncation lower bound), M08 location quotient (diverging scale centred near 1); M09 urban / M10 sex deferred as disabled options (NSC tables 2.3/2.4 national only, no regional split in sources), M11 historical deferred (1939 table only, no verified geometry), M12 change deferred (no comparable pair; 2021 estimate vs 2026 census are different measurements). Classifications: adaptive Jenks + fixed preserved, continuous gradient, quantile and equal-interval added, exact legends with class counts; single-row controls, collapsible Map options (region search, legend/labels/exact-values toggles, CSV/SVG/PNG client-side download), zoom buttons/drag pan/ctrl-wheel/pinch/reset/fullscreen (zero-dependency SVG viewBox), Tashkent/Fergana callout, outer-boundary-only outlines (internal candidate-district rings no longer drawn), shareable URL state extended (dataset/group/mode/classification/region/toggles; legacy measure= accepted). Region panel (side desktop / bottom sheet mobile): population, date, selected group count/share, share of group's national total, LQ, diversity, leading communities, national urban/sex context, historical availability, source line, full-profile link with return-to-map state, compare action. New /compare/ workspace (47 routes × 4 = 188 pages): 2–4 regions, single-dataset governance (incompatible comparisons impossible by construction, duplicates removed with explanation), summary cards, grouped bars, composition/diversity/LQ tables, national urban/sex context, CSV download, shareable URL; Regions index old two-region tool replaced by workspace link, nav dropdown + hero Compare point to it. Mini-maps gain extended classifications and outer-boundary outlines. 78 new strings/language (dictionaries 2,186 each; KAA machine-assisted pending native review as labelled). check_site 41,039 checks 0 failures (M2 guards: modes/classifications/panel/compare in 4 languages, embedded national/sex-urban recomputed), JS smoke 760/0 (all modes with table values recomputed independently, panel/search/zoom/toggles/download, compare 2–4/duplicate/dataset/URL), repo tests 32/32; screenshots ~/workspace/your_files/ethnoatlas-phase2/m2/.
- Phase 2 Milestone 1 (2.1 baseline + 2.2 design system + 2.3 homepage; built locally, **not pushed** — parent batches with Sobir present): baseline audit reports/phase2_baseline.md (184 pages/46 routes; RU-home 41px overflow and below-fold mobile map found; stale 180/45 doc claims synced); DESIGN_SYSTEM.md (navy #102A43, teal #006D77, turquoise #159E9C decorative-only, gold #B88942 with AA text variant #8A5A24, verified system font stack for EN/RU/ÖĞŞÇ/Karakalpak, tabular numerals, reduced-motion); homepage reconstructed (arc logo, six-item nav + Explore Atlas dropdown preserving all URLs, no-JS mobile menu, hero “A Century of Ethnic Diversity in Uzbekistan” + “One homeland, many peoples” slogan, data-generated key figures 39,047,321 / 1926–2026 / 14 / 141, dominant map with single-row controls, Discover cards, census timeline with 2021 estimate marked, evidence-linked featured findings, provenance footer with ORCID/methodology/citation/licences/corrections/GitHub/last verified) and design system applied site-wide in EN/UZ/RU/KAA (43 new strings per dictionary, 2,108 each). Integrity rules unchanged (missing never zero, truncation labelled, no district inference/dot-density/group colours, Demoscope permission-pending, 2026 final results presented 13 Nov 2026). check_site 39,848 checks 0 failures (new palette/hero/nav/footer guards), JS smoke 288/0, repo tests 32/32; before/after screenshots ~/workspace/your_files/ethnoatlas-phase2/{before,m1}/.
- External-review do-now list implemented locally (Sobir 2026-12-26: 2026 census accepted as final results, review step 2.1 relabel ignored; ORCID 0000-0002-2561-3589 confirmed his and published; not pushed): dataset metadata table in Research (status, publication/reference dates, original title/table, direct source URLs incl. stat.uz/census2026 final portal, revision history, verification date); regional-map denominator caption corrected ("Share of each region's population · National total 39,047,321", JS-swapped lines too); adaptive classification mode alongside fixed (default adaptive Fisher-Jenks optimal breaks per selection, log scale for counts, exact non-overlapping legend with class counts, labelled not comparable across groups/datasets; fixed comparable thresholds retained; URL state includes classification; mini-maps same); new Analysis page (46 EN pages x 4 = 184) publishing regional diversity F/Shannon/effective number per dataset separately (2026 k=8 truncation lower bound, 2021 k=22, never compared directly), location quotients (top-20 table + full 112-row CSV), sex ratio + urban share by group from NSC tables 2.3/2.4, plain-language formulas, per-chart CSVs; compact dataset status chips on Atlas/Trends/Research/Analysis linking to About, Trends warning paragraph replaced by chips + one sentence; corrections register in Research; citation formats (plain/APA/BibTeX, version 0.7.0) + ORCID in About and every footer. 119 new strings translated UZ/RU/KAA (Karakalpak machine-assisted pending native review). check_site extended (classification toggle, analytics recomputed independently, metadata/chips/corrections/ORCID guards): 38,112 checks, 184 pages, 0 failures; JS smoke 288 executions 0 failures; repo tests 32/32. Screenshots ~/workspace/your_files/ethnoatlas-reviewfix/.
- Homepage dataset-warning paragraph restored below the map graph in small type (Sobir revised instruction 2026-12-26, superseding the move to Research below): paragraph present once on each homepage (EN/UZ/RU/KAA) as `.dataset-note` (.82rem, muted) directly under the map figure; Research "Dataset note" section removed to avoid duplication (About #notes-on-use remains the full version). check_site guards inverted accordingly (present once + small-font class + below map on homepages, absent from Research): 36,677 checks, 180 pages, 0 failures; JS smoke 240/0. Built locally, not pushed.
- Homepage dataset-warning paragraph moved to Research (Sobir 2026-12-26): the seven-named-groups/truncation + "switching dataset is not a trend" paragraph removed from the home map in EN/UZ/RU/KAA (dataset labels kept); full text now once in Research under "Dataset note", with overlapping Methodology bullets trimmed (About #notes-on-use unchanged). check_site guards: paragraph absent from all homepages, present exactly once in each Research page: 36,676 checks, 180 pages, 0 failures; JS smoke 240/0. Built locally, not pushed.
- "Notes on use" consolidated (Sobir 2026-12-26): repeated notes block removed from all 14 region + 22 community profiles in EN/UZ/RU/KAA; full text once in About (#notes-on-use); community profiles keep only the one-line small-font 2021 source label; footer Sources & licences link unchanged. check_site guards: notes present in About, absent elsewhere: 36,664 checks, 180 pages, 0 failures; JS smoke 240/0. Built locally, not pushed.
- Declutter (Sobir instruction 2026-12-26: "Remove every unnecessary item"; built locally, not pushed): independence notice once (footer) and footer note removed; map/mini-map instruction and legend-explanation paragraphs, "Ranked list"/"Data table for the chart above"/"All community|regional profiles" headings removed (table captions carry the meaning); home headline stat boxes, coverage section + notices + estimate warning and "Start exploring" cards removed (coverage now only on Atlas, navigation/search already route); Atlas duplicated territorial map removed — Atlas is coverage-and-method only, map lives on home; community/region profile stat boxes (duplicate their tables), back-links and duplicate source lines removed; Trends lede, duplicate source lines, full-tables intro, second diversity paragraph and "What is not here yet" notices removed; Languages kept (unique table 2.10 cut) minus duplicate source/coverage link; Districts republic-total restatement and self-duplicating district notice removed; Research sources/licences table, licence/geometry paragraphs, coverage section and changelog removed (sources=About #sources incl. absorbed reference notes, coverage=Atlas, changelog=repo); About independence box and licence bullets duplicating #sources removed; tighter spacing/notice padding. Kept: all data/tables, honesty warnings once per page, search, comparator, one source line per visual, downloads, compact independence labelling, approved intro. check_site declutter guards added (no duplicated heading text, independence once, filler absent, Atlas map absent): 36,587 checks, 180 pages, 0 failures; JS smoke 240/0 (atlas map executions gone with the duplicated map); repo tests 32/32. HTML total 8,958,839 -> 8,048,179 bytes (-10.2%). Before/after screenshots ~/workspace/your_files/ethnoatlas-declutter/.
- Homepage introduction (Sobir approved 2026-12-26, warmer draft): short "One homeland, many peoples" text above the map on the homepage linking to the full introduction in About (#introduction), in EN/UZ (latest Latin)/RU/KAA (Karakalpak machine-assisted, native review pending as elsewhere). "More than 130 nationalities" labelled official figure; Mirziyoyev quote attributed; 39 million from 2026 census. Rebuild also removes duplicated hreflang lines on 15 mirror pages. check_site 36,452 checks, 180 pages, 0 failures; JS smoke 348/0; 390px home+About all four languages, no overflow.
- Fedorko reply recorded (2026-12-26): 2017 district dataset closed — Goskomstat current-accounting data obtained by the authors by official letter, not open access, author cannot share, post-2021 provision stopped/classified per author correspondence; no further pursuit, modern district ethnicity awaits NSC 2026 census district release. Verbatim reply in reports/correspondence/fedorko_reply_2026-12-26.md (correspondence, paraphrase only in public); DATA_SOURCES.md §4, sent-status record and literature records B/D updated. Author-sent vol.58 PDF (30,049,651 bytes, cloud.mail.ru link valid to 24.06.2027) could not be downloaded from project egress (403/404); truncated Wayback capture remains the local copy. Analytical note reports/fedorko_observation_tajik_2026.md cross-checks the author's observation on the Tajik decrease (2021 estimate vs 2026 census, regional table, no causal claim). Site district-coverage notice gains one neutral line that pre-census district ethnic data are not openly available (author correspondence, 2026), in EN/UZ/RU/KAA; built locally, not pushed.
- Benchmarking top adds (Sobir approved 2026-12-26, from reports/atlas_benchmarking_2026-12-26.md; built locally, **not yet pushed** — parent batches ~2.4 MB splits with Sobir present): (1) static site search in header on all 180 pages, lazy-loaded assets/search-index.json (56 KB; 14 regions, 22 communities, 141 1939 districts/cities, 8 census/estimate years, 9 pages; 4-language titles, old/new Uzbek spellings + Russian labels + transliterations folded in normalisation), grouped keyboard-accessible results (arrows/Enter/Escape, combobox ARIA), no-JS note; (2) national comparator on every region profile (region vs Uzbekistan share + pp difference, 2026 and 2021 separately, same-dataset only), compare-two-regions tool on Regions index (two selectors + dataset, side-by-side shares/difference/counts, never 2021-vs-2026 as change, server-rendered default pair), community profiles gain national-share columns + national benchmark marker under mini-map; (3) compact one-line source line under visuals ("Source: NSC Census 2026 (final) · Denominator: … · date · About" linking About#sources) replacing the longer short labels, not the removed citation blocks; (4) per-chart CSV downloads under major charts/tables (downloads/charts/: home composition, map regional all views, 14 region, 22 community, trends seven-group, languages mother-tongue; attribution headers, values checker-verified; districts/historical CSVs already existed); (5) map-first homepage (compact header with search, one-line lede, map controls+map in first viewport desktop/mobile, headline stats below map) and Atlas differentiated as coverage-and-method page (coverage first, then map). Shareable map URL state included (dataset/group/measure query params, restored on load, replaceState on change). All four languages (60 new strings/language). check_site extended (search index, comparator, CSV values, source line, map-first order): 37,175 checks, 180 pages, 0 failures; JS smoke extended (search/compare/URL state): 348 executions, 0 failures; repo tests 32/32. Screenshots ~/workspace/your_files/ethnoatlas-topadds/.
- Repeated citation blocks removed (Sobir instruction 2026-12-26: references are in About, do not repeat them on every page/section; built locally, **not yet pushed** — parent batches the push): full source/licence/denominator/attribution blocks under every chart/table/map, per-page "How to cite" blocks, footer licence paragraph, map boundary-attribution paragraphs and districts-page attribution paragraphs removed across all 180 pages (EN/UZ/RU/KAA). Data pages keep only short in-place labels (dataset type, denominator, reference date, territory where it varies) plus interpretation warnings (truncation, missing-never-zero, territory breaks, candidate-boundaries warning); map/mini-map JS source-line swapping simplified to the same short label in four languages. One authoritative references section in About (#sources: NSC 2026, egov 2021, Demoscope historical + 1939 districts, OSM/HDX/pdlpad boundaries, Natural Earth; licences, denominators, reference dates, territories, permission status, how-to-cite), linked from every page footer ("Sources & licences — About", localised); Research sources/licences table and download CSV attribution headers/rows unchanged. check_site guards updated (footer link all pages/languages, About full references, zero "CC BY"/how-to-cite text outside About/Research): 32,587 checks, 180 pages, 0 failures, JS smoke 296/0; repo tests 32/32. HTML total 9,001,628 -> 7,955,746 bytes (-11.6%); home 114,065 -> 109,974; trends 179,238 -> 164,811. Screenshots ~/workspace/your_files/ethnoatlas-citations/.
- Critical-review fixes (Sobir approved fix everything; applied locally, **not yet pushed** — parent batches the push; live site remains the pre-fix 180-page build until then): review in reports/critical_review_2026-12-26.md (5 Critical / 26 Major / 14 Minor; arithmetic verified clean). Docs/licence slice: LICENSE rewritten per component (code MIT; original documentation/site text/original compilations CC BY 4.0, Sobir Shukurov/EthnoAtlas UZ; carve-outs not relicensed — NSC 2026 CC BY 4.0 + stat.uz link, egov 2021 CC BY-SA 4.0 with stated share-alike position for egov-derived/mixed adaptations vs side-by-side collection and NSC attributed as dataset owner, Demoscope-derived historical/1939 tables not CC BY with permission requested 2026-12-26 reply pending and removal on request, boundary geometry ODbL 1.0 derivative database offered under ODbL © OpenStreetMap contributors + HDX COD-AB CC BY-IGO/OCHA + pdlpad/SOATO CC BY 4.0 as credited, Natural Earth public domain); RESEARCH_ETHICS "legally accessible only" qualified for the Demoscope owner-decision exception; METHODOLOGY expanded from stub (F = 1 − Σ sᵢ², plain meaning, k/truncation limits; fixed choropleth thresholds share 0.5/2/10/50% and count 1k/10k/100k/1M replacing quantiles; mini-map retitle "share of each region's population"; no interpolation); DATA_SOURCES consolidated licence positions, ODbL offer, indication-of-changes for recomputed shares/classes/F, access dates 2026-12-26; README/website README/PROJECT_PROGRESS stale claims corrected (180 pages live, four data components, licence not beside every individual figure, no-JS content-complete but controls inert, checker headless-JS smoke test per language); permission-request drafts replaced by sent-status records (sent 2026-12-26, replies pending, third-party personal emails removed); 1939 disclosure-review reasoning patched (M25), decision unchanged. Site-code fixes (C1 map keys, C4 thresholds/retitle, claims, i18n, checker) in parallel slice.
- 1939 district/city table published table-only after disclosure review (Sobir approved review + separate "Historical districts 1939" nav tab; built locally, since pushed and live): reports/district_1939_disclosure_review.md — 141 leaf units (116 districts + 25 cities), oblast-selected nationalities + partial-distribution residual, exact sums to oblasts and republic 6,271,269, 1,385 cells (22 zeros, 64 counts of 1–4 flagged † never altered), 210 subunits + 52 residual-overlapping extra cells held, no map (1939 geometry not verified, never on modern boundaries). New /districts-1939/ page in EN/UZ/RU/KAA (45 pages × 4 = 180), oblast filter + district search (original labels + transliteration), downloads/districts_1939.csv + data/districts_1939.json via scripts/extract_districts1939.py, About/Research/Home/Atlas coverage updated, nav single-row desktop all languages (tightened at ≥64rem), clean mobile wrap. Same Demoscope attribution/rights carve-out, permission reply pending. check_site 33,566 checks 0 failures; repo tests 32/32; screenshots ~/workspace/your_files/ethnoatlas-districts1939/.
- Phase 10 multilingual (Sobir: "Ok, next" + Karakalpak addition; built locally, since pushed and live): full Uzbek (Latin, latest orthography Ö Ğ Ş Ç), Russian and Karakalpak mirrors of all 44 pages (176 pages total) under website/uz/, website/ru/, website/kaa/, generated by scripts/build_i18n.py from committed dictionaries locales/strings_{uz,ru,kaa}.json (1,443 strings each, missing key aborts build); language switcher (EN | Özbek | Русский | Qaraqalpaqsha) + hreflang/x-default on every page; map/mini-map/stepper/filter JS localised; locale number formatting with identical values (checker-verified); original Russian historical labels preserved. Karakalpak published at owner's instruction as machine-assisted translation pending native-speaker review, labelled in footer + About; names from Ochiq Tuman/EcoAtlas forms where attested. Uzbek (Cyrillic) deferred (reviewed transliteration not yet checkable). check_site extended to 26,445 checks 0 failures; repo tests 32/32; desktop/mobile screenshots UZ home, RU trends, KAA home reviewed.
- Community mini-maps + census stepper (Sobir: add both, user-friendly/optimized; built locally, since pushed and live; mini-map since retitled and classes since fixed-threshold, see critical-review entry): "Where {group} live" mini-map (since retitled to within-region share) on all 22 community profiles replacing the regional bar chart — simplified geometry from the same vendored boundaries (~19 KB paths/page), shared assets/js/map.js, dataset toggle 2026/2021 where published in both, groups truncated in 2026 show 2021 estimate only with no 2026 shading, share/count, quantile legend (since replaced by fixed thresholds), tooltip, region links, top-5 list, no-JS default. Trends census-year stepper: discrete stops only (1926/1939/1959/1970/1979/1989 censuses, □ 2021 estimate, 2026 census), snaps with no interpolation, highlights chart markers/guide + long-table row, readout with territory/denominator/warnings, keyboard slider, discrete play (off by default, disabled under prefers-reduced-motion), assets/js/trends.js. check_site extended to 10,886 checks 0 failures; repo tests 32/32; interaction verified in headless Chrome.
- Historical national series published on the website (local at writing, since pushed and live): derived national tables 1926/1939/1959/1970/1979/1989 (733 rows, exact denominators) on Trends (small-multiple chart, full category tables, fractionalization with k) and in community profiles, downloadable historical_national.csv, full Demoscope Weekly reference in About (#demoscope-reference). Published on Sobir's explicit decision with full attribution; permission request sent 2026-12-26, reply pending, permission not claimed; not CC BY, rights remain with source. 1939 district + regional historical still held. check_site 9,302/0, tests 32/32.
- Interactive territorial map (Sobir's instruction, Stats NZ/ONS style): homepage hero + Atlas page; dataset (2026 census final / 2021 administrative estimate), ethnic-group and share/count controls; single-hue sequential quantile choropleth (since replaced by fixed thresholds) of the 14 territorial units, hover/focus tooltip, click/tap/keyboard to region profiles, synced ranked table; candidate research boundaries vendored (OSM ODbL + HDX CC BY-IGO + pdlpad CC BY 4.0, aggregated by SOATO region prefix, internal district borders hidden), Aral water blue / exposed bed sandy cross-border (Natural Earth, public domain); server-rendered default view works without JavaScript; check_site extended to 5,534 checks, repo tests 32/32. Not yet pushed/deployed at writing; since pushed and live (quantile classes since replaced by fixed thresholds, see critical-review entry).
- Tranche 10: egov 2021 estimate (330 obs) + NSC 2026 final tables 2.1/2.3/2.4/2.10 (1,575 obs) ingested, exact sums, preliminary=final (zero differences, final supersedes), processed 2,638 obs local, tests 32/32; historical demographic report 1926–2026 + regional 2021 vs 2026 (derived local); website 44 pages from publishable aggregates only (Demoscope series removed pending permission), accessibility pass, 4,583 checks; Demoscope permission draft (unsent at writing; sent 2026-12-26, reply pending) + GitHub Pages deployment doc/workflow example.
- Tranche 9: redistribution terms (NSC CC BY 4.0; egov permitted w/ conditions; Demoscope not documented); NSC 2026 final portal tables + egov 2021 estimate (21 groups) acquired; 2026 full group list still not found; Phase 9 static website skeleton (32 pages, published aggregates only, 1,253 checks pass, not deployed).
- Soviet republic tables: Demoscope 1959/1970/1979/1989 Uzbek SSR tables + Excel acquired locally (exact sums, HTML=Excel), 1989 full category list; registry 797, crosswalk 1,524, 466 observations ingested (processed 853 local), tests 28/28; no oblast ethnic table openly available.
- Tranche 8: harmonisation crosswalk for all 1926/1939 categories (562 rows, unresolved explicit), 1939 historical geography registry (357 rows, labels only), geography crosswalk, district disclosure review (selected-columns construction); tests 25/25.
- Tranche 7: processed dataset + first analysis (local), registry expansion, validation report; tests 18/18.
- Tranche 7: Phase 4 validation/digitization logs finalised; crosswalk +361 and 1939 geography +363 rows from ingested lists; processed CSV (local), indicators + tests 18/18; first descriptive analysis 1926/1939/2026 + 2026 regions (derived CSV/figures local pending terms).
- Tranche 5 (approval batch early): Demoscope 1939 district Excel + 1926/1939 republic pages + NSC 2026 preliminary PDF downloaded locally with SHA-256 manifest; aholi.stat.uz xlsx inspected (agriculture only, no ethnic list); Geographical Society origin retry failed (empty reply); raw files held local pending redistribution terms; initial GitHub push.
- Phase 0: project structure and foundation documents created locally (no GitHub repository yet).
- Phase 1 tranche 1: mandatory starting literature A–I verification begun; literature master/search log/review skeleton created.
- Initial Phase 3 feasibility spot-checks: data.egov.uz ethnic dataset, Demoscope 1926/1939 archive, 2026 census release status.
- Full autonomous execution authorization for Phases 0–12 recorded (see AGENTS.md).
- Tranche 2: literature master 35 records (31 verified); benchmarking first pass; census inventory + availability matrix; partial Geographical Society captures archived.
- Tranche 3 (no downloads): Phase 1 synthesis + gap assessment + historical source inventory; Phase 2 design/methodology/privacy requirements; Phase 5/6 registries seeded; 2017 data-request draft (unsent at writing; sent 2026-12-26, reply pending); Phase 8 statistical methodology prep.
- Tranche 4 (no downloads/GitHub): Phase 7 foundations — stdlib pipelines/ethnoatlas package (schema §7.2, validators §7.3, registry joins), 11 unit tests on synthetic fixtures (tests/ only) all passing; docs/data_dictionary.md + data/metadata/codebook.xlsx; Phase 9 design prep docs/website_information_architecture.md + translation_dictionary.csv seed (48 rows, Karakalpak blank where unverified); publications/manuscript_outline.md (placeholders only).

## 2026-12-26 — tranche 10 pushed
- Remote main 275588a (snapshot 554c693 + stale-page deletion). Pages workflow example remains local only (App cannot write .github).

- 2026-12-26: vol.58 full text archived and Fedorko 2020 verified in literature records.
