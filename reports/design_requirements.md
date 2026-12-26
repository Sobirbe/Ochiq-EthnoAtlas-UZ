# Design requirements — EthnoAtlas UZ (Phase 2 output, 2026-12-26)

Derived from `international_benchmarking_report.md` (11 platforms). Functional
patterns only; no design/code copied. Static-first, generated from the
research database; no backend in v1.

## Information architecture
- Dual entry (Stats NZ): place profiles (region/district) and ethnic-group
  profiles, one shared skeleton, every profile linkable and reachable by
  search, map click and cross-link. URL encodes census + comparator.
- Primary sections per spec §9.2 (Home, Atlas, Ethnic communities, Regions,
  Historical trends, Languages, Research and data, About); sections without
  verified data are hidden, never placeholder-filled.
- Faceted static search over pre-built profiles (place, group, census,
  language spelling variants incl. old Uzbek spellings); no live table
  builder/API in v1 (reject data.census.gov/IHGIS infrastructure scale).

## Comparison and profiles
- Default comparator always visible and labelled (nation for regions, region
  for districts, total population for groups); user may change it; maximum
  two entities on screen (Canada cap), full table as download.
- Notes-on-use at top of every profile (Stats NZ): census classification,
  boundary vintage, as-published vs harmonised flag, measurement type
  (census/estimate), small-count caution.
- How-to-cite block + catalogue identity on every profile (Canada); blank
  templates/data-item lists so schema is known before download (ABS).
- Per-group classification-history page (EPR atlas-as-documentation, Demoscope
  citation discipline): original label → harmonised label per census, with
  justification and source. No politically-relevant-only selection, no
  settlement polygons (EPR reject).

## Maps and charts
- Region/district choropleth only (ONS pattern adapted); census-year
  switcher; as-published vs harmonised toggle with explicit labelling (ABS
  recast adapted — both views kept, originals never overwritten).
- Accessible sequential palettes, colourblind-safe; no stereotypical group
  colours; legend, units, denominator, source, reference date on every map;
  missing data visually distinct from zero; keyboard-operable list alternative
  to the map.
- No continuous trend lines across non-comparable observations; census and
  estimate series visually separated; chart text alternatives (Stats NZ).

## Downloads and data identity
- Per-chart/per-table bundle (OWID): CSV + JSON metadata + README, full data
  vs displayed subset, source/citation in chart footer; PNG/SVG export.
- Stable join keys (IHGIS GISJOIN pattern): geographic_id, group_id,
  census/classification version on every cell, joining table ↔ boundary file;
  versioned, citable releases with public changelog (NZ update-note pattern).
- Pre-generated CSV/GeoJSON per census × level; no registration wall.
- HTML tables canonical; never PDF/Excel-only (Kazakhstan/Kyrgyzstan/ABS
  anti-pattern). Archival PDF per release allowed only with HTML/CSV twins.
- All groups shown; small counts flagged, never collapsed silently; any
  remainder line documents its contents (Demoscope).

## Languages, accessibility, performance
- Five languages (Uzbek Latin/Cyrillic, Russian, English, Karakalpak) from the
  data model — labels as data, not page copies; terminology dictionary first;
  Karakalpak labels only from verified sources, never invented; search accepts
  spelling variants; numerals/dates localised.
- User guide as a product (Stats NZ/ABS/Canada): geographic levels,
  classifications, comparison mechanics, linked from every profile.
- Responsive mobile-first; keyboard accessibility; screen-reader controls;
  light/dark where practical; performance benchmarked before launch. No
  benchmark's accessibility was verified in Phase 2 — full WCAG audit required.
- Historical units glossary (uyezd, okrug, raion…) linked from historical pages.
- Maintenance tied to census/data releases, not continuous refresh; curated
  narrative pages sparingly (Stats NZ storymap adapted), not a parallel
  five-language publishing system.
