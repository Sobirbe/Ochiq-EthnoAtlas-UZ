# First descriptive analysis (Phase 8, 2026-12-26)

Reproducible via `pipelines/build_processed_and_analysis.py`.
`analysis/analytical_results.csv` and figures are derived data, held local
pending redistribution terms. Descriptive only: no interpolation, no causal
claims. 1989 excluded — only 10 groups verified via Fedorko 2020, no full
table acquired yet. Denominators are published totals; territory differs by
census (1926 includes Tajik ASSR, excludes Karakalpakstan; 1939 Uzbek SSR;
2026 Republic of Uzbekistan, preliminary results, 7 named groups + Other).

## National composition (share of published total)
| Group | 1926 (5,272,801) | 1939 (6,271,269) | 2026 prelim. (39,047,321) |
|---|---|---|---|
| Uzbeks | 65.91% | 65.08% | 89.38% |
| Tajiks | 18.35% | 5.06% | 3.27% |
| Russians | 4.68% | 11.60% | 1.55% |
| Karakalpaks | 0.50% | 2.89% | 2.15% |
| Kyrgyz | 1.72% | 1.42% | 0.56% |
| Turkmens | 0.49% | 0.74% | 0.50% |
| Kazakhs | not same-id («Казаки» 2.03% separate) | 4.87% | 1.81% |
| Koreans | — | 1.16% | inside Other (truncation) |
| Tatars | 0.54% | 2.35% | inside Other (truncation) |

The 1926→1939 Tajik share drop and Karakalpak rise are inseparable from
territorial change (Tajik ASSR leaving, Karakalpakstan inside the 1939
republic); they must not be read as population movement alone. Likewise the
1939→2026 Uzbek share rise (+24.3 pp) mixes demographic change, migration,
reclassification and boundary effects — components not yet decomposed.

## Diversity (as-published categories)
Fractionalization F: 1926 = 0.528 (k=173), 1939 = 0.556 (k=94),
2026 = 0.199 (k=8). The 2026 value is a **lower bound** under 7+Other
truncation and is not comparable with full-list years; splitting Other
would raise it mechanically. Effective number of groups (inverse Simpson):
2.12 / 2.25 / 1.25 on the same caveat.

## 2026 regional composition (preliminary, p.62)
- Uzbek share highest in Khorezm (98.7%), Bukhara (97.5%), Andijan (96.1%);
  lowest in Karakalpakstan and Tashkent city/region (see results file).
- Karakalpaks 35.9% of Karakalpakstan (LQ 16.7); Kazakhs 11.0% there
  (LQ 6.1) and 8.9% in Tashkent Region (LQ 4.9); Russians 9.3% in Tashkent
  city (LQ 6.0); Tajiks 9.2% in Surkhandarya (LQ 2.8), 8.1% in Namangan
  (LQ 2.5).
- Regional fractionalization (7+Other lower bound) highest in
  Karakalpakstan (F=0.630), then Tashkent Region (0.336) and Tashkent city
  (0.278); lowest in Khorezm (0.026), Bukhara (0.050), Andijan (0.076).
  Diversity indices measure compositional heterogeneity only — not harmony,
  conflict or integration.

## Limitations
Preliminary vs final 2026; full 2026 group list missing; 1926/1939
classification wording not yet harmonised (crosswalk relations provisional);
no 1959–1989 tables yet; district 1939 observations pending disclosure
review. Next: acquire 1959/1970/1979/1989 republic tables, final 2026
tables, then territory-constant sensitivity variants.
