# 1939 district/city table — disclosure and data-quality review

Date: 2026-12-26. Reviewer: EthnoAtlas UZ (Muse, for Sobir Shukurov).
Approved by Sobir 2026-12-26: "Do the 1939 district disclosure review
and publish if it passes."

## Decision

**Publish, with scope limits.** Publish the 141 leaf units (116 whole
districts + 25 whole cities) with the oblast-selected nationalities
plus the partial-distribution residual, exactly as published, small
counts flagged (†) but not suppressed or altered. Do **not** publish
the 210 subunits (district centres, other villages, intra-city
districts), do **not** publish the 52 extra named cells that overlap
the residual, and do **not** draw any map: no verified 1939 boundary
geometry exists in the project, and historical counts are never drawn
on modern boundaries.

## Criteria (stated before applying them)

1. **Identifiability.** No cell, alone or combined with the other
   published tables on this site, may identify an individual or
   household. District aggregates from a census taken 87 years ago,
   with ethnicity as the only attribute and no age/sex/household
   cross-tabulation, are the test case.
2. **Proportionality / spec compliance.** Sobir's specification:
   aggregated legally accessible statistics only, disclosure controls
   respected, extra suppression *where there is risk*, no
   identification of individuals, missing never shown as zero,
   district publication only after this separate review.
3. **Data quality.** Exact reconciliation district → oblast →
   republic; residual definition understood; no double counting;
   names matched to the geography registry with unmatched names
   listed, never invented; blanks distinguished from zeros.
4. **No misleading geography.** No modern-boundary mapping or
   district-to-modern-district equivalence without verified boundary
   work.

## Source

Demoscope Weekly historical census archive, Excel workbook
`ussr_nac_39_ra.xls` ("National composition of districts, cities and
large villages of USSR union republics"), original materials RGAE
fond 1562, opis 336 as cited by Demoscope. Local copy SHA-256
`b255f810c1ef6dfd876bfd81d6edcb42e8ee703d8da0740248c2759bd8faf892`
(3,726,336 bytes, download manifest). Rights position is the same as
the historical national series already published: no documented
reuse terms found, permission requested from the editors
2026-12-26, reply pending, permission not claimed, published on the
project owner's decision with full attribution, not under the site's
CC BY claim. The source workbook is itself publicly downloadable
from demoscope.ru, which matters for proportionality below: this
site republishes a subset (Uzbek SSR leaf units, selected columns)
of an already-public aggregate table.

## Structure found (independently re-verified 2026-12-26)

357 Uzbek SSR rows = 6 oblast totals + 141 leaf units (116 whole
districts, 25 whole cities) + 210 subunits. Workbook ethnic columns:
102. Per oblast only 6–10 nationalities are distributed, plus the
residual column "Прочие (для областей, где население распределено
ТОЛЬКО по НЕСКОЛЬКИМ национальностям)" (others, for oblasts where
the population is distributed by only a few nationalities):

| Oblast (1939) | Leaf units | Total | Distributed nationalities |
|---|---|---|---|
| Бухарская (Bukhara) | 34 | 1,240,485 | Russians, Ukrainians, Uzbeks, Turkmens, Tajiks, Kazakhs, Tatars, Jews, Arabs + residual |
| Самаркандская (Samarkand) | 22 | 1,021,656 | Russians, Ukrainians, Uzbeks, Tajiks, Kazakhs, Kyrgyz, Tatars, Jews, Iranians, Koreans + residual |
| Ташкентская (Tashkent) | 18 | 1,241,975 | Russians, Ukrainians, Armenians, Uzbeks, Tajiks, Kazakhs, Tatars, Germans, Jews, Koreans + residual |
| Ферганская (Fergana) | 40 | 1,953,023 | Russians, Ukrainians, Uzbeks, Tajiks, Kyrgyz, Tatars, Karakalpaks, Uyghurs, Koreans + residual |
| Хорезмская (Khorezm) | 11 | 344,428 | Russians, Uzbeks, Turkmens, Kazakhs, Tatars, Koreans + residual |
| Каракалпакская АССР (Karakalpak ASSR) | 16 | 469,702 | Russians, Uzbeks, Turkmens, Kazakhs, Tatars, Karakalpaks, Koreans + residual |

Union of distributed nationalities: 16 (Russians, Ukrainians,
Uzbeks, Turkmens, Tajiks, Kazakhs, Tatars, Jews, Arabs, Kyrgyz,
Iranians, Koreans, Armenians, Germans, Karakalpaks, Uyghurs).

## Data-quality audit

- **Exact sums.** Leaf units sum exactly to each oblast total
  (difference 0 in all six); oblast totals sum exactly to the
  republic total 6,271,269, matching the published 1939 national
  table. Selected nationalities + residual sum exactly to every one
  of the 141 leaf totals and to every oblast total; no blanks in
  selected leaf cells.
- **Residual.** The residual is defined by the workbook itself as
  everyone not in the oblast's distributed list. It therefore
  differs in composition between oblasts and is never comparable
  across oblasts as a group. A group not distributed in an oblast
  (e.g. Ukrainians in Khorezm) is inside that oblast's residual —
  not zero, and shown as "not distributed in this oblast", never 0.
- **Extra named detail (held).** 52 leaf cells name a nationality
  outside the oblast's distributed list; they overlap the residual
  (summing all 102 columns exceeds the row total in 64 of 357
  rows). Publishing them alongside selected + residual would double
  count and invite misreading, so they stay internal/unresolved, as
  decided in tranche 8 (`data/metadata/disclosure_review_1939_district.csv`).
- **Republic reconciliation.** For nationalities distributed in all
  six oblasts (Russians 727,331; Uzbeks 4,081,096; Tatars 147,157)
  leaf sums equal the national table exactly. For the rest, leaf
  sums over the oblasts where distributed are below the national
  figure by exactly the amount sitting in other oblasts' residuals
  (e.g. Ukrainians 66,502 of 70,577; Karakalpaks 179,894 of
  181,420) — consistent, no contradiction.
- **Names.** All 357 rows match
  `data/metadata/historical_geography_registry_1939.csv` in sequence
  (114 labels differ only by trailing spaces in the workbook). No
  unmatched names; no names invented. Original Russian labels are
  preserved; transliterations are added only as search aids.
- **Duplicates.** No duplicate leaf names within an oblast.
- **Missing vs zero.** Blank = not distributed for that
  oblast/row (workbook header note: yellow = not distributed in all
  territories of the oblast), never zero. Reported zeros in
  distributed cells: 22, shown as 0.

## Cell-size audit (leaf units, selected + residual: 1,385 cells)

| Cell size | Cells |
|---|---|
| 0 (reported) | 22 |
| 1–4 | 64 |
| 5–9 | 37 |
| 10–49 | 129 |
| 50–99 | 85 |
| ≥100 | 1,048 |

Small cells (1–4) by group: Koreans 15, Turkmens 12, Karakalpaks 11,
Arabs 8, Kyrgyz 8, Iranians 5, Uyghurs 4, Armenians 1. Leaf-unit
totals: minimum 8,470 (г. Чимбай), median 39,957, maximum 584,955
(Ташкент). No leaf unit is a small place; the smallest denominator
is a town of eight and a half thousand.

Subunits, for contrast: 2,094 selected + residual cells, 156 of
size 1–4, including district centres and village groupings. They
remain unpublished — finest approved geography is the leaf
district/city, per tranche 8 and this review.

## Identifiability assessment

- The census was taken on 17 January 1939, 87 years ago. Anyone
  enumerated is now at least 87; the overwhelming majority are
  deceased. This is the standard reason historical census
  aggregates of this age are ordinarily publishable.
- Geography is whole districts/cities (minimum population 8,470),
  not mahallas, villages, households or addresses. The only
  attribute is ethnic category as published; there is no age, sex,
  occupation or household cross-tabulation at this level on the
  site, so no combination of published tables isolates a person.
- A cell of 1–4 in a district of tens of thousands says that a
  handful of people of that category were enumerated somewhere in
  that district in 1939. Without further attributes it identifies
  nobody, and the same figure is already in the publicly
  downloadable source workbook.
- Suppression of cells <5 was considered and rejected as
  disproportionate and ineffective: (a) risk is negligible for the
  reasons above; (b) suppressed values would be exactly derivable
  from district total − other cells − residual unless the residual
  and totals were also suppressed, destroying the table's
  reconciliation; (c) the source table is public, so suppression
  here would protect nothing while making the site's copy
  irreconcilable. Instead, counts of 1–4 are flagged († in HTML,
  `flag_small_count` in CSV) so readers treat them as the tiny,
  possibly enumeration-sensitive figures they are — flag, never
  alter, consistent with the project validators.
- Residual risk accepted and recorded: ethnic composition of a
  named historical district is published. That is the project's
  purpose, done with neutral terminology, no characterisation of
  any community, and territory/classification caveats attached.

## Geography / mapping

No verified 1939 boundary geometry exists in the project (checked
2026-12-26: boundary assets cover modern units only; the 1939
registry records labels/structure with modern mapping unresolved,
many-to-many for Bukhara/Samarkand/Tashkent/Fergana oblasts). The
publication is therefore **table only**, stated plainly on the page.
1939 districts are not drawn on modern boundaries and no
district-to-modern-district equivalence is asserted.

## Publication specification (as implemented)

- Page `/districts-1939/` + Uzbek/Russian/Karakalpak mirrors;
  oblast filter + district search (original Russian label and
  transliteration variants); per-oblast tables: district/city
  (original label), type, total, each distributed nationality and
  the residual as count (share %); oblast subtotal row; republic
  total 6,271,269.
- Download `downloads/districts_1939.csv` with attribution header,
  source/attribution/licence-status columns, `flag_small_count`
  for counts 1–4, and explicit `not_distributed` rows are **not**
  fabricated: only distributed cells are rows, with the oblast's
  distributed list documented in the header/README.
- Attribution: Demoscope Weekly + RGAE fond 1562, opis 336; same
  rights carve-out and permission-pending status as the historical
  national series; About reference updated.
- Checker enforces: exact sums in JSON/CSV/page data, 141 units,
  no subunit labels, small-count flags present and correct,
  four-language counterparts, coverage wording current.
