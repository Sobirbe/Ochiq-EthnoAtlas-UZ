# Data sources and feasibility spot-checks

Status vocabulary (spec §3.4): Verified and downloaded / Verified but not downloaded / Identified but not verified / Restricted access / Not found / Not applicable.

## Spot-checks, 2026-12-26 (Phase 3 overlap; full inventory pending)

### 1. data.egov.uz ethnic dataset — Identified but not verified (metadata incomplete)
- URL: https://data.egov.uz/eng/data/6117a05996188a0f14ac917b?page=1 ; dataset identifier per specification: 2-001-1779.
- Page title confirmed: "Permanent population by national and / or ethnic group, urban / rural place of residence".
- Reference date, geographical coverage, category list and download formats could not be read from the fetched page text (navigation only). Next: inspect via portal API/alternate language pages; do not assume district coverage.
- Related lead: a December 2026 secondary article reports NSC ethnic tables as of 1 Jan 2020 (national + administrative-territorial levels, 12 named groups + other) and 1 Jan 2025 (national, more groups). Treat as a lead to the underlying NSC tables, not as data.

### 2. Demoscope Weekly historical census archive — Verified but not downloaded
- Archive: https://www.demoscope.ru/weekly/ssp/census_types.php?ct=6 (direct fetch failed in this tranche; verified via indexed pages).
- 1939: "National composition of districts, cities and large villages of USSR union republics" exists with Excel file `ussr_nac_39_ra.xls`; source cited as RGAE fond 1562, op. 336. District-level 1939 ethnicity therefore appears obtainable.
- 1926: republic-level ethnic composition is documented (Uzbek SSR total 5,272,801 incl. Tajik ASSR; note a second figure 4,565,432 excluding Tajik ASSR appears in 1939 comparisons — territorial definition must be handled explicitly). Regional (oblast) 1926 tables still to be confirmed in the archive.
- Next: download the 1939 Excel and 1926 tables lawfully, checksum, and inventory coverage for Uzbek SSR districts.

### 3. 2026 Uzbekistan census — Verified (final results published 13 Nov 2026)
- No CISSTAT press release located in this tranche; the authoritative release is the National Statistics Committee's: final results presented 13 November 2026. Census fieldwork 15 Jan–28 Feb 2026; reference date 15 Jan 2026; permanent population 39,047,321 (+810.6k / +2.1% vs prior estimate); first census since 1989; ethnicity by self-identification.
- Published so far (via NSC presentation as reported): national ethnic composition for seven named groups + other (Uzbeks 34.90m/89.4%, Tajiks 1.28m/3.3%, Karakalpaks 0.84m/2.2%, Kazakhs 0.71m/1.8%, Russians 0.61m/1.6%, Kyrgyz 0.22m/0.6%, Turkmens 0.19m/0.5%, other ~0.30m/0.8%) and mother tongue (Uzbek 91.3%); regional ethnic detail reported by Kun.uz analysis of committee figures (14 territorial units).
- District-level release planned; publication may continue until 1 July 2027. Full category list (all groups, not only seven) not yet located — priority acquisition target.
- Caution: preliminary (30 June 2026) vs final (13 Nov 2026) figures and recalculated 2010–2026 series must not be mixed.

### 4. 2017 district-level dataset (Fedorko et al.) — CLOSED 2026-12-26: not open, do not pursue
- The 2018/2020 ethnogeographical studies used current statistical accounting of ethnic composition by rural districts and cities of regional/republican subordination (33 ethnic-environment types), obtained by the authors by official letter from Goskomstat (now the National Statistics Committee); the underlying table (as of 1 Jan 2017) was never in open access and has no public identifier.
- Author reply received 2026-12-26 (verbatim record `reports/correspondence/fedorko_reply_2026-12-26.md`, correspondence — paraphrase only in public): V. N. Fedorko cannot share the data, which are not considered open; after 2021 Goskomstat stopped providing such data, stating ethnic composition would be shown only by the census and that current-accounting data are classified. He recommends using only the 2026 census (14 regions, seven named groups + other).
- Status: **closed**. No further pursuit of the 2017 (or any pre-census current-accounting) district table; modern district ethnicity awaits the NSC 2026 census district release (publication may run to 1 July 2027). Do not reconstruct district counts from the zoning map.
- The reply attached Geographical Society vol. 58 (2020) as `58-жилд.pdf` (30,049,651 bytes) via a cloud.mail.ru stock link valid to 24.06.2027; download from project egress failed 2026-12-26 (stock page/folder API confirm the file; download-token endpoint 403, dispatcher URLs 404), so the truncated Wayback capture in `sources/` remains the local copy — retry via a normal browser before expiry.

## Source archive
`sources/` is currently empty: Geographical Society vol. 54/58 PDF downloads failed in this tranche (network/fetch error, not a paywall). Retry next tranche and record SHA-256 in `sources/source_checksums.csv`.

## Tranche 2 (2026-12-26)
- Census inventory (15 rows) and availability matrix (17 rows): `data/metadata/census_inventory.csv`, `data/metadata/data_availability_matrix.csv`; access log `data/metadata/source_access_log.csv`; summary `reports/tranche2_data_feasibility.md`.
- Demoscope 1939 district Excel verified live (3,726,336 bytes) but **not downloaded** — download approval timed out; retry needs Sobir present. Same for NSC 2026 preliminary-results PDF (94 pp., stat.uz): ethnic by 14 regions p.62, ethnicity×sex pp.63–70, language by region p.71; only 7 named groups + Other (300,019); full group list **Not found**; check aholi.stat.uz for Excel.
- data.egov.uz 2-001-1779 partly resolved: reference year 2021 inferred from citing sources; geography/categories/download link unresolved (portal text = navigation only).
- Geographical Society vol.54/58: origin unreachable from this egress; truncated Wayback captures (5 MiB each of 8.68 MB / 30.05 MB) archived in `sources/` with checksums; B = pp.42–54, D = pp.73–81, both verified. 2017 dataset: article cites Goskomstat materials as of 1.01.2017 + data.gov.uz, **no identifier/table number**. Author contact published in the article footnote (address not reproduced here). Full detail `reports/tranche2_geosoc.md`.

## Tranche 9 (2026-12-26): redistribution terms + renewed 2026 full-list search

Access date for all URLs below: 2026-12-26. Terms-page captures archived in
`data/raw/terms/` (local only, .gitignore); hashes in
`data/metadata/download_manifest.csv`. This is a documentation check, not legal advice.

### 1. Demoscope Weekly (demoscope.ru) — conclusion: OPEN LICENCE (editor's confirmation, 2026-12-28)
- Searched (RU/EN): «Демоскоп Weekly авторские права / перепечатка», "Demoscope Weekly
  copyright terms of use reproduction", site-restricted «при перепечатке / ссылка на
  Демоскоп», «использование материалов / разрешается». No reuse/copyright terms page found.
- Checked directly: current issue https://www.demoscope.ru/weekly/2026/01143/index.php
  (15–28 Dec 2026, ISSN 1726-2891, editor-in-chief Nikita Mkrtchyan), "О проекте"
  https://www.demoscope.ru/weekly/proekt.php (team/history/publisher — HSE Vishnevsky
  Institute of Demography; no reuse terms), and the appendix (ssp) table pages already
  archived (footer: demoscope@demoscope.ru, ISSN 1726-2887; no licence, no attribution
  formula, no © notice found).
- At the 2026-12-26 check, no reuse terms were documented on the site itself.
  A written permission request was sent to the editors that day.
  **Update (2026-12-28): editor Kirill Vladimirovich Reshetnikov replied that
  the tables are published under an open licence and republication is welcome,
  asking that links to the source be included** (record:
  `reports/demoscope_permission_granted_2026-12-28.md`). No specific licence
  name was stated, so the position is recorded as **"open licence (editor's
  confirmation)"** — no named Creative Commons licence is claimed for the
  Demoscope tables, they are not under the site's CC BY 4.0 licence and are
  not relicensed by this project; attribution and links to the Demoscope
  Weekly source pages are required. Raw downloads stay local.

### 2. NSC stat.uz / SIAT / census2026 portal — conclusion: PERMITTED WITH ATTRIBUTION (CC BY 4.0)
- stat.uz footer (https://stat.uz/en, captured `data/raw/terms/stat_uz_en.html`):
  "When referencing information, a link to www.stat.uz should be provided. All site
  materials are available under license: Creative Commons Attribution 4.0 International"
  (licence link http://creativecommons.org/licenses/by/4.0/).
- Final-results portal https://stat.uz/census2026/index.html footer (Uzbek):
  «Ma'lumotlardan foydalanganda manbani ko'rsatish va www.stat.uz ga havola berish shart
  (CC BY 4.0)» — when using the data, indicating the source and linking to www.stat.uz
  is mandatory (CC BY 4.0).
- SIAT dataset page https://siat.stat.uz/data/246/ : JSON-LD `"license":
  "https://creativecommons.org/licenses/by/4.0/"` and footer «Manba: O'zbekiston
  Respublikasi Statistika agentligi · Litsenziya: CC BY 4.0». No SIAT ethnic-composition
  dataset was located in search.
- aholi.stat.uz footer is narrower: «© 2026 O'zbekiston Respublikasi Milliy statistika
  qo'mitasi; materiallardan foydalanganda, www.aholi.stat.uz havolani keltirish
  majburiy» (link mandatory when using materials) — no CC licence stated on that
  subdomain. The 2026 preliminary PDF is hosted on stat.uz, so the stat.uz CC BY 4.0
  site-materials statement is the applicable documented term for it; aholi-hosted files
  are documented only as attribution/link-required.
- Conclusion: **permitted with attribution** for stat.uz / SIAT / census2026-portal
  aggregate tables: republish/derive under CC BY 4.0 with source credit to the
  National Statistics Committee of the Republic of Uzbekistan + link to
  www.stat.uz and licence notice. **Indication of changes (M11):** EthnoAtlas UZ
  recomputes shares, fixed-threshold map classes and fractionalization F from
  NSC counts; those derived values are indicated as changes from the NSC
  material wherever they appear, and counts are reproduced unaltered. (Project still keeps raw files local by convention;
  that is now a choice, not a terms requirement, for NSC material.)

### 3. data.egov.uz open-data portal — conclusion: PERMITTED WITH CONDITIONS (attribution/link + CC BY-SA 4.0 as displayed)
- Terms of Use https://data.egov.uz/eng/copyrights (body loaded via portal API
  https://data.egov.uz/apiClient/Main/GetNewsId?slug=portal-haqida-1 , archived
  `data/raw/terms/egov_terms_api.json`): "The User has the right to use (including
  repeatedly) open data freely, indefinitely, free of charge and without limitation of
  the territory of use, including the right to copy, publish, distribute, modify open
  data and combine it with other information, use open data for commercial purposes…"
  The current terms text itself states no attribution condition.
- Portal footer (dataset and terms pages, captured): `rel="license"` link to
  http://creativecommons.org/licenses/by-sa/4.0/ with CC BY-SA badge, plus "When using
  the site materials in whole or in part, a link to the site is required" and
  "© 2015–2026 All rights reserved". The predecessor portal's terms
  (https://olddata.gov.uz/uz/pages/copyright, search-indexed copy; direct fetch failed
  2026-12-26) additionally required lawful use, no distortion, and a source link.
- No dataset-level licence field exists in the API metadata (`accessRights: null`).
- Conclusion: **permitted with conditions** — republish with attribution to NSC via
  data.egov.uz + link, and treat adaptations as CC BY-SA 4.0 (share-alike) per the
  portal's displayed licence; do not distort. The share-alike condition is the
  portal-footer licence, not a dataset-specific field, so it is recorded as displayed,
  not overclaimed. Dataset owner as documented in the portal API metadata
  (tranche 9 §5 below): the National Statistics Committee of the Republic of
  Uzbekistan ("org NSC") — egov views/downloads attribute NSC as dataset owner
  via data.egov.uz. **Share-alike position (stated 2026-12-26, critical review
  M9):** egov-derived views/downloads and mixed artefacts incorporating
  egov-derived material in an adaptation (e.g. combined 2021-vs-2026
  comparisons, paired fractionalization figures) are offered under CC BY-SA 4.0
  for the egov-derived portion; mere side-by-side collection of independent
  datasets does not relicense the other datasets, which keep their own terms.
  **Indication of changes (M11):** shares, choropleth classes (fixed thresholds,
  see METHODOLOGY.md) and fractionalization F are recomputed by EthnoAtlas UZ
  from source counts and are indicated as changes wherever egov/NSC material
  appears; counts themselves are reproduced unaltered.

### 4. Renewed search: NSC 2026 full ethnic group list — still NOT FOUND (final portal checked exhaustively)
- New find: aholi.stat.uz homepage banner links the final-results data portal
  https://stat.uz/census2026/index.html ("yakuniy natijalar", 13 Nov 2026; press
  release + 407 tables, XLSX/CSV, republic/region/district/city). Homepage itself is
  unchanged (206,095 B, same as tranche-5 capture); its Publications menu still lists
  only the preliminary results.
- Downloaded lawfully (CC BY 4.0, see §2) to `data/raw/nsc2026-final/` with SHA-256 in
  the manifest: portal index HTML, full table bundle
  `data/census-data.fcca4a077088.json` (3,125,556 B, 407 tables), ethnic tables
  2.1 / 2.3 / 2.4 / 2.10 (English CSV via
  `api/download.php?lang=en&fmt=csv&t=<id>`), English press release PDF (11 pp.).
- Ethnic tables in the final portal: 2.1 (by region), 2.3 (× sex), 2.4 (× urban/rural),
  2.10 (mother tongue of selected nationalities) — **all still 7 named groups + Other**
  (Uzbeks 34,901,261; Tajiks 1,276,941; Karakalpaks 841,397; Kazakhs 707,329; Russians
  606,526; Kyrgyz 219,091; Turkmens 194,757; other 300,019; total 39,047,321 — identical
  to preliminary). Full-text search of all 407 tables for Tatar/Korean/Ukrainian/
  Armenian/Azerbaijani/Lyuli/Jewish (Cyrillic forms): zero hits. Table IDs 2.2, 2.8, 2.9
  are absent from the catalogue; reason not documented on the portal.
- Web searches (EN/RU/UZ, 2026-12-26): final-results reporting (Kun.uz 26 Nov, Gazeta,
  UzDaily, Daryo, Tashkent Times) likewise gives only 7 + Other; staged publication may
  continue to 1 Jul 2027. No full group list, no district ethnic table found.
- Status: full 2026 ethnic group list **Not found** as of 2026-12-26; the authoritative
  final portal has been checked table-by-table, so this is now a documented absence
  from the published final release, not an unsearched gap. Re-check the portal
  (table bundle filename is content-hashed) when later tranches run.

### 5. data.egov.uz dataset 2-001-1779 — RESOLVED via portal API, downloaded
- Metadata: https://data.egov.uz/apiClient/Main/GetById?id=6117a05996188a0f14ac917b
  ("Permanent population by national and / or ethnic group, urban / rural place of
  residence", org NSC, created 2021-08-14, updated 2025-07-02, nextUpdate 2027-06-29,
  periodType 4 unexplained, most meta fields null incl. referencePeriod).
- Data: https://data.egov.uz/apiData/MainData/GetByFile?id=6117a05996188a0f14ac917b&fileType=4&tableType=2
  (CSV; fileType 1 = JSON, also archived). Archived to `data/raw/egov/` with SHA-256.
- Content: 21 named groups + "boshqa millatlar" (other) × national + 14 regions; **no
  urban/rural split in the file despite the title, no district level**. Groups: Uzbek,
  Karakalpak, Russian, Ukrainian, Belarusian, Kazakh, Georgian, Azerbaijani,
  Lithuanian, Moldovan, Latvian, Kyrgyz, Tajik, Armenian, Turkmen, Estonian, Tatar,
  Jewish, German, Korean, Lyuli, other. National total 34,558,891 = permanent
  population at 1 Jan 2021 (reference date inferred from the total, not stated in
  metadata). All 15 columns sum exactly (group sum = total, every region).
- Use: a pre-census administrative-estimate table (2021), not census data; label as
  such. Licence: §3 above (attribution/link + CC BY-SA 4.0 as displayed).


## Boundary geometry for the territorial map (2026-12-26)

- File: `website/data/region_boundaries.json` (vendored; the site
  build has no dependency on any other project). Produced by
  `website/scripts/extract_boundaries.py` from the district
  candidate boundaries in Sobir Shukurov's Ochiq Tuman project
  (`data/boundary_source.geojson`, audited in its
  `docs/BOUNDARIES.md`): a planar partition built from
  OpenStreetMap admin_level=6 relations (**ODbL 1.0**, ©
  OpenStreetMap contributors) with HDX COD-AB inserts/gap
  assignment (**CC BY-IGO**, OCHA; attribution to OCHA) and a pdlpad/SOATO split
  (**CC BY 4.0**; "pdlpad" as credited in the source boundary file — the credit
  is not expanded anywhere in this repository, so it is reproduced as credited
  rather than guessed). **Candidate research boundaries, not official
  administrative boundaries** — stated on-page next to the map.
- Aggregation: district polygons grouped to the 14 territorial
  units by the first four digits of the SOATO code (region
  membership per the SIAT classifier's own region rows, via Ochiq
  Tuman `data/district_names.json`); all 14 units match the site
  region registry exactly (14/14, verified in check_site).
  Districts are dissolved to regions before simplification
  (internal district edges cancel and are neither stored nor
  drawn, so the map never implies district-level data); the
  dissolved boundary graph is split into shared arcs at junction
  vertices and each arc simplified once (Douglas–Peucker
  0.015°) for display, so a border shared by two regions is
  identical in both (external review 2026-12-28: the previous
  per-district-ring simplification drew stray interior line
  fragments; check_site.py now guards that no stored segment is
  interior to its region). **ODbL offer (M10):** the vendored geometry
  (`website/data/region_boundaries.json`) is a derivative database of
  OpenStreetMap data and is offered under the Open Database License
  (ODbL) 1.0 (https://opendatacommons.org/licenses/odbl/1-0/), with
  attribution © OpenStreetMap contributors
  (https://www.openstreetmap.org/copyright); HDX COD-AB (CC BY-IGO,
  OCHA) and pdlpad/SOATO (CC BY 4.0, as credited in source) components
  keep their own terms inside it. Access/assembly date: 2026-12-26.
- Aral Sea outlines: Natural Earth lakes/historic lakes
  (**public domain**; attribution to Natural Earth given on-page),
  generalised; access date 2026-12-26; exposed bed = historic
  (late-1950s) minus remaining-water polygons, drawn cross-border
  unclipped as basemap context only, never a data value. The bed
  is drawn under the region fills so it cannot mask a value.
- The map publishes only the two regional datasets (2026 census
  final, CC BY 4.0; 2021 administrative estimate, CC BY-SA 4.0).
  Historical (1926–1989) figures are never mapped on modern
  boundaries; national historical tables are published separately
  (next section).

## Historical national tables published (2026-12-26; licence confirmed 2026-12-28)

- **Record:** Sobir Shukurov instructed publication on 2026-12-26
  with full attribution and reference in the About section; a
  permission request was sent to demoscope@demoscope.ru the same
  day. **On 2026-12-28 editor Kirill Vladimirovich Reshetnikov
  confirmed the tables are published under an open licence and
  republication is welcome with links to the source pages**
  (no specific licence name stated; see
  `reports/demoscope_permission_granted_2026-12-28.md`).
- Scope published: derived **national** ethnic-composition tables
  1926 (173 categories, denominator 5,272,801 incl. Tajik ASSR;
  categories sum 5,267,658 + 5,143 foreigners), 1939 (94;
  6,271,269), 1959 (88 aggregate; 8,105,704), 1970 (123;
  11,959,582), 1979 (125; 15,389,307), 1989 (130; 19,810,077) —
  full published category lists, original Russian labels preserved
  (incl. 1926 «Казаки», period label for Kazakhs, not merged;
  aggregates never split), counts as published, shares recomputed,
  territory/classification/denominator caveats per census
  (1970/1989 ethnic-table vs present-population totals unresolved).
- Source: Demoscope Weekly historical census archive
  (demoscope.ru/weekly/ssp/): ussr_nac_26.php?reg=6,
  sng_nac_39.php?reg=8, sng_nac_59.php?reg=13, sng_nac_70.php?reg=4,
  sng_nac_79.php?reg=4, sng_nac_89.php?reg=4 (+ Excel files).
  Originals as cited there: RGAE fond 1562 opis 336 (1939; 1959
  ed.1566a–d Tables 3–4; 1970 ed.3998–4185 Table 7s; 1979
  ed.6174–6238 Table 9s), 1989 Goskomstat working archive Table 9s.
  Full reference + attribution wording + permission status:
  website About, #demoscope-reference (mirrored on Research and in
  the CSV header/README).
- **Licence carve-out:** historical derived tables are NOT under
  the site's CC BY 4.0 licence for its own original material (see
  `LICENSE` §3c) and are not relicensed by this project; they are
  republished under an open licence (editor's confirmation,
  2026-12-28), with attribution and links to the Demoscope Weekly
  source pages required. Indication of
  changes: counts reproduced as published; shares and
  fractionalization F recomputed by EthnoAtlas UZ and indicated as
  such.
- Held: all regional historical tables (none openly acquired
  1959–1989). Raw downloads and the full processed dataset stay
  local (gitignored); published derived aggregates live in
  `website/data/historical_national.json` +
  `website/downloads/historical_national.csv`, produced by
  `website/scripts/extract_historical.py` with exact-sum aborts.

## 1939 district/city table published (2026-12-26, disclosure review)

- **Decision record:** Sobir approved the disclosure review and
  publication if it passes (2026-12-26), with the data on a
  separate "Historical districts 1939" navigation tab as a
  historical section. Review: `reports/district_1939_disclosure_review.md`.
  Outcome: **publish with scope limits** — 141 leaf units (116 whole
  districts + 25 whole cities) in the six 1939 oblasts,
  oblast-selected nationalities (6–10 per oblast, 16 in union) plus
  the partial-distribution residual, exactly as published; counts
  of 1–4 flagged († / `flag_small_count`), never suppressed or
  altered (suppression would be exactly derivable from totals +
  residual and the source workbook is already public; smallest unit
  8,470 people, census 87 years ago, ethnicity the only attribute).
- Held: 210 subunits (district centres, other villages, intra-city
  districts) and 52 extra named cells overlapping the residual.
  No map: no verified 1939 boundary geometry in the project;
  historical counts never drawn on modern boundaries, no
  district-to-modern-district equivalence asserted.
- Audit: leaf units sum exactly to each oblast total (Bukhara
  1,240,485; Samarkand 1,021,656; Tashkent 1,241,975; Fergana
  1,953,023; Khorezm 344,428; Karakalpak ASSR 469,702), oblasts to
  republic 6,271,269; selected + residual exact on every leaf row;
  1,385 cells (22 reported zeros, 64 of size 1–4, 37 of 5–9);
  all 357 rows match the historical geography registry.
- Source: Demoscope Weekly workbook `ussr_nac_39_ra.xls`
  (https://www.demoscope.ru/weekly/ssp/ussr_nac_39_ra.xls), original
  RGAE fond 1562, opis 336. Same rights position as the historical
  national series: open licence (editor's confirmation,
  2026-12-28), republication welcome with source links;
  attribution required, not CC BY, not relicensed here. Shares
  recomputed by EthnoAtlas UZ (indicated change);
  counts unaltered, small counts flagged never suppressed. Published
  derived aggregates: `website/data/districts_1939.json` +
  `website/downloads/districts_1939.csv`, produced by
  `website/scripts/extract_districts1939.py` with exact-sum aborts.

## Consolidated licence positions (2026-12-26, critical review C2/M9/M10/M11; Demoscope updated 2026-12-28)

Access date for source positions below: 2026-12-26, except the
Demoscope editor's confirmation of 2026-12-28. Full text:
`LICENSE`.

| Component | Terms | Attribution / changes |
|---|---|---|
| Project code | MIT | Copyright (c) 2026 Sobir Shukurov |
| Original documentation, site text, original compilations | CC BY 4.0 | Sobir Shukurov, EthnoAtlas UZ; indicate changes |
| NSC 2026 census final (stat.uz) | CC BY 4.0 (NSC's terms) | National Statistics Committee of the Republic of Uzbekistan + link www.stat.uz; shares/classes/F recomputed by EthnoAtlas UZ = indicated changes |
| egov 2021 estimate, dataset 2-001-1779 (owner per portal metadata: NSC) | CC BY-SA 4.0 as displayed | NSC as dataset owner via data.egov.uz + link; egov-derived and mixed adaptations offered CC BY-SA 4.0 for the egov portion; side-by-side collection does not relicense other datasets; recomputed shares/classes/F indicated |
| Demoscope-derived historical national + 1939 district tables | Open licence (editor's confirmation, 2026-12-28; no specific licence name stated); NOT CC BY; not relicensed by this project | Demoscope Weekly with links to source pages (+ RGAE fond 1562 op. 336 for 1939); republication welcome with source links; shares/F recomputed and indicated |
| Boundary geometry (`region_boundaries.json`) | Derivative database offered under ODbL 1.0 | © OpenStreetMap contributors + OSM copyright link; HDX COD-AB CC BY-IGO (OCHA); pdlpad/SOATO CC BY 4.0 (pdlpad as credited in source, not expanded in repo) |
| Aral outlines | Natural Earth, public domain | Natural Earth attribution on-page |
