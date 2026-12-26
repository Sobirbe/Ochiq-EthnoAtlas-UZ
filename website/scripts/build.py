#!/usr/bin/env python3
"""Build the EthnoAtlas UZ static site (zero dependencies, stdlib only).

Data policy: the ONLY figures rendered are clearly published aggregates
already analysed in the project reports:
  * 1926 / 1939 national ethnic shares (groups named in
    analysis/first_analysis.md), plus the 1926 published label «Казаки»;
  * 2026 national and regional shares (7 named groups + Other,
    preliminary results table p.62);
  * fractionalization values reported in first_analysis.md /
    analytical_results.csv, with their truncation caveats.
Group counts are deliberately not republished; shares + denominators only.
Missing means "not separately published" and is never rendered as zero.

Input : ../analysis/analytical_results.csv if present (local derived file),
        otherwise data/published_aggregates.json written by a previous build.
Output: static HTML in website/ (relative links; works from file://,
        any sub-path, or any static host). No deployment is performed.
"""
import csv
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # website/
PROJECT = ROOT.parent                                   # ethnoatlas-uz/
CSV_PATH = PROJECT / "analysis" / "analytical_results.csv"
DATA_JSON = ROOT / "data" / "published_aggregates.json"
LOCALE = json.loads((ROOT / "locales" / "en.json").read_text(encoding="utf-8"))

GROUPS = [  # groups named in analysis/first_analysis.md, in its order
    ("eth_uzbek", "Uzbeks"), ("eth_tajik", "Tajiks"),
    ("eth_russian", "Russians"), ("eth_karakalpak", "Karakalpaks"),
    ("eth_kyrgyz", "Kyrgyz"), ("eth_turkmen", "Turkmens"),
    ("eth_kazakh", "Kazakhs"), ("eth_korean", "Koreans"),
    ("eth_tatar", "Tatars"), ("eth_other", "Other"),
]
GROUP_LABEL = dict(GROUPS)
GROUP_SLUG = {g: g.replace("eth_", "") for g, _ in GROUPS}
NAMED_2026 = [g for g, _ in GROUPS]  # 7 named + Other; korean/tatar absent

SOURCES = {
    1926: {
        "source": "1926 census, Uzbek SSR ethnic composition table as "
                  "republished in the Demoscope Weekly historical census "
                  "archive; analysed in EthnoAtlas UZ "
                  "analysis/first_analysis.md",
        "denominator": 5272801,
        "reference": "1926 census (exact reference day not recorded in "
                     "the project extract)",
        "territory": "Uzbek SSR including the Tajik ASSR and excluding "
                     "Karakalpakstan — not the modern territory",
    },
    1939: {
        "source": "1939 census, Uzbek SSR ethnic composition table as "
                  "republished in the Demoscope Weekly historical census "
                  "archive; analysed in EthnoAtlas UZ "
                  "analysis/first_analysis.md",
        "denominator": 6271269,
        "reference": "1939 census (exact reference day not recorded in "
                     "the project extract)",
        "territory": "Uzbek SSR in 1939 boundaries, including the "
                     "Karakalpak ASSR",
    },
    2026: {
        "source": "National Statistics Committee of Uzbekistan, 2026 "
                  "census preliminary results, ethnic composition by "
                  "region (p.62); analysed in EthnoAtlas UZ "
                  "analysis/first_analysis.md. Final tables have not "
                  "yet been reconciled in this project",
        "denominator": 39047321,
        "reference": "15 January 2026",
        "territory": "Republic of Uzbekistan (14 territorial units); "
                     "seven named groups + Other only — the full group "
                     "list has not been located",
    },
}


def fmt(n):
    return f"{n:,}"


def pct(v):
    return "—" if v is None else f"{v:.2f}"


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


# ---------------------------------------------------------------- data ----
def extract_from_csv():
    rows = list(csv.DictReader(CSV_PATH.open(encoding="utf-8")))
    national = {1926: {}, 1939: {}, 2026: {}}
    kazaki_1926 = None
    regional, regional_denom, regional_f = {}, {}, {}
    diversity = {}
    for r in rows:
        if r["table"] not in ("national_top15", "regional_2026",
                              "regional_diversity_2026",
                              "national_diversity"):
            continue
        # Recompute the share from count/denominator so displayed
        # rounding matches first_analysis.md (CSV share_pct is already
        # rounded to 3dp). Counts are used internally only and are
        # never written to the site or the download bundle.
        if r["count"] and r["denominator"]:
            share = 100.0 * int(r["count"]) / int(r["denominator"])
        elif r["share_pct"]:
            share = float(r["share_pct"])
        else:
            share = None
        if r["table"] == "national_top15":
            year = int(r["census_year"])
            if r["group_id"] == "eth1926_kazaki":
                kazaki_1926 = share
            elif r["group_id"] in GROUP_LABEL:
                national[year][r["group_id"]] = share
                assert int(r["denominator"]) == SOURCES[year]["denominator"], r
        elif r["table"] == "regional_2026" and r["geography"] != "Uzbekistan":
            regional.setdefault(r["geography"], {})[r["group_id"]] = share
            regional_denom[r["geography"]] = int(r["denominator"])
        elif r["table"] == "regional_diversity_2026" \
                and r["geography"] != "Uzbekistan":
            regional_f[r["geography"]] = float(
                re.search(r"F=([\d.]+)", r["value"]).group(1))
        elif r["table"] == "national_diversity":
            year = int(r["census_year"])
            diversity[year] = {
                "k": int(re.search(r"k=(\d+)", r["label"]).group(1)),
                "F": float(re.search(r"F=([\d.]+)", r["value"]).group(1)),
                "effN_simpson": float(
                    re.search(r"effN_simpson=([\d.]+)", r["value"]).group(1)),
            }
    data = {"national": {str(y): v for y, v in national.items()},
            "kazaki_1926_share_pct": kazaki_1926,
            "regional_2026": regional,
            "regional_2026_denominators": regional_denom,
            "regional_2026_fractionalization": regional_f,
            "national_diversity": {str(y): v for y, v in diversity.items()},
            "sources": {str(y): s for y, s in SOURCES.items()},
            "provenance": "Extracted by website/scripts/build.py from "
                          "analysis/analytical_results.csv (shares recomputed "
                          "from count/denominator for exact rounding; "
                          "only shares and denominators are published, "
                          "group counts are not republished)."}
    # sanity: published 2026 shares must sum to ~100 at every geography
    assert abs(sum(national[2026].values()) - 100) < 0.05, national[2026]
    for geo, vals in regional.items():
        assert len(vals) == 8 and abs(sum(vals.values()) - 100) < 0.05, geo
    assert len(regional) == 14, sorted(regional)
    return data


def load_data():
    if CSV_PATH.exists():
        data = extract_from_csv()
        DATA_JSON.parent.mkdir(parents=True, exist_ok=True)
        DATA_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False)
                             + "\n", encoding="utf-8")
        return data
    if DATA_JSON.exists():
        return json.loads(DATA_JSON.read_text(encoding="utf-8"))
    sys.exit("No data: neither analysis/analytical_results.csv nor "
             "website/data/published_aggregates.json found.")


# -------------------------------------------------------------- charts ----
SEQ = ["#08306b", "#08519c", "#2171b5", "#4292c6",
       "#6baed6", "#9ecae1", "#c6dbef"]  # ColorBrewer Blues, colourblind-safe
BAR = "#2171b5"


def esc(s):
    return html.escape(str(s), quote=True)


def bar_chart(items, aria_label, max_value=None, sequential=False):
    """items: [(label, value_or_None, value_text)]. Linear scale from zero.
    Missing values draw no bar and are labelled, never shown as zero."""
    vals = [v for _, v, _ in items if v is not None]
    maxv = max_value or (max(vals) if vals else 1)
    label_w, bar_w, row_h = 205, 400, 30
    width, height = 720, row_h * len(items) + 8
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" '
           f'aria-label="{esc(aria_label)}">']
    for i, (label, value, text) in enumerate(items):
        y = i * row_h + 4
        out.append(f'<text x="{label_w - 8}" y="{y + 16}" text-anchor="end" '
                   f'font-size="13" fill="currentColor">{esc(label)}</text>')
        if value is None:
            out.append(f'<text x="{label_w + 4}" y="{y + 16}" font-size="13" '
                       f'font-style="italic" fill="currentColor">'
                       f'not separately published</text>')
        else:
            w = max(1.5, bar_w * value / maxv)
            if sequential:
                idx = min(len(SEQ) - 1,
                          int((1 - value / maxv) * len(SEQ)))
                fill = SEQ[idx]
            else:
                fill = BAR
            out.append(f'<rect x="{label_w}" y="{y + 3}" width="{w:.1f}" '
                       f'height="18" fill="{fill}"></rect>')
            out.append(f'<text x="{label_w + w + 6:.1f}" y="{y + 16}" '
                       f'font-size="13" fill="currentColor">'
                       f'{esc(text)}</text>')
    out.append("</svg>")
    return "\n".join(out)


def trend_chart(data):
    """Grouped bars per group; no connecting lines across censuses whose
    territory/classification differ. 1926 «Казаки» is hatched + labelled."""
    years = [1926, 1939, 2026]
    fills = {1926: "#9ecae1", 1939: "#4292c6", 2026: "#08306b"}
    label_w, bar_w = 150, 440
    groups = [g for g, _ in GROUPS if g != "eth_other"]
    row_h, bar_h = 58, 15
    width, height = 720, row_h * len(groups) + 30
    maxv = 100.0
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="'
           'Grouped bar chart of national ethnic shares in 1926, 1939 and '
           '2026. Exact values are in the data table below. Territory and '
           'classification differ between censuses.">',
           '<defs><pattern id="hatch" width="6" height="6" '
           'patternUnits="userSpaceOnUse"><rect width="6" height="6" '
           'fill="#9ecae1"></rect><path d="M0 6 L6 0" stroke="#08306b" '
           'stroke-width="1.4"></path></pattern></defs>']
    lx = label_w
    for year in years:
        out.append(f'<rect x="{lx}" y="2" width="14" height="14" '
                   f'fill="{fills[year]}"></rect><text x="{lx + 19}" y="14" '
                   f'font-size="13" fill="currentColor">{year}</text>')
        lx += 90
    out.append(f'<rect x="{lx}" y="2" width="14" height="14" '
               f'fill="url(#hatch)"></rect><text x="{lx + 19}" y="14" '
               f'font-size="13" fill="currentColor">1926 label «Казаки»'
               f'</text>')
    for i, gid in enumerate(groups):
        y0 = 28 + i * row_h
        out.append(f'<text x="{label_w - 8}" y="{y0 + 26}" '
                   f'text-anchor="end" font-size="13" font-weight="bold" '
                   f'fill="currentColor">{esc(GROUP_LABEL[gid])}</text>')
        for j, year in enumerate(years):
            y = y0 + j * (bar_h + 2)
            value = data["national"][str(year)].get(gid)
            fill = fills[year]
            if gid == "eth_kazakh" and year == 1926:
                value = data["kazaki_1926_share_pct"]
                fill = "url(#hatch)"
            if value is None:
                out.append(f'<text x="{label_w + 4}" y="{y + 12}" '
                           f'font-size="12" font-style="italic" '
                           f'fill="currentColor">{year}: not separately '
                           f'published</text>')
            else:
                w = max(1.5, bar_w * value / maxv)
                out.append(f'<rect x="{label_w}" y="{y}" width="{w:.1f}" '
                           f'height="{bar_h}" fill="{fill}"></rect>')
                out.append(f'<text x="{label_w + w + 6:.1f}" y="{y + 12}" '
                           f'font-size="12" fill="currentColor">'
                           f'{value:.2f}%</text>')
    out.append("</svg>")
    return "\n".join(out)


def source_line(year, denominator=None):
    s = SOURCES[year]
    denom = denominator if denominator is not None else s["denominator"]
    return (f'<p class="source"><strong>{LOCALE["source"]}:</strong> '
            f'{esc(s["source"])}. <strong>{LOCALE["denominator"]}:</strong> '
            f'{fmt(denom)}. <strong>{LOCALE["reference_date"]}:</strong> '
            f'{esc(s["reference"])}. Territory: {esc(s["territory"])}.</p>')


def table(caption, headers, rows, numeric_cols=()):
    th = "".join(
        f'<th scope="col"{" class=num" if i in numeric_cols else ""}>'
        f'{esc(h)}</th>' for i, h in enumerate(headers))
    body = []
    for row in rows:
        cells = []
        for i, cell in enumerate(row):
            cls = ' class="num"' if i in numeric_cols else ""
            if i == 0:
                cells.append(f'<th scope="row">{cell}</th>')
            else:
                cells.append(f'<td{cls}>{cell}</td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    return (f'<div class="table-scroll"><table><caption>{esc(caption)}'
            f'</caption><thead><tr>{th}</tr></thead><tbody>'
            + "".join(body) + "</tbody></table></div>")


# ------------------------------------------------------------ template ----
NAV = [("nav_home", ""), ("nav_atlas", "atlas/"),
       ("nav_communities", "communities/"), ("nav_regions", "regions/"),
       ("nav_trends", "trends/"), ("nav_languages", "languages/"),
       ("nav_research", "research/"), ("nav_about", "about/")]


def page(depth, current, title, description, body):
    p = "../" * depth
    nav = "".join(
        f'<li><a href="{p}{path or "./"}"'
        f'{" aria-current=page" if path == current else ""}>'
        f'{esc(LOCALE[key])}</a></li>' for key, path in NAV)
    langs = " · ".join(
        [f'<strong aria-current="true">{esc(LOCALE["language_en"])}</strong>']
        + [f'<span aria-disabled="true" title="{esc(LOCALE["language_pending"])}">'
           f'{name} ({esc(LOCALE["language_pending"])})</span>'
           for name in ("Uzbek (Latin)", "Uzbek (Cyrillic)", "Russian",
                        "Karakalpak")])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — {esc(LOCALE['site_title'])}</title>
<meta name="description" content="{esc(description)}">
<link rel="stylesheet" href="{p}assets/css/site.css">
</head>
<body>
<a class="skip" href="#main">{esc(LOCALE['skip_to_content'])}</a>
<header class="site">
  <div class="masthead">
    <a class="title" href="{p}./">{esc(LOCALE['site_title'])}</a>
    <p class="subtitle">{esc(LOCALE['site_subtitle'])}</p>
  </div>
  <p class="independent">{esc(LOCALE['independent_notice'])}</p>
  <nav class="main" aria-label="{esc(LOCALE['nav_label'])}"><ul>{nav}</ul></nav>
  <p class="lang">{esc(LOCALE['language_label'])}: {langs}</p>
</header>
<main id="main"><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
<p>{esc(LOCALE['independent_notice'])}</p>
<p>{esc(LOCALE['footer_note'])}</p>
</div></footer>
<script src="{p}assets/js/site.js" defer></script>
</body>
</html>
"""


def write(rel, content):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return rel


def cite_block(title):
    return (f'<h2>{esc(LOCALE["how_to_cite"])}</h2><p>EthnoAtlas UZ '
            f'(independent research project; principal researcher Sobir '
            f'Shukurov), “{esc(title)}”, accessed [date]. Census figures '
            f'should also be cited to their original source, named under '
            f'each chart and table.</p>')


def coverage_table():
    rows = [
        ["1926 census", "Published here (national shares)",
         "Not published here", "Not published here",
         "No verified boundary geometry in the project yet"],
        ["1939 census", "Published here (national shares)",
         "Not published here",
         "Acquired by the project; not published here pending "
         "disclosure and redistribution review",
         "No verified boundary geometry in the project yet"],
        ["2026 census (preliminary table)",
         "Published here (7 named groups + Other)",
         "Published here (14 territorial units)",
         "Not released in the table used here",
         "No verified boundary geometry in the project yet"],
        ["Languages (mother tongue etc.)",
         "Not published here — no verified language table has been "
         "ingested and validated yet",
         "Not published here", "Not published here", "—"],
    ]
    return table("Data coverage of this website",
                 ["Source", "National", "Regional", "District", "Map"],
                 [[esc(c) for c in r] for r in rows])


# --------------------------------------------------------------- pages ----
def composition_2026(data):
    nat = data["national"]["2026"]
    order = sorted(nat, key=lambda g: -nat[g])
    items = [(GROUP_LABEL[g], nat[g], f"{nat[g]:.2f}%") for g in order]
    chart = bar_chart(items, "Horizontal bar chart of the 2026 census "
                      "preliminary ethnic composition of Uzbekistan: "
                      + "; ".join(f"{GROUP_LABEL[g]} {nat[g]:.2f} percent"
                                  for g in order)
                      + ". Linear scale. Exact values are in the data "
                        "table below.", max_value=100)
    rows = [[esc(GROUP_LABEL[g]), pct(nat[g])] for g in order]
    tbl = table("Ethnic composition of Uzbekistan, 2026 census "
                "(preliminary results, seven named groups + Other)",
                [LOCALE["group"], LOCALE["share_pct"]], rows,
                numeric_cols=(1,))
    return (f'<figure class="chart"><figcaption>Ethnic composition, '
            f'2026 census (preliminary results)</figcaption>{chart}'
            f'{source_line(2026)}</figure>'
            f'<h3>{esc(LOCALE["data_table_for_chart"])}</h3>{tbl}'
            f'{source_line(2026)}'
            f'<p>“Other” is the published residual category: every group '
            f'not among the seven named, including groups named in '
            f'earlier censuses such as Tatars, Koreans and Ukrainians. '
            f'Their absence as separate lines is a publication '
            f'truncation, not a disappearance, and never a zero.</p>')


def home(data):
    nat = data["national"]["2026"]
    body = f"""
<h1>Ethnic composition of Uzbekistan, 1926–2026</h1>
<p class="lede">An independent historical atlas of who lives in
Uzbekistan, built only from published census aggregates — with the
territory, classification and gaps of each census stated next to every
figure.</p>
<div class="headline">
  <div class="stat"><span class="value">{fmt(SOURCES[2026]['denominator'])}</span>
  <span class="label">residents counted, 2026 census preliminary results
  (reference date 15 January 2026)</span></div>
  <div class="stat"><span class="value">{nat['eth_uzbek']:.1f}%</span>
  <span class="label">Uzbeks, share of the 2026 preliminary total
  (seven named groups + Other)</span></div>
  <div class="stat"><span class="value">1926 · 1939 · 2026</span>
  <span class="label">census years published on this site so far —
  territory differs between them</span></div>
</div>
{composition_2026(data)}
<h2>What is — and is not — on this site</h2>
<p>This first skeleton publishes only figures already analysed and
documented in the project reports: national ethnic shares for 1926 and
1939, and national and regional shares for 2026 (preliminary results).
Sections without verified data are not filled with placeholders: the
<a href="atlas/">atlas map</a> waits for verified boundary geometry and
the <a href="languages/">languages</a> section waits for a validated
language table; both pages state their coverage instead of showing an
empty dashboard.</p>
{coverage_table()}
<p class="source"><strong>Coverage statement:</strong> project status as
documented in PROJECT_PROGRESS.md and analysis/first_analysis.md
(26 December 2026).</p>
<div class="warning"><strong>Read shares with their territory.</strong>
The 1926 total includes the Tajik ASSR and excludes Karakalpakstan;
1939 is the Uzbek SSR including the Karakalpak ASSR; 2026 is the
Republic of Uzbekistan. Changes between censuses therefore mix
demographic change, migration, reclassification and boundary change.
This site does not allocate causes. {esc(LOCALE['missing_not_zero'])}</div>
<h2>Start exploring</h2>
<div class="cards">
  <div class="card"><h3><a href="communities/">Ethnic communities</a></h3>
  <p>One profile per group named in the published tables, with its
  classification history and 2026 regional distribution where published.</p></div>
  <div class="card"><h3><a href="regions/">Regions</a></h3>
  <p>2026 preliminary composition of the 14 territorial units, each
  compared with the national composition.</p></div>
  <div class="card"><h3><a href="trends/">Historical trends</a></h3>
  <p>1926, 1939 and 2026 side by side — deliberately not joined by
  trend lines across non-comparable censuses.</p></div>
  <div class="card"><h3><a href="research/">Research and data</a></h3>
  <p>Sources, methodology, coverage, downloads of the published
  aggregates shown here, and how to cite them.</p></div>
</div>
{cite_block('Ethnic composition of Uzbekistan, 1926–2026')}"""
    return write("index.html", page(0, "", "Home",
                 "Historical Ethnodemographic Atlas of Uzbekistan: "
                 "published census ethnic composition, 1926, 1939, 2026.",
                 body))


def atlas(data):
    regional = data["regional_2026"]
    ranked = sorted(regional, key=lambda g: -regional[g]["eth_uzbek"])
    items = [(g, regional[g]["eth_uzbek"],
              f"{regional[g]['eth_uzbek']:.2f}%") for g in ranked]
    chart = bar_chart(items, "Ranked bar chart of the Uzbek share of "
                      "population by region, 2026 census preliminary "
                      "results, from highest to lowest. Exact values "
                      "are in the data table below. This ranked list "
                      "is the accessible alternative to a map, which "
                      "is not published yet.", max_value=100,
                      sequential=True)
    rows = [[f'<a href="../regions/{slug(g)}/">{esc(g)}</a>',
             pct(regional[g]["eth_uzbek"]),
             fmt(data["regional_2026_denominators"][g])] for g in ranked]
    tbl = table("Uzbek share of population by territorial unit, 2026 "
                "census (preliminary results), ranked",
                [LOCALE["geography"], LOCALE["share_pct"],
                 LOCALE["denominator"]], rows, numeric_cols=(1, 2))
    body = f"""
<h1>Atlas</h1>
<div class="warning"><strong>No map is published yet.</strong> The
project does not yet hold verified boundary geometry for any census
vintage, and historical counts must not be drawn on modern boundaries
without a defensible transformation. Rather than an empty dashboard or
a synthetic map, this page states the coverage and gives the regional
figures as a ranked, keyboard-accessible list. A choropleth will be
added only with verified boundaries per census year, a colourblind-safe
sequential palette, missing data visually distinct from zero, and this
list kept as its text alternative.</div>
<h2>Data coverage</h2>
{coverage_table()}
<p class="source"><strong>Coverage statement:</strong> project status as
documented in PROJECT_PROGRESS.md and analysis/first_analysis.md
(26 December 2026).</p>
<h2>Regional figures available now (2026, preliminary)</h2>
<figure class="chart"><figcaption>Uzbek share of population by
territorial unit, 2026 census (preliminary results) — darker shading
means a higher share; shading encodes value only, never identity
</figcaption>{chart}{source_line(2026)}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>
{tbl}{source_line(2026)}
<p>Full composition of each unit is on its
<a href="../regions/">regional profile</a>.</p>
{cite_block('Atlas — data coverage')}"""
    return write("atlas/index.html", page(1, "atlas/", "Atlas",
                 "Atlas data coverage: no verified boundary geometry "
                 "yet; 2026 regional shares as a ranked list.", body))


SPECIAL_NOTES = {
    "eth_kazakh": "In the 1926 table the corresponding published label "
                  "is «Казаки» (2.03%). The project crosswalk identifies "
                  "this as Kazakhs in period usage; it is shown hatched "
                  "and kept distinct from the later “Kazakhs” label "
                  "rather than silently merged.",
    "eth_korean": "Koreans are not among the seven groups named in the "
                  "2026 preliminary table, so in 2026 they fall inside "
                  "the residual “Other”. That is a publication "
                  "truncation, not a zero. No 1926 share is shown: "
                  "Koreans are not in the national table reproduced "
                  "in the project analysis.",
    "eth_tatar": "Tatars are not among the seven groups named in the "
                 "2026 preliminary table, so in 2026 they fall inside "
                 "the residual “Other”. That is a publication "
                 "truncation, not a zero.",
    "eth_karakalpak": "The 1926 territory excludes Karakalpakstan, so "
                      "the 1926 share is not comparable with 1939 "
                      "(Karakalpak ASSR inside the Uzbek SSR) or 2026.",
    "eth_tajik": "The 1926 territory includes the Tajik ASSR, which "
                 "left the Uzbek SSR before 1939; most of the "
                 "1926–1939 share change is inseparable from that "
                 "territorial change and must not be read as "
                 "population movement alone.",
    "eth_other": "“Other” is a residual category, not a community. In "
                 "2026 it contains every group outside the seven "
                 "named — including Tatars, Koreans and Ukrainians, "
                 "who were named in earlier censuses. It is profiled "
                 "here only so the truncation is explicit.",
}


def community_page(data, gid):
    label = GROUP_LABEL[gid]
    nat = data["national"]
    items, rows = [], []
    for year in (1926, 1939, 2026):
        value = nat[str(year)].get(gid)
        note = ""
        if gid == "eth_kazakh" and year == 1926:
            value = data["kazaki_1926_share_pct"]
            note = " (published label «Казаки»)"
        items.append((f"{year}{note}", value,
                      f"{value:.2f}%" if value is not None else ""))
        cell = (pct(value) if value is not None else
                f'<span class="missing">not separately published</span>')
        rows.append([str(year) + esc(note), cell,
                     fmt(SOURCES[year]["denominator"]),
                     esc(SOURCES[year]["reference"])])
    chart = bar_chart(items, f"Bar chart of the {label} share of the "
                      "national population in 1926, 1939 and 2026. "
                      "Territory differs between censuses; bars are "
                      "not joined. Exact values are in the data table "
                      "below.", max_value=100)
    tbl = table(f"{label}: share of the national population by census",
                [LOCALE["census"], LOCALE["share_pct"],
                 LOCALE["denominator"], LOCALE["reference_date"]],
                rows, numeric_cols=(1, 2))
    sources = "".join(source_line(y) for y in (1926, 1939, 2026))
    regional_html = ""
    if gid in data["regional_2026"]["Andijan Region"]:
        regional = data["regional_2026"]
        ranked = sorted(regional, key=lambda g: -regional[g].get(gid, 0))
        ritems = [(g, regional[g][gid], f"{regional[g][gid]:.2f}%")
                  for g in ranked]
        rchart = bar_chart(ritems, f"Ranked bar chart of the {label} "
                           "share of population by territorial unit, "
                           "2026 census preliminary results. Exact "
                           "values are in the data table below.",
                           sequential=True)
        rrows = [[f'<a href="../../regions/{slug(g)}/">{esc(g)}</a>',
                  pct(regional[g][gid]),
                  fmt(data["regional_2026_denominators"][g])]
                 for g in ranked]
        rtbl = table(f"{label}: share of population by territorial "
                     "unit, 2026 census (preliminary results), ranked",
                     [LOCALE["geography"], LOCALE["share_pct"],
                      LOCALE["denominator"]], rrows, numeric_cols=(1, 2))
        regional_html = f"""
<h2>Regional distribution, 2026 (preliminary)</h2>
<figure class="chart"><figcaption>{esc(label)} share by territorial
unit, 2026 — darker shading means a higher share</figcaption>
{rchart}{source_line(2026)}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{rtbl}{source_line(2026)}"""
    else:
        regional_html = f"""
<h2>Regional distribution, 2026</h2>
<div class="notice">No 2026 regional distribution is published for
{esc(label)}: the preliminary table names only seven groups plus
“Other”, and {esc(label)} fall inside “Other” at every level. This is
a publication truncation — {esc(LOCALE['missing_not_zero'].lower())}</div>"""
    special = (f'<div class="warning">{esc(SPECIAL_NOTES[gid])}</div>'
               if gid in SPECIAL_NOTES else "")
    body = f"""
<h1>{esc(label)}</h1>
<div class="notice"><strong>Notes on use.</strong> Shares are as
published in each census table, on that census's territory and
classification; they are not harmonised onto modern boundaries.
1926 includes the Tajik ASSR and excludes Karakalpakstan; 1939 is the
Uzbek SSR including the Karakalpak ASSR; 2026 is the Republic of
Uzbekistan, preliminary results, seven named groups + Other.
{esc(LOCALE['missing_not_zero'])}</div>
{special}
<h2>National share by census</h2>
<figure class="chart"><figcaption>{esc(label)} share of the national
population, 1926 / 1939 / 2026 (bars not joined: territory and
classification differ)</figcaption>{chart}{sources}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{tbl}{sources}
{regional_html}
<p><a href="../">All ethnic communities</a></p>
{cite_block(label)}"""
    return write(f"communities/{GROUP_SLUG[gid]}/index.html",
                 page(2, "communities/", label,
                      f"{label} in Uzbekistan: published census shares "
                      "1926, 1939, 2026 and 2026 regional distribution.",
                      body))


def communities_index(data):
    cards = []
    for gid, label in GROUPS:
        share = data["national"]["2026"].get(gid)
        status = (f"{share:.2f}% of the 2026 preliminary national total"
                  if share is not None else
                  "Inside “Other” in the 2026 preliminary table "
                  "(publication truncation, not zero)")
        cards.append(f'<div class="card"><h3><a href="{GROUP_SLUG[gid]}/">'
                     f'{esc(label)}</a></h3><p>{esc(status)}.</p></div>')
    body = f"""
<h1>Ethnic communities</h1>
<p class="lede">Profiles for the groups named in the published tables
used by this site. A group missing from a census table is shown as
“not separately published”, never as zero.</p>
<div class="filter"><label for="filter">Filter communities</label>
<input id="filter" type="search" data-filter-input
 placeholder="Type a group name" autocomplete="off">
<p data-filter-status aria-live="polite"></p></div>
<div class="cards" data-filter-list>{''.join(cards)}</div>
{source_line(2026)}
<p>Historical censuses named many more categories than the seven +
Other of the 2026 preliminary table (173 published categories in
1926, 94 in 1939, as counted in the project analysis). Profiles for
further groups will be added only from validated tables, with their
original labels preserved.</p>
{cite_block('Ethnic communities')}"""
    return write("communities/index.html",
                 page(1, "communities/", "Ethnic communities",
                      "Ethnic community profiles from published census "
                      "tables: 1926, 1939, 2026.", body))


def region_page(data, geo):
    vals = data["regional_2026"][geo]
    nat = data["national"]["2026"]
    denom = data["regional_2026_denominators"][geo]
    order = sorted(vals, key=lambda g: -vals[g])
    items = [(GROUP_LABEL[g], vals[g], f"{vals[g]:.2f}%") for g in order]
    chart = bar_chart(items, f"Bar chart of the ethnic composition of "
                      f"{geo}, 2026 census preliminary results: "
                      + "; ".join(f"{GROUP_LABEL[g]} {vals[g]:.2f} percent"
                                  for g in order)
                      + ". Exact values are in the data table below.",
                      max_value=100)
    rows = [[f'<a href="../../communities/{GROUP_SLUG[g]}/">'
             f'{esc(GROUP_LABEL[g])}</a>', pct(vals[g]), pct(nat[g])]
            for g in order]
    tbl = table(f"Ethnic composition of {geo} compared with Uzbekistan, "
                "2026 census (preliminary results)",
                [LOCALE["group"], f"{geo} (%)", "Uzbekistan (%)"],
                rows, numeric_cols=(1, 2))
    f_val = data["regional_2026_fractionalization"][geo]
    body = f"""
<h1>{esc(geo)}</h1>
<div class="notice"><strong>Notes on use.</strong> 2026 census
preliminary results, seven named groups + Other; the full group list
has not been located, so every other group — including Tatars, Koreans
and Ukrainians — is inside “Other”. {esc(LOCALE['missing_not_zero'])}
Historical composition of this unit is not published here: earlier
censuses used different territories and classifications, and no
defensible transformation to present boundaries has been validated
yet.</div>
<div class="headline">
  <div class="stat"><span class="value">{fmt(denom)}</span>
  <span class="label">residents counted (denominator), reference date
  15 January 2026</span></div>
  <div class="stat"><span class="value">{vals['eth_uzbek']:.2f}%</span>
  <span class="label">Uzbek share, vs {nat['eth_uzbek']:.2f}% nationally</span></div>
  <div class="stat"><span class="value">{f_val:.3f}</span>
  <span class="label">fractionalization F on the published 7 + Other
  categories — a lower bound under truncation; it measures
  compositional heterogeneity only, not harmony or integration</span></div>
</div>
<h2>Composition, 2026 (preliminary)</h2>
<figure class="chart"><figcaption>Ethnic composition of {esc(geo)},
2026 census (preliminary results)</figcaption>{chart}
{source_line(2026, denom)}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{tbl}
{source_line(2026, denom)}
<p>National comparator denominator: {fmt(SOURCES[2026]['denominator'])}.
Fractionalization source: EthnoAtlas UZ analysis/first_analysis.md
from the same preliminary table; splitting “Other” would raise F
mechanically.</p>
<p><a href="../">All regions</a></p>
{cite_block(geo)}"""
    return write(f"regions/{slug(geo)}/index.html",
                 page(2, "regions/", geo,
                      f"{geo}: ethnic composition, 2026 census "
                      "preliminary results, with national comparator.",
                      body))


def regions_index(data):
    regional = data["regional_2026"]
    cards = []
    for geo in sorted(regional):
        vals = regional[geo]
        top = max(vals, key=lambda g: vals[g])
        cards.append(
            f'<div class="card"><h3><a href="{slug(geo)}/">{esc(geo)}</a>'
            f'</h3><p>Largest published group: {esc(GROUP_LABEL[top])}, '
            f'{vals[top]:.2f}%. Denominator '
            f'{fmt(data["regional_2026_denominators"][geo])}.</p></div>')
    ranked = sorted(regional,
                    key=lambda g: -data["regional_2026_fractionalization"][g])
    rows = [[f'<a href="{slug(g)}/">{esc(g)}</a>',
             pct(regional[g]["eth_uzbek"]),
             f"{data['regional_2026_fractionalization'][g]:.3f}",
             fmt(data["regional_2026_denominators"][g])] for g in ranked]
    tbl = table("Territorial units ranked by fractionalization F "
                "(published 7 + Other categories; lower bound), 2026 "
                "census preliminary results",
                [LOCALE["geography"], "Uzbek share (%)",
                 "Fractionalization F (lower bound)",
                 LOCALE["denominator"]], rows, numeric_cols=(1, 2, 3))
    body = f"""
<h1>Regions</h1>
<p class="lede">The 14 territorial units of the 2026 census
preliminary table, each compared with the national composition on its
profile page.</p>
<div class="filter"><label for="filter">Filter regions</label>
<input id="filter" type="search" data-filter-input
 placeholder="Type a region name" autocomplete="off">
<p data-filter-status aria-live="polite"></p></div>
<div class="cards" data-filter-list>{''.join(cards)}</div>
<h2>Compositional heterogeneity, 2026 (preliminary)</h2>
{tbl}{source_line(2026)}
<p>Fractionalization F is computed on the published seven named
groups + Other, so it is a lower bound: splitting “Other” into its
constituent groups would raise it mechanically. F measures
compositional heterogeneity only — not harmony, conflict or
integration. Source of F: EthnoAtlas UZ analysis/first_analysis.md
from the same preliminary table.</p>
{cite_block('Regions')}"""
    return write("regions/index.html",
                 page(1, "regions/", "Regions",
                      "Regional profiles: 2026 census preliminary "
                      "ethnic composition of 14 territorial units.",
                      body))


def trends(data):
    nat = data["national"]
    rows = []
    for gid, label in GROUPS:
        if gid == "eth_other":
            continue
        cells = [esc(label)]
        for year in (1926, 1939, 2026):
            value = nat[str(year)].get(gid)
            if gid == "eth_kazakh" and year == 1926:
                cells.append(f"{data['kazaki_1926_share_pct']:.2f} "
                             f'<span class="missing">(label «Казаки»)</span>')
            elif value is None:
                cells.append('<span class="missing">not separately '
                             'published</span>')
            else:
                cells.append(pct(value))
        rows.append(cells)
    tbl = table("National ethnic shares (%) by census — territory and "
                "classification differ; see source lines below",
                [LOCALE["group"], "1926 (%)", "1939 (%)", "2026 (%)"],
                rows, numeric_cols=(1, 2, 3))
    div = data["national_diversity"]
    div_rows = [[y, str(div[y]["k"]), f"{div[y]['F']:.3f}",
                 f"{div[y]['effN_simpson']:.2f}"]
                for y in ("1926", "1939", "2026")]
    div_tbl = table("Diversity on as-published categories (2026 is a "
                    "lower bound under 7 + Other truncation and is not "
                    "comparable with full-list years)",
                    [LOCALE["census"], "Published categories (k)",
                     "Fractionalization F",
                     "Effective number of groups (inverse Simpson)"],
                    div_rows, numeric_cols=(1, 2, 3))
    sources = "".join(source_line(y) for y in (1926, 1939, 2026))
    body = f"""
<h1>Historical trends</h1>
<p class="lede">Three censuses side by side — and deliberately not
joined by lines, because their territories and classifications are
not the same.</p>
<div class="warning"><strong>Territory first.</strong> 1926 includes
the Tajik ASSR and excludes Karakalpakstan; 1939 is the Uzbek SSR
including the Karakalpak ASSR; 2026 is the Republic of Uzbekistan,
preliminary results, seven named groups + Other. The 1926→1939 fall
in the Tajik share and rise in the Karakalpak share are inseparable
from territorial change. The 1939→2026 rise in the Uzbek share mixes
demographic change, migration, reclassification and boundary effects;
this site does not decompose or allocate causes.
{esc(LOCALE['missing_not_zero'])} Tatars and Koreans inside the 2026
“Other” are a publication truncation, not a disappearance.</div>
<figure class="chart"><figcaption>National ethnic shares, 1926 /
1939 / 2026 (grouped bars, linear scale; no trend lines across
non-comparable censuses)</figcaption>{trend_chart(data)}{sources}
</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{tbl}{sources}
<p>The 1926 «Казаки» figure is the published label identified in the
project crosswalk as Kazakhs in period usage; it is kept distinct
from the later “Kazakhs” label rather than silently merged. Groups
not listed here were published in the historical tables (173
categories in 1926, 94 in 1939) but are outside the national table
reproduced in the project analysis so far.</p>
<h2>Diversity indices, with their caveat</h2>
{div_tbl}
<p class="source"><strong>{esc(LOCALE['source'])}:</strong> EthnoAtlas
UZ analysis/first_analysis.md, computed on as-published categories.
<strong>{esc(LOCALE['denominator'])}:</strong> 1926 —
{fmt(SOURCES[1926]['denominator'])}; 1939 —
{fmt(SOURCES[1939]['denominator'])}; 2026 —
{fmt(SOURCES[2026]['denominator'])}.
<strong>{esc(LOCALE['reference_date'])}:</strong> 1926 and 1939
censuses (exact reference days not recorded in the project extract);
15 January 2026. The 2026 F is a lower bound: splitting “Other”
would raise it mechanically. Diversity indices measure compositional
heterogeneity only.</p>
<h2>What is not here yet</h2>
<p>No 1959–1989 republic tables have been acquired and validated yet
(1989 is excluded from the project analysis: only ten groups are
verified, with no full table), and no administrative estimates are
mixed into the census series. Census and estimate series will always
be shown separately.</p>
{cite_block('Historical trends')}"""
    return write("trends/index.html",
                 page(1, "trends/", "Historical trends",
                      "National ethnic shares 1926, 1939, 2026 with "
                      "territory and classification caveats.", body))


def languages(data):
    body = f"""
<h1>Languages</h1>
<div class="warning"><strong>No language data are published here
yet.</strong> Ethnicity, mother tongue, language proficiency,
citizenship and country of birth are separate dimensions and are
never used interchangeably on this site. No language table has been
ingested and validated in the project so far, so this section shows
its coverage instead of an empty dashboard — and no figure is
borrowed from secondary reporting.</div>
<h2>What this section will require</h2>
<ul class="tight">
<li>A published census language table (for example mother tongue by
region) acquired from the original source, with its reference date,
denominator and category list recorded;</li>
<li>ethnicity × language cross-tabulations only where the source
itself publishes them — never inferred from ethnic shares;</li>
<li>the same source / denominator / reference-date labelling, and
missing-distinct-from-zero rule, as every other page.</li>
</ul>
<h2>Data coverage</h2>
{coverage_table()}
<p class="source"><strong>Coverage statement:</strong> project status
as documented in PROJECT_PROGRESS.md (26 December 2026). Ethnic
composition figures are on the <a href="../communities/">community</a>,
<a href="../regions/">regional</a> and
<a href="../trends/">trends</a> pages.</p>
{cite_block('Languages — data coverage')}"""
    return write("languages/index.html",
                 page(1, "languages/", "Languages",
                      "Languages section coverage: no validated "
                      "language table published yet.", body))


def research(data):
    src_rows = [[str(y), esc(SOURCES[y]["source"]),
                 fmt(SOURCES[y]["denominator"]),
                 esc(SOURCES[y]["reference"]),
                 esc(SOURCES[y]["territory"])] for y in (1926, 1939, 2026)]
    src_tbl = table("Sources of every figure published on this site",
                    [LOCALE["census"], LOCALE["source"],
                     LOCALE["denominator"], LOCALE["reference_date"],
                     "Territory"], src_rows, numeric_cols=(2,))
    body = f"""
<h1>Research and data</h1>
<p class="lede">How the figures on this site were produced, what they
cover, and how to reuse them responsibly.</p>
<h2>Downloads (published aggregates shown on this site)</h2>
<ul class="tight">
<li><a href="../downloads/published_aggregates.csv">published_aggregates.csv</a>
— tidy shares with geography, group, census, denominator, source and
reference date on every row.</li>
<li><a href="../data/published_aggregates.json">published_aggregates.json</a>
— the same aggregates plus diversity values and provenance, exactly
as consumed by the site build.</li>
<li><a href="../downloads/README.txt">README.txt</a> — contents,
caveats and citation for the download bundle.</li>
</ul>
<p>Only these clearly published aggregates are downloadable. Raw
source files and derived observation tables are held locally by the
project until redistribution terms are verified; they are not
redistributed here. Group counts are not republished in the bundle —
shares and denominators only.</p>
<h2>Sources</h2>
{src_tbl}
<h2>Methodology in brief</h2>
<ul class="tight">
<li>Census observations, administrative estimates, reconstructions
and projections are always distinguished; no estimate is mixed into
the census series on this site.</li>
<li>Historical categories are preserved as published. Mergers or
splits happen only through documented crosswalks; the 1926 label
«Казаки» is shown distinctly, with its identification as Kazakhs in
period usage stated, not silently merged.</li>
<li>No interpolation of missing ethnicity data, no inferred district
counts, no synthetic ethnic maps, no identification of individuals
or households. District-level publication requires separate
disclosure and quality review; there are no mahalla-level ethnicity
maps.</li>
<li>{esc(LOCALE['missing_not_zero'])} A group inside a residual
“Other” category is a publication truncation, not a disappearance.</li>
<li>Shares use published totals as denominators. Diversity indices
are computed on as-published categories; the 2026 value is a lower
bound under 7 + Other truncation. Indices measure compositional
heterogeneity only — not harmony, conflict or integration.</li>
<li>Colour encodes value or census year only (colourblind-safe
sequential palette). No colour is assigned to any ethnic group.</li>
</ul>
<h2>Data coverage</h2>
{coverage_table()}
<p class="source"><strong>Coverage statement:</strong> project status
as documented in PROJECT_PROGRESS.md and analysis/first_analysis.md
(26 December 2026).</p>
<h2>Reproducibility</h2>
<p>The site is static HTML/CSS with a small progressive-enhancement
script; it is generated by <code>website/scripts/build.py</code>
(Python standard library only) from the aggregates above, and checked
by <code>website/tests/check_site.py</code>. Interface strings live in
<code>website/locales/</code>: English is the published language;
Uzbek (Latin), Uzbek (Cyrillic) and Russian are unreviewed seed stubs
and Karakalpak is blank until verified — unreviewed text is never
rendered.</p>
<h2>Changelog</h2>
<ul class="tight"><li>0.1.0 (26 December 2026) — first static
skeleton: home, atlas coverage, community and regional profiles,
trends, languages coverage, research/data, about. Not yet deployed
as a public release.</li></ul>
{cite_block('Research and data')}"""
    return write("research/index.html",
                 page(1, "research/", "Research and data",
                      "Sources, methodology, coverage and downloads "
                      "for EthnoAtlas UZ published aggregates.", body))


def about(data):
    body = f"""
<h1>About EthnoAtlas UZ</h1>
<p class="lede">The Historical Ethnodemographic Atlas of Uzbekistan:
an independent, open-access research platform on the ethnic
composition and geographical distribution of Uzbekistan's population,
principally 1926–2026.</p>
<div class="notice"><strong>Independence.</strong>
{esc(LOCALE['independent_notice'])} Principal researcher and project
owner: Sobir Shukurov. No institution endorses, funds or reviews this
site unless explicitly stated on the page concerned.</div>
<h2>Scope and principles</h2>
<ul class="tight">
<li>Ethnodemography and population geography only.</li>
<li>Never fabricate data or references; distinguish census
observations from estimates, reconstructions and projections;
preserve original classifications; state uncertainty.</li>
<li>Never interpolate missing ethnicity, infer individual ethnicity
from proxies, infer district counts from regional shares, or create
synthetic ethnic maps.</li>
<li>Only appropriately aggregated, legally accessible statistics,
with disclosure controls and neutral terminology. No community is
characterised as inherently superior, inferior, threatening or
economically predisposed.</li>
<li>Human approval precedes any final academic publication.
District-level publication requires separate disclosure and
data-quality review.</li>
</ul>
<h2>Current limitations</h2>
<ul class="tight">
<li>2026 figures are the preliminary-results table analysed by the
project (seven named groups + Other); the full group list has not
been located and final tables have not yet been reconciled.</li>
<li>1926 and 1939 territories differ from the modern republic and
from each other; shares are not harmonised onto modern boundaries.</li>
<li>No 1959–1989 republic tables, no validated language table and no
verified boundary geometry yet — the corresponding sections state
their coverage instead of showing placeholders.</li>
<li>English is the only published interface language so far. Uzbek
(Latin and Cyrillic) and Russian translations are unreviewed seeds;
Karakalpak labels are blank until verified from reliable sources and
are never invented.</li>
<li>Raw and derived source tables are held locally pending
redistribution-terms verification; only the published aggregates on
this site are downloadable.</li>
</ul>
<h2>Contact and code</h2>
<p>Project repository:
<a href="https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ">github.com/Sobirbe/Ochiq-EthnoAtlas-UZ</a>.
Corrections that cite the original published table are welcome
through the repository.</p>
{cite_block('About EthnoAtlas UZ')}"""
    return write("about/index.html",
                 page(1, "about/", "About",
                      "About EthnoAtlas UZ: independent research, "
                      "principal researcher Sobir Shukurov, scope, "
                      "ethics and limitations.", body))


# ------------------------------------------------------------ downloads ----
def downloads(data):
    rows = []
    for year in (1926, 1939, 2026):
        for gid, share in sorted(data["national"][str(year)].items()):
            rows.append([year, "Uzbekistan (territory as published; "
                         "see source)", gid, GROUP_LABEL[gid], share,
                         SOURCES[year]["denominator"],
                         SOURCES[year]["reference"],
                         SOURCES[year]["source"]])
    rows.append([1926, "Uzbekistan (territory as published; see source)",
                 "eth1926_kazaki", "«Казаки» (published 1926 label)",
                 data["kazaki_1926_share_pct"],
                 SOURCES[1926]["denominator"], SOURCES[1926]["reference"],
                 SOURCES[1926]["source"]])
    for geo in sorted(data["regional_2026"]):
        for gid, share in sorted(data["regional_2026"][geo].items()):
            rows.append([2026, geo, gid, GROUP_LABEL[gid], share,
                         data["regional_2026_denominators"][geo],
                         SOURCES[2026]["reference"],
                         SOURCES[2026]["source"]])
    path = ROOT / "downloads" / "published_aggregates.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["census_year", "geography", "group_id", "group_label",
                    "share_pct", "denominator", "reference_date",
                    "source"])
        w.writerows(rows)
    readme = """EthnoAtlas UZ — published aggregates download bundle
====================================================

Contents
--------
published_aggregates.csv : tidy ethnic shares (%) exactly as shown on
    the website, with denominator, reference date and source per row.
../data/published_aggregates.json : the same aggregates plus diversity
    values and provenance, as consumed by the site build.

What this is
------------
Clearly published census aggregates only: 1926 and 1939 national
shares for the groups named in the project analysis (plus the 1926
published label «Казаки»), and 2026 national/regional shares from the
preliminary results table (seven named groups + Other). Group counts
are not republished; shares and denominators only.

Caveats (do not strip these when reusing)
-----------------------------------------
* Territory differs: 1926 includes the Tajik ASSR and excludes
  Karakalpakstan; 1939 is the Uzbek SSR including the Karakalpak
  ASSR; 2026 is the Republic of Uzbekistan, preliminary results.
* A group absent from a table is "not separately published", never
  zero. In 2026 every group outside the seven named — including
  Tatars, Koreans and Ukrainians — is inside "Other" (publication
  truncation, not disappearance).
* 2026 final tables have not yet been reconciled in this project.
* Raw and derived source tables are not redistributed here pending
  redistribution-terms verification.

Citation
--------
EthnoAtlas UZ (independent research project; principal researcher
Sobir Shukurov), published aggregates bundle, accessed [date].
Census figures should also be cited to their original source, named
in the source column of every row. This project does not imply
institutional endorsement.
"""
    (ROOT / "downloads" / "README.txt").write_text(readme,
                                                   encoding="utf-8")
    return ["downloads/published_aggregates.csv", "downloads/README.txt"]


def main():
    data = load_data()
    written = [home(data), atlas(data), communities_index(data)]
    written += [community_page(data, gid) for gid, _ in GROUPS]
    written.append(regions_index(data))
    written += [region_page(data, geo)
                for geo in sorted(data["regional_2026"])]
    written += [trends(data), languages(data), research(data),
                about(data)]
    written += downloads(data)
    print(f"Built {len(written)} files:")
    for rel in written:
        print(" ", rel)


if __name__ == "__main__":
    main()
