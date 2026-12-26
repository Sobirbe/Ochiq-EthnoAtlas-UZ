# Privacy and disclosure requirements — EthnoAtlas UZ (Phase 2 output, 2026-12-26)

Basis: benchmarking privacy notes + RESEARCH_ETHICS.md + spec §4/§6.4.

## Role
EthnoAtlas is a **redistributor of already-published aggregates**, not a census
office. Production disclosure regimes (swapping, perturbation, random
rounding, cell-key, differential privacy — ABS/Canada/ONS/US) are not applied
and published counts are never altered. Duties are fidelity, provenance, and
not creating new disclosure risk by combination.

## Rules
1. Publish only appropriately aggregated, legally accessible statistics;
   respect original disclosure controls; add suppression only where a new
   combination would isolate tiny groups in tiny areas.
2. Default publication level: national/regional. District-level publication
   requires separate disclosure + data-quality review per dataset. No
   mahalla-level ethnicity maps; no individual/household identification; no
   inference of individual ethnicity from names/language/appearance/address.
3. Never cross-tabulate beyond published tables to derive unpublished small
   cells. Flag (do not suppress or alter) very small published counts.
4. Missing, suppressed, not-applicable and genuine zero are distinct values
   in data and display.
5. Document source-side disclosure treatment where known (e.g. if 2026 census
   tables prove rounded/perturbed, state it at the table).
6. Internal research dataset and public-release dataset are separate;
   public files contain only redistribution-approved data, licence checked
   per source before republication (NSC, Demoscope, egov CC BY-SA claim to
   verify; EPR CC BY-NC-SA incompatible with CC BY release — do not reuse).
7. Sensitivity beyond disclosure: neutral respectful terminology, all groups
   shown, no loyalty/power framing, historical vs contemporary terms
   distinguished, classification change ≠ group disappearance.
8. Pre-release check per dataset: aggregation level, small-cell scan,
   licence, provenance citation, comparability flags. Human approval before
   final academic publication (spec §4).
