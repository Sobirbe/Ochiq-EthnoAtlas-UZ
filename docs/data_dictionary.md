# Data dictionary — EthnoAtlas UZ observation database

Machine-readable twin: `data/metadata/codebook.xlsx` (regenerate with
`python3 pipelines/make_codebook.py`). Schema implemented in
`pipelines/ethnoatlas/schema.py`; validators in `validate.py` (spec §7.3).

## Grain
One row = one published aggregate cell: source × table × reference date ×
geography (with boundary vintage) × demographic dimension × classification
version × group × sex × age group × urban/rural. Original published labels
and classifications are preserved; harmonisation is a separate, documented
layer (ethnicity_crosswalk.csv), never an overwrite.

## Value semantics (non-negotiable)
- `reported`: a published number, **including genuine zero** (`population_count = 0`).
- `missing`: source/table exists, value not obtained or unreadable.
- `suppressed`: withheld under disclosure control; carries no count/share.
- `not_applicable`: category did not exist in that census/classification.
These four are never conflated, in data, charts or maps (missing ≠ zero).

## Fields
| Field | Meaning |
|---|---|
| observation_id | Stable unique row ID |
| source_id / table_id | Join to source log; both required |
| reference_date / census_year | Date the count refers to, as published |
| geographic_id / geographic_level | Join `geography_registry.csv`; level must match registry |
| boundary_version | Boundary vintage; historical versions must be registered before use |
| demographic_dimension | ethnicity / mother_tongue / language_proficiency / citizenship / country_of_birth / migration_status — never interchangeable |
| classification_version | e.g. `census2026_published7`; group must be documented under it in `ethnicity_registry.csv` |
| group_id / original_group_label | Stable ID + label exactly as published |
| sex / age_group / urban_rural | `total` unless the published table breaks down further |
| mother_tongue_label | Published mother-tongue column label for ethnicity × mother-tongue cross-tabs (NSC 2026 final table 2.10); `group_id` stays the ethnic group, denominator is the ethnic-group total. Empty otherwise |
| population_count | Empty unless `reported`; negative invalid |
| denominator | Explicit base for any share; count may not exceed it |
| population_share | Percent 0–100; checked against count/denominator within 0.15 pp (published rounding) |
| value_status | See above |
| observation_type | census / administrative_estimate / reconstruction / projection — visually and analytically separated |
| verification_status | verified / identified_not_verified / unverified |
| comparability_status | comparable / comparable_with_caution / non_comparable / unknown |
| disclosure_status | public / flag_small_count / suppressed / internal_only. Small published counts (<5) are flagged, never suppressed or altered (privacy requirements §3) |
| source_page / source_table | Locator in the source publication |
| notes | Caveats and uncertainty |

## Validation
Duplicates (natural key), invalid geo/group IDs, group not documented under
the stated classification, level mismatch, unknown boundary version, missing
source refs, negative counts, share/denominator inconsistency, disclosure
incoherence, and group-sum vs published-total mismatches are reported as
issues. Nothing is auto-corrected; totals discrepancies are investigated
(residual/unknown categories may explain them).

## Storage
CSV interchange now (duckdb/pyarrow not installed in current environment).
Target per spec §7.1 once data acquired: DuckDB + Parquet internal,
CSV/Excel public release, public/internal datasets kept separate.
