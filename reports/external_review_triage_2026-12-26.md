# External review triage — 2026-12-26 (reviewer score 7.2/10)

## 1. Census-status verdict: site is correct; reviewer found only the preliminary volume

Two distinct NSC publications exist, both archived locally with checksums:

| Document | Exact title/status | Date | Local evidence |
|---|---|---|---|
| Preliminary volume | *Preliminary Results of Population and Agriculture Census Conducted in the Republic of Uzbekistan in 2026* (Uzbek: *dastlabki natijalari*), Tashkent 2026, 89 pp. | 30 June 2026 (per project record) | `data/raw/nsc2026/english_natija_merged-2_p42445.pdf`, title page "PRELIMINARY RESULTS"; ethnic-by-region p.62 |
| Final release | Press release *Results of the 2026 Population and Agricultural Census in the Republic of Uzbekistan — Final data*; portal *Aholini ro'yxatga olish 2026: yakuniy natijalar* (yakuniy = final), stat.uz/census2026, 407 tables | **13 November 2026** | `data/raw/nsc2026-final/press-reliz-2026_en.pdf` ("13 November 2026 … Final data", section V Ethnic composition); `census2026_index.html` title/meta "yakuniy natijalar" |

Ingested tables 2.1/2.3/2.4/2.10 came from the **final portal**, not the preliminary PDF. Preliminary vs final compared cell-by-cell: **zero differences in all 120 geography×group cells** (`reports/tranche10_ingestion.md`) — which is why the reviewer's figures match both. The reviewer located the preliminary volume and missed the final portal/press release.

**Recommended wording (keep, strengthen traceability):** "2026 census (final results, NSC, 13 November 2026; reference date 15 January 2026)" with direct links to stat.uz/census2026 and the final press release in About#sources, plus a one-line revision note: "Preliminary volume (30 June 2026) carried identical ethnic figures; final tables 2.1/2.3/2.4/2.10 ingested." Do NOT relabel preliminary. Reviewer's metadata checklist (publication/reference date, status, title, table/page, URL, revision history, verification date) is correct and should be added per dataset in About/Research — do-now.

## 2. Triage

### (a) Correct + do now
1. **Dataset metadata table** per dataset (above) in About/Research, direct final-portal + press-release links. Low effort, high trust.
2. **Denominator caption**: map source line "Denominator: 39,047,321" beside regional shares is misleading. Change to "Share of each region's population · National total 39,047,321" (4 languages). Reviewer correct.
3. **Adaptive classification mode** alongside fixed: per-group quantile/equal-interval breaks labelled "adaptive — not comparable across groups/years", default adaptive for single-group exploration, fixed retained for comparison. This synthesises reviewer 2.2 with our critical-review fix (quantile-only falsified magnitude; fixed-only makes Uzbek map 13/14 one colour). Continuous gradient optional later. Do not adopt reviewer's illustrative rainbow breaks.
4. **Publish analytics already computed**: fractionalization is on Trends (national, k stated); regional F, Shannon, HHI, effective number, location quotients exist in `analysis/` (287-row results) but are largely unpublished. Add Analysis content: regional diversity table/map mode + LQ in community/region profiles, with k/truncation warnings (2026 F=0.199 lower bound). Sex + urban/rural by ethnicity already ingested (tables 2.3/2.4) — surface in profiles.
5. **Compact status chips** (dataset + status, expandable) replacing repeated warning paragraphs — aligns with Sobir's declutter direction; keep one small-font note under homepage graph as he decided.
6. **Corrections register** page/section + citation formats (plain/BibTeX/RIS) in Research. Low effort.
7. **Homepage key indicators strip** (100 years · 14 regions · 141 historical units · 4 languages) — cheap, but keep Sobir's approved intro/motto hierarchy; do not replace with reviewer's promotional rewrite without his approval.

### (b) Correct + roadmap
- Map modes: diversity + concentration (LQ) choropleths (with 4 above); largest/second-largest group — only as analytical layer with plurality margins, not headline (see reject note); proportional circles for counts (good practice, medium effort); zoom/pan/fullscreen/PNG-SVG export; region selection without leaving map (partially: tooltip+click exists).
- Comparability status per observation (direct/partial/incompatible/insufficient) in database + Trends filter — valuable, schema work.
- Community profile enrichment: historical names, classification changes, bibliography per group, urban/rural + language sections (data partly in hand). Historical background text needs sourced writing per group — roadmap, no unsourced filler.
- Historical programme: 1897 mother-tongue (strict language≠ethnicity), 1924 delimitation context, 1959–1989 regional tables if sources found, Historical Administrative Geography Explorer (names/dates/transfers/confidence; boundary polygons only when verified).
- DOI per release (Zenodo), dataset versioning, Parquet/GeoJSON downloads, observation-level provenance export.
- Nav consolidation 9→6: plausible but Sobir just approved separate Historical districts tab and current structure; proposal-first with screenshot, his decision.
- Shared geography registry with Ochiq Tuman (SOATO etc.) — medium-term, identifiers only, no mahalla inference.

### (c) Already done (reviewer missed)
- Search (4 languages, spelling-folding), compare-two-regions + national comparator, shareable URL state, per-chart CSV, compact source lines, map-first home, mini-maps, census stepper, truncation/missing-never-zero, 1939 disclosure review, licence architecture per component, JS smoke tests, sitemap/canonical/hreflang, declutter pass. Fractionalization published nationally with definition/formula. ORCID: see flag below.

### (d) Reject / do not do
- Relabel 2026 as preliminary — demonstrably wrong (above).
- Dot-density geography — fabricates settlement at our scale (already rejected in benchmarking).
- Dominant-group headline map — near-monochrome (Uzbeks plurality in all 14 units); only as margin-aware analytical layer.
- Harmonised-geography reconstruction / contemporary-territory historical series as published data — high fabrication risk; only where documented reconstruction with confidence, roadmap research, never synthetic.
- Mahalla-level ethnicity inference — integrity breach, reviewer agrees.
- Rainbow/illustrative colour breaks; annual interpolation; religion-by-ethnicity; group photos/stereotypical colours.
- **ORCID 0000-0002-2561-3589**: reviewer asserts it is Sobir's — **verify with Sobir before publishing anywhere**; do not add on reviewer's say-so.

## 3. Prioritised plan
- **Phase A (days):** metadata table + final-source links; denominator caption; adaptive classification mode; status chips; corrections register + citation formats; key-indicators strip (Sobir-approved design).
- **Phase B (weeks):** publish regional diversity/LQ analytics + sex/urban-rural in profiles; proportional circles; comparability status in schema/Trends; community profile sections from in-hand data.
- **Phase C (roadmap):** historical geography explorer, 1897/1924, regional Soviet tables hunt, DOI/versioning, nav redesign proposal, Ochiq Tuman registry link.
