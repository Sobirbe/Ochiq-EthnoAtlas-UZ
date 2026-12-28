# Validation report — acquired tables (Phase 4, 2026-12-26)

> **Licence update (2026-12-28):** Demoscope Weekly editor Kirill
> Vladimirovich Reshetnikov confirmed the tables are published
> under an open licence and republication is welcome with links
> to the source pages (no specific licence name stated). Any
> permission-pending wording below records the position at the
> time of writing and is superseded; see
> `reports/demoscope_permission_granted_2026-12-28.md`.

> **Status update (2026-12-26, critical review M22):** this report
> records the position at acquisition. Since then: NSC terms were
> verified as CC BY 4.0 and egov as CC BY-SA 4.0 (attribution/link);
> Demoscope-derived historical national and 1939 district tables were
> published on the owner's decision with attribution, permission
> requested 2026-12-26 and reply pending, not CC BY (see
> `DATA_SOURCES.md`, `LICENSE`). Raw downloads and the full processed
> dataset remain local/gitignored. Read "held local pending terms"
> below as historical, not current, for the published derived tables.

All raw/derived data held local pending redistribution terms (Demoscope and
NSC terms unverified). Provenance and SHA-256: `data/metadata/download_manifest.csv`.

## Correction: USSR vs Uzbek SSR captures
Tranche-5 Demoscope HTML captures `ussr_nac_26.html` / `sng_nac_39.html` are
**USSR totals** (selector default), not Uzbek SSR. They are retained in the
manifest as such and must not be used as Uzbekistan data. Uzbek SSR tables
were acquired with selector parameters `ussr_nac_26.php?reg=6` (1926) and
`sng_nac_39.php?reg=8` (1939). Any figure derived from the unparameterised
captures would be wrong by an order of magnitude; none was published.

## Table-by-table checks
- **1926 Uzbek SSR** (Demoscope reg=6): 173 published categories; category
  sum 5,267,658 = USSR citizens; +5,143 foreigners = published total
  5,272,801. Territory includes Tajik ASSR, excludes Karakalpakstan — not
  modern Uzbekistan. Georgian sub-rows (а–г) excluded to avoid double
  counting; "nationality not indicated or indicated imprecisely" sub-block
  retained as published. Qurama and Kipchaks are separate categories.
  Historical label «Казаки» (106,980) is **not** merged with Kazakhs.
- **1939 Uzbek SSR** (Demoscope reg=8): 94 categories sum exactly to
  published 6,271,269.
- **1939 district workbook** (`ussr_nac_39_ra.xls`, RGAE f.1562): sheet
  Ray+Ter 4,577×207, 102 ethnic columns; 357 Uzbek SSR rows, 6 oblasts
  (Bukhara 85, Samarkand 56, Tashkent 54, Fergana 103, Khorezm 26,
  Karakalpak ASSR 33); oblast totals sum exactly to 6,271,269. District
  observations not yet built; district publication requires disclosure and
  data-quality review.
- **NSC 2026 preliminary, p.62**: 15 geographies × 7 named groups + Other;
  every row sums exactly to its published total; republic 39,047,321.
  Preliminary results — distinguish from final; full ethnic group list not
  located (aholi.stat.uz xlsx contains agriculture tables only).
- **Validators**: 387 observations (173+94+120), zero errors/warnings.
  Unit tests 18/18 (validators + indicators).
- **Unresolved**: Geographical Society vols 54/58 complete PDFs (partial
  Wayback captures only); data.egov.uz dataset 2-001-1779 metadata; 2017
  district dataset; 1989 full table (only 10 groups via Fedorko 2020 —
  excluded from first analysis); NSC PDF page-count note (89 vs earlier 94).
