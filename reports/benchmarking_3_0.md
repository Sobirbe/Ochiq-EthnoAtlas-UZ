# EthnoAtlas UZ 3.0 — benchmarking matrix (focused update)

2026-12-28. Focused update of `atlas_benchmarking_2026-12-26.md`
(20+ comparators, census offices and regional neighbours); that
report's verdict stands — deeper in time and languages than the
census-office comparators, plainer at the entry point. This pass
re-checks nine named models for what 3.0 should borrow or avoid.
Method: web search / page-text inspection 2026-12-28; JS-only
interaction (hover, mobile rendering) unobserved where noted.
Symbols: ● strong, ◐ partial, ○ absent/not applicable.

## Matrix

| Dimension | EthnoAtlas (pre-3.0) | OWID | ONS | US Census | Pantheon | Data Commons | PopulationPyramid | Pudding | IPUMS | ABS | MacroMicro |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Map/panel in first viewport | ◐ map below hero+stats | ● chart-first | ● map-first | ● map viewer | ● explore-first | ◐ search-first | ● one visual | ● thesis-first | ○ extract-first | ◐ profile-first | ● chart library |
| Plain-language indicator names | ○ M01–M08 codes | ● | ● | ◐ table codes (DP1/P3) | ● | ◐ variable ids | ● | ● | ○ variable codes | ◐ variable codes | ● |
| Place panel beside map | ◐ hidden until click | ◐ entity view | ● area panel | ◐ popups | ● profiles | ● place pages | ◐ summary block | ○ | ○ | ● QuickStats | ◐ dashboards |
| Compare places/groups | ● 2–4 regions | ● add entities | ◐ | ◐ side-by-side geos | ● rankings | ● scatter/timeline | ◐ tables | ◐ in-story | ◐ pooled extract | ◐ tiered profiles | ● cross-country |
| Time without fake continuity | ● discrete censuses | ◐ slider (annual data) | ◐ two censuses | ◐ change maps | ◐ eras | ◐ series join | ◐ annual modelled | ◐ in-story | ● sample docs | ◐ census years | ● series |
| Provenance at point of use | ● compact line → About | ● source footer | ● | ● notes/cite | ◐ | ● provenance per obs. | ● source line | ● method in story | ● variable docs | ● dictionary | ◐ |
| Download/share exact view | ● CSV/SVG/PNG + URL state | ● CSV/SVG/PNG/embed/API | ● share/embed | ● download/cite/API | ● download/API | ● CSV/API/embed | ◐ embed | ◐ data/code often | ● extract formats | ◐ DataPacks | ◐ paid tiers |
| Profiles (place ⇄ group) | ● 14 + 22 | ◐ entity pages | ◐ | ◐ profiles | ● people/place/occupation | ● place/variable | ◐ country page | ○ | ○ | ● QuickStats→Profiles | ◐ country pages |
| Editorial findings, evidence-linked | ◐ 3 cards | ● topic pages | ● headline bullets | ○ | ◐ rankings | ○ | ◐ generated summary | ● visual essays | ○ | ◐ articles | ◐ scorecards |
| Harmonisation honesty | ● truncation/k stated | ◐ | ● | ● alone vs in-combination | ◐ inclusion rule | ◐ joined sources | ○ modelled, smooth | ● caveats | ● comparability docs | ● classification dict. | ◐ |
| Languages | ● 5 | ◐ | ◐ EN/CY | ◐ | ◐ many, partial | ◐ | ◐ | ○ EN | ◐ docs | ○ EN | ◐ EN/ZH |

## What each model teaches 3.0

- **Our World in Data** — chart-first entry, plain titles, view
  switcher (chart/map/table), settings behind one button, source +
  download + share in the chart footer, URL encodes the exact view.
  Borrow: settings-in-expandable, plain names. Avoid: annual slider
  grammar — census observations must stay discrete.
- **ONS Census Maps / Ethnicity Facts & Figures** — map in the first
  screen, area panel, postcode search, headline bullets before
  tables, CSV under every table. Borrow: map+panel layout, findings
  as bullets. Avoid: dot-density at geographies we do not have.
- **US Census (map viewer + data.census.gov)** — alone vs
  alone-or-in-combination made explicit; table tools carry
  Notes/Download/Cite/Share/API together. Borrow: definition
  toggles stated in plain words. Avoid: table-code naming (DP1/P3)
  as user-facing labels — the M-code mistake.
- **Pantheon** — explore-first IA (visualisations / rankings /
  profiles), one question per view, country/occupation/era
  profiles. Borrow: pathway IA (region / community / history),
  rankings as findings. Avoid: a single popularity index; counts
  here are coverage of published categories, never a league table
  of peoples.
- **Data Commons** — place pages, map/timeline/scatter explorers,
  provenance attached to every observation, CSV/API/embed.
  Borrow: provenance discipline (already: compact line → About).
  Avoid: joined-series smoothness across incompatible sources;
  API-key infrastructure a static atlas does not need.
- **PopulationPyramid.net** — one visual, one country-year page,
  generated summary + key indicators, embed code. Borrow:
  generated, evidence-linked summary cards. Avoid: modelled annual
  interpolation presented as observation.
- **The Pudding** — thesis in the first screen, visual as evidence,
  method at the moment of the claim, mobile gets its own layout.
  Borrow: featured findings with method stated in-card. Avoid:
  scroll-jacking and bespoke heavy JS; the atlas stays static-first.
- **IPUMS International** — harmonised variables with per-variable
  comparability, universe, questionnaire text and availability.
  Borrow: comparability status per observation (already in the
  explorer). Avoid: registration/extract workflow for published
  aggregates.
- **ABS** — QuickStats (glanceable) → Community Profiles (deep) →
  TableBuilder (expert) tiering; per-variable dictionary.
  Borrow: panel (glance) → profile (deep) → Research & Data
  (expert) tiering. Avoid: code-first labels (ANCP/BPLP).
- **MacroMicro** — searchable indicator library, cross-country
  compare, heatmap tables, scorecards. Borrow: indicator naming
  and compare/heatmap grammar (already in Analysis). Avoid:
  paywalled depth and proprietary composite scores.

## Decisions applied in Milestone 1

1. Eight-item single-row nav (Home / Interactive Atlas /
   Communities / History / Compare / Analysis / Research & Data /
   About); dropdowns only where routes would otherwise orphan
   (Regions + Languages under Interactive Atlas; Trends + 1939
   districts under History). All legacy URLs preserved.
2. Homepage: compact hero, map (65–70%) + always-visible summary
   panel (30–35%) in the first viewport on desktop, map in the
   first viewport on mobile, ≤4 generated stats below the map,
   three Discover pathways, four generated evidence-linked
   findings. Composition chart and census timeline removed from
   home (duplicated elsewhere) — declutter, not data loss.
3. Cartography: plain indicator names, no M-codes in dropdowns;
   classification and other secondary controls in expandable
   map settings; keyboard navigation between regions; zoom/pan/
   fullscreen/download/share preserved.
4. Not adopted, with reasons: dot-density and ethnic-territory
   polygons (fabricate settlement), annual interpolation/slider
   (fabricates continuity), composite diversity score (hides k and
   truncation), registration/API keys (no need), dominant-group
   headline map (near-monochrome, erases minorities).

Sources checked 2026-12-28: OWID Grapher docs
(docs.owid.io/projects/etl/api/chart-api) and redesign note; ONS
Census Maps release + choropleth pages (ons.gov.uk); US Census
2020 Demographic Data Map Viewer + data.census.gov DP1/P3 tables;
Pantheon explore/profile pages (pantheon.world); Data Commons
docs (docs.datacommons.org, /api/); PopulationPyramid.net country
pages; The Pudding process/visual-essay descriptions; IPUMS
International descriptions; ABS QuickStats/Community Profiles
documentation; MacroMicro help centre and Cross-Country Database
note. Earlier comparator evidence: `atlas_benchmarking_2026-12-26.md`.
