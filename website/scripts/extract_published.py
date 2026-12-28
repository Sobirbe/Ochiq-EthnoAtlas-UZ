#!/usr/bin/env python3
"""Extract the publishable aggregates for EthnoAtlas UZ from raw inputs.

Raw third-party downloads must be parsed ONLY inside the sandbox, e.g.:

  /opt/hatch/bin/run-sandboxed \
    --input data/raw/egov/2-001-1779.csv \
    --input data/raw/nsc2026-final/table_2.1_en.csv \
    --input data/raw/nsc2026-final/table_2.3_en.csv \
    --input data/raw/nsc2026-final/table_2.4_en.csv \
    --input data/raw/nsc2026-final/table_2.10_en.csv \
    --input website/scripts/extract_published.py \
    --output website/data/published_aggregates.json \
    -- python3 website/scripts/extract_published.py \
         --egov data/raw/egov/2-001-1779.csv \
         --nsc-dir data/raw/nsc2026-final \
         --out website/data/published_aggregates.json
  (run from the project root; paths inside the box match the host paths)

Licence position (verified in tranche 9, see PROJECT_PROGRESS.md):
  * NSC stat.uz materials: CC BY 4.0, attribution + link to www.stat.uz.
  * data.egov.uz: permitted with conditions; footer CC BY-SA 4.0 + link
    to data.egov.uz (share-alike applies to egov-derived views/downloads).
  * Demoscope Weekly: historical (1926-1989) series are extracted
    separately (extract_historical.py); editor confirmed
    2026-12-28 they are under an open licence, republication
    welcome with source links (no specific licence name stated).

Validation is exact: every published column/row must sum to its
published total; any mismatch aborts without writing output.
Missing (not separately published) is represented by absence, never 0.
A reported 0 in a source cell is kept as a reported 0.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

# egov source label (Uzbek, apostrophes normalised) -> (group id, EN label)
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
    "boshqa millatlar": ("eth_other", "Other ethnic groups"),
}
# egov geography column (Uzbek) -> display name matching NSC table 2.1
EGOV_REGIONS = {
    "Qoraqalpog'iston Respublikasi": "Republic of Karakalpakstan",
    "Andijon": "Andijan Region",
    "Buxoro": "Bukhara Region",
    "Jizzax": "Jizzakh Region",
    "Qashqadaryo": "Kashkadarya Region",
    "Navoiy": "Navoi Region",
    "Namangan": "Namangan Region",
    "Samarqand": "Samarkand Region",
    "Surxondaryo": "Surkhandarya Region",
    "Sirdaryo": "Syrdarya Region",
    "Toshkent": "Tashkent Region",
    "Farg'ona": "Fergana Region",
    "Xorazm": "Khorezm Region",
    "Toshkent sh.": "Tashkent city",
}
NSC_GROUPS = {
    "Uzbeks": "eth_uzbek", "Karakalpaks": "eth_karakalpak",
    "Kazakhs": "eth_kazakh", "Tajiks": "eth_tajik",
    "Kyrgyz": "eth_kyrgyz", "Russians": "eth_russian",
    "Turkmens": "eth_turkmen", "other": "eth_other",
}
NSC_REGION_FIX = {"region": "Region"}  # display capitalisation only


def norm_apos(s):
    for ch in ("’", "‘", "ʻ", "ʼ", "`"):
        s = s.replace(ch, "'")
    return s.strip()


def cell(count, denominator):
    return {"count": count,
            "share_pct": 100.0 * count / denominator if denominator else None}


def fractionalization(counts):
    total = sum(counts)
    return 1.0 - sum((c / total) ** 2 for c in counts)


def parse_egov(path):
    rows = list(csv.reader(path.open(encoding="utf-8-sig", newline="")))
    header = [norm_apos(c) for c in rows[0]]
    assert header[1] == "Nomi", header
    geo_cols = header[2:]
    assert geo_cols[0].startswith("O'zbekiston Respublikasi"), geo_cols
    regions = [EGOV_REGIONS[g] for g in geo_cols[1:]]
    assert len(regions) == 14 and len(set(regions)) == 14, regions
    totals, groups = None, {}
    source_labels = {}
    for row in rows[1:]:
        if not row or not row[1].strip():
            continue
        label = norm_apos(row[1])
        values = [int(v) for v in row[2:]]
        assert len(values) == 15, row
        if label == "Jami":
            totals = values
            continue
        gid, _en = EGOV_GROUPS[label]
        assert gid not in groups, label
        groups[gid] = values
        source_labels[gid] = row[1].strip()
    assert totals is not None and len(groups) == 22, len(groups)
    assert totals[0] == 34558891, totals[0]
    # exact validation: groups sum to total in every column;
    # regions sum to the national column for total and every group.
    for col in range(15):
        s = sum(v[col] for v in groups.values())
        assert s == totals[col], (col, s, totals[col])
    assert sum(totals[1:]) == totals[0]
    for gid, v in groups.items():
        assert sum(v[1:]) == v[0], gid
    national = {gid: cell(v[0], totals[0]) for gid, v in groups.items()}
    regional = {}
    for i, region in enumerate(regions, start=1):
        regional[region] = {
            "denominator": totals[i],
            "groups": {gid: cell(v[i], totals[i])
                       for gid, v in groups.items()},
        }
    return regions, source_labels, {
        "denominator": totals[0], "national": national,
        "regional": regional,
        "diversity": {
            "national_fractionalization":
                fractionalization([v[0] for v in groups.values()]),
            "categories": len(groups),
            "regional_fractionalization": {
                r: fractionalization(
                    [g["count"] for g in regional[r]["groups"].values()])
                for r in regions},
        },
    }


def nsc_rows(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    title = lines[0].strip()
    data = [ln.split(";") for ln in lines[4:] if ln.strip()]
    header, units, body = data[0], data[1], data[2:]
    assert units[0] == "Unit of measure", units
    return title, header, body


def display_region(name):
    parts = name.split()
    return " ".join(NSC_REGION_FIX.get(p, p) for p in parts)


def parse_nsc(nsc_dir):
    title21, header21, body21 = nsc_rows(nsc_dir / "table_2.1_en.csv")
    group_cols = []
    for h in header21[2:]:
        label = h.split("›")[-1].strip()
        group_cols.append(NSC_GROUPS[label])
    assert len(group_cols) == 8, header21
    national, regional, regions = None, {}, []
    for row in body21:
        name, total = row[0].strip(), int(row[1])
        counts = {gid: int(v) for gid, v in zip(group_cols, row[2:])}
        assert sum(counts.values()) == total, (name, total)
        entry = {"denominator": total,
                 "groups": {gid: cell(c, total)
                            for gid, c in counts.items()}}
        if name == "Republic of Uzbekistan":
            national = entry
        else:
            region = display_region(name)
            regions.append(region)
            regional[region] = entry
    assert national["denominator"] == 39047321
    assert len(regions) == 14, regions
    for gid in group_cols:
        s = sum(regional[r]["groups"][gid]["count"] for r in regions)
        assert s == national["groups"][gid]["count"], gid
    assert sum(regional[r]["denominator"] for r in regions) \
        == national["denominator"]

    def national_by_group(filename, measures):
        """Tables 2.3/2.4/2.10: first block is the national block,
        one row per published group. Returns {gid: {measure: count}}."""
        _title, _header, body = nsc_rows(nsc_dir / filename)
        out = {}
        for row in body[1:9]:  # skip national total row; 8 group rows
            gid = NSC_GROUPS[row[0].strip()]
            total = int(row[1])
            assert total == national["groups"][gid]["count"], \
                (filename, gid, total)
            out[gid] = {"total": total}
            for measure, col in measures.items():
                out[gid][measure] = int(row[col])
        assert len(out) == 8, (filename, out.keys())
        return out

    sex = national_by_group("table_2.3_en.csv", {"men": 2, "women": 3})
    for gid, v in sex.items():
        assert v["men"] + v["women"] == v["total"], gid
    urban = national_by_group("table_2.4_en.csv",
                              {"urban": 2, "rural": 3})
    for gid, v in urban.items():
        assert v["urban"] + v["rural"] == v["total"], gid
    # 2.10: column 2 = named the language of their own ethnic group as
    # mother tongue. For the residual "other" that phrase has no single
    # referent, so it is not extracted for eth_other.
    tongue = national_by_group("table_2.10_en.csv",
                               {"mother_tongue_own_language": 2})
    tongue = {gid: v for gid, v in tongue.items() if gid != "eth_other"}
    for gid, v in tongue.items():
        assert 0 <= v["mother_tongue_own_language"] <= v["total"], gid

    return regions, {
        "denominator": national["denominator"],
        "national": national["groups"],
        "regional": regional,
        "sex_national": sex,
        "urban_rural_national": urban,
        "mother_tongue_own_national": tongue,
        "diversity": {
            "national_fractionalization": fractionalization(
                [g["count"] for g in national["groups"].values()]),
            "categories": 8,
            "regional_fractionalization": {
                r: fractionalization(
                    [g["count"] for g in regional[r]["groups"].values()])
                for r in regions},
        },
        "table_titles": {"2.1": title21},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--egov", required=True, type=Path)
    ap.add_argument("--nsc-dir", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    egov_regions, egov_labels, egov = parse_egov(args.egov)
    nsc_regions, nsc = parse_nsc(args.nsc_dir)
    assert set(egov_regions) == set(nsc_regions), \
        (egov_regions, nsc_regions)
    regions = nsc_regions  # NSC table order

    group_order = [gid for gid, _ in
                   sorted(EGOV_GROUPS.values(),
                          key=lambda t: -egov["national"][t[0]]["count"])]
    groups = []
    for gid in group_order:
        label = next(en for g, en in EGOV_GROUPS.values() if g == gid)
        groups.append({
            "id": gid, "label": label,
            "source_labels": {
                "egov2021": egov_labels[gid],
                "nsc2026": next((k for k, v in NSC_GROUPS.items()
                                 if v == gid), None),
            },
            "in_egov2021": True,
            "in_nsc2026": gid in nsc["national"],
        })

    data = {
        "schema_version": 2,
        "provenance": (
            "Extracted by website/scripts/extract_published.py, run "
            "sandboxed over data/raw/egov/2-001-1779.csv and "
            "data/raw/nsc2026-final/table_2.1/2.3/2.4/2.10_en.csv. "
            "All published row/column sums validated exactly. "
            "This file contains only the 2021 administrative "
            "estimate (CC BY-SA 4.0) and 2026 census final results "
            "(CC BY 4.0); historical 1926-1989 tables are in "
            "historical_national.json (Demoscope Weekly "
            "attribution and source links; open licence, editor's "
            "confirmation 28 December 2026; not CC BY). Changes by "
            "EthnoAtlas UZ: shares recomputed on published "
            "denominators, fractionalization computed on "
            "as-published categories."),
        "groups": groups,
        "regions": regions,
        "datasets": {
            "egov2021": {
                "kind": "administrative estimate",
                "kind_label": "2021 administrative estimate (not a census)",
                "reference_date": "1 January 2021 (inferred; see notes)",
                "reference_note": (
                    "The dataset title refers to permanent population "
                    "by ethnic composition; the reference date "
                    "1 January 2021 is inferred from the total and "
                    "portal metadata in the project records and is "
                    "not printed in the CSV itself."),
                "territory": "Republic of Uzbekistan, national + 14 "
                             "territorial units; no district level "
                             "and no urban/rural split in the file",
                "source": "data.egov.uz open data portal, dataset "
                          "2-001-1779 (permanent population by ethnic "
                          "composition)",
                "source_url": "https://data.egov.uz/",
                "licence": "CC BY-SA 4.0",
                "licence_url":
                    "https://creativecommons.org/licenses/by-sa/4.0/",
                "licence_note": (
                    "Reuse with attribution and a link to "
                    "data.egov.uz. Share-alike: adaptations of this "
                    "egov-derived view or download must be shared "
                    "under CC BY-SA 4.0."),
                **egov,
            },
            "nsc2026": {
                "kind": "census",
                "kind_label": "2026 census (final results)",
                "reference_date": "15 January 2026",
                "reference_note": (
                    "Final results; ethnic tables 2.1 (by region), "
                    "2.3 (by sex), 2.4 (urban/rural) and 2.10 "
                    "(mother tongue) publish seven named groups + "
                    "other only. No fuller group list has been "
                    "located in the final release."),
                "territory": "Republic of Uzbekistan, national + 14 "
                             "territorial units",
                "source": "National Statistics Committee of the "
                          "Republic of Uzbekistan, Population Census "
                          "2026 final results, tables 2.1, 2.3, 2.4 "
                          "and 2.10",
                "source_url": "https://www.stat.uz/",
                "licence": "CC BY 4.0",
                "licence_url":
                    "https://creativecommons.org/licenses/by/4.0/",
                "licence_note": (
                    "Reuse with attribution to the National "
                    "Statistics Committee of the Republic of "
                    "Uzbekistan and a link to www.stat.uz."),
                **nsc,
            },
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=2, ensure_ascii=False)
                        + "\n", encoding="utf-8")
    print(f"Wrote {args.out}: {len(groups)} groups, {len(regions)} "
          f"regions, egov2021 total {egov['denominator']:,}, "
          f"nsc2026 total {nsc['denominator']:,}")


if __name__ == "__main__":
    sys.exit(main())
