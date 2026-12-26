"""Ingest Demoscope Uzbek SSR republic tables 1959/1970/1979/1989 (tranche 9).

Inputs are the sandbox-parsed CSVs in data/interim/ (see
parse_demoscope_sng.py / parse_demoscope_sng_xls.py); raw downloads stay
in data/raw/ (gitignored, redistribution terms unverified) and derived
observations in data/interim/ (gitignored). Registry/geography rows are
appended from the actual published category lists only, each with its
source; no harmonisation is invented here (see build_harmonisation.py).

1959 publishes aggregates with "из них ..." subcomponents: observations
use the aggregate (group) rows only, so the group sum equals the
published total exactly; subcomponents are registered with their parent
aggregate but not double-counted as observations. Zero-count categories
that the HTML pages omit but the Excel template lists are registered and
observed as reported 0, sourced to the Excel file.
"""
import csv, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipelines"))
from ethnoatlas.schema import Observation, FIELD_NAMES
from ethnoatlas.registries import Registries
from ethnoatlas.validate import validate_observations

META = ROOT / "data" / "metadata"
INTERIM = ROOT / "data" / "interim"

YEARS = {
    1959: dict(yy="59", reg=13, ref="1959-01-15",
               archive="RGAE f.1562 op.336 ed.1566a-1566d, Table 3,4 (nationality x mother tongue)"),
    1970: dict(yy="70", reg=4, ref="1970-01-15",
               archive="RGAE f.1562 op.336 ed.3998-4185, Table 7s (nationality, mother tongue, second language)"),
    1979: dict(yy="79", reg=4, ref="1979-01-17",
               archive="RGAE f.1562 op.336 ed.6174-6238, Table 9s (nationality x mother tongue)"),
    1989: dict(yy="89", reg=4, ref="1989-01-12",
               archive="Goskomstat working archive, Table 9s (nationality x mother tongue)"),
}
# Denominator caveat per year: ethnic-table total vs present-population total
# in census_inventory.csv. Shares use the ethnic-table total.
TOTAL_NOTE = {
    1959: "ethnic-table total 8,105,704",
    1970: "ethnic-table total 11,959,582 (present-population total c.11.799m in other tables; variant unresolved)",
    1979: "ethnic-table total 15,389,307 (present population c.15.391m)",
    1989: "ethnic-table total 19,810,077 (present population 19.905m; gap unresolved)",
}
MAJOR = {  # label (lowercase) -> established registry group_id
    "узбеки": "eth_uzbek", "русские": "eth_russian", "таджики": "eth_tajik",
    "казахи": "eth_kazakh", "киргизы": "eth_kyrgyz",
    "каракалпаки": "eth_karakalpak", "туркмены": "eth_turkmen",
    "татары": "eth_tatar", "корейцы": "eth_korean", "украинцы": "eth_ukrainian",
}
TRANSLIT = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
                    ["a","b","v","g","d","e","e","zh","z","i","y","k","l","m","n",
                     "o","p","r","s","t","u","f","kh","ts","ch","sh","shch","","y","","e","yu","ya"]))


def slug(label):
    s = "".join(TRANSLIT.get(c, c) for c in label.lower())
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def group_id(year, label):
    base = re.sub(r"^из них\s+", "", label.lower())
    return MAJOR.get(base) or f"eth{year}_{slug(base)}"


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader()
        w.writerows({k: r.get(k, "") for k in fields} for r in rows)


def parsed(year):
    rows = read_csv(INTERIM / f"parsed_sng_nac_{year}_uzssr.csv")
    rows += read_csv(INTERIM / f"parsed_sng_nac_{year}_uzssr_xls_zero.csv")
    return rows


def extend_registries():
    eth = read_csv(META / "ethnicity_registry.csv")
    fields = list(eth[0].keys())
    have = {(r["group_id"], r["classification_version"]) for r in eth}
    added = Counter()
    for year, cfg in YEARS.items():
        parent = ""
        for r in parsed(year):
            label, kind = r["label"], r["row_kind"]
            if kind == "total":
                continue
            if kind.startswith("group"):
                parent = label  # aggregates precede their subcomponents
            gid = group_id(year, label)
            key = (gid, f"census{year}")
            src = (f"Demoscope sng_nac_{cfg['yy']}.xls (Uzbek SSR row, retrieved 2026-12-26); "
                   "zero-count category omitted by HTML page"
                   if kind.endswith("zero_in_xls") else
                   f"Demoscope sng_nac_{cfg['yy']}.php?reg={cfg['reg']} "
                   f"(Uzbek SSR table, retrieved 2026-12-26); source: {cfg['archive']}")
            if key in have:
                # 1989 ten groups pre-registered from Fedorko 2020: now verified
                # against the full acquired table; update provenance in place.
                for row in eth:
                    if (row["group_id"], row["classification_version"]) == key \
                            and "full list wider" in row["comparability_status"]:
                        row["comparability_status"] = (
                            "census nationality; full 1989 category list acquired "
                            "tranche 9 (129 named/residual rows + 1 zero); "
                            "harmonisation: see ethnicity_crosswalk.csv")
                        row["source_reference"] = src + "; previously Fedorko 2020 vol.58 Table 1/2"
                        row["verification_status"] = "verified (published table read)"
                continue
            eth.append({
                "group_id": gid, "original_label": label,
                "original_language": "Russian (Demoscope table)",
                "display_label_en": label, "census_year": year,
                "classification_version": f"census{year}",
                "parent_category": parent if kind.startswith("subcomponent") else "",
                "historical_aliases": "",
                "comparability_status": (
                    "subcomponent of published aggregate (parent_category); "
                    "not an additive observation row"
                    if kind.startswith("subcomponent") else
                    "harmonisation: see ethnicity_crosswalk.csv mapping_status; "
                    "original label preserved"),
                "source_reference": src,
                "verification_status": "verified (published table read)"})
            have.add(key); added[year] += 1
    write_csv(META / "ethnicity_registry.csv", fields, eth)
    print("ethnicity_registry rows:", len(eth), "added:", dict(added))

    geo = read_csv(META / "geography_registry.csv")
    gfields = list(geo[0].keys())
    have_geo = {r["geographic_id"] for r in geo}
    for year, cfg in YEARS.items():
        gid = f"uzb_ssr_{year}"
        if gid in have_geo:
            continue
        geo.append({
            "geographic_id": gid, "geographic_level": "country", "parent_id": "",
            "name_en": f"Uzbek SSR ({year} boundaries)", "name_uz_latn": "",
            "name_uz_cyrl": "", "name_ru": f"Узбекская ССР ({year})",
            "name_kaa_latn": "", "official_code_soato": "", "capital_en": "Tashkent",
            "boundary_version": f"uzbek_ssr_{year}",
            "validity_period": f"{year} census vintage",
            "source_reference": (f"Demoscope sng_nac_{cfg['yy']}.php?reg={cfg['reg']}; "
                                 "census_inventory.csv"),
            "verification_status": "verified (published table read); names RU/EN only; "
                                   "approximately modern territory, boundary "
                                   "differences to verify"})
    write_csv(META / "geography_registry.csv", gfields, geo)
    print("geography_registry rows:", len(geo))


def ingest(year, registries):
    cfg = YEARS[year]
    rows = parsed(year)
    total = next(int(r["count"]) for r in rows if r["row_kind"] == "total")
    groups = [(r["label"], int(r["count"])) for r in rows
              if r["row_kind"].startswith("group")]
    subs = [(r["label"], int(r["count"])) for r in rows
            if r["row_kind"].startswith("subcomponent")]
    gsum = sum(c for _, c in groups)
    print(f"{year}: {len(groups)} group rows (incl. zero), {len(subs)} subcomponents, "
          f"total={total} group_sum={gsum} diff={total-gsum}")
    assert gsum == total, year
    # 1959: each aggregate equals the sum of its following subcomponents
    parent, acc = None, 0
    for r in rows:
        if r["row_kind"].startswith("group"):
            if parent is not None and acc:
                assert acc == parent[1], (year, parent, acc)
            parent, acc = (r["label"], int(r["count"])), 0
        elif r["row_kind"].startswith("subcomponent"):
            acc += int(r["count"])
    obs = []
    for i, (label, count) in enumerate(groups):
        obs.append(Observation(
            observation_id=f"c{year}_uzssr_{i}",
            source_id=f"demoscope_sng_nac_{cfg['yy']}",
            table_id=f"sng_nac_{cfg['yy']}.php?reg={cfg['reg']}",
            reference_date=cfg["ref"], census_year=year,
            geographic_id=f"uzb_ssr_{year}", geographic_level="country",
            boundary_version=f"uzbek_ssr_{year}",
            demographic_dimension="ethnicity",
            classification_version=f"census{year}",
            group_id=group_id(year, label), original_group_label=label,
            population_count=count, denominator=total,
            value_status="reported", observation_type="census",
            verification_status="verified",
            comparability_status="comparable_with_caution",
            disclosure_status="internal_only",
            source_table=f"Demoscope sng_nac_{cfg['yy']} reg={cfg['reg']} (Uzbek SSR)",
            notes=(f"Uzbek SSR {year} boundaries; denominator = {TOTAL_NOTE[year]}; "
                   + ("zero-count category from Excel template, omitted by HTML page; "
                      if count == 0 else "")
                   + ("aggregate incl. 'из них' subcomponents (registered, not "
                      "additive observations); " if year == 1959 and
                      label.lower() in ("коми и коми-пермяки", "народности дагестана",
                                        "татары и татары крымские", "евреи",
                                        "народности севера") else "")
                   + "raw/derived held local pending redistribution terms")))
    write_csv(INTERIM / f"observations_{year}_uzssr.csv", FIELD_NAMES,
              [{f: getattr(o, f) for f in FIELD_NAMES} for o in obs])
    issues = validate_observations(obs, registries)
    counts = Counter((i.severity, i.code) for i in issues)
    print(f"   {len(obs)} observations, validation: {dict(counts) or 'zero issues'}")
    for i in issues[:10]:
        print("   ", i.severity, i.code, i.message)
    return obs, issues


def rebuild_processed():
    """data/processed/historical_ethnicity.csv = all interim observations
    with population_share computed (local/gitignored)."""
    names = ["observations_1926_uzssr", "observations_1939_uzssr",
             "observations_1959_uzssr", "observations_1970_uzssr",
             "observations_1979_uzssr", "observations_1989_uzssr",
             "observations_2026_regions"]
    obs = []
    for name in names:
        obs += read_csv(INTERIM / f"{name}.csv")
    for r in obs:
        r["population_share"] = round(
            int(r["population_count"]) / int(r["denominator"]), 8)
    out = ROOT / "data" / "processed" / "historical_ethnicity.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    write_csv(out, FIELD_NAMES, obs)
    print(f"processed: {len(obs)} observations -> {out.relative_to(ROOT)}")


def main():
    extend_registries()
    registries = Registries(META)
    all_issues = []
    for year in YEARS:
        _, issues = ingest(year, registries)
        all_issues += issues
    print("total validation issues:", len(all_issues))
    rebuild_processed()


if __name__ == "__main__":
    main()
