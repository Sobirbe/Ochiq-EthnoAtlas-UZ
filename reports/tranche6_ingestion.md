# Tranche 6 — initial push and first ingestion (2026-12-26)

> **Licence update (2026-12-28):** Demoscope Weekly editor Kirill
> Vladimirovich Reshetnikov confirmed the tables are published
> under an open licence and republication is welcome with links
> to the source pages (no specific licence name stated). Any
> permission-pending wording below records the position at the
> time of writing and is superseded; see
> `reports/demoscope_permission_granted_2026-12-28.md`.

> **Status update (2026-12-26, critical review M22):** raw downloads
> and full derived observation CSVs remain gitignored/local; derived
> historical national and 1939 district tables have since been
> published on the owner's decision with attribution, Demoscope
> permission requested 2026-12-26, reply pending, not CC BY (see
> `DATA_SOURCES.md`).

## Push
46 UTF-8 files (301,775 B) pushed to `Sobirbe/Ochiq-EthnoAtlas-UZ` main,
commit `f9e58f582c8a679523ade95216961bab0f3dd3fc` (provider initial commit
`dbc39c2` preceded it; our README replaced the generated one). Raw downloads
and derived observation CSVs are gitignored pending redistribution terms.

## Correction to tranche 5
The Demoscope HTML captures `ussr_nac_26.html` / `sng_nac_39.html` are USSR
totals (selector default), not Uzbek SSR. Uzbek SSR tables acquired via the
selector parameters `ussr_nac_26.php?reg=6` and `sng_nac_39.php?reg=8`,
checksums in `data/metadata/download_manifest.csv`.

## Ingestion (`pipelines/ingest_first_tables.py`)
- **1926 Uzbek SSR**: 173 published categories; group sum 5,267,658 (USSR
  citizens) + 5,143 foreigners = 5,272,801 published total. Territory incl.
  Tajik ASSR, excl. Karakalpakstan — not modern Uzbekistan. Georgian
  sub-rows (а–г) excluded to avoid double counting; the "nationality not
  indicated or indicated imprecisely" sub-block (incl. Uighurs 31,941) is
  retained as published. Qurama and Kipchaks appear as separate categories.
- **1939 Uzbek SSR**: 94 categories summing exactly to 6,271,269.
- **1939 district workbook** (`ussr_nac_39_ra.xls`): one sheet `Ray+Ter`
  (4,577 × 207), 102 ethnic columns; 357 Uzbek SSR rows across Bukhara (85),
  Samarkand (56), Tashkent (54), Fergana (103), Khorezm (26) oblasts and
  Karakalpak ASSR (33). Oblast totals sum exactly to the republic total.
  District observation build waits on a historical district geography
  registry and disclosure review.
- **NSC 2026 preliminary, p.62**: ethnic composition by region, 15
  geographies × 7 named groups + Other; every row sums exactly to its
  published total (republic 39,047,321). Male/female repeat sections are
  excluded by page anchor, not merged.

## Validation
Registries extended from source labels only (+256 ethnicity rows, +2
historical geographies). Validators pass with zero errors/warnings on
173 (1926) + 94 (1939) + 120 (2026) observations. Unit tests 11/11.

## Redistribution terms
No explicit Demoscope reuse licence was found (© Demoscope Weekly,
ISSN 1726-2887; tables are archival census facts, cited with attribution in
the literature). NSC publication terms likewise unverified. Raw files and
derived CSVs therefore stay local (`data/raw/`, `data/interim/`, gitignored);
code, registries, manifest and reports are published. Publishing derived
tables needs either verified terms or Sobir's decision with attribution.
