"""Sandbox cross-check of Demoscope sng_nac_YY.xls vs the HTML pages.

The Excel files are republic-level only (one sheet, republics x
nationalities; no oblast/district rows). The HTML Uzbek SSR pages omit
zero-count categories that the Excel template lists as 0; this script
verifies every shared label/count agrees and writes the zero-count
categories to data/interim/parsed_sng_nac_<year>_uzssr_xls_zero.csv.

Requires xlrd. Run via run-sandboxed with the .xls files, the parsed
HTML CSVs and this script declared as inputs, data/interim/ as output.
"""
import csv
from pathlib import Path

import xlrd

ROOT = Path(__file__).resolve().parent.parent
YEARS = {1959: "59", 1970: "70", 1979: "79", 1989: "89"}


def main():
    interim = ROOT / "data" / "interim"
    for year, yy in YEARS.items():
        wb = xlrd.open_workbook(str(ROOT / f"data/raw/demoscope/sng_nac_{yy}.xls"))
        assert wb.nsheets == 1, (year, wb.sheet_names())
        s = wb.sheet_by_index(0)
        hdr = 2 if year == 1959 else 1
        labels = [str(s.cell_value(hdr, c)).strip() for c in range(3, s.ncols)]
        uz = next(r for r in range(s.nrows) if s.cell_value(r, 1) == "Узбекская ССР")
        xls = {}
        for i, label in enumerate(labels):
            v = s.cell_value(uz, 3 + i)
            if label and v not in ("", "-"):
                xls[label] = int(v)
        html = {r["label"]: int(r["count"]) for r in csv.DictReader(
            open(interim / f"parsed_sng_nac_{year}_uzssr.csv", encoding="utf-8"))}
        norm = lambda d: {k.lower().replace("из них ", ""): v for k, v in d.items()}
        xn, hn = norm(xls), norm(html)
        diffs = [(k, xn[k], hn[k]) for k in sorted(set(xn) & set(hn)) if xn[k] != hn[k]]
        only_html = sorted(set(hn) - set(xn))
        zeros = [(label, xls[label]) for label in xls
                 if label.lower().replace("из них ", "") not in hn]
        assert not diffs and not only_html, (year, diffs, only_html)
        assert all(v == 0 for _, v in zeros), (year, zeros)
        print(f"{year}: xls republics={s.nrows} cols={len(xls)} "
              f"shared labels agree, zero-count categories omitted by HTML: "
              f"{[z for z, _ in zeros]}")
        with open(interim / f"parsed_sng_nac_{year}_uzssr_xls_zero.csv", "w",
                  newline="", encoding="utf-8") as fh:
            w = csv.writer(fh); w.writerow(["label", "count", "row_kind"])
            w.writerows((label, 0, "subcomponent_zero_in_xls"
                         if label.lower().startswith("из них")
                         else "group_zero_in_xls") for label, _ in zeros)


if __name__ == "__main__":
    main()
