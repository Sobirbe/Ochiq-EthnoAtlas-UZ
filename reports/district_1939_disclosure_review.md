# 1939 district/city table — disclosure and data-quality review

> **Licence update (2026-12-28):** Demoscope Weekly editor Kirill
> Vladimirovich Reshetnikov confirmed the tables are published
> under an open licence and republication is welcome with links
> to the source pages (no specific licence name stated). Any
> permission-pending wording below records the position at the
> time of writing and is superseded; see
> `reports/demoscope_permission_granted_2026-12-28.md`.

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
   aggregated statistics only, disclosure controls respected, extra
   suppression *where there is risk*, no
   identification of individuals, missing never shown as zero,
   district publication only after this separate review. (Rights
   position is separate from disclosure: Demoscope reuse terms are
   undocumented, permission requested 2026-12-26, reply pending;
   publication rests on the owner's decision with attribution, not
   on documented legal accessibility — see Source below and
   `RESEARCH_ETHICS.md`.)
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
(Ташкент). Note (M25): the large denominators do **not** by
themselves make a 1–4 cell non-identifying — identifiability of a
small cell turns on the cell size and the attributes published with
it, not on how large the surrounding district is. Denominator size
is relevant only to geography granularity (whole district/city, not
a village or mahalla); the identifiability argument below rests on
age of the census and absence of cross-tabulated attributes, not on
the minimum denominator.

Subunits, for contrast: 2,094 selected + residual cells, 156 of
size 1–4, including district centres and village groupings. They
remain unpublished **on this site** — finest approved geography is
the leaf district/city, per tranche 8 and this review. Honest
framing (critical review M25): the subunits are already in the
publicly downloadable source workbook, so holding them here is a
clarity/scope decision (avoiding a finer geography than the project
has reviewed and can present responsibly), **not** an effective
disclosure control — anyone can read them in the source. The same
applies to the 52 held residual-overlapping cells: held to prevent
double counting and misreading, not because holding them conceals
them.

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
- **Searchable-republication amplification, weighed (M25).** The
  source workbook is public, but this site makes the Uzbek SSR
  subset far more findable: indexed HTML in four languages,
  district search, and a downloadable CSV. That amplification is a
  real change in exposure even though no new numbers are created,
  and "already public" alone does not settle proportionality. It is
  accepted here because the data are 87-year-old whole-district
  aggregates with a single attribute, the amplification serves the
  project's stated scholarly purpose with caveats attached, and
  the alternative (citing a public source while hiding its subset)
  would reduce verifiability without reducing the source's
  availability. Recorded as a judgement, not a proof.
- **Sensitivity, not only identifiability (M25).** Some small cells
  sit in historically sensitive contexts — most sharply Koreans
  (15 of the 64 cells of size 1–4), enumerated in January 1939,
  roughly fifteen months after the 1937 deportation of Koreans to
  Central Asia; a count of 1–4 in a named district can read as a
  trace of deported families even where no individual is
  identifiable. Similar care applies to other groups subject to
  later deportation or repression. Mitigation is presentational,
  not numerical: neutral terminology, no ranking or highlighting
  of small cells, historical context in the page text, and no
  characterisation of any community. The numbers themselves are
  published unaltered, as in the source.
- **The † flag draws the eye (M25).** Flagging counts of 1–4
  necessarily directs attention to exactly the smallest, most
  sensitive cells. That cost is accepted because the alternative —
  silent publication — invites readers to treat enumeration-noise
  counts as precise, and suppression would be exactly derivable
  (above) while breaking reconciliation. The flag is kept visually
  quiet (a dagger and a footnote, no colour or sorting by cell
  size) so it cautions without spotlighting.
- Residual risk accepted and recorded: ethnic composition of a
  named historical district is published, in searchable form. That
  is the project's purpose, done with neutral terminology, no
  characterisation of any community, and territory/classification
  caveats attached. **Decision unchanged** after the M25 addenda
  above: publish leaf units with scope limits.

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
