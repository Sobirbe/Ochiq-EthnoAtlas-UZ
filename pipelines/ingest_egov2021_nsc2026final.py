#!/usr/bin/env python3
"""Tranche 10: ingest egov 2021 estimate + NSC 2026 final ethnic tables.

Raw files are user-downloaded third-party data and are parsed ONLY via
/opt/hatch/bin/run-sandboxed (pipelines/parse_egov2021_nsc2026final.py);
this script reads the parsed CSVs in data/interim/ (gitignored).

Sources / licences:
- data.egov.uz dataset 2-001-1779: 21 named groups + other nationalities
  x national + 14 regions, total 34,558,891. Reference date 1 Jan 2021 is
  inferred (dataset metadata has no reference period); it is an
  administrative estimate, NOT a census. Portal terms permit reuse with
  attribution/link; footer CC BY-SA 4.0.
- NSC Population Census 2026 final results, tables 2.1 (ethnicity by
  region), 2.3 (by sex), 2.4 (urban/rural), 2.10 (mother tongue within
  ethnic group): 7 named groups + other only. CC BY 4.0 with attribution
  and link to www.stat.uz. Reference date 15 Jan 2026.

Processed-dataset decision: the 2026 final table 2.1 supersedes the 2026
preliminary observations (data/interim/observations_2026_regions.csv,
retained locally and reconciled cell-by-cell in
reports/tranche10_ingestion.md); preliminary rows are NOT carried into
data/processed/historical_ethnicity.csv, so nothing is double-counted.

Denominators: ethnicity rows use the geography total (sex rows the
geography sex total, urban/rural rows the geography urban/rural total,
mother-tongue rows the ethnic-group total in that geography), so shares
within each cell sum to 100%. Tashkent city rural total is a reported 0,
so its rural rows carry no denominator and no share (undefined, not 0%).
"""
import csv, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipelines"))
from ethnoatlas.schema import Observation, FIELD_NAMES
from ethnoatlas.registries import Registries
from ethnoatlas.validate import validate_observations, totals_check

META = ROOT / "data" / "metadata"
INTERIM = ROOT / "data" / "interim"
RAW_INPUTS = ["data/raw/egov/2-001-1779.csv",
              "data/raw/nsc2026-final/table_2.1_en.csv",
              "data/raw/nsc2026-final/table_2.3_en.csv",
              "data/raw/nsc2026-final/table_2.4_en.csv",
              "data/raw/nsc2026-final/table_2.10_en.csv"]

EGOV_CLASS = "estimate2021_egov"
FINAL_CLASS = "census2026_final_published7"
# egov published label (apostrophes normalised) -> (group_id, EN display).
# EN display is a translation of the published Uzbek label, not a source label.
EGOV_GROUPS = {
    "o'zbek": ("eth_uzbek", "Uzbeks"),
    "qoraqalpoq": ("eth_karakalpak", "Karakalpaks"),
    "rus": ("eth_russian", "Russians"),
    "ukrain": ("eth_ukrainian", "Ukrainians"),
    "belorus": ("eth_belarusian", "Belarusians"),
    "qozoq": ("eth_kazakh", "Kazakhs"),
    "gruzin": ("eth_georgian", "Georgians"),
    "ozarbayjon": ("eth_azerbaijani", "Azerbaijanis"),
    "litvalik": ("eth_lithuanian", "Lithuanians"),
    "moldavan": ("eth_moldovan", "Moldovans"),
    "latish": ("eth_latvian", "Latvians"),
    "qirg'iz": ("eth_kyrgyz", "Kyrgyz"),
    "tojik": ("eth_tajik", "Tajiks"),
    "arman": ("eth_armenian", "Armenians"),
    "turkman": ("eth_turkmen", "Turkmens"),
    "eston": ("eth_estonian", "Estonians"),
    "tatar": ("eth_tatar", "Tatars"),
    "yahudiy": ("eth_jewish", "Jews"),
    "nemis": ("eth_german", "Germans"),
    "koreys": ("eth_korean", "Koreans"),
    "lo'li": ("eth_lyuli", "Lyuli"),
    "boshqa millatlar": ("eth_other", "Other nationalities"),
}
EGOV_GEO = {
    "O’zbekiston Respublikasi *": "uzb",
    "Qoraqalpog’iston Respublikasi": "uzb_qr",
    "Andijon": "uzb_andijon", "Buxoro": "uzb_buxoro",
    "Jizzax": "uzb_jizzax", "Qashqadaryo": "uzb_qashqadaryo",
    "Navoiy": "uzb_navoiy", "Namangan": "uzb_namangan",
    "Samarqand": "uzb_samarqand", "Surxondaryo": "uzb_surxondaryo",
    "Sirdaryo": "uzb_sirdaryo", "Toshkent": "uzb_toshkent",
    "Farg’ona": "uzb_fargona", "Xorazm": "uzb_xorazm",
    "Toshkent sh.": "uzb_toshkent_sh",
}
NSC_GEO = {
    "Republic of Uzbekistan": "uzb",
    "Republic of Karakalpakstan": "uzb_qr",
    "Andijan region": "uzb_andijon", "Bukhara region": "uzb_buxoro",
    "Jizzakh region": "uzb_jizzax", "Kashkadarya region": "uzb_qashqadaryo",
    "Navoi region": "uzb_navoiy", "Namangan region": "uzb_namangan",
    "Samarkand region": "uzb_samarqand",
    "Surkhandarya region": "uzb_surxondaryo",
    "Syrdarya region": "uzb_sirdaryo", "Tashkent region": "uzb_toshkent",
    "Fergana region": "uzb_fargona", "Khorezm region": "uzb_xorazm",
    "Tashkent city": "uzb_toshkent_sh",
}
NSC_GROUPS = {"Uzbeks": "eth_uzbek", "Karakalpaks": "eth_karakalpak",
              "Kazakhs": "eth_kazakh", "Tajiks": "eth_tajik",
              "Kyrgyz": "eth_kyrgyz", "Russians": "eth_russian",
              "Turkmens": "eth_turkmen", "other": "eth_other"}


def norm_apos(s):
    return s.replace("‘", "'").replace("’", "'").replace("`", "'")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader()
        w.writerows({k: r.get(k, "") for k in fields} for r in rows)


def run_parser():
    cmd = ["/opt/hatch/bin/run-sandboxed",
           "--input", "pipelines/parse_egov2021_nsc2026final.py"]
    for p in RAW_INPUTS:
        cmd += ["--input", p]
    cmd += ["--output", "data/interim/parsed_egov2021.csv",
            "--output", "data/interim/parsed_nsc2026final.csv",
            "--", "python3", "pipelines/parse_egov2021_nsc2026final.py"]
    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=ROOT, check=True)


def extend_registry(egov_labels, final_labels):
    eth = read_csv(META / "ethnicity_registry.csv")
    fields = list(eth[0].keys())
    have = {(r["group_id"], r["classification_version"]) for r in eth}
    added = Counter()
    for label in egov_labels:  # source order, labels verbatim
        gid, display = EGOV_GROUPS[norm_apos(label).lower()]
        if (gid, EGOV_CLASS) in have:
            continue
        eth.append({
            "group_id": gid, "original_label": label,
            "original_language": "Uzbek Latin (data.egov.uz file)",
            "display_label_en": display, "census_year": 2021,
            "classification_version": EGOV_CLASS, "parent_category": "",
            "historical_aliases": "",
            "comparability_status": (
                "administrative estimate (1 Jan 2021 inferred), not census "
                "self-identification; same label as a census category does "
                "not imply the same measurement; harmonisation: see "
                "ethnicity_crosswalk.csv"
                + ("; residual category, contents depend on the 21 named "
                   "groups" if gid == "eth_other" else "")),
            "source_reference": (
                "data.egov.uz dataset 2-001-1779 (NSC), retrieved 2026-12-26; "
                "reuse permitted with attribution/link, footer CC BY-SA 4.0"),
            "verification_status": "verified (published table read)"})
        have.add((gid, EGOV_CLASS)); added[EGOV_CLASS] += 1
    for label in final_labels:
        gid = NSC_GROUPS[label]
        if (gid, FINAL_CLASS) in have:
            continue
        eth.append({
            "group_id": gid, "original_label": label,
            "original_language": "English (NSC census2026 final tables)",
            "display_label_en": label, "census_year": 2026,
            "classification_version": FINAL_CLASS, "parent_category": "",
            "historical_aliases": "",
            "comparability_status": (
                "census self-identification (final results, supersedes "
                "preliminary census2026_published7); only 7 named groups "
                "published, full group list not published as of 2026-12-26"
                + ("; residual category, not a group" if gid == "eth_other"
                   else "")),
            "source_reference": (
                "NSC Population Census 2026 final results, tables "
                "2.1/2.3/2.4/2.10 (stat.uz/census2026), retrieved "
                "2026-12-26; CC BY 4.0, attribution + link to www.stat.uz"),
            "verification_status": "verified (published table read)"})
        have.add((gid, FINAL_CLASS)); added[FINAL_CLASS] += 1
    write_csv(META / "ethnicity_registry.csv", fields, eth)
    print("ethnicity_registry rows:", len(eth), "added:", dict(added))
    return len(eth)


def disclosure(count):
    return "flag_small_count" if 0 < count < 5 else "public"


def ingest_egov(geo_levels):
    rows = read_csv(INTERIM / "parsed_egov2021.csv")
    labels = []
    for r in rows:
        if r["group_label"] != "Jami" and r["group_label"] not in labels:
            labels.append(r["group_label"])
    assert len(labels) == 22, labels  # 21 named + other nationalities
    assert {norm_apos(l).lower() for l in labels} == set(EGOV_GROUPS)
    totals = {EGOV_GEO[r["geography_label"]]: int(r["count"])
              for r in rows if r["group_label"] == "Jami"}
    assert len(totals) == 15 and totals["uzb"] == 34558891, totals
    cells = defaultdict(dict)   # geo -> group_id -> (label, count)
    for r in rows:
        if r["group_label"] == "Jami":
            continue
        gid = EGOV_GROUPS[norm_apos(r["group_label"]).lower()][0]
        cells[EGOV_GEO[r["geography_label"]]][gid] = (
            r["group_label"], int(r["count"]))
    checks = []
    for geo, groups in cells.items():
        s = sum(c for _, c in groups.values())
        checks.append((f"egov column sum {geo}", s, totals[geo]))
        assert s == totals[geo], (geo, s, totals[geo])
    for gid in EGOV_GROUPS.values():
        gid = gid[0]
        regional = sum(cells[g][gid][1] for g in cells if g != "uzb")
        checks.append((f"egov regional sum {gid}", regional,
                       cells["uzb"][gid][1]))
        assert regional == cells["uzb"][gid][1], gid
    regional_total = sum(t for g, t in totals.items() if g != "uzb")
    checks.append(("egov regional totals sum", regional_total, totals["uzb"]))
    assert regional_total == totals["uzb"]
    obs = []
    for geo in EGOV_GEO.values():
        for label in labels:
            gid = EGOV_GROUPS[norm_apos(label).lower()][0]
            _, count = cells[geo][gid]
            obs.append(Observation(
                observation_id=f"e2021_{geo}_{gid}",
                source_id="egov_2_001_1779", table_id="2-001-1779",
                reference_date="2021-01-01", census_year=2021,
                geographic_id=geo, geographic_level=geo_levels[geo],
                boundary_version="contemporary (2026)",
                demographic_dimension="ethnicity",
                classification_version=EGOV_CLASS, group_id=gid,
                original_group_label=label, population_count=count,
                denominator=totals[geo], value_status="reported",
                observation_type="administrative_estimate",
                verification_status="verified",
                comparability_status="comparable_with_caution",
                disclosure_status=disclosure(count),
                source_table="data.egov.uz dataset 2-001-1779",
                notes=("Administrative estimate, NOT a census; reference "
                       "date 1 Jan 2021 inferred from total (dataset "
                       "metadata states no reference period); denominator "
                       "= geography total (Jami row); 21 named groups + "
                       "other nationalities; reuse: attribution/link, "
                       "CC BY-SA 4.0 (data.egov.uz)")))
    return labels, obs, checks, totals


def ingest_nsc_final(geo_levels):
    rows = read_csv(INTERIM / "parsed_nsc2026final.csv")
    # cell[(table, geo, row_label, column_label)] = raw string
    cell = {(r["table_id"], NSC_GEO[r["geography_label"]], r["row_label"],
             r["column_label"]): r["count_raw"] for r in rows}
    titles = {r["table_id"]: r["table_title"] for r in rows}
    geos = list(NSC_GEO.values())
    checks, obs = [], []

    def num(tid, geo, row, col):
        v = cell[(tid, geo, row, col)]
        return None if v == "x" else int(v)

    def add(tid, geo, label, count, denominator, sex="total",
            urban_rural="total", mother_tongue_label="", extra=""):
        gid = NSC_GROUPS[label]
        obs.append(Observation(
            observation_id=(f"c2026f_{tid.replace('.', '_')}_{geo}_{gid}"
                            f"_{sex}_{urban_rural}"
                            + (f"_{mother_tongue_label}" if mother_tongue_label
                               else "")).replace(" ", "_"),
            source_id="nsc2026_final", table_id=tid,
            reference_date="2026-01-15", census_year=2026,
            geographic_id=geo, geographic_level=geo_levels[geo],
            boundary_version="contemporary (2026)",
            demographic_dimension="ethnicity",
            classification_version=FINAL_CLASS, group_id=gid,
            original_group_label=label, sex=sex, urban_rural=urban_rural,
            mother_tongue_label=mother_tongue_label,
            population_count=count, denominator=denominator,
            value_status="reported", observation_type="census",
            verification_status="verified",
            comparability_status="comparable_with_caution",
            disclosure_status=disclosure(count),
            source_table=f"NSC 2026 final table {tid}: {titles[tid]}",
            notes=("Final results, supersedes preliminary; 7 named groups "
                   "+ other only (publication truncation); CC BY 4.0, "
                   "attribution + link to www.stat.uz. " + extra)))

    # --- 2.1 ethnicity by region (total population) ---
    group_cols = {f"of which by ethnicity: › {g}": g for g in NSC_GROUPS}
    totals21 = {}
    for geo in geos:
        geo_label = next(k for k, v in NSC_GEO.items() if v == geo)
        total = num("2.1", geo, geo_label, "Total population, persons")
        totals21[geo] = total
        s = sum(num("2.1", geo, geo_label, c) for c in group_cols)
        checks.append((f"2.1 row sum {geo}", s, total)); assert s == total
        for col, label in group_cols.items():
            add("2.1", geo, label, num("2.1", geo, geo_label, col), total,
                extra="Denominator = geography total population.")
    for col, label in group_cols.items():
        regional = sum(num("2.1", g, next(k for k, v in NSC_GEO.items()
                                          if v == g), col)
                       for g in geos if g != "uzb")
        national = num("2.1", "uzb", "Republic of Uzbekistan", col)
        checks.append((f"2.1 regional sum {label}", regional, national))
        assert regional == national, label
    assert totals21["uzb"] == 39047321

    # --- 2.3 by sex, 2.4 urban/rural (same block structure) ---
    for tid, parts in (("2.3", [("of which: › men", "male", {}),
                                ("of which: › women", "female", {})]),
                       ("2.4", [("of which: › in urban areas", "urban", {}),
                                ("of which: › in rural areas", "rural", {})])):
        for geo in geos:
            geo_label = next(k for k, v in NSC_GEO.items() if v == geo)
            geo_total = num(tid, geo, geo_label, "Total population, persons")
            checks.append((f"{tid} geo total vs 2.1 {geo}", geo_total,
                           totals21[geo]))
            assert geo_total == totals21[geo]
            part_totals = {name: num(tid, geo, geo_label, col)
                           for col, name, _ in parts}
            s = sum(part_totals.values())
            checks.append((f"{tid} parts sum {geo}", s, geo_total))
            assert s == geo_total, (tid, geo)
            for label in NSC_GROUPS:
                gtotal = num(tid, geo, label, "Total population, persons")
                g21 = num("2.1", geo, geo_label,
                          f"of which by ethnicity: › {label}")
                checks.append((f"{tid} group total vs 2.1 {geo} {label}",
                               gtotal, g21))
                assert gtotal == g21, (tid, geo, label)
                psum = sum(num(tid, geo, label, col) for col, _, _ in parts)
                checks.append((f"{tid} group parts sum {geo} {label}",
                               psum, gtotal))
                assert psum == gtotal, (tid, geo, label)
                for col, name, _ in parts:
                    denom = part_totals[name]
                    kw = (dict(sex=name) if tid == "2.3"
                          else dict(urban_rural=name))
                    add(tid, geo, label, num(tid, geo, label, col),
                        denom if denom > 0 else None,
                        extra=(f"Denominator = geography {name} total"
                               + (" (reported 0 in source; share undefined)."
                                  if denom == 0 else ".")), **kw)
            for col, name, _ in parts:
                s = sum(num(tid, geo, label, col) for label in NSC_GROUPS)
                checks.append((f"{tid} groups sum {geo} {name}", s,
                               part_totals[name]))
                assert s == part_totals[name], (tid, geo, name)

    # --- 2.10 mother tongue within ethnic group ---
    lang_cols = [c for c in dict.fromkeys(r["column_label"] for r in rows
                                          if r["table_id"] == "2.10")
                 if c != "Total population, persons"]
    x_cells = 0
    for geo in geos:
        geo_label = next(k for k, v in NSC_GEO.items() if v == geo)
        checks.append((f"2.10 geo total vs 2.1 {geo}",
                       num("2.10", geo, geo_label, "Total population, persons"),
                       totals21[geo]))
        assert num("2.10", geo, geo_label,
                   "Total population, persons") == totals21[geo]
        for label in NSC_GROUPS:
            gtotal = num("2.10", geo, label, "Total population, persons")
            assert gtotal == num("2.1", geo, geo_label,
                                 f"of which by ethnicity: › {label}")
            vals = {}
            for col in lang_cols:
                v = num("2.10", geo, label, col)
                if v is None:  # 'x': own language, counted in own column
                    x_cells += 1
                    continue
                vals[col] = v
            s = sum(vals.values())
            checks.append((f"2.10 language sum {geo} {label}", s, gtotal))
            assert s == gtotal, (geo, label, s, gtotal)
            for col, v in vals.items():
                lang = col.split("›")[-1].strip()
                add("2.10", geo, label, v, gtotal,
                    mother_tongue_label=lang,
                    extra=("Denominator = ethnic-group total in geography; "
                           "'x' cells (own language named in its own "
                           "column) are not separate observations."))
        # language columns: group rows sum to the geography total row
        for col in lang_cols:
            s = sum(num("2.10", geo, label, col) or 0
                    for label in NSC_GROUPS)
            total_row = num("2.10", geo, geo_label, col)
            checks.append((f"2.10 column sum {geo} {col}", s, total_row))
            assert s == total_row, (geo, col, s, total_row)
    print(f"2.10 'x' cells excluded (own language): {x_cells}")
    return obs, checks, totals21, x_cells


def reconcile_preliminary(final_obs):
    prelim = read_csv(INTERIM / "observations_2026_regions.csv")
    final = {(o.geographic_id, o.group_id): o for o in final_obs
             if o.table_id == "2.1"}
    diffs = []
    for r in prelim:
        o = final[(r["geographic_id"], r["group_id"])]
        if int(r["population_count"]) != o.population_count or \
                int(r["denominator"]) != o.denominator:
            diffs.append((r["geographic_id"], r["group_id"],
                          int(r["population_count"]), o.population_count,
                          int(r["denominator"]), o.denominator))
    return len(prelim), diffs


def rebuild_processed():
    names = ["observations_1926_uzssr", "observations_1939_uzssr",
             "observations_1959_uzssr", "observations_1970_uzssr",
             "observations_1979_uzssr", "observations_1989_uzssr",
             "observations_2021_egov", "observations_2026_final"]
    obs, per_file = [], {}
    for name in names:
        rows = read_csv(INTERIM / f"{name}.csv")
        per_file[name] = len(rows)
        obs += rows
    for r in obs:
        denom = r.get("denominator") or ""
        r["population_share"] = (
            round(int(r["population_count"]) / int(denom), 8)
            if denom and int(denom) > 0 else "")
    out = ROOT / "data" / "processed" / "historical_ethnicity.csv"
    write_csv(out, FIELD_NAMES, obs)
    print(f"processed: {len(obs)} observations {per_file}")
    return obs, per_file


def validate_processed(rows, registries):
    objs = []
    for r in rows:
        kw = {f: r.get(f, "") for f in FIELD_NAMES}
        kw["census_year"] = int(kw["census_year"])
        kw["population_count"] = int(kw["population_count"])
        kw["denominator"] = int(kw["denominator"]) if kw["denominator"] else None
        # processed share is a fraction; validator expects percent
        kw["population_share"] = (float(kw["population_share"]) * 100
                                  if kw["population_share"] != "" else None)
        objs.append(Observation(**kw))
    return validate_observations(objs, registries) + totals_check(objs)


def write_report(stats):
    p = ROOT / "reports" / "tranche10_ingestion.md"
    lines = [
        "# Tranche 10 ingestion: egov 2021 estimate + NSC 2026 final tables",
        "",
        "Generated by `pipelines/ingest_egov2021_nsc2026final.py` "
        "(raw files parsed only via `/opt/hatch/bin/run-sandboxed` into "
        "`data/interim/parsed_*.csv`). Descriptive ingestion only: no "
        "interpolation, no causal claims.",
        "",
        "## Sources and licences",
        "- **egov 2021 estimate** — data.egov.uz dataset 2-001-1779 (NSC): "
        "21 named groups + `boshqa millatlar` (other nationalities) × "
        "national + 14 regions (Karakalpakstan, 12 regions, Tashkent "
        "city), total 34,558,891. Reference date **1 Jan 2021 is inferred** "
        "from the total; dataset metadata states no reference period. It "
        "is an **administrative estimate, not a census** "
        "(`observation_type=administrative_estimate`, classification "
        f"`{EGOV_CLASS}`). No urban/rural or district split in the file. "
        "Reuse permitted with attribution/link; portal footer CC BY-SA 4.0.",
        "- **NSC 2026 final** — Population Census 2026 final results "
        "(stat.uz/census2026), reference date 15 Jan 2026, total "
        "39,047,321, classification "
        f"`{FINAL_CLASS}`. Tables ingested: 2.1 ethnicity by region; "
        "2.3 ethnicity by sex and region; 2.4 ethnicity by urban/rural "
        "and region; 2.10 mother tongue within ethnic group by region. "
        "All publish **7 named groups + other only**; the full ethnic "
        "group list remains unpublished. CC BY 4.0 with attribution and "
        "link to www.stat.uz.",
        "- Denominators: geography total (2.1, egov); geography sex total "
        "(2.3); geography urban/rural total (2.4); ethnic-group total in "
        "the geography (2.10, `mother_tongue_label` preserves the "
        "published column; `group_id` stays the ethnic group). Tashkent "
        "city rural total is a reported 0: its rural rows have no "
        "denominator/share (undefined, not 0%). Reported zeros elsewhere "
        "(e.g. egov `lo‘li` in Karakalpakstan, `latish` in Tashkent "
        "city) are kept as reported 0; counts 1–4 are "
        "`flag_small_count`, never suppressed or altered.",
        "",
        "## Validation (exact sums, all asserted in the pipeline)",
        f"- egov: {stats['egov_checks']} checks — every geography column "
        "sums to its `Jami` total, every group row sums over the 14 "
        "regions to the national figure, regional totals sum to "
        "34,558,891. All exact.",
        f"- NSC final: {stats['nsc_checks']} checks — 2.1 row sums and "
        "regional-to-national sums; 2.3/2.4 sex and urban/rural parts sum "
        "to group and geography totals and group totals match 2.1; 2.10 "
        "mother-tongue cells sum to each ethnic-group total and language "
        "columns sum to the geography total row "
        f"({stats['x_cells']} `x` cells excluded: own language already "
        "counted in the own-language column). All exact.",
        f"- Validators on the new observations: {stats['new_issues']} "
        "issues. Validators + totals check on the full processed dataset: "
        f"{stats['processed_issues']} issues.",
        "",
        "## Preliminary vs final 2026 (cell-by-cell)",
        f"Compared {stats['prelim_n']} preliminary observations "
        "(NSC preliminary p.62, `observations_2026_regions.csv`) with "
        "final table 2.1 on geography × group count and denominator: "
        + ("**no differences** — every cell is identical."
           if not stats["diffs"] else
           f"**{len(stats['diffs'])} differing cells**: "
           + "; ".join(str(d) for d in stats["diffs"])),
        "**Decision:** final supersedes preliminary. Preliminary rows are "
        "retained locally in `data/interim/observations_2026_regions.csv` "
        "for provenance and are **not** carried into the processed "
        "dataset (no double-counting); the crosswalk records "
        "`census2026_published7 → census2026_final_published7` "
        "supersession.",
        "",
        "## Observation counts",
        f"- egov 2021 estimate: {stats['egov_n']} (15 geographies × 22 "
        "categories).",
        f"- NSC 2026 final: {stats['final_n']} "
        f"({stats['final_by_table']}).",
        f"- Processed dataset: {stats['processed_n']} observations "
        f"(853 − 120 preliminary + {stats['egov_n']} egov + "
        f"{stats['final_n']} final). Per interim file: "
        f"{stats['per_file']}.",
        f"- Ethnicity registry: {stats['registry_n']} rows "
        f"(+22 `{EGOV_CLASS}`, +8 `{FINAL_CLASS}`, source labels only). "
        "Geography ids reuse the existing contemporary regional ids; no "
        "new geography rows.",
        "",
        "## Crosswalk additions (via `pipelines/build_harmonisation.py`)",
        f"- `{EGOV_CLASS} → {FINAL_CLASS}` (22): the 7 named groups are "
        "label continuity only — **same label, different measurement** "
        "(administrative estimate vs census self-identification); the 14 "
        "other named egov groups (incl. Ukrainians, Tatars, Koreans) map "
        "only to the 2026 residual `other` (publication truncation, not "
        "disappearance); egov residual is unresolved (contents differ).",
        "- `census1989 → estimate2021_egov` (130): canonical-label "
        "continuity for the 10 major groups, documented label "
        "translations for 10 further groups, `цыгане → lo‘li` candidate "
        "unverified, remaining named groups to the egov residual only, "
        "residuals unresolved.",
        "- `census2026_published7 → census2026_final_published7` (8): "
        "supersession, same published structure.",
        "",
        "## Limitations",
        "- 2021 reference date inferred; estimate methodology (register "
        "base, updating rules) undocumented in the dataset — 2021↔2026 "
        "differences mix measurement and demographic change and must not "
        "be read as either alone.",
        "- 2026 full ethnic group list still unpublished; groups named in "
        "2021 but not 2026 are inside `other`, never zero.",
        "- `population_share` in the processed CSV is a fraction (0–1), "
        "the pre-existing convention; the validator is fed percent.",
    ]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", p.relative_to(ROOT))


def main():
    run_parser()
    geo = {r["geographic_id"]: r for r in
           read_csv(META / "geography_registry.csv")}
    geo_levels = {gid: geo[gid]["geographic_level"]
                  for gid in set(EGOV_GEO.values()) | set(NSC_GEO.values())}
    egov_labels, egov_obs, egov_checks, _ = ingest_egov(geo_levels)
    final_obs, nsc_checks, _, x_cells = ingest_nsc_final(geo_levels)
    registry_n = extend_registry(
        egov_labels, list(NSC_GROUPS))  # 2.1 column order = dict order
    # crosswalk additions (idempotent regeneration)
    import build_harmonisation
    cw = build_harmonisation.build_crosswalk()
    print("crosswalk rows:", len(cw))
    registries = Registries(META)
    new_issues = (validate_observations(egov_obs + final_obs, registries)
                  + totals_check(egov_obs + final_obs))
    print(f"egov obs={len(egov_obs)} checks={len(egov_checks)}; "
          f"final obs={len(final_obs)} checks={len(nsc_checks)}; "
          f"new validation issues={len(new_issues)}")
    for i in new_issues[:20]:
        print(" ", i.severity, i.code, i.observation_id, i.message)
    assert not new_issues
    write_csv(INTERIM / "observations_2021_egov.csv", FIELD_NAMES,
              [{f: getattr(o, f) for f in FIELD_NAMES} for o in egov_obs])
    write_csv(INTERIM / "observations_2026_final.csv", FIELD_NAMES,
              [{f: getattr(o, f) for f in FIELD_NAMES} for o in final_obs])
    prelim_n, diffs = reconcile_preliminary(final_obs)
    print(f"preliminary vs final: {prelim_n} cells, {len(diffs)} diffs")
    processed, per_file = rebuild_processed()
    processed_issues = validate_processed(processed, registries)
    print("processed validation issues:", len(processed_issues))
    for i in processed_issues[:20]:
        print(" ", i.severity, i.code, i.observation_id, i.message)
    assert not processed_issues
    write_report(dict(
        egov_checks=len(egov_checks), nsc_checks=len(nsc_checks),
        x_cells=x_cells, new_issues=len(new_issues),
        processed_issues=len(processed_issues), prelim_n=prelim_n,
        diffs=diffs, egov_n=len(egov_obs), final_n=len(final_obs),
        final_by_table=dict(Counter(o.table_id for o in final_obs)),
        processed_n=len(processed), per_file=per_file,
        registry_n=registry_n))


if __name__ == "__main__":
    main()
