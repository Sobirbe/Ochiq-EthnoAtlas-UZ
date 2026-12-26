#!/usr/bin/env python3
"""Tranche 7: processed dataset, registry expansion, first descriptive analysis.

Inputs: data/interim/observations_*.csv (local, derived; redistribution terms
unverified). Outputs: data/processed/historical_ethnicity.csv,
analysis/analytical_results.csv, analysis/figures/*.png,
reports/validation_report.md, reports/digitization_log.csv,
analysis/first_analysis.md. Derived CSVs/figures stay local (gitignored).
No interpolation, no causal claims; 2026 = preliminary results, 7 named
groups + Other (publication truncation).
"""
import csv, math, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ethnoatlas.indicators import (fractionalization, herfindahl, shannon,
    effective_number_shannon, effective_number_simpson, location_quotient)

ROOT = Path(__file__).resolve().parents[1]
def read(p): return list(csv.DictReader(open(ROOT / p, encoding="utf-8")))
def write(p, rows, fields):
    (ROOT / p).parent.mkdir(parents=True, exist_ok=True)
    with open(ROOT / p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

obs = []
for name in ["observations_1926_uzssr", "observations_1939_uzssr", "observations_2026_regions"]:
    obs += read(f"data/interim/{name}.csv")
for r in obs:
    r["population_count"] = int(r["population_count"]); r["denominator"] = int(r["denominator"])
    r["population_share"] = round(r["population_count"] / r["denominator"], 8)
write("data/processed/historical_ethnicity.csv", obs, list(obs[0].keys()))

# --- Registry expansion: crosswalk from actual category lists ---
reg = read("data/metadata/ethnicity_registry.csv")
by_class = defaultdict(dict)
for r in reg: by_class[r["classification_version"]][r["group_id"]] = r
cross = read("data/metadata/ethnicity_crosswalk.csv")
seen = {(c["group_id"], c["from_classification"], c["to_classification"]) for c in cross}
added = 0
pairs = [("census1926", "census1939"), ("census1939", "census1989"),
         ("census1989", "census2026_published7"), ("census1939", "census2026_published7")]
named2026 = set(by_class["census2026_published7"]) - {"eth_other"}
for a, b in pairs:
    for gid, r in by_class[a].items():
        if (gid, a, b) in seen: continue
        if gid in by_class[b]:
            rel, note = "same group_id in both classifications (provisional)", \
                "Label continuity only; questionnaire wording/coding not yet compared; territory differs by census"
        elif b == "census2026_published7" and gid not in named2026:
            rel, note = "named earlier, inside 2026 published residual (Other)", \
                "Publication truncation in preliminary 7+Other table, NOT disappearance; full 2026 list not yet located"
        else:
            rel, note = "no same-id category in later classification", \
                "May reflect reclassification/merger/renaming; harmonisation not assessed — do not treat as zero"
        cross.append(dict(group_id=gid, from_classification=a, to_classification=b,
                          relation=rel, notes=note,
                          source_reference="Ingested category lists 1926/1939 (Demoscope), 1989 (Fedorko 2020), 2026 preliminary p.62 (NSC)"))
        added += 1
write("data/metadata/ethnicity_crosswalk.csv", cross, list(cross[0].keys()))

# --- Geography expansion: 1939 oblasts/districts as documented ---
geo = read("data/metadata/geography_registry.csv")
geo_ids = {g["geographic_id"] for g in geo}
inv = read("data/interim/inventory_1939_workbook_uzssr.csv")
oblast_ids = {}
for i, ob in enumerate(sorted({r["oblast"] for r in inv}), 1):
    oid = f"uzssr1939_oblast_{i:02d}"; oblast_ids[ob] = oid
    if oid not in geo_ids:
        geo.append(dict(geographic_id=oid, geographic_level="oblast (1939)", parent_id="uzb_ssr_1939",
            name_en="", name_uz_latn="", name_uz_cyrl="", name_ru=ob, name_kaa_latn="",
            official_code_soato="", capital_en="", boundary_version="uzbek_ssr_1939",
            validity_period="1939 census", source_reference="Demoscope ussr_nac_39_ra.xls (RGAE f.1562), Uzbek SSR rows",
            verification_status="verified as published label; no mapping to modern regions asserted"))
level = {"0t": "oblast total row (1939)", "1u": "city (1939)", "2r": "district (1939)"}
for i, r in enumerate(inv, 1):
    gid = f"uzssr1939_unit_{i:03d}"
    if gid in geo_ids: continue
    geo.append(dict(geographic_id=gid, geographic_level=level.get(r["ter_code"], "unit (1939)"),
        parent_id=oblast_ids[r["oblast"]], name_en="", name_uz_latn="", name_uz_cyrl="",
        name_ru=r["district"] + (f" ({r['ter']})" if r["ter"] else ""), name_kaa_latn="",
        official_code_soato="", capital_en="", boundary_version="uzbek_ssr_1939",
        validity_period="1939 census", source_reference="Demoscope ussr_nac_39_ra.xls (RGAE f.1562), Uzbek SSR rows",
        verification_status="verified as published label; district publication gated by disclosure review; no modern-boundary mapping"))
write("data/metadata/geography_registry.csv", geo, list(geo[0].keys()))

# --- Analysis ---
nat = {y: [r for r in obs if r["census_year"] == str(y) and r["geographic_level"] == "country"]
       for y in (1926, 1939, 2026)}
results = []
def add(**kw): results.append(kw)
for y, rows in nat.items():
    counts = [r["population_count"] for r in rows]; denom = rows[0]["denominator"]
    for r in sorted(rows, key=lambda x: -x["population_count"])[:15]:
        add(table="national_top15", census_year=y, geography=r["geographic_id"], group_id=r["group_id"],
            label=r["original_group_label"], count=r["population_count"], denominator=denom,
            share_pct=round(100 * r["population_count"] / denom, 3), value="", note=r["notes"])
    add(table="national_diversity", census_year=y, geography=rows[0]["geographic_id"], group_id="",
        label=f"k={len(rows)} published categories", count=sum(counts), denominator=denom, share_pct="",
        value=f"F={fractionalization(counts):.4f}; H={herfindahl(counts):.4f}; Shannon={shannon(counts):.4f}; "
              f"effN_shannon={effective_number_shannon(counts):.2f}; effN_simpson={effective_number_simpson(counts):.2f}",
        note="As-published categories; 2026 truncated to 7+Other so diversity is a lower bound and not comparable with full-list years; 1926 incl. Tajik ASSR excl. Karakalpakstan, citizens only in categories")
# matched-group change (same group_id), descriptive only
for gid in sorted(set.intersection(*[{r["group_id"] for r in nat[y]} for y in nat])):
    s = {y: next(r for r in nat[y] if r["group_id"] == gid) for y in nat}
    add(table="matched_group_change", census_year="1926-1939-2026", geography="national (territory differs)",
        group_id=gid, label=s[2026]["original_group_label"],
        count=f"{s[1926]['population_count']} / {s[1939]['population_count']} / {s[2026]['population_count']}",
        denominator=f"{s[1926]['denominator']} / {s[1939]['denominator']} / {s[2026]['denominator']}",
        share_pct=" / ".join(f"{100*s[y]['population_count']/s[y]['denominator']:.2f}" for y in (1926, 1939, 2026)),
        value=f"pp 1926-39 {100*(s[1939]['population_count']/s[1939]['denominator']-s[1926]['population_count']/s[1926]['denominator']):+.2f}; "
              f"pp 1939-2026 {100*(s[2026]['population_count']/s[2026]['denominator']-s[1939]['population_count']/s[1939]['denominator']):+.2f}",
        note="Territory and classification differ (1926 incl. Tajik ASSR excl. Karakalpakstan); descriptive only, no cause allocated; 2026 preliminary")
# 2026 regional
reg2026 = [r for r in obs if r["census_year"] == "2026"]
nat2026 = {r["group_id"]: r for r in nat[2026]}
geo_names = {g["geographic_id"]: g["name_en"] or g["name_ru"] for g in geo}
for gid_geo in sorted({r["geographic_id"] for r in reg2026}):
    rows = [r for r in reg2026 if r["geographic_id"] == gid_geo]
    counts = [r["population_count"] for r in rows]; denom = rows[0]["denominator"]
    for r in rows:
        lq = location_quotient(r["population_count"], denom,
                               nat2026[r["group_id"]]["population_count"], nat2026[r["group_id"]]["denominator"])
        add(table="regional_2026", census_year=2026, geography=geo_names.get(gid_geo, gid_geo),
            group_id=r["group_id"], label=r["original_group_label"], count=r["population_count"],
            denominator=denom, share_pct=round(100 * r["population_count"] / denom, 3),
            value=f"LQ={lq:.2f}" if lq else "", note="Preliminary results p.62; 7 named groups + Other")
    add(table="regional_diversity_2026", census_year=2026, geography=geo_names.get(gid_geo, gid_geo),
        group_id="", label="k=8 published categories", count=sum(counts), denominator=denom, share_pct="",
        value=f"F={fractionalization(counts):.4f}; effN_simpson={effective_number_simpson(counts):.2f}",
        note="Truncation caveat: 7+Other, lower-bound diversity")
write("analysis/analytical_results.csv", results,
      ["table", "census_year", "geography", "group_id", "label", "count", "denominator", "share_pct", "value", "note"])

# --- Figures (local only) ---
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
figdir = ROOT / "analysis/figures"; figdir.mkdir(parents=True, exist_ok=True)
groups = ["eth_uzbek", "eth_tajik", "eth_russian", "eth_kazakh", "eth_karakalpak", "eth_kyrgyz", "eth_turkmen"]
labels = ["Uzbeks", "Tajiks", "Russians", "Kazakhs*", "Karakalpaks", "Kyrgyz", "Turkmens"]
fig, ax = plt.subplots(figsize=(9, 5))
x = range(len(groups)); w = 0.27
for j, y in enumerate((1926, 1939, 2026)):
    vals = []
    for gid in groups:
        r = next((r for r in nat[y] if r["group_id"] == gid), None)
        vals.append(100 * r["population_count"] / r["denominator"] if r else 0)
    ax.bar([i + (j - 1) * w for i in x], vals, w, label=str(y))
ax.set_xticks(list(x)); ax.set_xticklabels(labels, rotation=20, ha="right")
ax.set_ylabel("Share of published total (%)"); ax.legend(title="Census")
ax.set_title("National ethnic composition, published categories\n1926 (incl. Tajik ASSR, excl. Karakalpakstan) · 1939 · 2026 preliminary (7+Other)\n*1926 Kazakhs under historical label 'Казаки' not merged; shown 0 = not same-id category")
fig.tight_layout(); fig.savefig(figdir / "fig1_national_shares.png", dpi=150); plt.close(fig)

regs = [g for g in sorted({r["geographic_id"] for r in reg2026}) if g != "uzb"]
fig, ax = plt.subplots(figsize=(9, 6))
uz = [100 * next(r for r in reg2026 if r["geographic_id"] == g and r["group_id"] == "eth_uzbek")["population_count"]
      / next(r for r in reg2026 if r["geographic_id"] == g)["denominator"] for g in regs]
order = sorted(range(len(regs)), key=lambda i: uz[i])
ax.barh([geo_names.get(regs[i], regs[i]) for i in order], [uz[i] for i in order])
ax.set_xlabel("Ethnic Uzbeks, % of regional population (denominator: regional total)")
ax.set_title("2026 preliminary census: Uzbek share by region (p.62, 7 named groups + Other)")
fig.tight_layout(); fig.savefig(figdir / "fig2_2026_regional_uzbek_share.png", dpi=150); plt.close(fig)
print(f"obs={len(obs)} crosswalk_added={added} geo_rows={len(geo)} results={len(results)}")
