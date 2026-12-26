# Analytical note — Fedorko observation on 2026 census vs earlier administrative data (internal, 2026-12-26)

## Attributed expert observation

In his reply of 2026-12-26 (verbatim record:
`reports/correspondence/fedorko_reply_2026-12-26.md`), V. N. Fedorko
states that the published 2026 census figures differ substantially
from the Goskomstat current-accounting data previously at his
team's disposal, and that the sharp decrease in the number of
Tajiks looks especially strange to him, raising questions he does
not expect to be answered clearly. He recommends using only the
2026 census data now. This is recorded as an attributed expert
observation, not as a project finding; no cause is asserted here.

## Cross-check against project data (2021 estimate vs 2026 census)

Sources: data.egov.uz dataset 2-001-1779 (2021 administrative
estimate, reference date inferred 1 Jan 2021, denominator
34,558,891) and NSC Population Census 2026 final results
(reference date 15 Jan 2026, denominator 39,047,321), as published
on the site (`website/data/published_aggregates.json`). The two
are different measurement systems five years apart; differences
mix real change with method, coverage and classification, and are
not a measured rate of change.

Tajiks, national: 1,657,336 (4.80%) in the 2021 estimate →
1,276,941 (3.27%) in the 2026 census: count −380,395 (−23.0%)
while the total population denominator grew +13.0%; share
−1.53 pp. No other named group shows a national count decrease of
this size in the same comparison.

Tajiks by region (2021 estimate → 2026 census):

| Region | 2021 count (share) | 2026 count (share) | Count change | Share change |
|---|---|---|---|---|
| Republic of Karakalpakstan | 283 (0.01%) | 533 (0.02%) | +250 (+88.3%) | +0.01 pp |
| Andijan Region | 39,639 (1.24%) | 33,753 (0.96%) | −5,886 (−14.8%) | −0.29 pp |
| Bukhara Region | 60,898 (3.13%) | 14,461 (0.69%) | −46,437 (−76.3%) | −2.44 pp |
| Jizzakh Region | 33,051 (2.34%) | 27,801 (1.82%) | −5,250 (−15.9%) | −0.52 pp |
| Kashkadarya Region | 135,262 (4.06%) | 119,545 (3.24%) | −15,717 (−11.6%) | −0.82 pp |
| Navoi Region | 14,355 (1.42%) | 6,787 (0.57%) | −7,568 (−52.7%) | −0.84 pp |
| Namangan Region | 255,699 (8.92%) | 254,723 (8.09%) | −976 (−0.4%) | −0.83 pp |
| Samarkand Region | 280,447 (7.10%) | 112,916 (2.56%) | −167,531 (−59.7%) | −4.54 pp |
| Surkhandarya Region | 334,120 (12.46%) | 273,695 (9.17%) | −60,425 (−18.1%) | −3.29 pp |
| Syrdarya Region | 80,018 (9.29%) | 60,429 (6.33%) | −19,589 (−24.5%) | −2.96 pp |
| Tashkent Region | 164,519 (5.53%) | 139,898 (3.72%) | −24,621 (−15.0%) | −1.81 pp |
| Fergana Region | 223,516 (5.85%) | 210,203 (4.96%) | −13,313 (−6.0%) | −0.89 pp |
| Khorezm Region | 433 (0.02%) | 201 (0.01%) | −232 (−53.6%) | −0.01 pp |
| Tashkent city | 35,096 (1.30%) | 21,996 (0.68%) | −13,100 (−37.3%) | −0.62 pp |

The pattern is geographically concentrated: Samarkand and Bukhara
regions account for −213,968 of the −380,395 national count
difference, and their Tajik shares fall by 4.54 and 2.44 pp
respectively, while Namangan (the other large Tajik population)
is almost unchanged in count. A uniform demographic process
would not be expected to produce this regional concentration;
differences in how ethnicity was recorded in current accounting
versus census self-identification, and/or re-identification
between the two systems, are candidate explanations — stated here
only as hypotheses for manuscript discussion, with no causal claim
and no adjudication between the two sources. Both series remain
published on the site side by side, clearly labelled, exactly as
sourced.

## Implications

- Flag for the manuscript (Phase 11): discuss the
  administrative-estimate/census break for Tajiks (and the
  general Uzbek-share rise in all 14 regions) as a measurement
  discontinuity, citing Fedorko's observation with attribution.
- Do not splice 2021 estimate and 2026 census into a trend; site
  wording already enforces this.
- District-level pre-census data are closed (see DATA_SOURCES.md):
  no district test of this pattern is possible from open sources.
