# Tranche 2 — data feasibility (Phase 3 start), 2026-12-26

Scope: census inventory + availability matrix; Demoscope 1939/1926 acquisition;
NSC 2026 census primary tables; data.egov.uz dataset 2-001-1779 metadata.
Integrity: census vs estimate kept distinct; unverified fields marked
"to verify" in the CSVs; no data fabricated; no paywall bypass attempted.

## Outputs
- `data/metadata/census_inventory.csv` — 15 rows (1897, 1920, 1926, 1937,
  1939, 1959, 1970, 1979, 1989, post-1991 estimates, 2017, 2020, 2021/egov,
  2025, 2026). Statuses: 3 Verified but not downloaded, 11 Identified but
  not verified, 1 Restricted access (1937).
- `data/metadata/data_availability_matrix.csv` — 17 dataset rows with spec
  §3.4 fields. Statuses: 4 Verified but not downloaded, 11 Identified but
  not verified, 1 Restricted access (1937 archival), 1 Not found (2026 full
  ethnic group list).
- `data/metadata/source_access_log.csv` — 9 access records with exact URLs.
- `data/raw/` — **empty: no files downloaded this tranche** (see blocker).

## Blocker — downloads need approval retry
The download exec (Demoscope Excel + 1926 page) hit a platform approval
timeout; per platform instruction it was not retried. Sobir/parent approval
is needed to retry. Verified by HEAD on 2026-12-26, ready to fetch:
- `https://www.demoscope.ru/weekly/ssp/ussr_nac_39_ra.xls` — 200,
  application/vnd.ms-excel, **3,726,336 bytes**, last-modified 2019-12-24.
  Uzbek SSR sheet/row coverage therefore **not yet inspected**; citing
  examples confirm district/city/large-village structure and RGAE fond 1562
  op. 336 provenance, with some oblasts tabulated for only several groups
  plus "other".
- `https://www.demoscope.ru/weekly/ssp/ussr_nac_26.php` — 200, CP1251 HTML.
  Republic-level 1926 table; regional (oblast) availability and the Uzbek
  SSR `reg` parameter still to confirm from page content.
- `https://www.demoscope.ru/weekly/ssp/sng_nac_39.php` — 200, CP1251.
On approval: download to `data/raw/` unaltered, SHA-256 into
`source_access_log.csv`, open the .xls and inventory Uzbek SSR coverage.

## 2026 census — primary source located and read, full list not published
Primary NSC publication found: *Preliminary Results of Population and
Agriculture Census Conducted in the Republic of Uzbekistan in 2026*
(Tashkent, 2026, 94 pp.), English PDF at
https://stat.uz/img/news/english_natija_merged-2_p42445.pdf
(read via browser fetch; file download/checksum pending same approval).
It contains, by 14 territorial units: ethnic composition (p. 62),
ethnicity × sex (pp. 63–70), main language of communication / mother
tongue (p. 71), urban/rural, age, place of birth, residence status.
**Only seven named groups + Other** in both ethnicity (Uzbek 34,901,261;
Tajik 1,276,941; Karakalpak 841,397; Kazakh 707,329; Russian 606,526;
Kyrgyz 219,091; Turkmen 194,757; Other 300,019; total 39,047,321 at
15 Jan 2026) and language (Uzbek 35,654,647; Karakalpak 910,462; Tajik
851,326; Russian 787,493; Kazakh 561,316; Turkmen 114,274; Kyrgyz 79,559;
Other 88,244). The PDF states data are preliminary and points to
https://aholi.stat.uz (Uzbek/Russian/English) — not yet inspected for
Excel tables. Final results presented 13 Nov 2026 carry the same headline
ethnic numbers in reporting; no full group list, and no district table,
was located. Staged publication runs to 1 Jul 2027 with district detail
planned — the full list is recorded **Not found** as of 2026-12-26, not
assumed unpublished forever. Ethnicity is self-identification without
documents; 97.3% enumerated, remainder supplemented from administrative
databases (NSC reporting) — keep distinct from pre-census administrative
estimates, whose 2010–2026 totals were recalculated after the census.

## data.egov.uz 2-001-1779 — metadata only partly resolved
Confirmed: title "Permanent population by national and / or ethnic group,
urban / rural place of residence", identifier 2-001-1779, URL
https://data.egov.uz/eng/data/6117a05996188a0f14ac917b?page=1 (HEAD 200,
88,823 bytes; browser text yields title + navigation only).
Inferred, **to verify on portal**: reference year 2021 (citing sources
label it 2021; Jews 9,865 in 2021 and Uzbeks 84.4% match official 2021
estimates); portal-wide formats JSON/CSV/XML/XLS/RDF and CC BY-SA 4.0
licence come from secondary sources, not the dataset passport.
Not resolved: geography level (district coverage must not be assumed),
full category list, dataset-specific formats, download link. Guessed
alternate-language path returned 404; the 2023-02-02 archived copy
returned 403 via browser fetch and was not circumvented. Next step:
live-browser inspection of the dataset page or the portal API passport
endpoint.

## Historical notes for the matrix
- 1897 has no nationality question — ethnicity is a mother-tongue proxy,
  with Sart/Kazakh/Kyrgyz terminology that must not be silently relabelled;
  Bukhara/Khiva protectorates are effectively missing.
- 1920 Turkestan coverage is Civil-War incomplete; tribal/generic
  self-names (e.g. Qurama) appear alongside nationality.
- 1926 Uzbek SSR totals differ by territory: 5,272,801 incl. Tajik ASSR,
  4,565,432 excl. it in 1939 comparisons, c. 4.45–4.66m in some literature.
  Every figure must carry its territorial definition.
- 1937 is Restricted access (suppressed; RGAE fond 1562) — not a usable
  open series point. 1939 district data exist openly (above) but carry
  falsification/undercount caveats and per-oblast group collapsing.
- 1959–1989 republic ethnic tables are documented via Demoscope citing
  literature; exact URLs, oblast/district ethnic availability, and
  present-vs-permanent variants (e.g. 1989: 19.905m vs 19.810m) are
  "to verify" in the matrix.
- 2017 district table (Fedorko zoning source) remains unrecovered;
  2020 (12 groups + other, national + regional) and 2025 (20 + other,
  national) NSC tables are so far secondary reproductions only — leads,
  not data, until primary tables are acquired. No ethnic SIAT dataset
  was located this tranche (SIAT population totals are recalculated
  series, not ethnic).

## Next executable steps (in order)
1. On Sobir's approval, download + checksum: Demoscope 1939 .xls, 1926
   and 1939 republic pages, NSC 2026 preliminary PDF; inspect Uzbek SSR
   coverage in the .xls; update log/matrix statuses to
   "Verified and downloaded".
2. Inspect aholi.stat.uz for 2026 Excel tables / fuller group list;
   monitor staged releases to 1 Jul 2027.
3. Live-browser or API inspection of data.egov.uz dataset passport.
4. Verify Demoscope URLs for 1897/1959/1970/1979/1989 and oblast/district
   ethnic availability per census.
