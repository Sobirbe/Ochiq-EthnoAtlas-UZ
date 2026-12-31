# Project progress — EthnoAtlas UZ

## 2026-12-31 — Usability fixes and phone map

- Priority 1 fixes published (07ee222): map inset, group names on largest/second-group maps, Compare difference column removed, locale formats.
- Built and checked locally: phone ranked bars, wider page, shorter menus. check_site 104,959 checks, 240 pages, 0 failures; JS smoke 2,945, 0 failures; repo tests pass. Not tested on real devices.

## 2026-12-30 — Map, homepage and URL integrity

- Fixed legend precision, zero-area counts, unavailable-group recovery and dataset continuity in comparisons. Moved method warnings above regional tables.
- Moved findings forward, made rankings and history expandable, and separated the mobile inset from the map. English homepage at 390 × 844 measured 3,957 px high, down from 7,548 px.
- Kept GitHub Pages as the public address. Removed duplicate alternate links and checked all 240 canonical URLs. Domain connection deferred by owner.
- Local verification passed 104,957 site checks and 2,945 JS executions. Chromium desktop and mobile flows passed across five editions. No published data or download changes.

Previous update: 2026-12-28 (Uzbek Cyrillic mirror /uz-cyrl/ added on owner instruction — transliteration of the Latin text via scripts/make_uz_cyrl.py, 2,629 strings, 240 pages, switcher "Til:" label removed; check_site 94,309/0, JS smoke 1,145/0; built locally, not yet pushed. Earlier same day: Demoscope Weekly open licence confirmed by editor Kirill Vladimirovich Reshetnikov — republication welcome with source links; no specific licence name stated, recorded as "open licence (editor's confirmation)"; pending-permission wording replaced site-wide, in downloads and docs; record reports/demoscope_permission_granted_2026-12-28.md; built and checked locally, not yet pushed). Tranche entries below are a dated log and record the state at the time of writing; the phase-status table is the current claim.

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

## Authorization
Sobir Shukurov granted full autonomous execution authorization for Phases 0–12 on 2026-12-26 (routine research, development, commits to the authorized repo, deployment to free hosting). Exceptions: expenditure; restricted/confidential data; irreversible deletion; credential disclosure; formal journal submission/external publication; unresolvable legal/ethical/scientific issues; platform-mandated confirmations.

## Status conventions
Not started / In progress / Completed and verified / Completed with limitations / Blocked / Deferred. A task is not completed merely because code or text has been generated.

## Phase status
| Phase | Status | Notes |
|---|---|---|
| 0 Foundation | Completed with limitations | Repo https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ created by Sobir; initial push tranche 5 |
| 1 Literature review | Completed with limitations | Synthesis + research_gap_assessment.md + historical_source_inventory.csv (37 rows) done tranche 3; gaps: eLIBRARY, Soviet catalogue work, full texts A/J/M, Karakalpak |
| 2 Benchmarking | Completed with limitations | 11 platforms; design_requirements.md, methodology_best_practices.md, privacy_and_disclosure_requirements.md done tranche 3; live-interaction/accessibility second pass still open |
| 3 Data discovery/feasibility | In progress | Census inventory 15 rows, availability matrix 17 rows; egov 2021 + NSC 2026 final + Demoscope historical acquired; 2026 full group list still not found; 2017 district table unrecovered (request sent 2026-12-26, reply pending) |
| 4 Data acquisition | Completed with limitations | Downloads acquired locally with SHA-256 (download_manifest.csv); raw files held local (gitignored); Demoscope open licence confirmed 2026-12-28 (editor's confirmation; source links required); Geographical Society origin still unreachable |
| 5 Classification harmonization | In progress | Registry 827 rows, crosswalk 1,684 rows (1926/1939/1959–1989/2021/2026 lists); unresolved categories explicit, never guessed |
| 6 Geographical harmonization | In progress | Modern 14 units + 1939 registry (357 rows, no modern mapping asserted); candidate research boundaries vendored (ODbL derivative, see DATA_SOURCES.md); Karakalpak names pending native review |
| 8 Analysis | In progress | Historical demographic report (1926–2026, 2021 estimate marked); site publishes shares/F with k and non-comparability caveats (F = 1 − Σ sᵢ², METHODOLOGY.md); derived CSV/figures held local |
| 7 Database | In progress | Processed CSV 2,638 obs local (egov 2021 + NSC 2026 final, prelim superseded); published aggregates extracted to website/data/*.json with exact-sum aborts; CSV interchange |
| 9 Website | In progress | Live on GitHub Pages, 184 pages (46 routes × EN/UZ/RU/KAA): interactive map + mini-maps (adaptive/fixed classification), historical national + 1939 district tables published with attribution and source links (Demoscope open licence, editor's confirmation 2026-12-28; not CC BY), checker incl. headless-JS smoke test per language. Phase 2 Milestone 1 done locally 2026-12-26, not yet pushed: 2.1 baseline audit (reports/phase2_baseline.md), 2.2 design system (DESIGN_SYSTEM.md, navy/teal palette, verified system font stack), 2.3 homepage reconstruction (six-item nav + Explore Atlas dropdown, hero, data-generated key figures, Discover cards, census timeline, featured findings, provenance footer) applied site-wide via CSS in 4 languages; check_site 39,848 checks 0 failures, JS smoke 288/0, repo tests 32/32. Phase 2 Milestone 2 done locally 2026-12-26, not yet pushed: 2.4 advanced cartography (modes M01–M08 implemented, M09–M12 deferred disabled with reasons — national-only urban/sex, table-only historical, no comparable change pair; Jenks/fixed/continuous/quantile/equal-interval classifications; zoom/pan/fullscreen, region search, toggles, CSV/SVG/PNG download, Tashkent/Fergana callout, outer-boundary outlines), 2.5 region panel (side/bottom-sheet, return-to-map state), 2.6 /compare/ workspace (2–4 regions, one dataset, 188 pages); check_site 41,039/0, JS smoke 760/0, repo tests 32/32 |
| 10 Multilingual | Completed with limitations | EN/UZ-Latn (Ö Ğ Ş Ç)/UZ-Cyrl (/uz-cyrl/, transliteration of Latin text, 2026-12-28)/RU/KAA mirrors of all 48 routes (240 total), switcher without "Til:" label + hreflang, localised JS, identical values checked; KAA machine-assisted pending native review (labelled) |
| 11–12 | Not started | Manuscript outline prep done tranche 4 (Phase 11) |

## 2026-12-28 — EthnoAtlas 3.0 Milestone 1 (benchmarking + P1 IA + P2 homepage + P3 cartography), built locally, not pushed
- Benchmarking: reports/benchmarking_3_0.md (concise matrix, focused update of atlas_benchmarking_2026-12-26.md; OWID/ONS/US Census/Pantheon/Data Commons/PopulationPyramid/Pudding/IPUMS/ABS/MacroMicro; borrow/avoid + decisions applied).
- P1 IA: eight-item single-row nav Home/Interactive Atlas/Communities/History/Compare/Analysis/Research & Data/About in all 5 languages (fluid nav size); dropdowns only Regions+Languages (Interactive Atlas) and Trends+1939 districts (History, landing explorer/); all legacy URLs preserved.
- P2 Homepage: hero title + explore-since-1926 subtitle + slogan secondary (support paragraph/action buttons removed); map 68% + always-visible national summary panel 32% desktop (region summary on selection, close/Esc returns to national, panel below map on mobile, map in first mobile viewport); four generated stats below map (1926–2026, 14, 22, 141); three Discover pathways (region/community/history); four generated evidence-linked findings (Karakalpakstan F=0.630 vs Khorezm 0.026; Karakalpaks relative concentration 16.67, 35.92% vs 2.15%; Uzbeks 71.39%→89.38% 1989–2026, groups named in both censuses only; Bukhara–Khorezm composition similarity 0.987); duplicated composition chart + census timeline removed from home.
- P3 Cartography: plain indicator names (Population share/count, Largest/Second-largest ethnic group, Ethnic diversity, Diversity index — Shannon, Effective number of groups, Relative concentration), no M-codes in dropdowns/captions/notes (hidden search aliases only); classification + secondary controls in expandable Map settings (three single-row primary controls); keyboard navigation (arrows between regions by label-point centres, Space/Enter opens, Esc to national); zoom/pan/fullscreen/CSV/SVG/PNG/share URL state preserved.
- Five languages, dictionaries 2,678 strings each (UZ-Cyrl via make_uz_cyrl.py); check_site 94,148 checks 240 pages 0 failures, JS smoke 1,175/0 (extended: default national panel, close-to-national, arrow/Space/Escape, plain names, classification-in-settings, findings recomputed), repo tests 32/32; screenshots ~/workspace/your_files/ethnoatlas-3-0/m1/{before,after}/. Not pushed.

## 2026-12-28 — EthnoAtlas 3.0 Milestone 2 (P7 Analysis tab workspace), built locally, not pushed
- Eight tabs Overview/Diversity/Concentration/Composition/Similarity/Urbanisation/Gender/Historical replacing the long Analysis page; panels server-rendered independently, JS switching + URL hash state + arrow keys, legacy #matrix/#urban-rural mapped, no-JS all panels visible with anchor links; plain-language generated main finding per tab, expandable method/formula, citations About only with compact source labels.
- Indicators F/Shannon/effective/HHI/CR/LQ/dissimilarity D retained; Simpson diversity added as identity Simpson = F (never independent); new regional similarity matrix (Bukhara–Khorezm 0.987 most, Karakalpakstan–Namangan 0.483 least), most/least pairs + Jensen–Shannon divergence (nats), region-vs-national similarity/JSD, 1989→2026 pp change (Uzbeks +17.99pp, Russians −6.79pp, named-in-both only); formulas/category treatment/denominators/truncation lower bound per tab, 2021 vs 2026 diversity never directly compared; validation F=0.198868/H=0.525154/effective=1.690719/HHI=0.801132 asserted build+checker+JS.
- New CSVs similarity (91 pairs)/similarity-national/pp-change; Simpson column in diversity/historical CSVs; search deep links to tabs. Five languages, dictionaries 2,777 strings each (UZ-Cyrl via make_uz_cyrl.py). Screenshots ~/workspace/your_files/ethnoatlas-3-0/m2/. Not pushed.

## 2026-12-28 — EthnoAtlas 3.0 Milestone 4 (P8 citations + P9 visual/dark + P10 multilingual + P11 search + P12 integrity), built locally, not pushed
- P8: About rebuilt as an eleven-section accordion (project/objectives, researcher + ORCID/independence, sources/archive incl. Demoscope open-licence per-census links, methodology, correspondence/comparability incl. Notes on use, limitations, ethics, licensing, citation incl. APA/BibTeX/RIS generator moved from Research, revision history, contact/corrections); fragment links open their section, no-JS native details. Elsewhere only essential labels (2026 Census (final) · 15 Jan 2026 / 2021 Administrative Estimate (not a census) / year Census · Historical boundaries) + denominators; long source paragraphs and atlas coverage notices condensed; export attribution unchanged and checker-guarded.
- P9: palette navy/teal/turquoise/blue/gold (AA blue #175E9E light / #8FC1EA dark, audited both schemes), explicit light/dark toggle persisted in localStorage with pre-stylesheet init (system preference default, explicit choice wins), whitespace/hierarchy increased, chart panels stay fixed-light.
- P10: compact language dropdown (details, no-JS), language remembered on explicit switch only, redirect only on the English root home page (deep links never hijacked), page + URL state/fragment preserved.
- P11: typo-tolerant search (bounded Damerau-Levenshtein, 1 edit 4–6 letters / 2 edits 7+, years and short terms exact-only), categorized results, exact first, five scripts/transliteration/partial retained.
- P12: docs/data_integrity.md (dataset versioning 0.7.0, source registry, provenance, validation, revision/duplicate detection, downloads verification); generated downloads/source_registry.csv (5 datasets) and downloads/manifest.csv (SHA-256 for every download); checker verifies manifest hashes/file list, registry completeness, duplicate keys/rows in all download CSVs, attribution headers.
- Five languages, dictionaries 2,907 strings each (36 new; UZ-Cyrl derived via make_uz_cyrl.py; Karakalpak machine-assisted pending review as labelled). check_site 99,903 checks 240 pages 0 failures; JS smoke 1,365/0 (typo/partial/year-guard, theme, root-redirect null on deep link); repo tests 32/32; mobile overflow rechecked 320–390px in browser. Screenshots ~/workspace/your_files/ethnoatlas-3-0/m4/. Not pushed.

## 2026-12-28 — EthnoAtlas 3.0 Milestone 5 (P13 mobile/performance + P14 accessibility + P15 critical review/final), built locally, not pushed
- P13: 94 headless-Chromium loads (18 representative pages at 360/1440px; home/RU/KAA/Analysis/Compare/Explorer/Communities/About at 320/360/390/412/768/1024/1440/1920px; dark scheme 4 pages × 390/1440; landscape 844×390): horizontal overflow 0px and console errors/warnings 0 in all loads, failed requests 0, CLS 0 in 91 loads (max 0.0128 Communities 768px). Performance measured honestly, lab only (no Lighthouse run, no field CWV): home HTML 151,985 B (40.5 KB gzip), Analysis 260,981 B (43.8 gzip, largest), CSS 39,692 B, map.js 69,790 B, JS total 166,068 B/10 files per-page subset, search index 108,578 B lazy; localhost medians indicative only (home ~0.6s, Analysis ~1.1s, high variance).
- P14: WCAG AA contrast computed for all text/background token pairs, light + dark (all ≥4.5:1; turquoise/gold decorative only); in-browser audit 8 pages: 0 unlabelled controls, empty buttons/links, broken aria refs, duplicate ids, heading skips; keyboard walk + 3px focus outline; map regions labelled links. No screen-reader test (AA audited, not certified). Three defects found + fixed (CSS only, new checker guards): mobile menu label absolutely positioned over language/theme controls ≤52rem (screenshot-visible, overflow-invisible) → in flow; language dropdown clipping off-screen at 844px landscape (x=−79) → anchored to .header-tools; classification select 19px → 44px map-control style. Fixes re-measured in browser.
- P15: reports/critical_review_3_0.md scored 84/100 (UX 16.5/20, cartography 12/15, credibility 13.5/15, integrity 14/15, design 8/10, analytics 8.5/10, mobile 4/5, performance 3.5/5, accessibility 4/5) with evidence, honest weaknesses (KAA unreviewed, UZ-Cyrl transliteration, 2026 truncation, no modern districts, Fergana label collisions, HTML weight, self-review) and backlog. reports/phase3_final.md: M1–M5 summary, QA, before/after screenshot list (m1/before → m5, 12 final shots ~/workspace/your_files/ethnoatlas-3-0/m5/), changed-files inventory for parent batched push (407 files, 27.38 MB, 13 batches ~2.4 MB; M5-only = site.css + check_site.py + 2 reports + PROJECT_PROGRESS/CHANGELOG, no HTML churn), deployment checklist. Downloads: 475 references 0 missing, manifest 63 SHA-256 all match. check_site 99,906 checks 240 pages 0 failures, JS smoke 1,365/0, repo tests 32/32. Five languages. **EthnoAtlas 3.0 complete locally, not pushed** — parent batches push with Sobir present, then live verification.

## 2026-12-28 — EthnoAtlas 3.0 Milestone 3 (P5 Communities + P4 History + P6 Compare), built locally, not pushed
- P5 Communities: profiles reordered evidence-only (name, latest separately published population/share with rank and peak relative concentration + region, national count/share, discrete unconnected history markers 1926–1989 + 2021 hollow square + 2026 with missing as dash — no series drawn for the residual or Lyuli, mini-map, top-5 ranking bars by count and by share with national-share benchmark line, concentration CR/D/LQ, urban/rural + sex with national benchmarks where published and honest not-published otherwise, classification names/aliases as published, related communities by one transparent criterion — closest regional distribution in the 2021 estimate, overlap index, residual excluded, no cultural relatedness claimed (Koreans→Tatars 0.746) — and explicit download). Directory: alias search (documented labels only; «цыгане» never a Lyuli alias), sort alphabetical / latest population with the mixed-measurement warning, filters historical availability and peak-concentration band (≥5 / 2–5 / <2), cards show aliases, historical years and peak concentration; no-JS all 22 visible.
- P4 History: explorer timeline stops 1897 documented gap + 1926/1939/1959/1970/1979/1989/2021 estimate/2026 (clickable, aria-current), prev/next + play/pause stepping discretely between published observations only (reduced-motion disables play, no interpolation, no modern-boundary projection), year/community selectors, count-% measure toggle with selected-value readout, compare-observations panel (two observations side by side with comparability status; arithmetic difference only where both carry values and neither is incompatible/insufficient, labelled not a measured change where a break exists; default Uzbeks 2026 vs 1989 +17.99pp), neutral storytelling sections (what the published record shows / where it breaks / what it does not show, all numbers generated), comparability indicators retained; mode-explanation list removed (declutter), citations stay in About.
- P6 Compare: 2–4 regions retained; "How does my region compare with Uzbekistan?" button on Compare and every region profile (national=1 URL state, panel server-rendered for no-JS) with region-vs-national shares, pp differences, relative concentration, similarity, largest/second-largest and diversity against national; summary cards gain second-largest + similarity with Uzbekistan; similarity matrix (pairs + vs national; default Karakalpakstan–Tashkent city 0.503, Karakalpakstan–Uzbekistan 0.528), pp differences from the first region, explicit 2021-vs-2026 arithmetic-difference table labelled not measured demographic change, CSV download extended with similarity/pp/national/2021–2026 sections (missing stays empty).
- Five languages, dictionaries 2,871 strings each (UZ-Cyrl derived via make_uz_cyrl.py; Karakalpak machine-assisted pending review as labelled). check_site and JS smoke extended (directory alias/sort/filter, timeline/play/measure/compare, national button/URL restore, recomputed similarity/pp/related values). Screenshots ~/workspace/your_files/ethnoatlas-3-0/m3/. Not pushed.

## Tranche 1 results (2026-12-26)
- Phase 0 documents: README, ROADMAP, PROJECT_PROGRESS, AGENTS, DATA_SOURCES, METHODOLOGY, RESEARCH_ETHICS, CHANGELOG, LICENSE (MIT code / CC BY 4.0 data — owner confirmation pending at the time; confirmed and rewritten per-component 2026-12-26, see below). Directory structure per spec.
- Literature: A, C, F, G, I bibliographically verified (A corrected: 252 pp., not 221; 2nd ed. of 1998 work). B and D identified via citing literature, full texts pending (Geographical Society PDF downloads failed — network/fetch, not paywall). E not found (DOI unresolved). H (Tursunov 1957, Prilutsky 1991) confirmed only as citations in Saipova 2025.
- Feasibility: 2026 census final results published 13 Nov 2026 by NSC (39,047,321 at 15 Jan 2026; national + regional ethnic data reported; district release planned by 1 Jul 2027; full group list not yet located). No CISSTAT release found. Demoscope holds 1939 district-level ethnic table (Excel) and 1926 republic-level data. data.egov.uz ethnic dataset exists (title confirmed) but metadata unread. 2017 district dataset behind Fedorko zoning not yet recovered.

## Tranche 2 results (2026-12-26)
- Literature: 58 new logged searches (Crossref ×24, web ×30 EN/RU/UZ-Latin/UZ-Cyrillic/Karakalpak, snowballing C/G/F/I; OpenAlex budget-exhausted, one Crossref 429 — neither retried). 25 new records; master 35 total, **31 verified** after B/D verification from partial captures; 4 identified-not-verified (P, R, X, Z). E verified (Fedorko 2021 Herald 11(25), Serbian counterpart of D). H1/H2 resolved (Tursunov 1957; Prilutsky 1991 diss. abstract). Key find: Ilkhamov (ed.) *Этнический атлас Узбекистана* (2002) — prior atlas, contested unofficial 2000 estimates; no "first" claim defensible. No Karakalpak-language scholarly literature found (not proof of absence); no Soviet-era ethnic-composition monograph found; eLIBRARY unsearched.
- Geographical Society vols 54/58: origin unreachable (not paywall); truncated Wayback captures archived in sources/ with SHA-256 (5,242,880 B each; true sizes 8,677,692 / 30,049,651). B pp.42–54, D pp.73–81 verified. 2017 dataset: cited only as Goskomstat materials 1.01.2017 + data.gov.uz — **no identifier**; author contact published in the article footnote (address not reproduced here). Detail: reports/tranche2_geosoc.md.
- Phase 3: census_inventory.csv (15 rows), data_availability_matrix.csv (17 rows), source_access_log.csv (9). Demoscope 1939 Excel + NSC 2026 preliminary PDF (94 pp.; ethnicity by region/sex, language by region; 7 groups + Other only) verified live but **not downloaded — approval card timed out, retry with Sobir present**. Full 2026 group list Not found; aholi.stat.uz unchecked. egov 2-001-1779: 2021 inferred, geography/categories unresolved.
- Phase 2 benchmarking first pass done: 11 platforms assessed; headline — no benchmark does historical district ethnodemography across boundary/classification change. Adopt Stats NZ dual profiles, Canada comparison cap, OWID download bundle, IHGIS join keys; reject PDF-only dissemination and small-group collapsing. reports/international_benchmarking.csv/.md.


## Tranche 3 results (2026-12-26, no downloads attempted)
- Phase 1 completed with limitations: `literature/literature_review.md` expanded to full synthesis (Soviet tradition, post-independence, post-1989 estimate decades, pre/post-2026 census, Ilkhamov 2002 atlas + Fedorko zoning classifications, existing datasets, methodological limitations, unresolved questions, defensible originality — no "first atlas" claim); `literature/research_gap_assessment.md`; `literature/historical_source_inventory.csv` (37 rows from census inventory + literature data sources).
- Phase 2 completed with limitations: `reports/design_requirements.md`, `reports/methodology_best_practices.md`, `reports/privacy_and_disclosure_requirements.md` from benchmarking findings.
- Phase 5/6 foundations (verified sources only, per-row source + comparability): `data/metadata/ethnicity_registry.csv` (50 rows: 2026 published 7+Other, 2017 estimate 7+Other, 1989/2019 ten groups, 1926/1939 documented categories incl. Qurama/Kipchak as identified-not-verified), `ethnicity_crosswalk.csv` (33 rows; Tatar/Korean/Ukrainian named→residual flagged as publication truncation, not disappearance), `geography_registry.csv` (country + Karakalpakstan + 12 regions + Tashkent city; EN/UZ-Latin/UZ-Cyrillic/RU names, SOATO codes identified-not-verified, Karakalpak names blank except Karakalpakstan — never invented), `boundary_change_log.csv` (8 documented changes 1924–1938, each sourced).
- `reports/data_request_2017_draft.md`: RU+EN draft request to Fedorko for 1.01.2017 district table — **draft only, not sent at that point, Sobir approves** (sent later 2026-12-26, reply pending).
- Phase 8 prep: `analysis/statistical_methodology.md` (indicator/diversity/LQ formulas, limitations, sensitivity plan; no results).
- All CSVs parse with uniform row widths (validated 2026-12-26).

## Tranche 4 results (2026-12-26, no downloads/GitHub attempted)
- Phase 7 foundations: `pipelines/ethnoatlas/` stdlib-only package (duckdb/pyarrow absent — checked, not installed; openpyxl present). `schema.py` §7.2 observation dataclass + enums, value_status reported/missing/suppressed/not_applicable (genuine zero = reported 0); `registries.py` joins geography/ethnicity registries; `validate.py` §7.3 validators — duplicates, invalid geo/group IDs, group-not-in-classification, level mismatch, unknown boundary version, missing source refs, negative counts, share/denominator consistency (0.15pp rounding tolerance), disclosure coherence, small-count flag (<5, flag never suppress), totals-vs-group-sum check. Issues reported, never auto-corrected.
- Tests: `tests/test_validate.py`, 11 tests, **all passing**, synthetic fixtures only, labelled and confined to tests/.
- `docs/data_dictionary.md` + `data/metadata/codebook.xlsx` (schema + registry sheets; regenerate via `pipelines/make_codebook.py`).
- Phase 9 prep: `docs/website_information_architecture.md` (routes/components/data contracts from design_requirements; no coding); `data/metadata/translation_dictionary.csv` seed 48 rows (15 geography from registry, 13 ethnic display names, 20 UI terms; EN/UZ-Latin/UZ-Cyrillic/RU; Karakalpak filled only for Karakalpakstan, blank elsewhere; status seed_unreviewed).
- Phase 11 prep: `publications/manuscript_outline.md` — structure with evidence placeholders tied to data availability, no conclusions/findings, journal suitability criteria.
- Next after acquisition: ingest first validated tables through validators; extend registries; then database build (install duckdb/pyarrow only if needed/available).

## Tranche 5 results (2026-12-26, approval batch brought forward by Sobir)
- Downloads acquired to data/raw/ (held local only, .gitignore; provenance/SHA-256 in data/metadata/download_manifest.csv): Demoscope 1939 district Excel ussr_nac_39_ra.xls 3,726,336 B sha256 b255f810… (https empty reply, http succeeded, exact expected size); 1926 republic page 73,602 B 32cb047d…; 1939 republic page 16,859 B f056f7eb…; NSC 2026 preliminary PDF 2,305,677 B d3e8240f… (pdfinfo 89 pages vs earlier 94pp note — discrepancy flagged).
- aholi.stat.uz checked: preliminary-results xlsx (33,308 B, 30a4d7ed…) inspected — agriculture tables 1.1–1.11 only, **no ethnic tables/full ethnic group list**; prelim publication page carries no file links. Full 2026 group list remains Not found.
- Geographical Society vols 54/58 origin retry: empty reply again (both https PDFs); partial Wayback captures retained, not replaced.
- Tests: 11 unit tests passing (unittest).
- Next: ingest 1939/1926/2026 through validators (needs xlrd or conversion for .xls); verify Demoscope/NSC redistribution terms before publishing raw/derived tables; Sobir browser/Uzbek-IP retry for vols 54/58.

## Limitations
- Complete vol.54/58 PDFs not obtained (partial captures only); Sobir retry from Uzbek IP/browser suggested, verify byte sizes before replacing.
- data/raw/ empty pending download approval; 2026 primary PDF read online but not archived/checksummed.
- Literature gaps: Karakalpak, eLIBRARY, full texts A/J/M, conference-volume contents, Mulladzhanov/Asanov unconfirmed.

## Next executable tasks (in order)
1. **Batched approval items — Sobir present, warned, one batch:** (a) create GitHub repo `EthnoAtlasUZ` + push; (b) downloads to data/raw/ with SHA-256: Demoscope 1939 district Excel (ussr_nac_39_ra.xls, 3,726,336 B), Demoscope 1926 + 1939 republic pages, NSC 2026 preliminary PDF (94 pp.); (c) Sobir retries Geographical Society vol.54 (8,677,692 B) / vol.58 (30,049,651 B) from his browser/Uzbek IP, verify sizes before replacing partial captures; (d) check aholi.stat.uz for 2026 Excel tables/full group list.
2. Sobir decision: send `reports/data_request_2017_draft.md` to Fedorko (and/or NSC variant); resolve egov 2-001-1779 via live browser/API.
3. On acquisition: Phase 4 digitization/validation (1939/1926/2026 totals, Uzbek SSR coverage in 1939 file); extend ethnicity/geography registries from original tables; verify SOATO codes + Karakalpak names from official sources.
4. Literature closure: eLIBRARY/OpenAlex retry, Soviet catalogue work, full texts A/J/M, 1980 Nauka volume chapters.
5. Phase 7 database build once first tables validated; Phase 9 website only after data feasibility confirmed on acquired data.

- Repository created by Sobir 2026-12-26: https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ (empty at verification). Push batched with downloads, approval cards, 26 Dec midday.

## Tranche 6 results (2026-12-26, initial push + first ingestion)
- Initial push to https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ after Sobir selected the repo in the Muse GitHub App: 46 UTF-8 files, 301,775 B, commit f9e58f582c8a679523ade95216961bab0f3dd3fc on main (provider initial commit dbc39c2 preceded it; README replaced by ours). Tests 11/11.
- Correction: tranche-5 Demoscope HTML captures were USSR totals (selector default), not Uzbek SSR. Uzbek SSR tables acquired: ussr_nac_26.php?reg=6 (70,186 B, sha256 319e8f77…) and sng_nac_39.php?reg=8 (16,111 B, ae73daa8…); manifest updated, raw held local.
- `pipelines/ingest_first_tables.py` (xlrd for .xls; venv /tmp/ethno-venv): 1926 Uzbek SSR 173 groups, group sum 5,267,658 = USSR citizens, +5,143 foreigners = published 5,272,801 (incl. Tajik ASSR, excl. Karakalpakstan; Georgian sub-rows excluded to avoid double count; "nationality not indicated" sub-block retained). 1939 Uzbek SSR 94 groups sum exactly to published 6,271,269. 1939 district workbook: 1 sheet (Ray+Ter, 4,577×207), 102 ethnic columns, 357 Uzbek SSR rows across 6 oblasts (Bukhara 85, Samarkand 56, Tashkent 54, Fergana 103, Khorezm 26, Karakalpak ASSR 33); oblast totals sum exactly to republic total 6,271,269. NSC 2026 p.62 ethnic-by-region: 15 geographies × 8 groups, every row sums exactly to its total; male/female repeat sections excluded by page anchor.
- Registries extended from source labels only: +256 ethnicity rows (1926/1939 categories as published, RU labels preserved, EN display = original label, harmonisation not yet assessed), +2 historical geography rows (uzb_ssr_1926, uzb_ssr_1939). Validators: 173 + 94 + 120 observations, zero errors/warnings. Derived CSVs in data/interim/ (gitignored until redistribution terms verified).
- Redistribution: no explicit Demoscope reuse licence found in search (journal ISSN 1726-2887, © Demoscope Weekly; facts cited with attribution in literature); NSC official publication terms likewise unverified. Raw + derived tables stay local; code, registries, manifest, reports publish. Next: district-level 1939 observation build (needs historical district geography registry + disclosure review before any district publication), harmonisation crosswalk 1926/1939→modern, terms verification letters if Sobir approves.

## Tranche 7 results (2026-12-26)
- Phase 4 completed with limitations: reports/validation_report.md + reports/digitization_log.csv finalised; USSR-vs-Uzbek SSR capture correction documented; source_access_log updated. Raw/derived held local pending redistribution terms.
- Phase 5/6 expansion from ingested lists: ethnicity_crosswalk +361 rows (1926→1939→1989→2026 relations; named→2026 residual = publication truncation; no same-id ≠ zero; «Казаки» not merged with Kazakhs); geography_registry +363 rows (1939 oblasts/districts/cities as published, boundary_version uzbek_ssr_1939, no modern mapping, district publication disclosure-gated).
- Phase 7: data/processed/historical_ethnicity.csv (387 obs with shares, local/gitignored); indicators module + 7 new tests, 18/18 passing; codebook regenerated.
- Phase 8 first analysis: analysis/first_analysis.md + analytical_results.csv (182 rows, local) + 2 figures (local). Headlines: Uzbek share 65.9% (1926, incl. Tajik ASSR) / 65.1% (1939) / 89.4% (2026 prelim.); F=0.528/0.556/0.199 with 2026 truncation lower-bound caveat; 2026 regional LQs (Karakalpaks in Karakalpakstan 16.7, Russians in Tashkent city 6.0). No causal claims; 1989 excluded (10 groups only).
- Next: 1959–1989 republic tables; final 2026 tables/full group list; 1939 district observation build + disclosure review; harmonisation assessment; website only after data contracts validated on processed data.

## Tranche 8 results (2026-12-26, harmonisation + disclosure)
- Ethnicity crosswalk completed for every acquired category (`pipelines/build_harmonisation.py`, idempotent; 562 rows with target_group_id/mapping_status/evidence_level): 1926 (173) + 1939 (94) → 2026 published-7 (7 label-continuity each; 154+82 to residual Other only = publication truncation; Qurama/Kipchak/Fergana-Samarkand Turks/Yaghnobis/Sart-Kalmyks/Tyurki/Kashgartsy/Taranchi/Bukhartsy + residuals explicitly unresolved, empty target); 1926→1939 (63 same-label, 12 name variants, 6 candidate aggregates unverified, 94 absent-unresolved — 1926 list is USSR template, 83 zero in Uzbek SSR); 1939→1989 (10 continuity, 84 unresolved, full list not acquired).
- Correction: 1926 «Казаки» = Kazakhs (period usage; 1926 publication lists Казаки under Kazakh ASSR; count matches Khudayarov 2026 exactly), superseding tranche-7 "not merged". Registry corrections: removed Qurama/Kipchak census1939 rows (absent from acquired 1939 table) and eth_kazakh census1926 казахи row (not a published label); ethnicity registry 303 rows.
- Historical geography: `historical_geography_registry_1939.csv` 357 workbook rows (labels/structure, no totals): 6 oblast totals + 141 leaf units (25 cities + 116 districts) + 210 subunits; partition sums exact. geography_registry unit levels/parents corrected. `geography_crosswalk.csv`: 1926 territory unresolved vs modern; 1939 provisional; Karakalpakstan label continuity provisional; Khorezm candidate unverified; 4 oblasts many-to-many unresolved. No district-modern mapping asserted.
- Disclosure review (`data/metadata/disclosure_review_1939_district.csv`, report tranche8): workbook distributes only 6–10 selected nationalities per oblast + partial residual; selected+residual exact for every leaf unit; all-102-column sum double-counts (52 extra named leaf cells, 64/357 rows exceed total); blank = not distributed, never zero. Leaf small cells: 64 of 1,385 cells are 1–4 (flag, never alter). Decision: district build = leaf + selected/residual only, subunit publication not approved, extra detail internal, raw/derived local pending redistribution terms.
- Tests 25/25 (11 validate + 7 indicators + 7 harmonisation); validators zero issues on 387 observations. Next: 1939 district observation build (local), 1959–1989 tables, final 2026 list, boundary work.

## Tranche 9 results (2026-12-26, terms + 2026 search; no push)
- Redistribution terms (detail DATA_SOURCES.md tranche 9, captures data/raw/terms/): Demoscope Weekly **not documented** (no reuse terms on About/issue/appendix pages or RU/EN search; raw+derived stay local, editor permission is next step). NSC stat.uz/SIAT/census2026 portal **permitted with attribution, CC BY 4.0** (footer: all site materials CC BY 4.0 + link to www.stat.uz; aholi.stat.uz link-mandatory only, no CC stated). data.egov.uz **permitted with conditions** (terms grant free copy/publish/distribute/modify incl. commercial; footer CC BY-SA 4.0 + link required; no dataset-level licence field).
- 2026 full ethnic group list: **still Not found**, now exhaustively: NSC final-results portal stat.uz/census2026 (found via aholi banner; 407 tables) ethnic tables 2.1/2.3/2.4/2.10 all 7 named + Other, identical to preliminary; full-bundle search zero hits for Tatar/Korean/Ukrainian/etc.; IDs 2.2/2.8/2.9 absent, reason undocumented. Final ethnic CSVs + press release + table bundle downloaded to data/raw/nsc2026-final/ (CC BY 4.0, SHA-256 in manifest).
- egov 2-001-1779 resolved via portal API and downloaded (data/raw/egov/): 21 named groups + other × national+14 regions, total 34,558,891 (1 Jan 2021 inferred, administrative estimate not census), no urban/rural split in file despite title, no district level, all column sums exact.

## Tranche 9b results (2026-12-26, Soviet republic tables)
- Demoscope Uzbek SSR republic tables acquired for 1959 (sng_nac_59 reg=13), 1970/1979/1989 (reg=4) + Excel files + USSR-total base pages (12 files, SHA-256 manifest, raw local). Exact sums: 1959 84 groups + 35 «из них» subcomponents = 8,105,704; 1970 122 = 11,959,582; 1979 125 = 15,389,307; 1989 129 (full category list) = 19,810,077. HTML vs Excel agree exactly; HTML omits zero-count categories listed in Excel (registered as reported 0). 1959 aggregates = subcomponent sums exact; observations aggregate-only. Ethnic-table totals differ from present-population totals (1970/1989 gaps unresolved, flagged).
- No oblast-level ethnic table openly on Demoscope for these censuses (Excel republic-level only; rus_nac_* = Russia regions).
- Ingested via pipelines/ingest_soviet_tables.py + sandbox parsers: registry 303→797, geography +4 republic vintages, 466 new observations (processed 853 local), validators zero issues. Crosswalk extended in build_harmonisation.py to 1,524 rows (sequential pairs, 1939→1989 direct superseding ten-group rows, →2026; candidate renames/aggregate splits/residuals explicitly unresolved). Inventory/matrix statuses updated. Tests 28/28. Detail: reports/tranche_soviet_republic_tables_1959_1989.md.

## Tranche 9c results (2026-12-26, Phase 9 website skeleton)
- Zero-dependency static site in website/ (32 pages: home, atlas coverage notice, communities + 10 profiles, regions + 14 profiles, trends, languages coverage notice, research, about; generator scripts/build.py; locales EN published, UZ/RU unreviewed stubs, Karakalpak blank). Only published aggregates (1926/1939 national shares, 2026 preliminary national/regional shares) with source/denominator/reference date per view; missing = not separately published, never zero; no map (no verified geometry), no language figures, no group colours; independent-research labelling. Checks: build OK, website/tests/check_site.py 1,253 checks 0 failures, local serve 200s. Not deployed. Note: NSC figures CC BY 4.0 (tranche 9 terms); Demoscope-derived 1926/1939 shares shown as cited published aggregates only — bulk derived tables remain local pending Demoscope permission/Sobir decision.
- Tests overall 28/28. Next: Demoscope permission request draft; ingest egov 2021 estimate + NSC 2026 final tables (CC BY) through validators; 1939 district build; boundary geometry; UZ/RU translation review; deploy decision.

## Tranche 10 results (2026-12-26, egov/NSC-final ingestion + analysis + site population)
- Ingestion (pipelines/parse_egov2021_nsc2026final.py sandboxed parse; ingest_egov2021_nsc2026final.py idempotent): egov 2021 administrative estimate 330 obs (21 named groups + other × national+14 regions, total 34,558,891, 1 Jan 2021 inferred, NOT census), 38 exact-sum checks; NSC 2026 final tables 2.1/2.3/2.4/2.10 = 1,575 obs (ethnicity by region/sex/urban-rural + mother tongue within ethnic group, 7 named + Other, 39,047,321 at 15 Jan 2026), 893 exact-sum checks. Preliminary vs final: zero differences across all 120 geography×group cells; final supersedes preliminary (preliminary retained local, excluded from processed). Processed dataset 2,638 obs local (853 − 120 prelim + 330 + 1,575), validators 0 issues, tests 32/32. Registry 827 rows, crosswalk 1,684 (egov→2026 truncation explicit; estimate↔census same label, different measurement). Detail: reports/tranche10_ingestion.md.
- Phase 8: analysis/historical_demographic_report.md + analytical_results.csv (287 rows, local) + fig3/fig4 (local), via pipelines/build_analysis_v2.py. Uzbek share 65.9% (1926 incl. Tajik ASSR) → 65.1% → 62.2% (1959) → 71.4% (1989) → 84.5% (2021 estimate) → 89.4% (2026 census); Russians peak 13.5% (1959) → 1.6% (2026); Tatars/Koreans/Ukrainians not separately published 2026 (inside Other, never zero). Diversity F not comparable across category truncation (k stated; common-7+rest sensitivity included). Regional 2021 vs 2026: Uzbek share higher in census in all 14 regions (+0.8 to +10.5 pp) — measurement-plus-demography, no causal/trend reading, no interpolation.
- Website populated from publishable aggregates only (NSC CC BY 4.0 + egov CC BY-SA conditions, attribution/link/licence on every view and download row): 44 pages (22 community profiles, 14 region profiles, trends 2021 estimate vs 2026 census labelled, languages from table 2.10), downloads 489 rows. Demoscope-derived 1926/1939 series REMOVED from public site pending permission, replaced by coverage notices (missing ≠ zero, absence of publication ≠ absence of population). Accessibility audit pass with fixes (heading order, skip link, contrast AA both schemes, focusable scroll regions, hatching not colour alone, forced-colors); check_site.py 4,583 checks 0 failures; local serve smoke 200s. Not deployed.
- reports/demoscope_permission_request_draft.md (RU+EN, recipient editorial address verified, NOT SENT at that point — Sobir decision (sent later the same day, see below)) for republishing derived aggregate tables/CSV with attribution. docs/deployment_github_pages.md + .github/workflows/pages.yml.example (inert): branch deploy cannot serve website/ subfolder; recommended GitHub Actions route with exact paste/settings steps for Sobir (App cannot edit workflows), post-deploy checklist, rollback.
- Decisions needed from Sobir: send-or-not Demoscope permission draft and Fedorko 2017 data-request draft; enable Pages via Actions workflow paste (deploy gate: site now contains no Demoscope numbers, so deployable as-is on licence grounds).

- Tranche 10 pushed 2026-12-26: snapshot commit 554c6930a1f973a1fdc8052d923c88c4dc2e5f58 (131 files; .github/workflows/pages.yml.example excluded — GitHub App 403 on .github tree), stale website/regions/sirdarya-region/index.html deleted in 275588a68f92c827d2abc9c466789ae0608637af. Tests 32/32, check_site 4,583/0 verified before push.

- 2026-12-26: Sobir approved sending both drafts. Sent from his Gmail: Demoscope permission request to the Demoscope Weekly editors; Fedorko 2017 district-table request to the author's published contact address (not reproduced here). Replies pending. (Superseded later on 2026-12-26: derived Demoscope historical tables were then published on Sobir's explicit decision with attribution, permission still pending and not claimed — see entries below.)

- 2026-12-26: GitHub Pages deployed via workflow commit 3d49ac5 (Sobir authorised Muse in his signed-in browser); Actions run succeeded; live https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/ verified (2026 census headline, coverage notices, attribution).

- 2026-12-26: Interactive territorial map built locally (not pushed): homepage hero + /atlas/, dataset/group/share-count controls, quantile choropleth of 14 units, tooltip, region-profile links, synced ranked table, no-JS default view. Boundaries vendored in website/data/region_boundaries.json (candidate research boundaries: OSM ODbL + HDX CC BY-IGO + pdlpad CC BY 4.0 via Ochiq Tuman boundary_source, SOATO-prefix aggregation, 14/14 registry match; Aral Natural Earth public domain, bed under fills). Only publishable 2021/2026 regional aggregates; no Demoscope/historical numbers. check_site 5,534 checks 0 failures; repo tests 32/32; JS interaction verified in headless Chrome (incl. 2026 truncation disabling); desktop/mobile screenshots taken. Awaiting batched push with Sobir present.

- 2026-12-26: Historical national series published locally (not yet
  pushed; parent batches one push with the map while Sobir present).
  Sobir's explicit decision ("Permission is confirmed; u may publish
  it now with reference in the About section" + "Do so" after being
  told no Demoscope reply had arrived) recorded honestly everywhere:
  published on project owner's decision with full Demoscope Weekly
  attribution; permission request sent 2026-12-26, reply pending,
  permission NOT claimed; historical tables not under CC BY,
  rights remain with source. Scope: derived national tables
  1926/1939/1959/1970/1979/1989 (733 category rows; denominators
  5,272,801 incl. Tajik ASSR / 6,271,269 / 8,105,704 / 11,959,582 /
  15,389,307 / 19,810,077; exact reconciliation incl. 1926
  5,267,658 + 5,143 foreigners), Trends small-multiple chart (seven
  2026-named groups, census points + unconnected 2021 estimate
  marker, territory/truncation annotations), full per-census tables,
  fractionalization with k (2026 truncation lower bound), community
  historical series by exact original-label matching («Казаки»
  preserved/not merged, 1959 Tatar aggregate unsplit, Lyuli not
  equated with «цыгане»), downloadable historical_national.csv with
  attribution header, About #demoscope-reference full reference.
  Held: 1939 district/city (disclosure review) + regional historical.
  extract_historical.py + historical_national.json added; map not
  regressed; check_site extended (historical vs JSON/CSV/processed,
  About reference, district absence) — 9,302 checks 0 failures;
  repo tests 32/32.

- 2026-12-26: Community mini-maps + Trends census stepper built
  locally (not pushed; parent batches push with Sobir present).
  Mini-map on all 22 profiles (replaces regional bar chart):
  simplified paths from vendored geometry, shared map.js, top-5
  list, truncated groups 2021-only/no 2026 shading, no-JS default;
  profile page ~23.5 KB -> ~51.7 KB raw (~15.8 KB gzip). Stepper:
  eight discrete published stops only, no interpolation, readout
  warnings travel (1926 Tajik ASSR/«Казаки», 2026 truncation),
  marker/guide/row highlight, play discrete + reduced-motion safe.
  check_site 10,886 checks 0 failures; repo tests 32/32; headless
  Chrome interaction verified (Russians dataset/measure switch,
  Tatars no 2026 view, stepper 1926/2021/2026); screenshots in
  ~/workspace/your_files/ethnoatlas-minimap/.

- 2026-12-26: Phase 10 multilingual built locally (not pushed;
  parent batches push with Sobir present). Sobir "Ok, next" +
  explicit Karakalpak addition overriding earlier hold. Full
  UZ-Latn (latest orthography Ö Ğ Ş Ç)/RU/KAA mirrors of all 44
  pages (176 total) via scripts/build_i18n.py + committed
  dictionaries locales/strings_{uz,ru,kaa}.json (1,443 strings
  each; missing key aborts build). Switcher EN|Özbek|Русский|
  Qaraqalpaqsha + hreflang/x-default every page; map/mini-map/
  stepper/filter JS localised; locale number formatting, embedded
  values identical across languages (checker); original Russian
  historical labels preserved. KAA labelled machine-assisted
  pending native-speaker review (footer + About); region/group
  names from Ochiq Tuman/EcoAtlas attested forms where available,
  flagged list in handoff. UZ-Cyrl deferred (transliteration not
  yet reliably checkable). check_site 26,445 checks 0 failures;
  repo tests 32/32; screenshots ~/workspace/your_files/
  ethnoatlas-i18n/ (UZ home, RU trends, KAA home, desktop+mobile).

- 2026-12-26: 1939 district disclosure review completed and table
  published locally (not pushed; parent batches push with Sobir
  present, split ~2.5 MB batches). Sobir approved review + separate
  "Historical districts 1939" nav tab (historical section, distinct
  from Atlas/Regions/Trends; landing states 1939 territories, not
  comparable district-by-district with modern districts; nav
  single-row desktop in EN/UZ/RU/KAA at 1280px after tightening,
  clean mobile wrap). Review reports/district_1939_disclosure_review.md:
  publish leaf units only (141 = 116 districts + 25 cities),
  oblast-selected nationalities + residual, exact sums
  district->oblast->republic 6,271,269, 1,385 cells (22 zeros,
  64 counts 1-4 flagged never suppressed/altered, 37 of 5-9),
  smallest unit 8,470, 210 subunits + 52 residual-overlapping extra
  cells held, table only (no verified 1939 geometry). Page
  /districts-1939/ + UZ/RU/KAA mirrors (180 pages total), oblast
  filter + search, districts_1939.csv/json downloads, About/
  Research/Home/Atlas coverage updated. Demoscope attribution,
  not CC BY, permission reply pending. check_site 33,566 checks
  0 failures; repo tests 32/32; screenshots
  ~/workspace/your_files/ethnoatlas-districts1939/.

## Critical review and fixes (2026-12-26)
- Adversarial critical review at Sobir's request:
  `reports/critical_review_2026-12-26.md` (5 Critical, 26 Major,
  14 Minor themes; arithmetic core verified clean). Sobir approved
  fixing everything.
- Docs/licence slice done locally (not yet pushed; parent batches
  the push): `LICENSE` rewritten per component — code MIT; original
  documentation/site text/original compilations CC BY 4.0 (Sobir
  Shukurov, EthnoAtlas UZ); carve-outs not relicensed (NSC 2026
  CC BY 4.0 + stat.uz link; egov 2021 CC BY-SA 4.0 with stated
  share-alike position for egov-derived/mixed adaptations and
  side-by-side collection distinguished, NSC attributed as dataset
  owner per portal metadata; Demoscope-derived tables not CC BY,
  permission requested 2026-12-26 reply pending, removal on
  request; boundary geometry ODbL 1.0 derivative database offered
  under ODbL, © OpenStreetMap contributors, HDX COD-AB CC BY-IGO
  (OCHA), pdlpad/SOATO CC BY 4.0 as credited in source; Natural
  Earth public domain). `RESEARCH_ETHICS.md` qualified: the
  Demoscope publication is an owner-decision exception, not
  "legally accessible" republication, until permission arrives.
  `METHODOLOGY.md` expanded from stub: F = 1 − Σ sᵢ² definition,
  plain meaning, k/truncation non-comparability; fixed choropleth
  thresholds (share 0.5/2/10/50%, count 1k/10k/100k/1M) replacing
  quantiles; mini-map retitle to within-region share; no
  interpolation/invented geography. `DATA_SOURCES.md` consolidated
  licence table, ODbL offer, indication-of-changes (recomputed
  shares/classes/F), access dates 2026-12-26. READMEs/CHANGELOG
  stale claims corrected (180 pages live, four data components,
  no-JS limits, JS smoke test). Permission-request drafts replaced
  by sent-status records (both sent 2026-12-26, replies pending;
  third-party personal email addresses removed from public
  reports). 1939 disclosure review reasoning patched (M25) with
  decision unchanged.
- Site-code slice (map key bug C1, fixed thresholds C4, claims
  C5/M3–M6, i18n, checker JS smoke test) handled in parallel;
  this section records docs/licence only. Nothing in this slice
  was pushed or deployed by its author.

- 2026-12-26 repeated citation blocks removed on Sobir's instruction (references belong in About, not repeated per page/section): short dataset labels only on data pages (type/denominator/reference date/territory + interpretation warnings), footer "Sources & licences — About" link on all 180 pages, one authoritative About #sources section (all datasets + geometry, licences, denominators, dates, permission status, how-to-cite), Research source table + download attribution unchanged. check_site 32,587/0 (JS smoke 296/0), repo tests 32/32, HTML -11.6% by bytes. Built locally, not yet pushed — parent batches with Sobir present.

- 2026-12-26: Sobir confirmed licence defaults (code MIT; original content CC BY 4.0 with dataset carve-outs; egov share-alike and ODbL positions as stated).

- 2026-12-26 benchmarking top adds built locally (not pushed): header site search (4 languages, lazy 56 KB index, 141 districts), region-vs-national comparator + compare-two-regions tool, compact one-line source lines linking About, per-chart CSVs (downloads/charts/), map-first homepage + Atlas as coverage/method, shareable map URL state. check_site 37,175/0, JS smoke 348/0, repo tests 32/32. Parent to batch push with Sobir present.

- 2026-12-26 Fedorko reply received (same day as request; verbatim
  reports/correspondence/fedorko_reply_2026-12-26.md): 2017 district
  table was Goskomstat data obtained by official letter, not open,
  author cannot share; after 2021 provision stopped (census only,
  current-accounting classified per author). 2017 dataset CLOSED,
  do not pursue; modern districts await NSC 2026 district release.
  Author attached vol.58 PDF (30,049,651 B, cloud.mail.ru link to
  24.06.2027); download from project egress failed (403/404),
  truncated Wayback capture remains local copy, retry via browser.
  Analytical note reports/fedorko_observation_tajik_2026.md:
  attributed observation that 2026 census differs substantially
  from earlier administrative data, esp. Tajiks; cross-checked
  (2021 estimate 1,657,336/4.80% -> 2026 census 1,276,941/3.27%;
  Samarkand -59.7%, Bukhara -76.3% count), no causal claim,
  flagged for manuscript. Site coverage notice gains one neutral
  paraphrased line in 4 languages (built locally, not pushed).
- 2026-12-26: Geographical Society vol.58 full PDF obtained via author Fedorko (uploaded by Sobir; 30,049,651 B, SHA-256 3f1c20e2…, archived gitignored sources/uzgzh_58-zhild_2020_full.pdf). Fedorko 2020 (pp.73–81) full-text verified: 1989 census vs Goskomstat 1 Jan 2019 current-accounting data, ten largest groups, 14 regions. Tajiks 1,596.1k (4.80%) in 2019 administrative data — consistent with 2021 estimate 1,657k and far above 2026 census 1,277k, corroborating the census-vs-accounting break. No other ethnodemography article in vol.58 TOC.
- 2026-12-26: Fedorko/Yanchuk/Kurbanov 2020 Geographical Bulletin 4(55):63-80 PDF uploaded by Sobir, archived sources/fedorko_yanchuk_kurbanov_2020_geographical_bulletin.pdf (990,198 B, SHA-256 f63f4267...), full-text verified. Data are Goskomstat current accounting at 1 Jan 2017 (not 2019 — that is vol.58 article), district-level behind zoning not open (closed lead). Zoning: 4 provinces, 6 okrugs, 32 areas, 33 ethnic-environment types, 3 tiers. Tables 6-7 footer totals erroneous in original.

- 2026-12-26 declutter built locally (not pushed): removed duplicated headings/notices/source lines, home stats/coverage/start-exploring, Atlas duplicated map (coverage/method only), profile stat boxes, Research duplicate sources/coverage/changelog, About duplicate independence/licence text; Languages kept. check_site 36,587/0 with declutter guards, JS smoke 240/0, repo tests 32/32, HTML -10.2%. Screenshots ~/workspace/your_files/ethnoatlas-declutter/.

- 2026-12-26: Map controls (dataset / ethnic group / share-count) forced to a single row desktop+mobile all languages (proportional flex, truncation on narrow screens); homepage heading cleanup — "Who lives where" lede removed, H1 "One homeland, many peoples" intro + motto + Read the introduction, map section headed "Ethnic composition of Uzbekistan". check_site 36,584 checks 0 failures, JS smoke 240/0. Not pushed.

- 2026-12-26: "Notes on use" block removed from all region/community profiles (Sobir); consolidated once in About #notes-on-use, all 4 languages; footer Sources & licences link remains.

- 2026-12-26: Homepage dataset-warning paragraph (seven named groups + other / switching dataset is not a trend) moved to Research "Dataset note" (Sobir); removed from home map all 4 languages, dataset labels kept, overlapping Research Methodology bullets trimmed, About Notes on use unchanged. check_site 36,676/0, JS smoke 240/0. Not pushed.

- 2026-12-26: Dataset-warning paragraph restored on homepage below map graph in small type (Sobir revised instruction, superseding Research move); Research Dataset note removed, About Notes on use unchanged, all 4 languages. check_site 36,677/0, JS smoke 240/0. Not pushed.

- 2026-12-26: External-review do-now implemented locally (not pushed): metadata table, denominator caption, adaptive (Jenks, default) + fixed classification, Analysis page (diversity/LQ/sex/urban), status chips, corrections register, citation formats, ORCID 0000-0002-2561-3589 published (Sobir confirmed). 184 pages, check_site 38,112/0, JS smoke 288/0, tests 32/32. Screenshots ~/workspace/your_files/ethnoatlas-reviewfix/.

## 2026-12-26 — Phase 2 Milestone 1 (2.1/2.2/2.3), built locally, not pushed
- 2.1 Baseline: reports/phase2_baseline.md (184 pages, HTML 8,161,154 B, home EN 104,241 B, CSS 15,987 B, 0 broken of 11,168 internal links, 0 console errors, map top 624px desktop/735px mobile, RU home 41px horizontal overflow found); before screenshots ~/workspace/your_files/ethnoatlas-phase2/before/; stale 180-page/45-route claims synced to 184/46 in README, website/README and this file's phase table (dated log entries unchanged).
- 2.2 Design system: DESIGN_SYSTEM.md; palette navy #102A43 / teal #006D77 / turquoise #159E9C (decorative only, 3.11:1) / bg #F7F9FC / text #172B4D / muted #526581 / border #E2E8F0 / gold #B88942 decorative with AA text variant #8A5A24 (5.58:1); system sans stack verified for ÖĞŞÇ + Karakalpak áǵńóúı + Cyrillic (no webfont); tabular numerals, spacing/heading/table tokens, reduced-motion, forced-colors, print. Sequential teal-to-navy map/bar scale; no colour assigned to any group.
- 2.3 Homepage + site-wide CSS: original arc logo (+favicon), six-item single-row nav (Home/Explore Atlas dropdown with Regions/Trends/Historical districts 1939/Languages/Communities/Analysis/Research & Data/About, all legacy URLs preserved), no-JS mobile menu, accessible search + language switcher; hero “A Century of Ethnic Diversity in Uzbekistan”, slogan “One homeland, many peoples” secondary, Explore/Compare/Download actions; key figures generated from data (39,047,321; 1926–2026; 14; 141); map dominant with single-row controls; Discover previews, census timeline (2021 estimate hollow/gold, labelled not a census), featured findings computed from 2026 aggregates with source line; footer author/ORCID/methodology/citation/licences/corrections/GitHub/last verified 26 December 2026. 43 new strings translated UZ/RU/KAA (dictionaries 2,108 each, missing key aborts; KAA machine-assisted pending review as labelled). After: map top 659px desktop / 841px mobile (EN; RU desktop overflow fixed), HTML 8,355,766 B (+2.4%), home EN 109,527 B, CSS 20,823 B, 0 broken of 11,800 links; check_site 39,848/0, JS smoke 288/0, repo tests 32/32; screenshots ~/workspace/your_files/ethnoatlas-phase2/m1/. Not pushed — parent batches with Sobir present.

## 2026-12-26 — Phase 2 Milestone 2 (2.4/2.5/2.6), built locally, not pushed
- 2.4 Advanced cartography on home + Explore Atlas (mini-maps: extended classifications + outer-boundary outlines): modes M01 share, M02 count proportional circles (not dot density), M03 largest, M04 second-largest (residual "Other ethnic groups (aggregated)"), M05 fractionalisation, M06 Shannon, M07 effective number, M08 location quotient (diverging near 1). Deferred with on-map reasons: M09 urban + M10 sex (national-only tables 2.3/2.4), M11 historical (1939 table only, no verified geometry), M12 change (no comparable pair). Classifications adaptive Jenks + fixed + continuous + quantile + equal-interval, exact legends; single-row controls, collapsible options (region search, legend/labels/values toggles, CSV/SVG/PNG download), zoom/pan/pinch/reset/fullscreen, Tashkent/Fergana callout, extended URL state (legacy measure= kept).
- 2.5 Region panel: side panel desktop / bottom sheet mobile with population, date, selected group, share of national total, LQ, diversity, leading communities, national urban/sex context, historical availability, source line, profile link preserving map state (return-to-map link), compare action; explore multiple regions without leaving the map.
- 2.6 Comparison workspace /compare/ (188 pages): 2–4 regions, one dataset only (incompatible comparisons prevented by construction, duplicates explained), summary cards, grouped bars, composition/diversity/LQ tables, national urban/sex context, CSV download, shareable URL.
- Integrity unchanged: missing never zero, truncation labelled (k stated), residual never a community, no dot-density/group colours, candidate boundaries labelled, Aral honesty, Demoscope permission-pending, 2026 final, Karakalpak pending-review label. 78 new strings/language (2,186 each). check_site 41,039/0, JS smoke 760/0 (mode values recomputed), repo tests 32/32; screenshots ~/workspace/your_files/ethnoatlas-phase2/m2/. Not pushed — parent batches with Sobir present.

## 2026-12-26 — Phase 2 Milestone 3 (2.7/2.8/2.9), built locally, not pushed
- 2.7 Analytical dashboard: Analysis workspace with national indices per dataset separately (k/F/H/effective/HHI/CR1/CR3/CR5/denominator; 2026 validation F=0.198868, H=0.525154, effective=1.690719, HHI=0.801132 asserted), interactive regional rankings (browser recompute from unrounded counts, sortable), embedded 2026 F choropleth, share heatmap + LQ matrix (2021 collapsed), concentration/dissimilarity by group (D distributional across 14 regions, not neighbourhood segregation), concentration curves (7 named groups, residual excluded), urban/rural + sex-ratio charts (national only), historical F/H observation charts with k per point, no interpolation; interpretation/formula/source/denominator/year/limitations/CSV per visual.
- 2.8 Community profiles (22): latest separately published figure with year/source (2021-only groups shown as 2021, never zero/fabricated 2026), documented names as published, concentration CR/LQ/D, leading regions by count and share, sex/urban/mother-tongue or honest not-published section, references, enriched CSV (36 rows).
- 2.9 Historical explorer /explorer/ (192 pages): 1897 documented gap (no verified data, mother tongue separate), 1926–1989 + 2021 estimate + 2026; Original / Harmonised classification (exact-label alignment only) / Harmonised geography disabled with reason; comparability direct/partial/incompatible/insufficient, comparable-only filter, search, stepper, URL state; boundary research register reports/boundary_research_register.md + site summary, no unverified geometry.
- 340 new strings/language (2,526 each; KAA machine-assisted pending native review). check_site 46,505 checks 0 failures, JS smoke 872/0, repo tests 32/32; screenshots ~/workspace/your_files/ethnoatlas-phase2/m3/. Deferred by design: harmonised geography, 1897 values, regional urban/sex (national-only sources), Karakalpak native review, Demoscope permission reply.

## 2026-12-26 — Phase 2 Milestone 4 (2.10–2.16, final), built locally, not pushed
- 2.10 i18n parity (192 pages, 2,630 strings/language, identical key sets, stable ids), language switch preserves map/compare/explorer/analysis URL state (analysis rank params added), Uzbek terminology normalised. 2.11 search 243 entries (indicators, publications, historical labels; exact-before-partial, grouped, keyboard), URL parameters documented. 2.12 research centre (catalogue, dictionary, correspondence summary from 1,684-row crosswalk, boundary docs, revision/corrections registers, reproducibility, APA/BibTeX/RIS citation generator, publications, limitations/licences; CSV/JSON/GeoJSON/SVG/PNG/PDF-print exports (XLSX twins removed 2026-12-26 deploy fix: binary, not pushable via UTF-8-only route; CSV opens in spreadsheet software), Parquet documented unavailable — no pyarrow; CITATION.cff + .zenodo.json ready, no DOI/deposit invented). 2.13 mobile 320–1920 + landscape, overflow fixed to zero. 2.14 lab perf/a11y (headless only, no field CWV/Lighthouse claim; CLS 0, WCAG 2.2 AA audit). 2.15 QA: check_site 46,725/0, JS smoke 908/0, repo tests 32/32. 2.16 reports/phase2_final.md (features, before/after, validation, multilingual, mobile, limitations, deployment checklist, ~2.4MB push batches; commit/live verification pending parent push with Sobir present). Screenshots ~/workspace/your_files/ethnoatlas-phase2/m4/. Phase 2 complete locally.

## 2026-12-28 — External-review map geometry/display fixes, built locally, not pushed
- Dissolved-before-simplification region geometry (shared-arc simplification, stdlib extractor), regenerated region_boundaries.json + GeoJSON download, checker interior-segment guard; faded Aral bed, eastern inset in Tashkent/Fergana callout, label-collision and mobile zoom/dropdown fixes. check_site 100,197/0, JS smoke 1,365/0, repo tests 32/32; screenshots ~/workspace/your_files/ethnoatlas-review20261228/. No locale dictionaries edited; not pushed.

## 2026-12-28 — Task B: Uzbek orthography + one-decimal percentages, built locally, not pushed
- Uzbek Latin sh/ch digraphs converted to ş/ç site-wide (dictionary, JS, generated pages; documented exceptions only: Shukurov, Ochiq Tuman, SHA/OCHA, English/Sheets, Qaraqalpaqsha, share/shannon parameters, latish source label, URLs/identifiers); UZ-Cyrl regenerated from corrected Latin. Displayed percentages one decimal everywhere incl. pp differences, legend bins, JS and findings; floor <0.1% for nonzero <0.05%, 0.0% true zero; counts/CSV full precision. Stale undissolved-GeoJSON Research sentence replaced with dissolved topology-preserving wording in all five languages (KAA machine-assisted). Dictionaries 2,807 strings/language. check_site 103,613/0 (new orthography/percentage guards), JS smoke 1,365/0, repo tests 32/32; screenshots ~/workspace/your_files/ethnoatlas-taskb-20261228/. Not pushed.
