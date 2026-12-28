# Tranche 8 — harmonisation crosswalk, 1939 historical geography, disclosure review (2026-12-26)

> **Licence update (2026-12-28):** Demoscope Weekly editor Kirill
> Vladimirovich Reshetnikov confirmed the tables are published
> under an open licence and republication is welcome with links
> to the source pages (no specific licence name stated). Any
> permission-pending wording below records the position at the
> time of writing and is superseded; see
> `reports/demoscope_permission_granted_2026-12-28.md`.

> **Status update (2026-12-26, critical review M22):** raw/full
> derived counts remain local/gitignored, but the 1939 leaf-unit
> table covered by this disclosure work has since been published
> table-only after the separate review in
> `reports/district_1939_disclosure_review.md`, on the owner's
> decision with Demoscope attribution, permission reply pending,
> not CC BY. Subunits and residual-overlapping extra cells remain
> held, as decided here.

Builds on tranche 7 (processed data, first analysis, registry expansion).
Builder: `pipelines/build_harmonisation.py` (idempotent). Raw and derived
counts remain local/gitignored pending Demoscope/NSC redistribution terms;
this tranche publishes labels, structure, mappings and aggregate audit
counts only.

## Ethnicity crosswalk (`data/metadata/ethnicity_crosswalk.csv`, 562 rows)

Every acquired category now has an explicit mapping row: 1926 (173) and
1939 (94) each to the 2026 published-7 list; 1926→1939; 1939→1989
(ten acquired groups); plus the earlier 1989/2017/2019→2026 rows.
New columns: `target_group_id`, `mapping_status`, `evidence_level`.
Unresolved rows have an empty target — never a guessed group.

1926/1939 → 2026 published-7:
- Resolved label continuity (provisional, contents may differ): the seven
  named groups in both years.
- Resolved historical label: 1926 «Казаки» = Kazakhs (period Central Asian
  usage; the 1926 publication lists Казаки under the Kazakh ASSR, no
  separate казахи row exists in the Uzbek SSR table, and the count matches
  Khudayarov 2026's Kazakh figure exactly). This supersedes the tranche-7
  "not merged" caution. Not Cossacks.
- Resolved to published residual only: 154 (1926) + 82 (1939) categories
  not named in the 2026 preliminary table. This is publication truncation
  (full 2026 list unpublished), not disappearance or group continuity.
- Unresolved: Qurama, Kipchaks, Fergana/Samarkand Turks, Yaghnobis,
  Sart-Kalmyks (documented consolidation, destination not documented);
  Тюрки / Ottoman Turks / 1939 турки, Kashgartsy, Taranchi, Bukhartsy
  (scope unverified); residual/unknown categories (never equated with
  2026 Other).

1926 → 1939: 63 same-label, 12 documented name variants (e.g.
Белоруссы→белорусы, Мордва→мордовцы, Эсты→эстонцы, Айсоры→ассирийцы,
Казаки→казахи), 6 candidate subcategory→aggregate rows flagged
unverified (Jewish subcategories, Leningrad Finns, Czechs+Slovaks split),
94 absent from the 1939 list and explicitly unresolved (the 1926 list is
a USSR-wide template: 83 categories are zero in the Uzbek SSR), 2
consolidation (Qurama/Kipchaks), 2 residual.

1939 → 1989: 10 label continuity, 84 unresolved (full 1989 list not
acquired; absence from Fedorko's ten-group table is not zero).

Registry corrections: removed the secondary-literature Qurama/Kipchak
`census1939` rows (the acquired 1939 table does not list them) and the
`eth_kazakh census1926` row labelled казахи (not in the 1926 table;
Казаки is the published label). Ethnicity registry 306 → 303 rows.

## Historical geography (`historical_geography_registry_1939.csv`, 357 rows)

Workbook structure verified arithmetically (totals held local): 6 oblast
totals + 141 leaf units (25 whole cities + 116 whole districts) + 210
subunits (district centres, other villages, Tashkent city districts).
Cities + districts sum exactly to each oblast total; oblasts sum to the
republic total. `geography_registry.csv` unit levels/parents corrected to
this structure (tranche 7 had classified by ter_code alone). Labels and
structure only — no population totals published.

Geography crosswalk (`geography_crosswalk.csv`): 1926 republic territory
differs from modern Uzbekistan (incl. Tajik ASSR, excl. Karakalpakstan) —
unresolved; 1939 republic approximately modern, provisional; Karakalpak
ASSR → Karakalpakstan label continuity provisional; Khorezm single
candidate unverified; Bukhara/Samarkand/Tashkent/Fergana oblasts
many-to-many vs modern regions, unresolved with candidate lists. No
district-to-modern-district mapping is asserted.

## Disclosure review (`disclosure_review_1939_district.csv`)

Key finding: the workbook distributes only 6–10 selected nationalities
per oblast, plus a partial-distribution residual column.
Selected + residual sums exactly to every leaf total. Summing all 102
ethnic columns double-counts: 52 extra named leaf cells overlap the
residual, and 64 of 357 rows exceed their total. Blank means
not-distributed, never zero.

Small-cell scan (aggregate counts): leaf selected+residual cells 1,385 —
22 zeros, 64 cells of 1–4, 37 of 5–9. Subunit cells 2,094 — 156 cells
of 1–4. Decision: district build uses leaf units and oblast-selected
columns + residual only; counts <5 flagged, never altered/suppressed;
subunit ethnic publication not approved; extra named detail held
internal until source methodology is clarified; no modern district map
until boundary equivalence is verified.

## Next

1939 district observation build (leaf, selected+residual, local until
redistribution terms verified); 1959–1989 republic tables; final 2026
tables/full group list; boundary work for modern mapping.
