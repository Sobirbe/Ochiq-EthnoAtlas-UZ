#!/usr/bin/env python3
"""Sandbox parser for tranche 10 raw files (user-downloaded third-party).

Run ONLY via /opt/hatch/bin/run-sandboxed (see
ingest_egov2021_nsc2026final.py, which invokes it that way). Reads the
egov 2021 estimate CSV and NSC 2026 final tables 2.1/2.3/2.4/2.10 and
writes tidy parsed CSVs to data/interim/. No interpretation beyond
preserving published labels and cell values ('x' kept verbatim).
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INTERIM = ROOT / "data" / "interim"
GROUPS_2026 = ["Uzbeks", "Karakalpaks", "Kazakhs", "Tajiks", "Kyrgyz",
               "Russians", "Turkmens", "other"]


def write(name, fields, rows):
    INTERIM.mkdir(parents=True, exist_ok=True)
    with open(INTERIM / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    print(name, len(rows))


def parse_egov():
    path = ROOT / "data/raw/egov/2-001-1779.csv"
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = [r for r in csv.reader(fh) if any(c.strip() for c in r)]
    header = rows[0]
    assert header[1] == "Nomi", header
    geo_labels = [h.strip() for h in header[2:]]
    out = []
    for r in rows[1:]:
        for geo, val in zip(geo_labels, r[2:]):
            out.append(dict(row_no=r[0].strip(), group_label=r[1].strip(),
                            geography_label=geo, count=int(val)))
    write("parsed_egov2021.csv",
          ["row_no", "group_label", "geography_label", "count"], out)


def nsc_rows(name):
    path = ROOT / "data/raw/nsc2026-final" / name
    text = path.read_text(encoding="utf-8-sig")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    title = lines[0].strip()
    hdr = next(i for i, ln in enumerate(lines)
               if ln.startswith("Region / indicator"))
    header = lines[hdr].split(";")
    body = [ln.split(";") for ln in lines[hdr + 2:]]  # skip unit row
    return title, header, body


def parse_nsc():
    out = []
    # 2.1 wide: geography rows x ethnic-group columns
    title, header, body = nsc_rows("table_2.1_en.csv")
    cols = [h.strip() for h in header[1:]]
    for r in body:
        for col, val in zip(cols, r[1:]):
            out.append(dict(table_id="2.1", table_title=title,
                            geography_label=r[0].strip(),
                            row_label=r[0].strip(), column_label=col,
                            count_raw=val.strip()))
    # 2.3 / 2.4 / 2.10 long blocks: geography total row, then group rows
    for tid in ("2.3", "2.4", "2.10"):
        title, header, body = nsc_rows(f"table_{tid}_en.csv")
        cols = [h.strip() for h in header[1:]]
        geo = None
        for r in body:
            label = r[0].strip()
            if label not in GROUPS_2026:
                geo = label
            assert geo, (tid, label)
            for col, val in zip(cols, r[1:]):
                out.append(dict(table_id=tid, table_title=title,
                                geography_label=geo, row_label=label,
                                column_label=col, count_raw=val.strip()))
    write("parsed_nsc2026final.csv",
          ["table_id", "table_title", "geography_label", "row_label",
           "column_label", "count_raw"], out)


if __name__ == "__main__":
    parse_egov()
    parse_nsc()
