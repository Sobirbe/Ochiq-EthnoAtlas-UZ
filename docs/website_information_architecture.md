# Website information architecture — EthnoAtlas UZ (Phase 9 prep)

Design prep only; **no website coding** until data acquired and validated
(spec gate). Maps `reports/design_requirements.md` to pages/components and
fixes the data contracts the static site will consume.

## Pages (spec §9.2; hide any section lacking verified data)
| Route | Page | Key components | Data contract |
|---|---|---|---|
| `/` | Home | Latest census headline, composition chart, regional map, coverage panel, independent-research notice | `national_summary.json`, `coverage.json` |
| `/atlas/` | Interactive atlas | Census switcher, level/group/measure selectors, choropleth + keyboard list alternative, legend with denominator/source/date | `atlas/{census}_{level}.json` + GeoJSON per boundary version |
| `/communities/` + `/communities/{group_id}/` | Ethnic community profiles | Notes-on-use, trend (breaks at non-comparable points), regional distribution, urban/rural, classification-history table, references | `groups/{group_id}.json` |
| `/regions/` + `/regions/{geographic_id}/` | Regional profiles | Same skeleton as group profiles; composition, history, comparator (nation default), data availability | `regions/{geographic_id}.json` |
| `/trends/` | Historical trends | Absolute/share charts, census vs estimate series separated, side-by-side comparison (max 2 entities) | `trends/national.json` |
| `/languages/` | Languages | Ethnicity vs mother tongue kept distinct; cross-tabs only where published | `languages.json` (hidden until data) |
| `/research/` | Research and data | Downloads (CSV/Excel/GeoJSON/codebook), methodology, literature, how-to-cite, changelog | release manifest |
| `/about/` | About | Independence statement, ethics, limitations, contact | static |

Every profile: notes-on-use at top (classification, boundary vintage,
as-published vs harmonised, census vs estimate, small-count caution),
how-to-cite block, source + reference date on every chart/map, missing
visually distinct from zero, text alternative for charts.

## Data contracts (precomputed JSON, generated from validated database)
Common cell shape mirrors the observation schema — the site never invents
fields:
```json
{"geographic_id":"uzb_samarqand","group_id":"eth_tajik","census_year":2026,
 "classification_version":"census2026_published7","boundary_version":"contemporary (2026)",
 "value_status":"reported","population_count":null,"denominator":null,
 "population_share":null,"observation_type":"census",
 "comparability_status":"unknown","disclosure_status":"internal_only",
 "source_id":"…","source_table":"…"}
```
(nulls above are shape illustration only — production JSON is generated
solely from validated observations; no placeholder statistics ship.)
- `coverage.json`: per census × level × dimension availability matrix
  (drives section visibility and "no data" states).
- Labels are data: every name resolves via `translation_dictionary.csv`
  keys (geographic_id / group_id / ui keys), five languages, Karakalpak
  only where verified — blank renders fallback + review flag, never invented.
- Downloads per chart: CSV + JSON metadata + README (OWID pattern);
  stable join keys geographic_id/group_id/classification_version (IHGIS pattern).

## Technical choices (to confirm at build)
Static-first (Astro or equivalent), MapLibre choropleths, ECharts charts,
precomputed JSON, GitHub Actions validation + deploy to free hosting.
Mobile-first, WCAG audit before launch (no benchmark accessibility was
verified in Phase 2), colourblind-safe sequential palettes, no stereotypical
group colours, light/dark where practical.
