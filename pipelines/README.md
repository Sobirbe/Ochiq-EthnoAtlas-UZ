# Pipelines

Stdlib-only Python package `ethnoatlas` (duckdb/pyarrow not installed in the
current environment; CSV is the interchange format until they are available —
no heavy installs without need). Schema per spec §7.2, validators per §7.3.
Validators report issues; they never auto-correct data. Run tests:
`python3 -m unittest discover -s tests -v` from repository root.
