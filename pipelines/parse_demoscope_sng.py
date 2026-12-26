"""Sandbox parser for downloaded Demoscope sng_nac_YY Uzbek SSR pages.

Run via run-sandboxed (downloaded files are untrusted input), e.g.:
  run-sandboxed --input pipelines/parse_demoscope_sng.py \
    --input data/raw/demoscope/sng_nac_59_uzssr.html ... \
    --output data/interim/ -- python3 pipelines/parse_demoscope_sng.py

Writes data/interim/parsed_sng_nac_<year>_uzssr.csv (label,count,row_kind)
plus a printed summary. Row kinds: total / group / subcomponent
("из них ..." rows are components of the preceding aggregate and must not
be added to the group sum). Nothing is altered or harmonised here.
"""
import csv, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
YEARS = {1959: "59", 1970: "70", 1979: "79", 1989: "89"}
TOTAL_LABELS = {"всего", "все национальности"}


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.rows = []; self.row = None; self.cell = None
        self.selected = None; self._opt = None
    def handle_starttag(self, t, a):
        a = dict(a)
        if t == "tr": self.row = []
        if t in ("td", "th") and self.row is not None: self.cell = ""
        if t == "option":
            self._opt = (a.get("value"), "selected" in a, "")
    def handle_data(self, d):
        if self.cell is not None: self.cell += d
        if self._opt is not None:
            v, sel, txt = self._opt; self._opt = (v, sel, txt + d)
    def handle_endtag(self, t):
        if t in ("td", "th") and self.cell is not None:
            self.row.append(" ".join(self.cell.replace("\xa0", " ").split()))
            self.cell = None
        if t == "tr" and self.row is not None:
            self.rows.append(self.row); self.row = None
        if t == "option" and self._opt is not None:
            v, sel, txt = self._opt
            if sel: self.selected = (v, " ".join(txt.split()))
            self._opt = None


def parse(path):
    p = TableParser()
    p.feed(path.read_text(encoding="cp1251", errors="replace"))
    out = []
    for r in p.rows:
        if len(r) != 2 or not r[1].replace(" ", "").isdigit():
            continue
        label, count = r[0], int(r[1].replace(" ", ""))
        low = label.lower()
        if low in TOTAL_LABELS:
            kind = "total"
        elif low.startswith("из них"):
            kind = "subcomponent"
        else:
            kind = "group"
        out.append((label, count, kind))
    return p.selected, out


def main():
    interim = ROOT / "data" / "interim"
    interim.mkdir(parents=True, exist_ok=True)
    for year, yy in YEARS.items():
        src = ROOT / "data" / "raw" / "demoscope" / f"sng_nac_{yy}_uzssr.html"
        selected, rows = parse(src)
        totals = [c for _, c, k in rows if k == "total"]
        groups = [(l, c) for l, c, k in rows if k == "group"]
        subs = [(l, c) for l, c, k in rows if k == "subcomponent"]
        gsum = sum(c for _, c in groups)
        print(f"{year}: selected={selected} rows={len(rows)} groups={len(groups)} "
              f"subcomponents={len(subs)} total={totals} group_sum={gsum} "
              f"diff={(totals[0]-gsum) if totals else None}")
        for l, c in subs:
            print(f"   subcomponent: {l} = {c}")
        # residual / unspecified rows are where double-counting hides; show them
        for l, c in groups:
            if any(s in l.lower() for s in ("прочие", "других", "не указав", "не указавшие")):
                print(f"   residual-like group row: {l} = {c}")
        print(f"   first groups: {groups[:5]}")
        print(f"   last groups: {groups[-5:]}")
        with open(interim / f"parsed_sng_nac_{year}_uzssr.csv", "w",
                  newline="", encoding="utf-8") as fh:
            w = csv.writer(fh); w.writerow(["label", "count", "row_kind"])
            w.writerows(rows)


if __name__ == "__main__":
    main()
