#!/usr/bin/env python3
"""Extract publishable 1939 district/city aggregates for the website.

Reads the local Demoscope workbook data/raw/demoscope/
ussr_nac_39_ra.xls (gitignored raw; converted to .xlsx in a temp dir
with LibreOffice and read with openpyxl) plus the historical
geography registry, and writes website/data/districts_1939.json:
the 141 leaf units (116 whole districts + 25 whole cities) in the
six Uzbek SSR oblasts, oblast-selected nationalities plus the
partial-distribution residual, exactly as published.

Publication basis: disclosure and data-quality review
reports/district_1939_disclosure_review.md (2026-12-26, approved by
Sobir Shukurov). Subunits (210) and the 52 extra named cells that
overlap the residual are NOT extracted. Small counts (1-4) are
flagged, never suppressed or altered. No map: no verified 1939
boundary geometry exists in the project.

Rights: same position as the historical national series — full
attribution to Demoscope Weekly (original RGAE fond 1562, opis
336) with a link to the source workbook. On 2026-12-28 editor
Kirill Vladimirovich Reshetnikov confirmed the tables are
published under an open licence and republication is welcome
with source links; no specific licence name was stated, so this
is recorded as "open licence (editor's confirmation)", not a
named Creative Commons licence and not under the site's CC BY
claim.

Validation (any mismatch aborts): 357 Uzbek SSR rows matching the
registry in sequence; leaf units sum exactly to each oblast total;
oblast totals sum to 6,271,269; selected + residual sums exactly to
every leaf and oblast total; no blanks in selected leaf cells.
"""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent  # repo root
RAW = ROOT / "data" / "raw" / "demoscope" / "ussr_nac_39_ra.xls"
REGISTRY = ROOT / "data" / "metadata" / \
    "historical_geography_registry_1939.csv"
OUT = ROOT / "website" / "data" / "districts_1939.json"

UZ_OBLASTS = ["Бухарская", "Самаркандская", "Ташкентская",
              "Ферганская", "Хорезмская", "Каракалпакская АССР"]
OBLAST_EN = {"Бухарская": "Bukhara oblast",
             "Самаркандская": "Samarkand oblast",
             "Ташкентская": "Tashkent oblast",
             "Ферганская": "Fergana oblast",
             "Хорезмская": "Khorezm oblast",
             "Каракалпакская АССР": "Karakalpak ASSR"}
GROUP_EN = {"Русские": "Russians", "Украинцы": "Ukrainians",
            "Узбеки": "Uzbeks", "Туркмены": "Turkmens",
            "Таджики": "Tajiks", "Казахи": "Kazakhs",
            "Татары": "Tatars", "Евреи": "Jews", "Арабы": "Arabs",
            "Киргизы": "Kyrgyz", "Иранцы": "Iranians",
            "Корейцы": "Koreans", "Армяне": "Armenians",
            "Немцы": "Germans", "Каракалпаки": "Karakalpaks",
            "Уйгуры": "Uyghurs"}
RESIDUAL_EN = "Other (partial distribution)"
REPUBLIC_TOTAL = 6271269

TRANSLIT = {"а": "a", "б": "b", "в": "v", "г": "g", "д": "d",
            "е": "e", "ё": "e", "ж": "zh", "з": "z", "и": "i",
            "й": "y", "к": "k", "л": "l", "м": "m", "н": "n",
            "о": "o", "п": "p", "р": "r", "с": "s", "т": "t",
            "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch",
            "ш": "sh", "щ": "shch", "ъ": "", "ы": "y", "ь": "",
            "э": "e", "ю": "yu", "я": "ya"}


def translit(s):
    return "".join(TRANSLIT.get(ch.lower(), ch.lower()) for ch in s)


def read_workbook():
    import openpyxl
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx",
             "--outdir", tmp, str(RAW)],
            check=True, capture_output=True, timeout=300)
        xlsx = Path(tmp) / (RAW.stem + ".xlsx")
        wb = openpyxl.load_workbook(xlsx, data_only=True,
                                    read_only=True)
        rows = list(wb.active.iter_rows(values_only=True))
    labels = {c: str(rows[5][c]).strip()
              for c in range(17, len(rows[5]))
              if rows[5][c] not in (None, "")}
    residual = [v for v in labels.values()
                if v.startswith("Прочие (для")][0]
    data = []
    for r in rows[12:]:
        if str(r[7]) in UZ_OBLASTS:
            data.append({
                "oblast": r[7],
                "district": (r[11] or "").strip(),
                "ter": (r[13] or "").strip(),
                "total": int(r[16]),
                "groups": {labels[c]: (int(r[c])
                                       if r[c] not in (None, "")
                                       else None)
                           for c in labels},
            })
    return residual, data


def main():
    if not RAW.exists():
        sys.exit(f"raw workbook missing: {RAW}")
    residual_label, data = read_workbook()
    registry = list(csv.DictReader(REGISTRY.open(encoding="utf-8")))
    assert len(data) == len(registry) == 357, (len(data),
                                               len(registry))
    for d, r in zip(data, registry):
        assert d["oblast"] == r["oblast_label_ru"], (d, r)
        assert d["district"] == r["district_label_ru"].strip(), (d, r)
        assert d["ter"] == r["territory_label_ru"].strip(), (d, r)
        d["row_type"] = r["row_type"]
        d["level"] = r["geographic_level"]
        d["id"] = r["geographic_id"]

    oblast_rows = [d for d in data if d["row_type"] == "oblast_total"]
    leaf = [d for d in data if d["row_type"] == "leaf_unit"]
    assert len(oblast_rows) == 6 and len(leaf) == 141
    assert sum(d["total"] for d in oblast_rows) == REPUBLIC_TOTAL

    oblasts = []
    small = zero = 0
    for o in oblast_rows:
        selected = [k for k, v in o["groups"].items()
                    if v is not None]
        assert residual_label in selected
        named = [k for k in selected if k != residual_label]
        assert all(k in GROUP_EN for k in named), named
        units = [d for d in leaf if d["oblast"] == o["oblast"]]
        assert sum(d["total"] for d in units) == o["total"], o
        assert sum(o["groups"][k] for k in selected) == o["total"]
        out_units = []
        for d in units:
            assert all(d["groups"][k] is not None for k in selected)
            assert sum(d["groups"][k] for k in selected) == d["total"]
            cells = []
            for k in selected:
                v = d["groups"][k]
                small += 1 <= v <= 4
                zero += v == 0
                cells.append({
                    "label_ru": k,
                    "label_en": GROUP_EN.get(k, RESIDUAL_EN),
                    "count": v,
                    "share_pct": 100.0 * v / d["total"],
                    "flag_small_count": 1 <= v <= 4,
                })
            unit = {
                "id": d["id"], "name_ru": d["district"],
                "name_translit": translit(d["district"]),
                "level": d["level"], "total": d["total"],
                "cells": cells,
            }
            # clean display names + source spelling fields
            # (rules in district_names_1939.py)
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from district_names_1939 import display_fields
            unit.update(display_fields(d["district"], d["level"]))
            out_units.append(unit)
        oblasts.append({
            "label_ru": o["oblast"],
            "label_en": OBLAST_EN[o["oblast"]],
            "slug": translit(o["oblast"]).replace(" ", "-"),
            "total": o["total"],
            "groups": [{"label_ru": k,
                        "label_en": GROUP_EN.get(k, RESIDUAL_EN),
                        "count": o["groups"][k],
                        "share_pct": 100.0 * o["groups"][k]
                        / o["total"]} for k in selected],
            "units": out_units,
        })
    assert (small, zero) == (64, 22), (small, zero)

    doc = {
        "dataset": "districts_1939",
        "title": "Districts and cities, 1939 census",
        "reference_date": "17 January 1939",
        "territory": "Uzbek SSR including the Karakalpak ASSR, "
                     "in its 1939 oblasts and districts — not "
                     "modern regions or districts.",
        "denominator": REPUBLIC_TOTAL,
        "units_total": len(leaf),
        "districts": sum(1 for d in leaf
                         if d["level"] == "district"),
        "cities": sum(1 for d in leaf if d["level"] == "city"),
        "residual_label_ru": residual_label,
        "source": "Demoscope Weekly historical census archive",
        "source_table": "ussr_nac_39_ra.xls",
        "source_url": "https://www.demoscope.ru/weekly/ssp/"
                      "ussr_nac_39_ra.xls",
        "original_source": "1939 census materials, Russian State "
                           "Archive of the Economy (RGAE), fond "
                           "1562, opis 336, as cited by Demoscope "
                           "Weekly.",
        "attribution": "Source: Demoscope Weekly historical census "
                       "archive (demoscope.ru), 1939 district/city "
                       "table for the Uzbek SSR; original census "
                       "materials RGAE fond 1562, opis 336. Derived "
                       "table by EthnoAtlas UZ.",
        "licence_status": "Open licence (editor's confirmation, 28 December 2026): Demoscope Weekly editor Kirill Vladimirovich Reshetnikov confirmed the tables are published under an open licence and republication is welcome with links to the Demoscope Weekly source pages. No specific licence name was stated; not under the site's CC BY claim and not relicensed by this project. Attribution and source links required. Published "
                          "after disclosure review on 26 December 2026.",
        "oblasts": oblasts,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    print(f"wrote {OUT}: {len(leaf)} leaf units, "
          f"{sum(len(o['units']) * len(o['groups']) for o in oblasts)}"
          f" cells, small={small}, zero={zero}")


if __name__ == "__main__":
    main()
