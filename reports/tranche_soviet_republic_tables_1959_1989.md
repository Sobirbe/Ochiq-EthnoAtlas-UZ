# Soviet republic tables 1959–1989 — acquisition and ingestion

> **Licence update (2026-12-28):** Demoscope Weekly editor Kirill
> Vladimirovich Reshetnikov confirmed the tables are published
> under an open licence and republication is welcome with links
> to the source pages (no specific licence name stated). Any
> permission-pending wording below records the position at the
> time of writing and is superseded; see
> `reports/demoscope_permission_granted_2026-12-28.md`.

> **Status update (2026-12-26, critical review M22):** raw tables
> remain local/gitignored, but derived national tables from this
> acquisition are now published on the site on the owner's decision
> with Demoscope attribution, permission requested 2026-12-26, reply
> pending, not CC BY. "Held local pending terms" below is the
> position at acquisition, not the current one.

Date: 2026-12-26. Raw and derived tables held local only (gitignored)
pending Demoscope redistribution terms; code, registries, manifest and
this report are publishable. No push made (parent batches).

## Acquired (Demoscope Weekly, open pages + Excel)

| Census | Page | Excel | Group rows | Published total | Group sum |
|---|---|---|---|---|---|
| 1959 | sng_nac_59.php?reg=13 | sng_nac_59.xls | 84 + 35 «из них» subcomponents (+4 zero groups, +4 zero subcomponents in Excel) | 8,105,704 | exact, diff 0 |
| 1970 | sng_nac_70.php?reg=4 | sng_nac_70.xls | 122 (+1 zero in Excel) | 11,959,582 | exact, diff 0 |
| 1979 | sng_nac_79.php?reg=4 | sng_nac_79.xls | 125 | 15,389,307 | exact, diff 0 |
| 1989 | sng_nac_89.php?reg=4 | sng_nac_89.xls | 129 = full category list (+1 zero, Oroki, in Excel) | 19,810,077 | exact, diff 0 |

Base (USSR-total) pages also captured to identify the Uzbek SSR `reg`
codes from the selectors (1959 reg=13, not 4 — selector order differs).
12 files in `data/raw/demoscope/`, SHA-256 in
`data/metadata/download_manifest.csv`, access log updated. HTTPS gave
intermittent empty replies; retries succeeded; no approval card expired.

Archival sources as stated on the pages: 1959 RGAE f.1562 op.336
ed.1566a–1566d Table 3,4; 1970 ed.3998–4185 Table 7s; 1979
ed.6174–6238 Table 9s; 1989 Goskomstat working archive Table 9s.

## Cross-checks

- HTML vs Excel: every shared label/count agrees exactly for all four
  years (sandbox parsers `pipelines/parse_demoscope_sng.py`,
  `pipelines/parse_demoscope_sng_xls.py`).
- HTML pages omit zero-count categories that the Excel template lists
  as 0 (1959: Livs, Tofalars, Udins, Vietnamese + 4 Northern
  subcomponents; 1970: Kets; 1989: Oroki). Registered/observed as
  reported 0, sourced to the Excel file.
- 1959 aggregates (Komi+Komi-Permyaks, Dagestan peoples, Tatars+Crimean
  Tatars, Jews, Northern peoples) each equal the sum of their «из них»
  subcomponents exactly. Observations use aggregate rows only;
  subcomponents are registered with `parent_category`, never
  double-counted.
- Denominators are ethnic-table totals. They differ from
  present-population totals (1970 c.11.799m, 1979 c.15.391m, 1989
  19.905m); variants unresolved, flagged per observation.
- 1979 lists both «Лица других национальностей и не указавшие
  национальности» (1,415) and «Лица, не указавшие национальности» (47);
  both are included in the exact sum, so both are kept as published.

## Regional level

Not openly available on Demoscope for Uzbek SSR oblasts in these
censuses: the Excel files are one republics×nationalities sheet, and
the linked `rus_nac_*` regional pages cover Russia only. Republic level
only acquired; oblast ethnic tables would need another source
(published census volumes / archival Table 9s by oblast).

## Ingestion

- `pipelines/ingest_soviet_tables.py` (idempotent): ethnicity registry
  303 → 797 rows (1959: 126, 1970: 123, 1979: 125, 1989: 130; the ten
  pre-registered 1989 groups updated to full-table provenance),
  geography registry +4 (`uzb_ssr_1959/1970/1979/1989`), observations
  88+123+125+130 = 466 in `data/interim/observations_<year>_uzssr.csv`,
  validators zero issues, processed dataset rebuilt at 853 observations
  (local).
- `pipelines/build_harmonisation.py` extended: crosswalk 562 → 1,524
  rows — sequential pairs 1939→1959→1970→1979→1989, 1939→1989 direct
  (supersedes ten-group rows), each year →2026 published-7. Same-label
  = provisional continuity; candidate renames (e.g. авары→аварцы,
  айсоры→ассирийцы, иранцы→персы) marked
  `candidate_name_variant_unverified`; 1959 aggregate splits and
  residuals explicitly unresolved with empty target. Geography
  crosswalk +4 provisional rows.
- Census inventory + availability matrix statuses updated.
- Tests 28/28 (`tests/test_soviet_tables.py` added; observation checks
  skip when interim CSVs absent).

## Blockers / next

- Demoscope redistribution terms still unverified: raw/derived local.
- Oblast-level ethnic composition 1959–1989 not acquired (no open
  Demoscope table found).
- Ethnic-table vs present-population total gaps (esp. 1970, 1989)
  unresolved; do not splice denominators.
- Candidate renames and aggregate-split continuity need coding-rule
  verification before analytical use.
