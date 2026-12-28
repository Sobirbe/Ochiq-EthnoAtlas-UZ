#!/usr/bin/env python3
"""Extract publishable historical national aggregates for the website.

Reads the validated local processed dataset
(data/processed/historical_ethnicity.csv, 2,638 observations) and
writes website/data/historical_national.json: derived national
ethnic-composition tables for the 1926, 1939, 1959, 1970, 1979 and
1989 censuses, exactly as published (full category lists, original
Russian labels preserved, counts unchanged, shares recomputed on the
published ethnic-table denominator).

Publication basis: full attribution to the Demoscope Weekly
historical census archive, with links to the source pages. On
2026-12-28 Demoscope Weekly editor Kirill Vladimirovich
Reshetnikov confirmed the tables are published under an open
licence and republication is welcome with source links. No
specific licence name was stated, so record the position as
"open licence (editor's confirmation)" and never claim a named
Creative Commons licence for these tables. Historical derived
tables are NOT under the site's CC BY claim and are not
relicensed by this project.

Held back: all regional historical tables. Only country-level
rows are read here; the 1939 district/city table is extracted
separately after disclosure review.

Validation: per-census category sums must reconcile exactly with the
published denominator (1926: categories sum to USSR citizens
5,267,658; +5,143 foreigners = denominator 5,272,801). Any mismatch
aborts.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent  # repo root
SRC = ROOT / "data" / "processed" / "historical_ethnicity.csv"
OUT = ROOT / "website" / "data" / "historical_national.json"

CENSUSES = {
    1926: {
        "reference_date": "17 December 1926",
        "territory": "Uzbek SSR including the Tajik ASSR, excluding "
                     "Karakalpakstan — not modern Uzbekistan. A total "
                     "of 4,565,432 excluding the Tajik ASSR appears "
                     "in 1939 comparisons; shares here use the "
                     "published denominator 5,272,801 (incl. Tajik "
                     "ASSR).",
        "classification": "1926 census nationality list as published "
                          "(173 categories, incl. reported zeros and "
                          "a 'nationality not indicated' sub-block; "
                          "Georgian sub-rows excluded at ingestion "
                          "to avoid double counting).",
        "table": "ussr_nac_26.php?reg=6",
        "table_url": "https://www.demoscope.ru/weekly/ssp/"
                     "ussr_nac_26.php?reg=6",
        "original_source": "1926 All-Union census published tables, "
                           "as transcribed in the Demoscope Weekly "
                           "historical census archive.",
        "denominator": 5272801,
        "reconciliation": "Published categories sum to 5,267,658 "
                          "(USSR citizens); the denominator adds "
                          "5,143 foreigners = 5,272,801.",
        "caveat": "Territory differs from every later census here: "
                  "the Tajik ASSR is included and Karakalpakstan "
                  "excluded, so 1926 shares (above all Tajik and "
                  "Karakalpak) are not directly comparable with "
                  "1939 onwards.",
    },
    1939: {
        "reference_date": "17 January 1939",
        "territory": "Uzbek SSR including the Karakalpak ASSR, "
                     "excluding Tajikistan (separate SSR since 1929) "
                     "— closer to, but not identical with, modern "
                     "Uzbekistan.",
        "classification": "1939 census nationality list as published "
                          "(94 categories).",
        "table": "sng_nac_39.php?reg=8",
        "table_url": "https://www.demoscope.ru/weekly/ssp/"
                     "sng_nac_39.php?reg=8",
        "original_source": "1939 census materials, Russian State "
                           "Archive of the Economy (RGAE), fond 1562, "
                           "opis 336, as cited by Demoscope Weekly.",
        "denominator": 6271269,
        "reconciliation": "94 published categories sum exactly to "
                          "6,271,269.",
        "caveat": "Territory and classification both changed since "
                  "1926; the fall in the Tajik share and rise in the "
                  "Karakalpak share between 1926 and 1939 are "
                  "inseparable from that territorial change.",
    },
    1959: {
        "reference_date": "15 January 1959",
        "territory": "Uzbek SSR within its 1959 boundaries.",
        "classification": "1959 census nationality list as published "
                          "(88 aggregate categories incl. 4 reported "
                          "zeros from the Excel template; 35 'of "
                          "which' subcomponents are registered in the "
                          "project database but are not additive "
                          "rows here).",
        "table": "sng_nac_59.php?reg=13 (+ sng_nac_59.xls)",
        "table_url": "https://www.demoscope.ru/weekly/ssp/"
                     "sng_nac_59.php?reg=13",
        "original_source": "1959 census materials, RGAE fond 1562, "
                           "opis 336, ed. 1566a–1566d, Tables 3–4, "
                           "as cited by Demoscope Weekly.",
        "denominator": 8105704,
        "reconciliation": "88 published aggregate categories sum "
                          "exactly to 8,105,704; HTML page and Excel "
                          "file agree exactly.",
        "caveat": "Some categories are aggregates (e.g. 'Tatars and "
                  "Crimean Tatars' combined); they are shown as "
                  "published and never split.",
    },
    1970: {
        "reference_date": "15 January 1970",
        "territory": "Uzbek SSR within its 1970 boundaries.",
        "classification": "1970 census nationality list as published "
                          "(123 categories incl. 1 reported zero, "
                          "Kets, from the Excel template).",
        "table": "sng_nac_70.php?reg=4 (+ sng_nac_70.xls)",
        "table_url": "https://www.demoscope.ru/weekly/ssp/"
                     "sng_nac_70.php?reg=4",
        "original_source": "1970 census materials, RGAE fond 1562, "
                           "opis 336, ed. 3998–4185, Table 7s, as "
                           "cited by Demoscope Weekly.",
        "denominator": 11959582,
        "reconciliation": "123 published categories sum exactly to "
                          "11,959,582; HTML page and Excel file agree "
                          "exactly.",
        "caveat": "Denominator is the ethnic-table total "
                  "11,959,582, which differs from the "
                  "present-population total (c. 11.80 million) in "
                  "other 1970 tables; the variant is unresolved and "
                  "denominators must not be spliced.",
    },
    1979: {
        "reference_date": "17 January 1979",
        "territory": "Uzbek SSR within its 1979 boundaries.",
        "classification": "1979 census nationality list as published "
                          "(125 categories, incl. both 'persons of "
                          "other nationalities and not indicating "
                          "nationality' and 'persons not indicating "
                          "nationality' as separate published rows).",
        "table": "sng_nac_79.php?reg=4 (+ sng_nac_79.xls)",
        "table_url": "https://www.demoscope.ru/weekly/ssp/"
                     "sng_nac_79.php?reg=4",
        "original_source": "1979 census materials, RGAE fond 1562, "
                           "opis 336, ed. 6174–6238, Table 9s, as "
                           "cited by Demoscope Weekly.",
        "denominator": 15389307,
        "reconciliation": "125 published categories sum exactly to "
                          "15,389,307; HTML page and Excel file agree "
                          "exactly.",
        "caveat": "Denominator is the ethnic-table total; it differs "
                  "slightly from the present-population total "
                  "(c. 15.39 million) in other 1979 tables.",
    },
    1989: {
        "reference_date": "12 January 1989",
        "territory": "Uzbek SSR within its 1989 boundaries (last "
                     "Soviet census; independence 1991).",
        "classification": "1989 census nationality list as published "
                          "(130 categories incl. 1 reported zero, "
                          "Oroki, from the Excel template; full "
                          "category list).",
        "table": "sng_nac_89.php?reg=4 (+ sng_nac_89.xls)",
        "table_url": "https://www.demoscope.ru/weekly/ssp/"
                     "sng_nac_89.php?reg=4",
        "original_source": "1989 census materials, Goskomstat "
                           "working archive, Table 9s (nationality "
                           "by mother tongue), as cited by "
                           "Demoscope Weekly.",
        "denominator": 19810077,
        "reconciliation": "130 published categories sum exactly to "
                          "19,810,077; HTML page and Excel file agree "
                          "exactly.",
        "caveat": "Denominator is the ethnic-table total "
                  "19,810,077, below the present-population total "
                  "(19.905 million) in other 1989 tables; the gap "
                  "is unresolved and denominators must not be "
                  "spliced. The next census is 2026 (37 years "
                  "later, seven named groups + other).",
    },
}

# Site community profile -> original labels that may be shown as that
# group's historical series, per census. Exact-label matching only;
# aggregates are flagged, never split; labels that are not the same
# category (e.g. historical 'цыгане' vs Lyuli, 1926 'тюрки' vs
# Azerbaijanis) are deliberately NOT mapped.
PROFILE_LABELS = {
    "eth_uzbek": ["узбеки"],
    "eth_tajik": ["таджики"],
    "eth_kazakh": ["казахи", "казаки"],  # 1926 period label, noted
    "eth_karakalpak": ["каракалпаки"],
    "eth_russian": ["русские"],
    "eth_kyrgyz": ["киргизы"],
    "eth_turkmen": ["туркмены"],
    "eth_tatar": ["татары", "татары и татары крымские"],
    "eth_korean": ["корейцы"],
    "eth_ukrainian": ["украинцы"],
    "eth_azerbaijani": ["азербайджанцы"],
    "eth_armenian": ["армяне"],
    "eth_lyuli": [],
    "eth_belarusian": ["белорусы", "белоруссы"],
    "eth_jewish": ["евреи"],
    "eth_moldovan": ["молдаване"],
    "eth_german": ["немцы"],
    "eth_georgian": ["грузины"],
    "eth_lithuanian": ["литовцы"],
    "eth_estonian": ["эстонцы", "эсты"],
    "eth_latvian": ["латыши"],
    "eth_other": [],
}


def main():
    rows = list(csv.DictReader(SRC.open(encoding="utf-8")))
    censuses = []
    for year, meta in CENSUSES.items():
        sel = [r for r in rows if int(r["census_year"]) == year]
        assert sel, year
        assert {r["geographic_level"] for r in sel} == {"country"}, year
        denoms = {int(r["denominator"]) for r in sel}
        assert denoms == {meta["denominator"]}, (year, denoms)
        total = sum(int(r["population_count"]) for r in sel)
        if year == 1926:
            assert total == 5267658 and total + 5143 == meta["denominator"]
        else:
            assert total == meta["denominator"], (year, total)
        out_rows = []
        for r in sorted(sel, key=lambda r: (-int(r["population_count"]),
                                            r["original_group_label"])):
            count = int(r["population_count"])
            out_rows.append({
                "group_id": r["group_id"],
                "original_label": r["original_group_label"],
                "count": count,
                "share_pct": 100.0 * count / meta["denominator"],
                "value_status": r["value_status"],
            })
        shares = [r["share_pct"] / 100.0 for r in out_rows]
        censuses.append({
            "year": year, **meta,
            "categories": len(out_rows),
            "category_sum": total,
            "fractionalization": 1.0 - sum(s * s for s in shares),
            "rows": out_rows,
        })
        print(year, len(out_rows), "categories, sum", total,
              "denominator", meta["denominator"])
    doc = {
        "schema_version": 1,
        "dataset": "historical_national",
        "kind": "census",
        "source": "Demoscope Weekly historical census archive "
                  "(demoscope.ru), Uzbek SSR national "
                  "ethnic-composition tables 1926–1989",
        "source_url": "https://www.demoscope.ru/weekly/ssp/"
                      "census_types.php?ct=6",
        "attribution": "Source: Demoscope Weekly historical census "
                       "archive (demoscope.ru); original census "
                       "materials as cited per census (incl. RGAE "
                       "fond 1562, opis 336). Derived tables by "
                       "EthnoAtlas UZ: counts as published, shares "
                       "recomputed on the published denominator.",
        "licence_status": "Open licence (editor's confirmation, 28 December 2026): Demoscope Weekly editor Kirill Vladimirovich Reshetnikov confirmed the tables are published under an open licence and republication is welcome with links to the Demoscope Weekly source pages. No specific licence name was stated; not under the site's CC BY claim and not relicensed by this project. Attribution and source links required.",
        "profile_labels": PROFILE_LABELS,
        "censuses": censuses,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    sys.exit(main())
