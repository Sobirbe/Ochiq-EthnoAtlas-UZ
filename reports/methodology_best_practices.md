# Methodology best practices — EthnoAtlas UZ (Phase 2 output, 2026-12-26)

From benchmarking (`international_benchmarking_report.md`) + project rules
(AGENTS.md, METHODOLOGY.md). Adopt/adapt/reject decisions are recorded here so
later phases do not relitigate them silently.

## Adopt
- **Dual profiles + default comparator** (Stats NZ): place and group profiles;
  comparator labelled, changeable, capped at two on screen (Canada).
- **Notes-on-use first** (Stats NZ): classification, boundary vintage,
  measurement type and small-count caution precede every profile's numbers.
- **Per-table citation** (Demoscope): original volume/table/page, what was
  recalculated, what a remainder line contains — plus the CSV twin Demoscope
  lacks.
- **Download bundle + versioned releases** (OWID/IHGIS): CSV + JSON metadata +
  README per chart/table; stable join keys; DOI-versioned dataset releases.
- **Group documentation pages** (EPR): coding/classification decisions per
  group across censuses, with sources — without EPR's political selection or
  settlement polygons.
- **Rebasing transparency** (Kyrgyzstan, inverted): when estimates are
  recalculated on a new census, say so at the table; census counts and
  intercensal estimates are separate series, never spliced silently.

## Adapt
- **Historical recasting** (ABS Time Series Profile): keep both as-published
  (original boundaries/classification, never overwritten) and harmonised
  (common boundaries/classification, labelled reconstruction) views. A single
  ABS-style recast would violate preserve-originals.
- **Choropleth granularity** (ONS): region/district only; output-area
  granularity rejected on disclosure/performance grounds.
- **Extract system** (IHGIS): pre-generated files per census × level instead
  of a registration-walled extract server.
- **Trilingual collection** (Kazakhstan): archival PDF only with HTML/CSV twins.

## Reject
- PDF/Excel-only dissemination; collapsing small groups into "other" in
  headline tables; perturbing/rounding published historical counts (census-
  office production regimes — ABS/Canada/ONS/US — do not apply to a
  redistributor; fidelity + aggregation level + caution flags instead);
  politically-relevant-only group selection; expert-coded ethnic polygons;
  general-purpose table-builder/API infrastructure; registration walls.

## Project-specific rules the benchmarks do not supply
- No benchmark handles a century of boundary + classification change at
  district level; EthnoAtlas methodology (Phases 5–8) must therefore carry:
  classification registry/crosswalk, geography registry/boundary log,
  comparability status on every observation, territory stated per figure
  (1926 incl./excl. Tajik ASSR), measurement type per figure (census vs
  administrative estimate), residual contents documented, missing ≠ zero ≠
  suppressed.
- Diversity indices are descriptive statistics, not measures of harmony,
  conflict or performance (see `analysis/statistical_methodology.md`).
- Classification changes are explained as administrative history, never as
  group appearance/disappearance.
