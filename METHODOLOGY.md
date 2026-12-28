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
- Display rounding (owner instruction 2026-12-28): displayed
  shares and percentages are rounded to one decimal place in
  tables, charts, labels, axes and tooltips (percentage-point
  differences likewise); a nonzero share below 0.05% is shown as
  <0.1% and 0.0% means a true zero. Counts are unchanged;
  downloadable data and methodology/validation formulas keep
  full precision.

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

## 1939 district/city display names

- The source label is preserved verbatim (`name_source_ru`, also
  `name_ru`) and shown as the second name column; display names
  never overwrite it. Rules are implemented in
  `website/scripts/district_names_1939.py` and applied identically
  by the extractor, the site build, the CSV and the search index.
- `г.` prefix -> type city; trailing `(рц в г. X)` -> district
  centre field (prepositional form as published), `(б.Y)` ->
  former-name field. District adjectives lose `-ский`; every
  language displays the resulting place stem with the type in its
  own column, so a city and its same-stem district share a display
  name and are told apart by type and source spelling.
- English is a clean transliteration of the stem (дж -> j, never
  dzh; кх -> kh; ж -> zh, х -> kh, ш -> sh, ч -> ch); Uzbek is the
  same stem in the latest Latin orthography (ş/ç; дж/ж -> j,
  х -> x), introducing q/ğ/ö only in attested modern forms
  (Kattaqörğon, Jizzax, Qarşi, Şahrisabz, Termiz, Qöqon, Buxoro,
  Samarqand, Toşkent, Farğona, Andijon, Çust, Urganç, Xiva,
  Namangan, Nukus) where the stem identity is unambiguous.
  Russian display is the stem, with four noun restorations
  (Бухар -> Бухара, Каршин -> Карши, Хивин -> Хива,
  Ферган -> Фергана). Karakalpak reuses the English form except
  four forms already attested in the site's Karakalpak
  dictionary; Karakalpak names are never invented.
- Where the adjective stem is not the place name itself
  (inserted -ин-, e.g. Камашинский, Ак-Дарьинский), the display
  name is flagged `name_display_uncertain` (17 of 141 units,
  shown with ‡) instead of being corrected into a guessed modern
  equivalent. No display name asserts that a 1939 district equals
  a modern district.

## Home-page historical visual and History narrative

- The home-page small multiples (seven groups named in 2026,
  1926-2026) show discrete markers only: no connectors across the
  1926 territory break (ring), the 2021 administrative estimate
  (hollow square) or the 2026 publication truncation (double
  ring), and no interpolation between observations. Values are
  generated from `historical_national.json` and the published
  2021/2026 aggregates; the downloadable CSV is the Trends
  seven-groups file. Full citations live once in About.
- The History narrative separates descriptive observations in the
  published record from explanations documented in literature
  already verified in this repository (`literature/`), with full
  references in About (#history-references) and short labels in
  place. Where that verified evidence is thin (migration flows by
  ethnic group; deportations beyond the documented 1937 Korean
  deportation note), the page says so instead of supplying a
  figure or narrative from unverified sources.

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
- Phase 2.7 workspace (Analysis page). All indices are computed
  from unrounded published counts, each dataset separately, on
  as-published categories with k stated: HHI = Σ sᵢ² = 1 − F;
  CR1/CR3/CR5 = combined share of the 1/3/5 largest published
  categories (nationally and per region); interactive regional
  rankings (F/H/exp(H)/HHI/CR1/CR3/CR5) recompute in the browser
  from embedded unrounded counts. Mandatory validation, 2026
  census eight published categories, denominator 39,047,321:
  F = 0.198868, H = 0.525154, exp(H) = 1.690719,
  HHI = 0.801132 (checker-asserted in Python and in the JS smoke
  test, all four languages).
- Region × community matrices show exact values as cell text:
  within-region shares (sequential shading) and location
  quotients (diverging shading centred near 1), 2026 main and
  2021 in a collapsed section; no colour is assigned to any
  group. The static 2026 fractionalisation choropleth uses the
  fixed F breaks 0.10/0.20/0.30/0.45 on candidate research
  boundaries and links to the interactive map mode.
- Group concentration: CR1/CR3/CR5 across the 14 territorial
  units (share of the group in its 1/3/5 largest regions), peak
  location quotient, and the dissimilarity index
  D = ½ Σ |g_r/G − (P_r − g_r)/(P − G)| comparing the group's
  distribution with everyone else's. D is a distributional
  measure across 14 large regions — the share of the group that
  would have to move between regions for the two distributions
  to match — **not** neighbourhood segregation, which these
  aggregates cannot measure. Concentration curves (2026 seven
  named groups) rank regions by location quotient descending and
  plot cumulative group share against cumulative national
  population share; the diagonal is proportional distribution;
  the residual is excluded because it is an aggregate, not a
  community. Urban/rural 100% stacked bars and women-per-100-men
  charts are national only (tables 2.4/2.3); no regional split
  exists in the sources.
- Historical-observation indices: F and H at each published
  national observation (1926–1989 censuses on as-published lists
  of 88–173 categories, 2021 estimate k = 22 marked as an
  estimate, 2026 census k = 8) with k printed under every point,
  dashed guide lines only, no interpolation. Rows are not
  comparable with each other; the 2026 value is a truncation
  lower bound. Every visual carries a plain interpretation,
  formula, one source line with denominator and year,
  limitations ("How to read this"), and a CSV download.

- Analysis tab workspace (3.0 P7) replaces the long Analysis
  page: eight server-rendered panels (Overview / Diversity /
  Concentration / Composition / Similarity / Urbanisation /
  Gender / Historical), one shown at a time with JavaScript and
  the tab in the URL hash (legacy `#matrix` / `#urban-rural`
  map to Composition / Urbanisation); without JavaScript all
  panels render and the tab links are anchors. Each panel
  opens with a generated plain-language main finding; method
  and formula are expandable; citations stay once in About
  with one compact source label per visual.
- Simpson diversity 1 − Σ sᵢ² is fractionalization F itself —
  an identity, shown under both names for findability and
  never counted as independent evidence; its complement
  Σ sᵢ² is HHI. The Simpson column/CSV field therefore repeats
  F exactly (checker-asserted).
- Regional composition similarity = 1 − ½Σ|pᵢ − qᵢ| over the
  as-published categories (residual as one category, each
  unit's own population as denominator; 1 = identical shares),
  with Jensen–Shannon divergence
  ½KL(p‖m) + ½KL(q‖m), m = (p + q)/2, in nats (0 to ln 2).
  Similarity matrix, most/least similar pairs and
  region-vs-national values are 2026 (k = 8: similarity an
  upper bound, divergence a lower bound under truncation);
  2021 pairs (k = 22) are shown separately and never compared
  directly with 2026.
- Percentage-point (pp) change is the arithmetic difference
  of two shares, shown only 1989 → 2026 for groups named in
  both censuses, each share on its own denominator, with
  territory/classification breaks stated. No 2021 → 2026 pp
  change and no 2021-vs-2026 diversity comparison: estimate
  and census are not comparable as change.

## Community profiles and historical explorer (2.8/2.9)

- Each of the 22 profiles leads with the **latest separately
  published** population with its dataset, year and source:
  groups named in the 2026 census show 2026; groups published
  only in the 2021 estimate (e.g. Koreans 174,210) show 2021 and
  state they sit inside the 2026 residual — never zero, never a
  fabricated 2026 figure. Names and labels are documented only
  as published (display name, 2021/2026 source labels, historical
  original labels by census); unmatched categories are never
  silently merged (e.g. Lyuli vs «цыгане»; Azerbaijani 1926
  «тюрки» not merged). Concentration (CR/LQ/D), leading regions
  by count and by within-region share, sex/urban/mother-tongue
  where published (mother tongue is not ethnicity; absent cuts
  are stated as not published, never estimated), classification
  notes, references and a per-community CSV complete each
  profile. The residual profile states throughout that it is an
  aggregate, not a community.
- Historical explorer (`/explorer/`): observations 1897
  (documented gap — no verified local data; the 1897 census had
  no nationality question, mother tongue was the proxy and is
  kept separate), 1926, 1939, 1959, 1970, 1979, 1989, 2021
  (administrative estimate) and 2026. Modes: **Original
  observations** (category list exactly as published, original
  labels preserved); **Harmonised classification** (only the 22
  profile groups aligned by exact original-label matching, with
  documented special cases — Kazakh 1926 «Казаки», Estonian
  «Эсты», Belarusian «Белоруссы», Tatar/Jewish 1959 aggregates);
  **Harmonised geography** disabled with the reason (no verified
  historical boundary geometry; 1939 table-only; historical
  counts are never drawn on modern boundaries). Comparability
  status per observation: **direct** (exact category, broadly
  continuing territory, in practice 1939–1989), **partial**
  (territory/definition/measurement break: all 1926, 1959
  aggregates, 2021 estimate, 2026 against the historical
  series), **incompatible** (residual across classifications;
  Lyuli vs «цыгане»), **insufficient** (not separately
  published, inside a residual, or the 1897 gap). A
  comparable-only filter keeps direct observations only.
- Boundary research register (`reports/boundary_research_register.md`,
  summarised on the explorer page): unit, names, hierarchy,
  year, source, scale, georeferencing, confidence, licence and
  verification for the modern 14 units, 1939 oblasts/districts/
  cities, 1926 and 1897 territories, 1924–1938 boundary changes
  and Aral outlines. No unverified geometry is published;
  not-recorded fields are stated honestly. Karakalpak names in
  the geography registry remain blank where unverified (1 of 384
  rows) and are never invented.

## Maps and choropleth classes

- The territorial map and community mini-maps use candidate research
  boundaries for the 14 modern territorial units (see
  `DATA_SOURCES.md` for provenance and the ODbL offer); they show
  only the two published regional datasets (2021 estimate, 2026
  census). Historical figures are never mapped on modern
  boundaries. No colour is assigned to any ethnic group: a
  single-hue sequential teal-to-navy scale encodes value only
  (diverging scale only for the location quotient, centred near
  1); dataset identity is carried by the selector, caption and
  source line, never by colour alone. Internal district rings of
  the candidate geometry are not drawn: only each region's outer
  boundary is stroked.
- Map modes (Phase 2.4, M01-M12). Implemented where the published
  data support them: **M01** share of region, **M02** count as
  proportional circles at each region's label point (area encodes
  count; not dot density, no settlement locations), **M03/M04**
  largest / second-largest published group (shading is that
  group's share; the residual is labelled "Other ethnic groups
  (aggregated)", never a community), **M05** fractionalisation,
  **M06** Shannon H, **M07** effective number exp(H) — all on
  as-published categories with k stated, 2026 a truncation lower
  bound not comparable with 2021 — and **M08** location quotient
  (regional share / national share). **Deferred, listed disabled
  with the reason on the map:** M09 urban share and M10 sex ratio
  (NSC tables 2.3/2.4 publish national cuts only; no regional
  split exists in the sources used), M11 historical distribution
  (1939 districts are table-only, no verified geometry; national
  historical series have no map), M12 change (no comparable pair:
  the 2021 administrative estimate and 2026 census are different
  measurements with different category truncation).
- Five classifications, exact legend intervals with class counts
  (continuous shows a gradient with exact min/max). **Adaptive**
  (default): Fisher-Jenks optimal 5-class breaks for that
  selection (log scale for counts and location quotients),
  labelled not comparable across selections. **Fixed**: round
  thresholds per indicator shared by every selection (share
  0.5/2/10/50%, count 1k/10k/100k/1M, F 0.1/0.2/0.3/0.45,
  H 0.25/0.5/0.75/1, effective 1.25/1.5/2/2.5, LQ 0.5/0.8/1.25/2).
  **Continuous** gradient, **quantile** and **equal-interval**
  breaks are computed for the current selection and labelled not
  comparable across selections.
- Region panel (2.5) and comparison workspace (2.6) compute only
  from the same published aggregates; comparison is governed by a
  single dataset selector so incompatible comparisons cannot be
  constructed, duplicates are removed with an explanation, and
  urban/sex appear only as national context.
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
