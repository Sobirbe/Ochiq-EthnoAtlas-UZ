# International benchmarking — first pass (Phase 2)

EthnoAtlas UZ · Access date: 2026-12-26 · Companion file: `international_benchmarking.csv` (12 rows, one per platform, criteria per spec §2.2)

## Scope and limits

Assessed from accessible public pages via search and text fetch only; no logins, no
interactive testing of JavaScript tools. Where a tool's behaviour could not be observed
(map interaction, mobile rendering, full accessibility), the CSV says "not assessed"
rather than guessing. No designs or code were copied; recommendations below are
functional patterns, to be implemented independently.

Platforms assessed (11): Stats NZ Place and ethnic group summaries (+ user guide),
IPUMS IHGIS, UK ONS Census Maps, Statistics Canada Census Profile, ABS Census
Community Profiles, US data.census.gov, Demoscope Weekly Annex, Our World in Data,
EPR Dataset Family / Atlas (ETH Zürich), Kazakhstan Bureau of National Statistics
(Census 2021 collections), Kyrgyzstan National Statistical Committee (Census 2022
publications).

Partially inaccessible (1 + 1 component):

- **Tajikistan Agency on Statistics** — no direct Census 2020 dissemination page was
  located in this pass; only an official roadmap PDF citing Census 2020 Volume 3
  (ethnic composition, languages, citizenship). Row retained with "not assessed"
  cells; needs a Tajik/Russian-language search in Phase 3. Secondary ethnic-share
  reporting was not used as platform evidence.
- **Stats NZ ethnic-diversity storymap** — as named, not located. Found instead: an
  ArcGIS map app for 2013–2023 ethnic-group population change by SA2/territorial
  authority, and a coverage/composition storymap reference in Stats NZ's geographic
  data service. The storymap itself is marked not assessed.

## Headline finding

No benchmark does what EthnoAtlas UZ must do: **historical** ethnic composition at
district level across a century of boundary and classification change. The census
offices (NZ, UK, Canada, Australia, US) are single-census (or two-census) profile/map
systems with excellent comparison and download mechanics. The historical depth lives
in Demoscope (tables, no maps/profiles) and IPUMS IHGIS (extracts + boundaries, no
visualisation). EPR contributes group-level documentation discipline, not demography.
Post-Soviet neighbours (Kazakhstan, Kyrgyzstan) disseminate ethnic data as PDF
thematic collections and handbook tables — the gap EthnoAtlas fills is real, and
their PDF-only practice is the anti-pattern. EthnoAtlas should therefore combine:
NZ-style dual profiles + Canada-style comparison/downloads + OWID-style download
bundles + IHGIS-style join keys/metadata + Demoscope-style per-table citation,
generated statically.

## Adopt

1. **Dual entry: place profiles and ethnic-group profiles** (Stats NZ). Every region/
   district page and every ethnic-group page is a first-class, linkable profile with
   the same topic skeleton. This is the single most transferable structure.
2. **Default comparator with changeable comparison** (Stats NZ: total population;
   Canada: add a second geography, capped at two, bulk files beyond that). For
   EthnoAtlas: district vs region vs nation; group vs total; census year vs census
   year. Cap on-screen comparison at two; offer the full table as download.
3. **Notes-on-use at the top of every profile** (Stats NZ: multiple ethnicity,
   confounding by age/area). EthnoAtlas equivalent: classification of that census,
   boundary vintage, "counts are as published / harmonised" flag, small-count caution.
4. **Per-chart/per-table download bundle** (OWID): CSV + machine-readable metadata
   (JSON) + human README, full data vs displayed subset, source and citation in the
   footer of every chart. Static files can deliver all of this without an API.
5. **Stable join keys and versioned releases** (IHGIS GISJOIN; DOI-versioned
   datasets): every district/group/census cell carries IDs that join table ↔
   boundary file; releases are versioned and citable.
6. **Per-table source citation with methodology notes** (Demoscope): original
   volume/table/page, what was recalculated, what a remainder line contains.
   EthnoAtlas adds the CSV twin Demoscope lacks.
7. **How-to-cite block + catalogue identity on every profile** (Canada), and
   **blank templates / data-item lists** (ABS) so users know the full schema before
   downloading.
8. **User guide as a product** (Stats NZ guide + videos; ABS/Canada guides):
   geographic levels, ethnic classifications, and comparison mechanics explained
   once, linked from every profile — essential in five languages.
9. **Atlas-as-documentation** (EPR): a page per ethnic group documenting coding/
   classification decisions and sources across censuses — for EthnoAtlas, original
   label → harmonised label history, with justification.

## Adapt

- **Historical comparison** (ABS Time Series Profile recasts 2011/2016 onto 2021
  boundaries/classifications with a comparability caution): EthnoAtlas needs both
  views — as-published (original boundaries/classification, never overwritten) and
  harmonised (common boundaries/classification, labelled as reconstruction).
  ABS-style single recast would violate the project's preserve-originals rule.
- **Interactive choropleth** (ONS topic-tree + area panel): adopt the pattern at
  region/district level with pre-rendered static tiles/GeoJSON and a census-year
  switcher; reject output-area granularity (disclosure and performance burden with
  no analytical gain for Uzbekistan districts).
- **Search** (data.census.gov single area/topic box): adapt as faceted static search
  over pre-built profile pages (place, group, census, language variants incl. old
  spellings), not a live table builder or API in v1.
- **Extract system** (IHGIS Data Finder): adapt as pre-generated CSV/GeoJSON per
  census × level, plus the metadata bundle; no registration wall.
- **Storymap narrative** (Stats NZ ArcGIS apps): adapt sparingly — a small number of
  curated narrative pages (e.g. 1926→2026 national story) linking into profiles,
  not a parallel publishing system to maintain in five languages.
- **Trilingual thematic collection** (Kazakhstan): keep as archival PDF record of
  each release, but always with HTML/CSV twins — never PDF-only.
- **Rebasing footnotes** (Kyrgyzstan handbooks): when estimates are recalculated on
  a new census, say so at the table. EthnoAtlas: census counts and intercensal
  estimates must be separate series in the IA, never spliced silently.

## Reject

- **PDF-only / Excel-only dissemination** (Kazakhstan, Kyrgyzstan, ABS profiles):
  unsearchable, unjoinable, poor on mobile and screen readers.
- **Collapsing small groups into "other" in headline tables** (Kyrgyzstan handbook;
  Demoscope's ≥100 display threshold): show all groups; flag small counts instead.
  A remainder line is acceptable only with its contents documented (Demoscope does
  document it — keep that part).
- **Perturbing or rounding published historical counts** (ABS random adjustment,
  Canada random rounding, ONS cell-key, US differential privacy are census-office
  disclosure regimes applied at production). EthnoAtlas republishes aggregates:
  it must preserve originals exactly and handle risk by aggregation level and
  caution flags, never by altering numbers (see privacy notes).
- **Politically-relevant-only group selection and settlement polygons** (EPR):
  EthnoAtlas covers all census groups; expert-coded ethnic polygons presented as
  geography would imply a precision and a political claim the project must not make.
  District choropleths of census shares only.
- **General-purpose infrastructure** (US table builder/API keys/microdata, OWID
  Grapher engine, IHGIS extract server, NZ six-monthly multi-source refresh):
  maintenance burden incompatible with a one-researcher static atlas. Static-first
  generation from the research database is the sustainable equivalent.
- **Registration walls** for downloads (IHGIS extracts).

## Design requirements distilled for EthnoAtlas (Phase 9 input)

1. Two profile types (place, group), one shared skeleton; every profile reachable
   by search, map click, and cross-link; shareable URLs encoding census/comparator.
2. Comparison: max two entities on screen + full-table download; default comparator
   always visible and labelled.
3. Every chart/table: source line, census + boundary vintage + classification flag,
   download bundle (CSV + JSON metadata + README), PNG/SVG export.
4. Map: region/district choropleth, census-year switcher, as-published vs harmonised
   toggle with explicit labelling; no-data districts visually distinct from zero.
5. Historical units glossary (uyezd, okrug, raion…) and classification-history page
   per group (Demoscope + EPR patterns).
6. Five languages from the data model (labels as data, not page copies); search
   accepts spelling variants; numerals/dates localised.
7. Accessibility/mobile: HTML tables as the canonical form (not Excel/PDF), chart
   text alternatives (Stats NZ pattern), keyboard-operable map alternative (list).
   Full WCAG audit still required — no benchmark's accessibility was verified here.
8. Maintenance: everything generated from versioned database releases; update
   cadence tied to census/data releases, with a public changelog (NZ update-note
   pattern), not continuous refresh.

## Privacy / disclosure notes

- Benchmarks split by role: census offices protect microdata at production
  (swapping, perturbation, rounding, suppression, differential privacy);
  redistributors (IHGIS, Demoscope, OWID, EPR) publish aggregates with provenance.
  EthnoAtlas is a redistributor of already-published aggregates — its duty is
  fidelity (no alteration), provenance, and not creating new disclosure risk by
  combining tables to isolate tiny groups in tiny areas.
- Practical rules: publish at region/district level as sources do; flag (do not
  suppress or alter) very small counts; never cross-tabulate beyond published
  tables to derive unpublished small cells; document any source-side disclosure
  treatment where known (e.g. if 2026 census tables are rounded/perturbed, say so).
- Sensitivity beyond disclosure: ethnic composition is politically sensitive in
  Central Asia. Neutral terminology, all groups shown, no ranking-by-"loyalty"
  framing, no power-access coding (EPR reject above), and classification changes
  explained as administrative history, not group disappearance/appearance.
- Licensing: EPR is CC BY-NC-SA (incompatible with reuse in a CC BY data release);
  OWID content CC BY; census-office material varies — check per source in Phase 3/4
  before republication, especially NSC Uzbekistan and Demoscope tables.

## Gaps for a second pass

Live interaction testing (ONS map, Stats NZ tool, data.census.gov) in a real
browser incl. mobile; Tajikistan with Tajik/Russian search; Stats NZ storymap
proper; accessibility statements of NZ/Canada/ONS; IHGIS Data Finder table
inventory for Kazakhstan 2009 as a worked example of ethnic-table structure.
