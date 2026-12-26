# Statistical methodology — EthnoAtlas UZ (Phase 8 prep, 2026-12-26)

Definitions only. **No results**: no dataset has been downloaded yet, so
nothing here is computed. Indicators are calculated only where acquired data
support them, per spec §8. Notation: for geography *g*, census/estimate *t*,
group *i*: count n(g,i,t), total N(g,t) = Σᵢ n(g,i,t), share p(g,i,t) =
n(g,i,t)/N(g,t). Every indicator inherits the observation's measurement type
(census/estimate), boundary version, classification version and comparability
status; indicators across non-comparable observations are not computed.

## 1. Population indicators
- Absolute population n; share p (report as % with denominator stated).
- Absolute change Δn = n(t2) − n(t1); percentage change 100·Δn/n(t1);
  percentage-point share change 100·(p(t2) − p(t1)). Always report count and
  share change together — a group can grow while its share falls.
- Annualized intercensal growth r = (n(t2)/n(t1))^(1/(t2−t1)) − 1, with exact
  reference dates, not calendar-year differences. Descriptive only; it
  allocates no cause (migration/fertility/mortality/reclassification).
- Urban/rural shares within group and within geography, kept distinct.
- Distribution of a group across regions: n(g,i,t)/n(nation,i,t) — never
  confused with the group's share inside the region p(g,i,t). Both are
  reported, labelled.

## 2. Diversity indicators (per geography × time, comparable classifications only)
- Fractionalization (ethnic diversity index): F = 1 − Σᵢ pᵢ². Probability two
  randomly drawn residents belong to different groups. Range [0, 1−1/k].
- Herfindahl–Hirschman concentration: H = Σᵢ pᵢ² = 1 − F. Report one of F/H
  as headline, the other in downloads, to avoid double-counting the same
  quantity as two findings. (Ekkel's 1976 ethnic-mosaic index in the Soviet
  canon is a related concentration measure; if computed for comparability
  with Fedorko-school work, its exact formula must be taken from the source,
  not assumed.)
- Shannon entropy: S = −Σᵢ pᵢ ln pᵢ (nats); normalized S/ln k where k = number
  of categories in that classification version. Normalization makes values
  sensitive to k — always state k and the classification version.
- Effective number of groups: exp(S) (Shannon) and 1/H (inverse Simpson).
  Interpret as "equally sized groups equivalent", nothing more.
- Limitations, stated wherever shown: indices depend on category granularity
  (splitting "Other" raises diversity mechanically), on residual contents,
  and on boundary scale (modifiable areal unit problem — district diversity
  ≠ regional diversity). They measure compositional heterogeneity only:
  **not social harmony, conflict, integration or economic performance.**

## 3. Geographical indicators
- Location quotient: LQ(g,i,t) = p(g,i,t)/p(nation,i,t). LQ > 1 = group
  over-represented in g relative to nation. Unstable for tiny counts — flag
  where n(g,i,t) is small; never rank districts by LQ without counts.
- Geographical concentration of a group: H_geo(i,t) = Σ_g (n(g,i,t)/
  n(nation,i,t))², with effective number of regions 1/H_geo.
- Change in concentration ΔH_geo between comparable censuses, decomposed
  narratively only where boundary/classification effects can be excluded.

## 4. Ethnicity and language
- Ethnic counts, mother-tongue counts and proficiency are separate dimensions
  (spec §5.2). Aggregate differences (e.g. Uzbek mother tongue 91.3% vs
  ethnic Uzbeks 89.4% in published 2026 headlines) do **not** identify
  individual language choice (ecological fallacy). Individual-level
  statements require actual ethnicity × language cross-tabulations (1989
  Table 9s; 2026 if released).

## 5. Historical change attribution
Migration, natural increase, boundary change and classification change are
investigated only with supporting evidence per component. Unexplained
residual change is reported as unexplained. No assimilation/migration claim
from count change alone (spec §8.5). Territory-constant and
classification-constant variants are computed before any substantive
interpretation (e.g. 1926 incl./excl. Tajik ASSR; Karakalpakstan in/out).

## 6. Sensitivity plan
Recompute headline indicators under: (a) classification level (named groups
only vs full list vs residual split where documented); (b) unknown/other
included vs excluded from denominator; (c) boundary version (as-published vs
harmonised); (d) population definition (present vs permanent where both
exist, e.g. 1989 19.905m vs 19.810m variants); (e) rounded published counts
(Fedorko tables in thousands) vs exact counts; (f) missing observations
excluded — never interpolated. Report the range, not a single preferred
number, where variants disagree materially.

## 7. Presentation rules
Counts with shares; denominators and reference dates on every table/chart;
census and estimate series visually and verbally separated; non-comparable
points not joined by trend lines; small counts flagged; residual contents
documented; uncertainty and missingness stated (spec §4).
