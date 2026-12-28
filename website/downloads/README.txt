EthnoAtlas UZ — published aggregates download bundle
====================================================

Contents
--------
published_aggregates.csv : tidy counts and shares (%) exactly as
    shown on the website. Every row carries dataset type, geography,
    group, measure, denominator, reference date, source, source link,
    licence, licence link and licence note.
../data/published_aggregates.json : the same aggregates plus
    diversity values, original source labels and provenance, as
    consumed by the site build.
historical_national.csv : derived national ethnic-composition
    tables for the 1926, 1939, 1959, 1970, 1979 and 1989 censuses
    (category lists as ingested, with stated exclusions; attribution header at the top
    of the file; source/attribution/licence-status columns on
    every row).
../data/historical_national.json : the same historical aggregates
    with per-census provenance, as consumed by the site build.
districts_1939.csv : derived 1939 census district/city table
    (141 whole districts and cities, oblast-selected nationalities
    plus residual; attribution header at the top of the file;
    source/attribution/licence-status columns on every row).
../data/districts_1939.json : the same 1939 district aggregates
    with provenance, as consumed by the site build.
source_registry.csv : one row per published dataset with version
    (0.7.0), provenance, licence, denominator and validation
    status. manifest.csv : every download file with byte size and
    SHA-256 checksum; verify a download with sha256sum and compare
    (docs/data_integrity.md in the repository).
The CSV files open directly in spreadsheet software (Excel,
LibreOffice Calc, Google Sheets); no separate spreadsheet-format
copies are published, so the CSV rows, licence columns and
attribution notes are the single canonical version.

Datasets and licences (attribution required — do not strip)
-----------------------------------------------------------
1. nsc2026 — National Statistics Committee of the Republic of
   Uzbekistan, Population Census 2026 final results, tables 2.1,
   2.3, 2.4 and 2.10 (seven named groups + other; national + 14
   territorial units; reference date 15 January 2026; total
   39,047,321). Licence: CC BY 4.0
   (https://creativecommons.org/licenses/by/4.0/). Reuse with
   attribution to the National Statistics Committee of the Republic
   of Uzbekistan and a link to www.stat.uz (https://www.stat.uz/).
2. egov2021 — data.egov.uz open data portal, dataset 2-001-1779,
   permanent population by ethnic composition (21 named groups +
   other; national + 14 territorial units; total 34,558,891). This
   is a 2021 ADMINISTRATIVE ESTIMATE, not a census; the reference
   date 1 January 2021 is inferred and is not printed in the source
   CSV. Licence: CC BY-SA 4.0
   (https://creativecommons.org/licenses/by-sa/4.0/). Reuse with
   attribution and a link to data.egov.uz (https://data.egov.uz/).
   SHARE-ALIKE: adaptations of egov-derived views or downloads must
   be shared under CC BY-SA 4.0.
3. historical_national and districts_1939 — Demoscope Weekly
   historical census archive (demoscope.ru), Uzbek SSR national
   ethnic-composition tables 1926, 1939, 1959, 1970, 1979, 1989
   and the 1939 district/city workbook ussr_nac_39_ra.xls;
   original census materials as
   cited per census (incl. Russian State Archive of the Economy,
   RGAE fond 1562, opis 336; 1989 Goskomstat working archive,
   Table 9s). NOT CC BY: attribution to Demoscope Weekly and the
   original materials, with links to the Demoscope Weekly source
   pages, is required. Open licence (editor's confirmation,
   28 December 2026): editor Kirill Vladimirovich Reshetnikov
   confirmed the tables are published under an open licence and
   republication is welcome with source links; no specific
   licence name was stated, so none is claimed here. Counts as
   published, original Russian labels preserved (incl. 1926
   «Казаки», period label for Kazakhs, not merged), shares
   recomputed on the published denominator.

Caveats (do not strip these when reusing)
-----------------------------------------
* An estimate is not a census. Differences between egov2021 and
  nsc2026 mix any real change with method, coverage, reference-date
  and classification differences; they are not a measured rate of
  change.
* A group absent from a dataset is "not separately published",
  never zero. In nsc2026 every group outside the seven named —
  including Tatars, Koreans and Ukrainians — is inside "other
  ethnic groups" (publication truncation, not disappearance). The
  2021 and 2026 residuals are defined differently and are not
  comparable.
* Historical national tables (1926-1989) are in
  historical_national.csv under the attribution/rights terms
  above - not CC BY. Territory and classification differ between
  censuses (1926 incl. Tajik ASSR, excl. Karakalpakstan; a total
  of 4,565,432 excl. Tajik ASSR appears in 1939 comparisons);
  denominators are ethnic-table totals (1970/1989 differ from
  present-population totals - do not splice). Regional historical
  tables are absent (none openly acquired for 1959-1989). The
  1939 district/city table is published table-only after
  disclosure review (leaf units only; subunits held; each oblast
  distributed only a few nationalities, the rest is in its
  residual; counts of 1-4 flagged, never altered; 1939 districts
  do not correspond to modern districts and no map is published).
  Modern district-level data are otherwise absent, pending
  release.
* Fractionalization values in the JSON are computed on as-published
  categories (173 in 1926 down to 8 in 2026) and are not
  comparable across datasets; the 2026 value is a truncation
  lower bound.

Citation
--------
EthnoAtlas UZ (independent research project; principal researcher
Sobir Shukurov), published aggregates bundle, accessed [date].
Figures must also be cited to their original source under its
licence/attribution terms, as named in the source and licence
columns of every row; historical figures to Demoscope Weekly
(demoscope.ru) and the original materials cited per census.
This project does not imply institutional endorsement.
