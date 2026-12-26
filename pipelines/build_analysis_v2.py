#!/usr/bin/env python3
"""Phase 8 analysis v2 (tranche 10): national series 1926-2026 and
regional 2021 estimate vs 2026 census comparison.

Reads data/processed/historical_ethnicity.csv (local). Writes
analysis/historical_demographic_report.md,
analysis/analytical_results.csv and analysis/figures/*.png (local,
gitignored). Descriptive only: no interpolation between observation
years, no causal claims. Absent from a published list = not separately
published, never zero (reported zeros stay zero). The 2021 figures are
an administrative estimate (1 Jan 2021 inferred), not a census; 2026
publishes 7 named groups + other only, so diversity indices on
as-published categories are not comparable across truncation levels —
a common-7+rest aggregation is reported alongside as a sensitivity.
"""
import csv, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipelines"))
from ethnoatlas.indicators import (fractionalization, herfindahl, shannon,
    effective_number_shannon, effective_number_simpson, location_quotient)

YEARS = [1926, 1939, 1959, 1970, 1979, 1989, 2021, 2026]
YEAR_META = {
    1926: ("1926 census, Uzbek SSR incl. Tajik ASSR, excl. Karakalpakstan",
           "17 Dec 1926", "Demoscope ussr_nac_26 reg=6"),
    1939: ("1939 census, Uzbek SSR", "17 Jan 1939",
           "Demoscope sng_nac_39 reg=8"),
    1959: ("1959 census, Uzbek SSR", "15 Jan 1959",
           "Demoscope sng_nac_59 reg=13"),
    1970: ("1970 census, Uzbek SSR", "15 Jan 1970",
           "Demoscope sng_nac_70 reg=4"),
    1979: ("1979 census, Uzbek SSR", "17 Jan 1979",
           "Demoscope sng_nac_79 reg=4"),
    1989: ("1989 census, Uzbek SSR", "12 Jan 1989",
           "Demoscope sng_nac_89 reg=4"),
    2021: ("2021 administrative ESTIMATE (not a census), Republic of "
           "Uzbekistan", "1 Jan 2021 (inferred)",
           "data.egov.uz dataset 2-001-1779 (CC BY-SA 4.0, attribution/link)"),
    2026: ("2026 census final results, Republic of Uzbekistan, "
           "7 named groups + other", "15 Jan 2026",
           "NSC final table 2.1 (CC BY 4.0, attribution + www.stat.uz)"),
}
MAJORS = [("eth_uzbek", "Uzbeks"), ("eth_tajik", "Tajiks"),
          ("eth_russian", "Russians"), ("eth_kazakh", "Kazakhs"),
          ("eth_karakalpak", "Karakalpaks"), ("eth_kyrgyz", "Kyrgyz"),
          ("eth_turkmen", "Turkmens"), ("eth_tatar", "Tatars"),
          ("eth_korean", "Koreans"), ("eth_ukrainian", "Ukrainians")]
# Year-specific group_ids for a major group under its published aggregate /
# historical label (see ethnicity_crosswalk.csv).
SPECIAL_ID = {(1926, "eth_kazakh"): "eth1926_kazaki",
              (1959, "eth_tatar"): "eth1959_tatary_i_tatary_krymskie"}
NAMED7 = ["eth_uzbek", "eth_karakalpak", "eth_kazakh", "eth_tajik",
          "eth_kyrgyz", "eth_russian", "eth_turkmen"]
REGIONS = ["uzb_qr", "uzb_andijon", "uzb_buxoro", "uzb_jizzax",
           "uzb_qashqadaryo", "uzb_navoiy", "uzb_namangan",
           "uzb_samarqand", "uzb_surxondaryo", "uzb_sirdaryo",
           "uzb_toshkent", "uzb_fargona", "uzb_xorazm", "uzb_toshkent_sh"]


def read(p):
    with open(ROOT / p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def fmt(n):
    return f"{n:,}"


def main():
    obs = read("data/processed/historical_ethnicity.csv")
    geo_names = {r["geographic_id"]: r["name_en"]
                 for r in read("data/metadata/geography_registry.csv")}
    # total-population ethnicity cells only (no sex/urban/mother-tongue rows)
    base = [r for r in obs if r["sex"] == "total"
            and r["urban_rural"] == "total" and not r["mother_tongue_label"]]
    nat = {}
    for y in YEARS:
        rows = [r for r in base if int(r["census_year"]) == y
                and r["geographic_level"] == "country"]
        assert rows, y
        nat[y] = rows
    denom = {y: int(nat[y][0]["denominator"]) for y in YEARS}

    def major_row(y, gid):
        want = SPECIAL_ID.get((y, gid), gid)
        return next((r for r in nat[y] if r["group_id"] == want), None)

    def share(y, gid):
        r = major_row(y, gid)
        return (100 * int(r["population_count"]) / denom[y]
                if r else None)

    def common7_counts(rows, year):
        """7 named groups + aggregated rest (sensitivity aggregation)."""
        counts, rest = [], 0
        by_id = {r["group_id"]: int(r["population_count"]) for r in rows}
        for gid in NAMED7:
            want = SPECIAL_ID.get((year, gid), gid)
            counts.append(by_id.get(want, 0))
        rest = sum(by_id.values()) - sum(counts)
        return counts + [rest]

    results = []

    def add(**kw):
        results.append(kw)

    # --- national major-group series ---
    for y in YEARS:
        src = f"{YEAR_META[y][2]}; denominator = published total " \
              f"{fmt(denom[y])}; reference {YEAR_META[y][1]}"
        for gid, label in MAJORS:
            r = major_row(y, gid)
            if r is None:
                add(table="national_series_major", census_year=y,
                    geography="national", group_id=gid, label=label,
                    count="", denominator=denom[y], share_pct="",
                    value="not separately published",
                    note=f"Inside residual other (publication truncation), "
                         f"never zero. {src}")
            else:
                note = src
                if (y, gid) == (1926, "eth_kazakh"):
                    note = ("1926 published label 'Казаки' = Kazakhs "
                            "(crosswalk resolved_historical_label). " + src)
                if (y, gid) == (1959, "eth_tatar"):
                    note = ("1959 published aggregate 'татары и татары "
                            "крымские' (Tatars incl. Crimean Tatars), not "
                            "Tatars alone. " + src)
                if y == 2021:
                    note = "ADMINISTRATIVE ESTIMATE, not census. " + src
                add(table="national_series_major", census_year=y,
                    geography="national", group_id=gid, label=label,
                    count=int(r["population_count"]), denominator=denom[y],
                    share_pct=round(share(y, gid), 3), value="", note=note)
    # --- national diversity ---
    diversity = {}
    for y in YEARS:
        counts = [int(r["population_count"]) for r in nat[y]]
        c7 = common7_counts(nat[y], y)
        diversity[y] = dict(k=len(counts), total=sum(counts),
                            F=fractionalization(counts),
                            H=herfindahl(counts), S=shannon(counts),
                            effS=effective_number_shannon(counts),
                            effSim=effective_number_simpson(counts),
                            F7=fractionalization(c7))
        add(table="national_diversity", census_year=y, geography="national",
            group_id="", label=f"k={len(counts)} published categories",
            count=sum(counts), denominator=denom[y], share_pct="",
            value=(f"F={diversity[y]['F']:.4f}; H={diversity[y]['H']:.4f}; "
                   f"Shannon={diversity[y]['S']:.4f}; "
                   f"effN_shannon={diversity[y]['effS']:.2f}; "
                   f"effN_simpson={diversity[y]['effSim']:.2f}; "
                   f"F_common7rest={diversity[y]['F7']:.4f}"),
            note=("As-published categories; F not comparable across "
                  "truncation levels (2021 k=22 vs 2026 k=8; splitting a "
                  "residual raises F mechanically). F_common7rest "
                  "aggregates every year to the 2026 named 7 + rest. "
                  + ("1926 categories sum to USSR citizens "
                     f"{fmt(sum(counts))}, denominator incl. foreigners "
                     f"{fmt(denom[y])}. " if y == 1926 else "")
                  + f"{YEAR_META[y][2]}; reference {YEAR_META[y][1]}"))
    # --- regional 2021 vs 2026 ---
    reg = {}
    for y in (2021, 2026):
        for g in REGIONS + ["uzb"]:
            rows = [r for r in base if int(r["census_year"]) == y
                    and r["geographic_id"] == g]
            reg[(y, g)] = rows
    regional = {}
    for g in REGIONS:
        entry = {}
        for y in (2021, 2026):
            rows = reg[(y, g)]
            d = int(rows[0]["denominator"])
            counts = [int(r["population_count"]) for r in rows]
            uz = next(int(r["population_count"]) for r in rows
                      if r["group_id"] == "eth_uzbek")
            top = sorted(rows, key=lambda r: -int(r["population_count"]))[:3]
            entry[y] = dict(denom=d, uz_share=100 * uz / d,
                            F=fractionalization(counts), k=len(counts),
                            F7=fractionalization(common7_counts(rows, y)),
                            top=[(r["original_group_label"],
                                  100 * int(r["population_count"]) / d)
                                 for r in top])
        entry["pp"] = entry[2026]["uz_share"] - entry[2021]["uz_share"]
        regional[g] = entry
        add(table="regional_2021_vs_2026", census_year="2021-2026",
            geography=geo_names[g], group_id="eth_uzbek", label="Uzbeks",
            count="", denominator=f"{entry[2021]['denom']} / "
                                   f"{entry[2026]['denom']}",
            share_pct=f"{entry[2021]['uz_share']:.2f} / "
                      f"{entry[2026]['uz_share']:.2f}",
            value=(f"pp change {entry['pp']:+.2f}; "
                   f"F2021(k=22)={entry[2021]['F']:.4f} "
                   f"F2026(k=8)={entry[2026]['F']:.4f} "
                   f"F_common7rest 2021={entry[2021]['F7']:.4f} "
                   f"2026={entry[2026]['F7']:.4f}; largest 2021: "
                   + ", ".join(f"{l} {s:.1f}%" for l, s in entry[2021]["top"])
                   + "; largest 2026: "
                   + ", ".join(f"{l} {s:.1f}%" for l, s in entry[2026]["top"])),
            note=("ESTIMATE (1 Jan 2021 inferred, data.egov.uz "
                  "2-001-1779) vs CENSUS (15 Jan 2026, NSC final 2.1): "
                  "differences mix measurement/base and demographic "
                  "change; no causal reading. Denominators = regional "
                  "totals. F not comparable across k=22 vs k=8; "
                  "F_common7rest is the structural sensitivity."))
    # --- 2026 regional location quotients (final) ---
    nat26 = {r["group_id"]: r for r in nat[2026]}
    for g in REGIONS:
        rows = reg[(2026, g)]
        d = int(rows[0]["denominator"])
        for r in rows:
            lq = location_quotient(int(r["population_count"]), d,
                                   int(nat26[r["group_id"]]
                                       ["population_count"]), denom[2026])
            add(table="regional_2026_final", census_year=2026,
                geography=geo_names[g], group_id=r["group_id"],
                label=r["original_group_label"],
                count=int(r["population_count"]), denominator=d,
                share_pct=round(100 * int(r["population_count"]) / d, 3),
                value=f"LQ={lq:.2f}" if lq else "",
                note="NSC 2026 final table 2.1; denominator = regional "
                     "total; reference 15 Jan 2026; 7 named + other")
    # --- 2026 national sex / urban / mother tongue ---
    for gid, label in [(g, l) for g, l in MAJORS if g in NAMED7] + \
                      [("eth_other", "other")]:
        fem = next(r for r in obs if r["table_id"] == "2.3"
                   and r["geographic_id"] == "uzb" and r["group_id"] == gid
                   and r["sex"] == "female")
        urb = next(r for r in obs if r["table_id"] == "2.4"
                   and r["geographic_id"] == "uzb" and r["group_id"] == gid
                   and r["urban_rural"] == "urban")
        gtotal = int(nat26[gid]["population_count"])
        add(table="national_2026_sex_urban", census_year=2026,
            geography="national", group_id=gid, label=label, count=gtotal,
            denominator=denom[2026],
            share_pct=round(100 * gtotal / denom[2026], 3),
            value=(f"female {100*int(fem['population_count'])/gtotal:.1f}% "
                   f"of group; urban "
                   f"{100*int(urb['population_count'])/gtotal:.1f}% of group"),
            note="NSC 2026 final tables 2.3/2.4; reference 15 Jan 2026")
        mt = [r for r in obs if r["table_id"] == "2.10"
              and r["geographic_id"] == "uzb" and r["group_id"] == gid]
        for r in sorted(mt, key=lambda r: -int(r["population_count"])):
            add(table="national_2026_mother_tongue", census_year=2026,
                geography="national", group_id=gid, label=label,
                count=int(r["population_count"]), denominator=gtotal,
                share_pct=round(100 * int(r["population_count"]) / gtotal, 3),
                value=f"mother tongue: {r['mother_tongue_label']}",
                note="NSC 2026 final table 2.10; denominator = ethnic-"
                     "group total; reference 15 Jan 2026")

    fields = ["table", "census_year", "geography", "group_id", "label",
              "count", "denominator", "share_pct", "value", "note"]
    with open(ROOT / "analysis/analytical_results.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader()
        w.writerows(results)
    print(f"analytical_results.csv: {len(results)} rows")

    figures(nat, denom, share, regional, geo_names)
    report(nat, denom, share, diversity, regional, geo_names, obs)


def figures(nat, denom, share, regional, geo_names):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figdir = ROOT / "analysis/figures"; figdir.mkdir(parents=True,
                                                     exist_ok=True)
    # Fig 3: national major-group shares, two panels
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    for gid, label in MAJORS:
        xs, ys = [], []
        for y in YEARS:
            s = share(y, gid)
            if s is not None:
                xs.append(y); ys.append(s)
        ax = axes[0] if gid == "eth_uzbek" else axes[1]
        ax.plot(xs, ys, marker="o", linestyle="none", label=label)
        if 2021 in xs:  # estimate marker hollow
            ax.plot([2021], [ys[xs.index(2021)]], marker="o",
                    markerfacecolor="white", markeredgewidth=2,
                    markersize=11, color=ax.lines[-1].get_color())
    axes[0].set_ylabel("Uzbeks, % of published total")
    axes[0].legend(loc="lower right")
    axes[1].set_ylabel("Share of published total (%)")
    axes[1].set_xlabel("Observation year (no interpolation between "
                       "observations; hollow marker = 2021 estimate)")
    axes[1].legend(ncol=3, fontsize=8)
    for ax in axes:
        ax.grid(alpha=0.3)
        ax.set_xticks(YEARS)
    fig.suptitle("National ethnic composition, major groups, 1926-2026\n"
                 "Denominator: published total each year. 1926 incl. Tajik\n"
                 "ASSR, excl. Karakalpakstan; 1939-1989 Uzbek SSR; 2021\n"
                 "administrative estimate (1 Jan 2021 inferred); 2026 census\n"
                 "final (15 Jan 2026, 7 named + other; Tatars/Koreans/\n"
                 "Ukrainians not separately published in 2026).\n"
                 "Sources: Demoscope republic tables; data.egov.uz\n"
                 "2-001-1779; NSC 2026 final table 2.1",
                 fontsize=9)
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    fig.savefig(figdir / "fig3_national_major_shares.png", dpi=150)
    plt.close(fig)
    # Fig 4: regional Uzbek share dumbbell 2021 estimate vs 2026 census
    order = sorted(REGIONS, key=lambda g: regional[g][2026]["uz_share"])
    fig, ax = plt.subplots(figsize=(10, 7))
    for i, g in enumerate(order):
        a, b = regional[g][2021]["uz_share"], regional[g][2026]["uz_share"]
        ax.plot([a, b], [i, i], color="grey", alpha=0.6, zorder=1)
        ax.scatter([a], [i], marker="o", facecolors="none",
                   edgecolors="tab:blue", s=70, zorder=2,
                   label="2021 estimate" if i == 0 else "")
        ax.scatter([b], [i], marker="o", color="tab:orange", s=55,
                   zorder=2, label="2026 census final" if i == 0 else "")
        ax.text(max(a, b) + 0.7, i, f"{regional[g]['pp']:+.1f} pp",
                va="center", fontsize=8)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([geo_names[g] for g in order])
    ax.set_xlabel("Ethnic Uzbeks, % of regional total (denominator: "
                  "regional population)")
    ax.set_xlim(35, 108)
    ax.grid(axis="x", alpha=0.3)
    ax.legend()
    ax.set_title("Uzbek share by region: 2021 administrative estimate\n"
                 "(1 Jan 2021 inferred, data.egov.uz 2-001-1779) vs\n"
                 "2026 census final (15 Jan 2026, NSC table 2.1)\n"
                 "Estimate-vs-census differences mix measurement/base\n"
                 "and demographic change - not a pure trend",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(figdir / "fig4_regional_uzbek_share_2021_2026.png",
                dpi=150)
    plt.close(fig)
    print("figures: fig3_national_major_shares.png, "
          "fig4_regional_uzbek_share_2021_2026.png")


def report(nat, denom, share, diversity, regional, geo_names, obs):
    L = []
    add = L.append
    add("# Historical demographic report — EthnoAtlas UZ (Phase 8, v2)")
    add("")
    add("Generated by `pipelines/build_analysis_v2.py` from "
        "`data/processed/historical_ethnicity.csv`; machine-readable "
        "results in `analysis/analytical_results.csv`, figures in "
        "`analysis/figures/` (derived files held local). Descriptive "
        "only: **no interpolation** between observation years and **no "
        "causal claims**. A group absent from a published list is *not "
        "separately published* (inside the residual), never zero; "
        "reported zeros stay zero.")
    add("")
    add("> **Measurement warning.** The series mixes censuses (1926, "
        "1939, 1959, 1970, 1979, 1989, 2026) with a **2021 "
        "administrative estimate** (data.egov.uz 2-001-1779; 1 Jan 2021 "
        "inferred; methodology undocumented). Territory also changes "
        "(1926 includes the Tajik ASSR and excludes Karakalpakstan; "
        "1939–1989 Uzbek SSR; 2021/2026 Republic of Uzbekistan). "
        "Differences between adjacent observations therefore mix "
        "demographic change, migration, reclassification, boundary "
        "change and measurement differences; components are not "
        "decomposed here.")
    add("")
    add("## Sources, denominators, reference dates")
    add("")
    add("| Year | Observation | Reference date | Denominator (published "
        "total) | Source |")
    add("|---|---|---|---|---|")
    for y in YEARS:
        add(f"| {y}{' (estimate)' if y == 2021 else ''} | "
            f"{YEAR_META[y][0]} | {YEAR_META[y][1]} | {fmt(denom[y])} | "
            f"{YEAR_META[y][2]} |")
    add("")
    add("1926 published categories sum to 5,267,658 USSR citizens; the "
        "denominator 5,272,801 adds 5,143 foreigners. Ethnic-table "
        "totals for 1970/1989 differ from present-population totals in "
        "other tables (unresolved, see ingestion reports); shares use "
        "the ethnic-table total throughout.")
    add("")
    add("## National composition: major groups")
    add("")
    add("Table 1. Share of published total (%). Source/denominator/"
        "reference date per year as in the table above. `n.s.p.` = not "
        "separately published (inside residual other).")
    add("")
    add("| Group | " + " | ".join(
        f"{y}{' est.' if y == 2021 else ''}" for y in YEARS) + " |")
    add("|---|" + "---|" * len(YEARS))
    for gid, label in MAJORS:
        cells = []
        for y in YEARS:
            s = share(y, gid)
            cells.append("n.s.p." if s is None else f"{s:.2f}")
        add(f"| {label} | " + " | ".join(cells) + " |")
    add("")
    add("Notes: 1926 Kazakhs under the historical label «Казаки» "
        "(crosswalk `resolved_historical_label`). 1959 Tatars are the "
        "published aggregate «татары и татары крымские» (incl. Crimean "
        "Tatars). 2026 publishes 7 named groups + other only, so "
        "Tatars, Koreans and Ukrainians are inside `other` — their "
        "2021 estimate counts (Tatars 187,330; Koreans 174,210; "
        "Ukrainians 67,869) show the residual is not negligible.")
    add("")
    add("Table 2. Counts (persons), same sources/denominators/dates as "
        "Table 1.")
    add("")
    add("| Group | " + " | ".join(
        f"{y}{' est.' if y == 2021 else ''}" for y in YEARS) + " |")
    add("|---|" + "---|" * len(YEARS))
    for gid, label in MAJORS:
        cells = []
        for y in YEARS:
            r = next((r for r in nat[y]
                      if r["group_id"] == SPECIAL_ID.get((y, gid), gid)),
                     None)
            cells.append("n.s.p." if r is None
                         else fmt(int(r["population_count"])))
        add(f"| {label} | " + " | ".join(cells) + " |")
    add("")
    uz = {y: share(y, "eth_uzbek") for y in YEARS}
    add(f"The Uzbek share rises from {uz[1926]:.1f}% (1926, territory "
        f"incl. Tajik ASSR) and {uz[1939]:.1f}% (1939) through "
        f"{uz[1959]:.1f}% (1959), {uz[1970]:.1f}% (1970), "
        f"{uz[1979]:.1f}% (1979) and {uz[1989]:.1f}% (1989) to "
        f"{uz[2021]:.1f}% in the 2021 estimate and {uz[2026]:.1f}% in "
        "the 2026 census. The 1926→1939 Tajik share fall "
        f"({share(1926,'eth_tajik'):.1f}% → {share(1939,'eth_tajik'):.1f}%) "
        "and Karakalpak rise are inseparable from territorial change. "
        "Russian and Tatar shares peak in the Soviet censuses and are "
        "far lower by 2021/2026; how much is migration, mortality, "
        "reclassification or measurement is not decomposed here.")
    add("")
    add("![Figure 1](figures/fig3_national_major_shares.png)")
    add("")
    add("*Figure 1. Major-group shares of the published total, "
        "1926–2026. Denominator: published total each year (see source "
        "table). 2021 is an administrative estimate (hollow marker); "
        "2026 is census final, 7 named + other. No interpolation "
        "between observations. Sources: Demoscope republic tables; "
        "data.egov.uz 2-001-1779; NSC 2026 final table 2.1.*")
    add("")
    add("## Diversity indices")
    add("")
    add("Table 3. Fractionalization F = 1 − Σ p², Herfindahl H = Σ p², "
        "Shannon entropy and effective numbers, on as-published "
        "categories (k), plus F on a common aggregation (2026 named 7 "
        "+ aggregated rest) for every year. Denominator: published "
        "total (1926: categories sum to citizens, see note above); "
        "sources/dates as in the source table.")
    add("")
    add("| Year | k | F | H | Shannon | eff. N (Shannon) | eff. N "
        "(Simpson) | F common-7+rest |")
    add("|---|---|---|---|---|---|---|---|")
    for y in YEARS:
        d = diversity[y]
        add(f"| {y}{' est.' if y == 2021 else ''} | {d['k']} | "
            f"{d['F']:.3f} | {d['H']:.3f} | {d['S']:.3f} | "
            f"{d['effS']:.2f} | {d['effSim']:.2f} | {d['F7']:.3f} |")
    add("")
    add("**Comparability caveat (prominent):** F on as-published "
        "categories is **not comparable across truncation levels** — "
        "2021 has k=22 categories, 2026 only k=8 (7 + other), and "
        "splitting a residual raises F mechanically, so the 2026 value "
        "is a lower bound relative to a full list. The common-7+rest "
        "column removes that structural difference but not territory "
        "or measurement differences (2021 estimate vs censuses). "
        "Diversity indices measure compositional heterogeneity only — "
        "not harmony, conflict or integration.")
    add("")
    add("## Regional comparison: 2021 estimate vs 2026 census")
    add("")
    add("> **Estimate-vs-census caveat.** 2021 is an administrative "
        "estimate (1 Jan 2021 inferred, total 34,558,891) and 2026 a "
        "census (15 Jan 2026, total 39,047,321): the national total "
        "differs by +4,488,430 (+13.0%) over five years, while several "
        "named groups are *smaller* in the census than in the estimate "
        "(e.g. Tajiks, Kazakhs, Kyrgyz, Russians nationally). Regional "
        "changes below therefore cannot be read as demographic change "
        "alone; base, coverage and classification differences are "
        "unquantified. No causal claims are made.")
    add("")
    add("Table 4. By region: Uzbek share (denominator = regional "
        "total), change in percentage points, fractionalization "
        "as-published (k=22 in 2021, k=8 in 2026 — not comparable) and "
        "on the common-7+rest aggregation, and the three largest "
        "published categories each year. Sources: data.egov.uz "
        "2-001-1779 (2021 estimate) and NSC 2026 final table 2.1 "
        "(2026 census); reference dates 1 Jan 2021 (inferred) and "
        "15 Jan 2026.")
    add("")
    add("| Region | Uzbek % 2021 est. | Uzbek % 2026 | pp | F 2021 "
        "(k=22) | F 2026 (k=8) | F common-7+rest 2021 → 2026 | Largest "
        "2021 | Largest 2026 |")
    add("|---|---|---|---|---|---|---|---|---|")
    for g in REGIONS:
        e = regional[g]
        top21 = ", ".join(f"{l} {s:.1f}%" for l, s in e[2021]["top"])
        top26 = ", ".join(f"{l} {s:.1f}%" for l, s in e[2026]["top"])
        add(f"| {geo_names[g]} | {e[2021]['uz_share']:.2f} | "
            f"{e[2026]['uz_share']:.2f} | {e['pp']:+.2f} | "
            f"{e[2021]['F']:.3f} | {e[2026]['F']:.3f} | "
            f"{e[2021]['F7']:.3f} → {e[2026]['F7']:.3f} | {top21} | "
            f"{top26} |")
    add("")
    hi = max(REGIONS, key=lambda g: regional[g]["pp"])
    lo = min(REGIONS, key=lambda g: regional[g]["pp"])
    add(f"The Uzbek share is higher in the 2026 census than in the "
        f"2021 estimate in every region; the gap is largest in "
        f"{geo_names[hi]} ({regional[hi]['pp']:+.1f} pp) and smallest "
        f"in {geo_names[lo]} ({regional[lo]['pp']:+.1f} pp). Given the "
        "estimate-vs-census caveat, this pattern is reported as a "
        "measurement-plus-demography difference, not as a trend. "
        "Composition remains most heterogeneous in Karakalpakstan and "
        "Tashkent city/region and most homogeneous in Khorezm, Bukhara "
        "and Andijan on either aggregation.")
    add("")
    add("![Figure 2](figures/fig4_regional_uzbek_share_2021_2026.png)")
    add("")
    add("*Figure 2. Uzbek share of the regional total, 2021 "
        "administrative estimate (1 Jan 2021 inferred, data.egov.uz "
        "2-001-1779) vs 2026 census final (15 Jan 2026, NSC table "
        "2.1). Denominator: regional population. Estimate-vs-census "
        "differences mix measurement/base and demographic change.*")
    add("")
    add("## 2026 census: sex, urban/rural, mother tongue (national)")
    add("")
    add("Table 5. NSC 2026 final tables 2.3/2.4/2.10, reference "
        "15 Jan 2026. Female/urban shares use the ethnic-group total "
        "as denominator; mother-tongue shares likewise.")
    add("")
    add("| Group | % female | % urban | Own language as mother tongue "
        "% | Uzbek as mother tongue % | Russian as mother tongue % |")
    add("|---|---|---|---|---|---|")
    nat26 = {r["group_id"]: int(r["population_count"]) for r in nat[2026]}
    for gid, label in [(g, l) for g, l in MAJORS if g in NAMED7] + \
                      [("eth_other", "other")]:
        gtotal = nat26[gid]
        fem = next(int(r["population_count"]) for r in obs
                   if r["table_id"] == "2.3" and r["geographic_id"] == "uzb"
                   and r["group_id"] == gid and r["sex"] == "female")
        urb = next(int(r["population_count"]) for r in obs
                   if r["table_id"] == "2.4" and r["geographic_id"] == "uzb"
                   and r["group_id"] == gid and r["urban_rural"] == "urban")
        mt = {r["mother_tongue_label"]: int(r["population_count"])
              for r in obs if r["table_id"] == "2.10"
              and r["geographic_id"] == "uzb" and r["group_id"] == gid}
        own = mt.get("language of own ethnic group")
        def pct(lang):
            return (f"{100*mt[lang]/gtotal:.1f}" if lang in mt
                    else "(own language)")
        add(f"| {label} | {100*fem/gtotal:.1f} | {100*urb/gtotal:.1f} | "
            f"{100*own/gtotal:.1f} | {pct('Uzbek')} | {pct('Russian')} |")
    add("")
    add("Russians and the residual `other` are the most urban and "
        "female-skewed published categories; Kyrgyz and Turkmens the "
        "most rural. Mother-tongue retention (own language) is highest "
        "for Uzbeks and Russians and lowest for Kyrgyz, Tajiks and "
        "Turkmens, with Uzbek the main alternative mother tongue — "
        "descriptive composition only, no assimilation claim is made "
        "from a single cross-section.")
    add("")
    add("## Limitations")
    add("")
    add("- 2026 full ethnic group list unpublished (7 + other); "
        "diversity is a lower bound and named-group series for Tatars, "
        "Koreans, Ukrainians and others stop at the 2021 estimate.")
    add("- 2021 estimate methodology and exact reference date "
        "undocumented; estimate-vs-census differences are not "
        "decomposed.")
    add("- Territory/classification change across 1926–1989 (see "
        "geography and ethnicity crosswalks); label continuity is "
        "provisional, contents may differ.")
    add("- No district-level series yet (1939 district build and 2026 "
        "district release pending); no interpolation between "
        "observations.")
    add("")
    add("Reproducibility: `pipelines/ingest_egov2021_nsc2026final.py` "
        "(ingestion + validation + preliminary-vs-final reconciliation) "
        "then `pipelines/build_analysis_v2.py` (this report, results "
        "CSV, figures).")
    out = ROOT / "analysis/historical_demographic_report.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
