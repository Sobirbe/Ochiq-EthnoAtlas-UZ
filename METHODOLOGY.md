# Methodology

Summary of the methods actually used on the published site and in the
repository. Full requirements: `reports/methodology_best_practices.md`
and `reports/privacy_and_disclosure_requirements.md`; source-by-source
detail and licence positions: `DATA_SOURCES.md`; licensing by
component: `LICENSE`.

## Observations and classifications

- Every observation carries its source, reference date, territory /
  boundary version, classification version, and verification,
  comparability and disclosure status. Census observations,
  administrative estimates, reconstructions and projections are
  distinct kinds of observation and are labelled as such wherever
  they appear (the 2021 data.egov.uz table is an administrative
  estimate with an inferred reference date, never a census).
- Ethnicity, mother tongue, language proficiency, citizenship,
  country of birth and migration status are separate dimensions,
  never used interchangeably.
- Historical categories are preserved in their original labels and
  classifications. Mergers/splits happen only via documented
  crosswalks; categories that cannot be matched reliably are marked
  non-comparable or unresolved, never silently merged, and
  non-comparable observations are not connected by trend lines.
  Aggregates published by a source are never split; a group absent
  from a published list is "not separately published" (inside the
  residual), never zero. Missing, suppressed, not-applicable and a
  genuine reported zero are distinct values throughout.
- Denominators are the published totals of the table in question,
  with territory stated (e.g. 1926 includes the Tajik ASSR and
  excludes Karakalpakstan; it is not modern Uzbekistan). Shares are
  recomputed from published counts and indicated as changes from
  the source material.

## No interpolation, no invented geography

- Missing ethnicity observations are never interpolated, estimated
  or carried forward; charts and the census-year stepper show only
  the published observation points, unconnected where measurement or
  territory breaks.
- District counts are never inferred from regional shares, and no
  synthetic ethnic maps are produced. Historical counts are not
  displayed on modern boundaries without a defensible
  transformation: the 1939 district/city table is published
  table-only because no verified 1939 boundary geometry exists in
  the project, and no district-to-modern-district equivalence is
  asserted. District-level publication requires a separate
  disclosure and data-quality review; there are no mahalla-level
  ethnicity maps.

## Diversity: fractionalization F

- Definition: **F = 1 − Σ sᵢ²**, where sᵢ is group i's share of the
  published total and the sum runs over all k categories in the
  published list, including the residual "other" category as
  published.
- Plain meaning: F is the probability that two residents drawn at
  random (with replacement) from the published composition belong
  to different published categories. F = 0 when one category holds
  everyone; F approaches 1 − 1/k as the k categories approach equal
  shares. F is a description of the published category list, not a
  measure of harmony, conflict, integration or economic
  performance.
- Comparability limits: F depends mechanically on k and on how the
  residual is defined. A truncated list (2026: seven named groups +
  other, k = 8) folds every unnamed group into one residual, which
  lowers F relative to a fuller list — the 2026 value is a lower
  bound on the full-list value and is **not comparable** with
  historical F computed over 88–173 categories. F values are
  therefore always shown with their k, and cross-census or
  estimate-vs-census F differences are arithmetic descriptions of
  differently-truncated lists, not measured changes in diversity.
  The same caution applies to any share difference between the 2021
  estimate and the 2026 census: it mixes demographic change with
  measurement and coverage differences and is never presented as a
  rate of change.

## Analysis page indices

- Regional diversity (Analysis page): F as above, Shannon
  H = −Σ sᵢ ln sᵢ, and effective number of groups exp(H), computed
  per region on as-published categories, each dataset separately
  (2026 k = 8 truncation lower bound; 2021 k = 22); never compared
  across datasets.
- Location quotient LQ = regional share / national share for the
  same group and dataset (2026 published; full group × region
  table as CSV). LQ > 1 means over-representation relative to the
  national share; it is not a measure of segregation by itself.
- Sex ratio (women per 100 men) and urban share by group come
  directly from NSC 2026 tables 2.3/2.4 national cuts as ingested.

## Maps and choropleth classes

- The territorial map and community mini-maps use candidate research
  boundaries for the 14 modern territorial units (see
  `DATA_SOURCES.md` for provenance and the ODbL offer); they show
  only the two published regional datasets (2021 estimate, 2026
  census). Historical figures are never mapped on modern
  boundaries. No colour is assigned to any ethnic group: a
  single-hue sequential scale encodes value only, and the 2021
  estimate is additionally hatched so dataset identity never depends
  on colour alone.
- Two classification modes (external review, 2026-12-26).
  **Adaptive** (default, for exploring one group): Fisher–Jenks
  optimal 5-class breaks for that selection (log scale for
  counts); the map states that colours are
  not comparable across groups or datasets in this mode.
  **Fixed** (for comparison): round thresholds shared by every
  selection — share classes break at **0.5% / 2% / 10% / 50%** and
  count classes at **1,000 / 10,000 / 100,000 / 1,000,000** — so
  the same shade means the same range for every group and dataset.
  Neither mode uses per-selection quantiles. Legend intervals are
  non-overlapping with class counts; a selection may leave some
  fixed classes empty — that is information, not a defect.
- Regional shares use each region's own population as denominator;
  map captions state this and give the national total as context,
  never as the denominator.
- Community mini-maps are titled by what they show: the group's
  **share of each region's population** (within-region share), not
  where the group's members live (the distribution of the group
  across regions is a different quantity and is given in the
  accompanying table where published).

## Validation

- Published tables reconcile exactly: category counts sum to the
  published total at every level shown (national, regional,
  oblast/district for 1939), extraction aborts on any mismatch, and
  the site checker re-verifies sums, shares, flags, attribution and
  cross-language value identity, including a headless-JavaScript
  smoke test of the map controls in each language. Generated code
  or text alone is not treated as completion; see
  `PROJECT_PROGRESS.md` for phase status and limitations.
