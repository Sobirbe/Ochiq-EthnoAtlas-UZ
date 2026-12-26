"""Ingest first acquired tables (tranche 6): Demoscope 1926/1939 Uzbek SSR
republic tables, Demoscope 1939 district workbook (Uzbek SSR oblasts),
NSC 2026 preliminary ethnic composition by region.

Raw files stay in data/raw/ (gitignored, redistribution terms unverified);
derived observation CSVs go to data/interim/ (also gitignored until terms
are verified). Nothing here invents categories: unregistered groups and
historical geographies are reported by the validators, not silently mapped.

Requires xlrd for the .xls workbook (pip install xlrd); HTML/PDF-text
parsing is stdlib. NSC PDF text via: pdftotext -layout <pdf> /tmp/nsc2026.txt
"""
import csv, re, sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipelines"))
from ethnoatlas.schema import Observation, FIELD_NAMES
from ethnoatlas.registries import Registries
from ethnoatlas.validate import validate_observations

RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"

# Russian label (lowercase, as published) -> registry group_id, only where the
# registry already documents the group. Everything else stays unregistered.
LABEL2GROUP = {
    "узбеки": "eth_uzbek", "русские": "eth_russian", "таджики": "eth_tajik",
    "казахи": "eth_kazakh", "киргизы": "eth_kyrgyz",
    "каракалпаки": "eth_karakalpak", "туркмены": "eth_turkmen",
    "татары": "eth_tatar", "корейцы": "eth_korean", "украинцы": "eth_ukrainian",
    "курама": "eth_qurama", "кипчаки": "eth_kipchak",
    "uzbeks": "eth_uzbek", "karakalpaks": "eth_karakalpak",
    "kazakhs": "eth_kazakh", "tajiks": "eth_tajik", "kyrgyz": "eth_kyrgyz",
    "russians": "eth_russian", "turkmens": "eth_turkmen", "other": "eth_other",
}


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.rows = []; self.row = None; self.cell = None
    def handle_starttag(self, t, a):
        if t == "tr": self.row = []
        if t in ("td", "th") and self.row is not None: self.cell = ""
    def handle_data(self, d):
        if self.cell is not None: self.cell += d
    def handle_endtag(self, t):
        if t in ("td", "th") and self.cell is not None:
            self.row.append(" ".join(self.cell.split())); self.cell = None
        if t == "tr" and self.row is not None:
            self.rows.append(self.row); self.row = None


def html_rows(path):
    p = TableParser()
    p.feed(path.read_text(encoding="cp1251", errors="replace"))
    return p.rows


def num(s):
    s = s.replace("\xa0", "").replace(" ", "").replace(",", ".")
    return int(float(s)) if s not in ("", "-", "–") else None


def obs(**kw):
    base = dict(sex="total", age_group="total", urban_rural="total",
                demographic_dimension="ethnicity", observation_type="census",
                verification_status="unverified",
                comparability_status="comparable_with_caution",
                disclosure_status="internal_only")
    base.update(kw)
    return Observation(**base)


def ingest_1926():
    rows = html_rows(RAW / "demoscope/ussr_nac_26_uzssr.html")
    out, total, foreigners = [], None, None
    in_unspecified_block = False
    for r in rows:
        if len(r) == 10 and r[1].replace(" ", "").isdigit():
            label, both = r[0], num(r[3])  # total, both sexes
            if label == "Итого граждан СССР":
                total = both; continue
            if label == "Иностранцы":
                foreigners = both; continue
            if label.startswith("Народность не указана"):
                in_unspecified_block = True
                label = "а) Тавлинцы"  # parent heading merged into first sub-row
            elif re.match(r"^[а-я]\)", label) and not in_unspecified_block:
                continue  # sub-components of Грузины; including them double-counts
            out.append((label, both, num(r[6]), num(r[9])))  # total/urban/rural both sexes
    # Published total population = USSR citizens + foreigners (5,272,801).
    return out, (total + foreigners if total and foreigners else total)


def ingest_1939_republic():
    rows = html_rows(RAW / "demoscope/sng_nac_39_uzssr.html")
    out, total = [], None
    for r in rows:
        if len(r) == 2 and r[1].replace(" ", "").isdigit():
            if r[0].lower() == "всего":
                total = num(r[1]); continue
            out.append((r[0], num(r[1])))
    return out, total


UZ_OBLASTS = {"Бухарская", "Самаркандская", "Ташкентская", "Ферганская",
              "Хорезмская", "Каракалпакская АССР"}


def ingest_1939_workbook():
    import xlrd
    s = xlrd.open_workbook(str(RAW / "demoscope/ussr_nac_39_ra.xls")).sheet_by_index(0)
    labels = {c: str(s.cell_value(5, c)) for c in range(17, s.ncols)
              if s.cell_value(5, c) != ""}
    rows = []
    for r in range(12, s.nrows):
        if str(s.cell_value(r, 7)) not in UZ_OBLASTS:
            continue
        rows.append({
            "oblast": s.cell_value(r, 7), "district": s.cell_value(r, 11),
            "ter": s.cell_value(r, 13), "ter_code": s.cell_value(r, 14),
            "total": s.cell_value(r, 16) or None,
            "groups": {labels[c]: (int(s.cell_value(r, c)) if s.cell_value(r, c) != "" else None)
                       for c in labels},
        })
    return labels, rows


GEO2026 = {
    "Republic of Uzbekistan": ("uzb", "country"),
    "Rep. of Karakalpakstan": ("uzb_qr", "autonomous_republic"),
    "Andijan Region": ("uzb_andijon", "region"), "Bukhara Region": ("uzb_buxoro", "region"),
    "Jizzakh Region": ("uzb_jizzax", "region"), "Kashkadarya Region": ("uzb_qashqadaryo", "region"),
    "Navoi Region": ("uzb_navoiy", "region"), "Namangan Region": ("uzb_namangan", "region"),
    "Samarkand Region": ("uzb_samarqand", "region"), "Surkhandarya Region": ("uzb_surxondaryo", "region"),
    "Syrdarya Region": ("uzb_sirdaryo", "region"), "Tashkent Region": ("uzb_toshkent", "region"),
    "Fergana Region": ("uzb_fargona", "region"), "Khorezm Region": ("uzb_xorazm", "region"),
    "Tashkent city": ("uzb_toshkent_sh", "city"),
}
GROUPS2026 = ["Uzbeks", "Karakalpaks", "Kazakhs", "Tajiks", "Kyrgyz",
              "Russians", "Turkmens", "Other"]


def ingest_2026(txt_path):
    text = Path(txt_path).read_text(encoding="utf-8", errors="replace")
    # Restrict to the p.62 total-population table; later sections repeat the
    # layout for males/females and must not be read as totals.
    start = text.find("Ethnic composition of the population, by region",
                      text.find("ETHNIC COMPOSITION"))
    end = text.find("Distribution of the population by ethnic composition\n", start)
    text = text[start:end]
    out = []
    for line in text.splitlines():
        for name, (gid, level) in GEO2026.items():
            if line.startswith(name):
                parts = [x for x in re.split(r"\s{2,}", line[len(name):].strip()) if x.strip()]
                if not all(re.fullmatch(r"[\d ]+", x) for x in parts):
                    continue
                nums = [int(x.replace(" ", "")) for x in parts]
                if len(nums) == 9:
                    out.append((name, gid, level, nums[0], dict(zip(GROUPS2026, nums[1:]))))
    # The PDF repeats the regional table (total/male/female sections);
    # keep the first occurrence per geography and verify repeats agree.
    seen, deduped = {}, []
    for row in out:
        if row[1] in seen:
            assert seen[row[1]][3:] == row[3:], f"conflicting repeat for {row[0]}"
            continue
        seen[row[1]] = row; deduped.append(row)
    return deduped


def write_csv(path, observations):
    INTERIM.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELD_NAMES); w.writeheader()
        for o in observations:
            w.writerow({f: getattr(o, f) for f in FIELD_NAMES})


def summarise(name, observations, registries, extra_boundaries=()):
    issues = validate_observations(observations, registries,
                                   extra_boundary_versions=extra_boundaries)
    counts = Counter((i.severity, i.code) for i in issues)
    print(f"\n== {name}: {len(observations)} observations")
    for (sev, code), n in sorted(counts.items()):
        print(f"   {sev} {code}: {n}")
    return issues


def registry_label_map(year):
    """original_label -> group_id from ethnicity_registry for one census."""
    path = ROOT / "data" / "metadata" / "ethnicity_registry.csv"
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["classification_version"] == f"census{year}":
            out[r["original_label"].lower()] = r["group_id"]
            out[re.sub(r"^[а-я]\)\s*", "", r["original_label"]).lower()] = r["group_id"]
    return out


def main(nsc_txt="/tmp/ethno-ingest/nsc2026.txt"):
    registries = Registries(ROOT / "data" / "metadata")
    map26 = {**LABEL2GROUP, **registry_label_map(1926)}
    map39 = {**LABEL2GROUP, **registry_label_map(1939)}

    rows26, total26 = ingest_1926()
    print(f"1926 Uzbek SSR: {len(rows26)} groups, published total={total26}, "
          f"group sum={sum(v for _, v, _, _ in rows26 if v)}")
    o26 = [obs(observation_id=f"c1926_uzssr_{i}", source_id="demoscope_ussr_nac_26",
               table_id="ussr_nac_26.php?reg=6", reference_date="1926-12-17",
               census_year=1926, geographic_id="uzb_ssr_1926", geographic_level="country",
               boundary_version="uzbek_ssr_1926_incl_tajik_assr",
               classification_version="census1926",
               group_id=map26.get(label.lower(), "unregistered:" + label),
               original_group_label=label, population_count=v, denominator=total26,
               source_table="Demoscope ussr_nac_26 reg=6",
               notes="Uzbek SSR incl. Tajik ASSR, excl. Karakalpakstan; boundary not modern")
           for i, (label, v, u, r) in enumerate(rows26) if v is not None]
    write_csv(INTERIM / "observations_1926_uzssr.csv", o26)
    summarise("1926 republic", o26, registries, ("uzbek_ssr_1926_incl_tajik_assr",))

    rows39, total39 = ingest_1939_republic()
    print(f"\n1939 Uzbek SSR: {len(rows39)} groups, published total={total39}, "
          f"group sum={sum(v for _, v in rows39 if v)}")
    o39 = [obs(observation_id=f"c1939_uzssr_{i}", source_id="demoscope_sng_nac_39",
               table_id="sng_nac_39.php?reg=8", reference_date="1939-01-17",
               census_year=1939, geographic_id="uzb_ssr_1939", geographic_level="country",
               boundary_version="uzbek_ssr_1939",
               classification_version="census1939",
               group_id=map39.get(label.lower(), "unregistered:" + label),
               original_group_label=label, population_count=v, denominator=total39,
               source_table="Demoscope sng_nac_39 reg=8",
               notes="Uzbek SSR 1939 boundaries incl. Karakalpak ASSR")
           for i, (label, v) in enumerate(rows39) if v is not None]
    write_csv(INTERIM / "observations_1939_uzssr.csv", o39)
    summarise("1939 republic", o39, registries, ("uzbek_ssr_1939",))

    labels, wb_rows = ingest_1939_workbook()
    by_oblast = Counter(r["oblast"] for r in wb_rows)
    oblast_totals = {r["oblast"]: r["total"] for r in wb_rows
                     if r["district"] == r["oblast"].replace(" АССР", "") or r["ter_code"] == "0t" and r["district"] == r["oblast"]}
    print(f"\n1939 workbook: {len(labels)} ethnic columns; Uzbek SSR rows={len(wb_rows)} "
          f"by oblast={dict(by_oblast)}")
    print(f"   oblast total rows: {oblast_totals}")
    with open(INTERIM / "inventory_1939_workbook_uzssr.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["oblast", "district", "ter", "ter_code", "total"])
        for r in wb_rows:
            w.writerow([r["oblast"], r["district"], r["ter"], r["ter_code"], r["total"]])

    rows2026 = ingest_2026(nsc_txt)
    print(f"\n2026 NSC: {len(rows2026)} geographies parsed")
    o2026 = []
    for name, gid, level, total, groups in rows2026:
        ssum = sum(groups.values())
        print(f"   {name}: total={total} group_sum={ssum} diff={total-ssum}")
        for label, v in groups.items():
            o2026.append(obs(
                observation_id=f"c2026_{gid}_{LABEL2GROUP[label.lower()]}",
                source_id="nsc2026_preliminary", table_id="ethnic_composition_by_region",
                reference_date="2026-01-15", census_year=2026,
                geographic_id=gid, geographic_level=level,
                boundary_version="contemporary (2026)",
                classification_version="census2026_published7",
                group_id=LABEL2GROUP[label.lower()], original_group_label=label,
                population_count=v, denominator=total,
                verification_status="verified",
                source_page="62", source_table="Ethnic composition of the population, by region",
                notes="Preliminary results; 7 named groups + Other only"))
    write_csv(INTERIM / "observations_2026_regions.csv", o2026)
    summarise("2026 regions", o2026, registries)


if __name__ == "__main__":
    main(*sys.argv[1:])
