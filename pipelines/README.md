# Pipelines

Stdlib-only Python package `ethnoatlas` (duckdb/pyarrow not installed in the
current environment; CSV is the interchange format until they are available —
no heavy installs without need). Schema per spec §7.2, validators per §7.3.
Validators report issues; they never auto-correct data. Run tests:
`python3 -m unittest discover -s tests -v` from repository root.

Tranche 10: `ingest_egov2021_nsc2026final.py` parses the egov 2021
estimate and NSC 2026 final tables only via `/opt/hatch/bin/run-sandboxed`
(`parse_egov2021_nsc2026final.py` -> `data/interim/parsed_*.csv`), extends
the ethnicity registry/crosswalk, validates, reconciles 2026 preliminary
vs final (final supersedes; preliminary retained locally, not in the
processed dataset), rebuilds `data/processed/historical_ethnicity.csv`
and writes `reports/tranche10_ingestion.md`. Then
`build_analysis_v2.py` writes `analysis/historical_demographic_report.md`,
`analysis/analytical_results.csv` and figures. The tranche-7
`build_processed_and_analysis.py` is superseded for processed/analysis
outputs (it would reintroduce preliminary 2026 rows).
