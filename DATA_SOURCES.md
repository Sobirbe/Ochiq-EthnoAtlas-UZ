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

### 4. 2017 district-level dataset (Fedorko et al.) — Identified but not verified
- The 2018/2020 ethnogeographical studies used current statistical accounting of ethnic composition by rural districts and cities of regional/republican subordination (33 ethnic-environment types). The underlying official table (reported as of 1 Jan 2017) has not been located yet; original dataset identifier unknown.
- Leads: article footnotes/references in Geographical Society vol. 54 (2018) and vol. 58 (2020) — PDFs could not be downloaded in this tranche (fetch failed); CyberLeninka full text of the 2020 article; author contact (V. N. Fedorko) as a lawful request route; archived open-data portal versions.
- Do not reconstruct district counts from the zoning map.

## Source archive
`sources/` is currently empty: Geographical Society vol. 54/58 PDF downloads failed in this tranche (network/fetch error, not a paywall). Retry next tranche and record SHA-256 in `sources/source_checksums.csv`.

## Tranche 2 (2026-12-26)
- Census inventory (15 rows) and availability matrix (17 rows): `data/metadata/census_inventory.csv`, `data/metadata/data_availability_matrix.csv`; access log `data/metadata/source_access_log.csv`; summary `reports/tranche2_data_feasibility.md`.
- Demoscope 1939 district Excel verified live (3,726,336 bytes) but **not downloaded** — download approval timed out; retry needs Sobir present. Same for NSC 2026 preliminary-results PDF (94 pp., stat.uz): ethnic by 14 regions p.62, ethnicity×sex pp.63–70, language by region p.71; only 7 named groups + Other (300,019); full group list **Not found**; check aholi.stat.uz for Excel.
- data.egov.uz 2-001-1779 partly resolved: reference year 2021 inferred from citing sources; geography/categories/download link unresolved (portal text = navigation only).
- Geographical Society vol.54/58: origin unreachable from this egress; truncated Wayback captures (5 MiB each of 8.68 MB / 30.05 MB) archived in `sources/` with checksums; B = pp.42–54, D = pp.73–81, both verified. 2017 dataset: article cites Goskomstat materials as of 1.01.2017 + data.gov.uz, **no identifier/table number**. Author contact published: viktor-f-89@mail.ru. Full detail `reports/tranche2_geosoc.md`.
