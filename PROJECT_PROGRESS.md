# Project progress — EthnoAtlas UZ

Last updated: 2026-12-26 (tranche 7).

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
| 3 Data discovery/feasibility | In progress | Census inventory 15 rows, availability matrix 17 rows; downloads pending approval (see below) |
| 4 Data acquisition | Completed with limitations | Tranche 5 downloads acquired locally with SHA-256 (download_manifest.csv); raw held local pending redistribution terms; Geographical Society origin still unreachable |
| 5 Classification harmonization | In progress | ethnicity_registry.csv (50 rows) + ethnicity_crosswalk.csv (33) seeded from verified sources only, tranche 3 |
| 6 Geographical harmonization | In progress | geography_registry.csv (15 contemporary units) + boundary_change_log.csv (8 changes) seeded tranche 3; official SOATO list + Karakalpak names to verify |
| 8 Analysis | In progress | First descriptive analysis done tranche 7 (1926/1939/2026 national, 2026 regional); 1989 excluded, full table not acquired |
| 7 Database | In progress | Processed CSV built tranche 7 (387 obs, local); duckdb/pyarrow unavailable, CSV interchange; codebook regenerated |
| 9 Website | In progress (design prep only) | IA + data contracts + i18n seed tranche 4; no coding until data acquired/validated |
| 10–12 | Not started | Manuscript outline prep done tranche 4 (Phase 11) |

## Tranche 1 results (2026-12-26)
- Phase 0 documents: README, ROADMAP, PROJECT_PROGRESS, AGENTS, DATA_SOURCES, METHODOLOGY, RESEARCH_ETHICS, CHANGELOG, LICENSE (MIT code / CC BY 4.0 data — owner confirmation pending). Directory structure per spec.
- Literature: A, C, F, G, I bibliographically verified (A corrected: 252 pp., not 221; 2nd ed. of 1998 work). B and D identified via citing literature, full texts pending (Geographical Society PDF downloads failed — network/fetch, not paywall). E not found (DOI unresolved). H (Tursunov 1957, Prilutsky 1991) confirmed only as citations in Saipova 2025.
- Feasibility: 2026 census final results published 13 Nov 2026 by NSC (39,047,321 at 15 Jan 2026; national + regional ethnic data reported; district release planned by 1 Jul 2027; full group list not yet located). No CISSTAT release found. Demoscope holds 1939 district-level ethnic table (Excel) and 1926 republic-level data. data.egov.uz ethnic dataset exists (title confirmed) but metadata unread. 2017 district dataset behind Fedorko zoning not yet recovered.

## Tranche 2 results (2026-12-26)
- Literature: 58 new logged searches (Crossref ×24, web ×30 EN/RU/UZ-Latin/UZ-Cyrillic/Karakalpak, snowballing C/G/F/I; OpenAlex budget-exhausted, one Crossref 429 — neither retried). 25 new records; master 35 total, **31 verified** after B/D verification from partial captures; 4 identified-not-verified (P, R, X, Z). E verified (Fedorko 2021 Herald 11(25), Serbian counterpart of D). H1/H2 resolved (Tursunov 1957; Prilutsky 1991 diss. abstract). Key find: Ilkhamov (ed.) *Этнический атлас Узбекистана* (2002) — prior atlas, contested unofficial 2000 estimates; no "first" claim defensible. No Karakalpak-language scholarly literature found (not proof of absence); no Soviet-era ethnic-composition monograph found; eLIBRARY unsearched.
- Geographical Society vols 54/58: origin unreachable (not paywall); truncated Wayback captures archived in sources/ with SHA-256 (5,242,880 B each; true sizes 8,677,692 / 30,049,651). B pp.42–54, D pp.73–81 verified. 2017 dataset: cited only as Goskomstat materials 1.01.2017 + data.gov.uz — **no identifier**; author email viktor-f-89@mail.ru published. Detail: reports/tranche2_geosoc.md.
- Phase 3: census_inventory.csv (15 rows), data_availability_matrix.csv (17 rows), source_access_log.csv (9). Demoscope 1939 Excel + NSC 2026 preliminary PDF (94 pp.; ethnicity by region/sex, language by region; 7 groups + Other only) verified live but **not downloaded — approval card timed out, retry with Sobir present**. Full 2026 group list Not found; aholi.stat.uz unchecked. egov 2-001-1779: 2021 inferred, geography/categories unresolved.
- Phase 2 benchmarking first pass done: 11 platforms assessed; headline — no benchmark does historical district ethnodemography across boundary/classification change. Adopt Stats NZ dual profiles, Canada comparison cap, OWID download bundle, IHGIS join keys; reject PDF-only dissemination and small-group collapsing. reports/international_benchmarking.csv/.md.


## Tranche 3 results (2026-12-26, no downloads attempted)
- Phase 1 completed with limitations: `literature/literature_review.md` expanded to full synthesis (Soviet tradition, post-independence, post-1989 estimate decades, pre/post-2026 census, Ilkhamov 2002 atlas + Fedorko zoning classifications, existing datasets, methodological limitations, unresolved questions, defensible originality — no "first atlas" claim); `literature/research_gap_assessment.md`; `literature/historical_source_inventory.csv` (37 rows from census inventory + literature data sources).
- Phase 2 completed with limitations: `reports/design_requirements.md`, `reports/methodology_best_practices.md`, `reports/privacy_and_disclosure_requirements.md` from benchmarking findings.
- Phase 5/6 foundations (verified sources only, per-row source + comparability): `data/metadata/ethnicity_registry.csv` (50 rows: 2026 published 7+Other, 2017 estimate 7+Other, 1989/2019 ten groups, 1926/1939 documented categories incl. Qurama/Kipchak as identified-not-verified), `ethnicity_crosswalk.csv` (33 rows; Tatar/Korean/Ukrainian named→residual flagged as publication truncation, not disappearance), `geography_registry.csv` (country + Karakalpakstan + 12 regions + Tashkent city; EN/UZ-Latin/UZ-Cyrillic/RU names, SOATO codes identified-not-verified, Karakalpak names blank except Karakalpakstan — never invented), `boundary_change_log.csv` (8 documented changes 1924–1938, each sourced).
- `reports/data_request_2017_draft.md`: RU+EN draft request to Fedorko for 1.01.2017 district table — **draft only, not sent, Sobir approves**.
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
