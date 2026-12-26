#!/usr/bin/env python3
"""Build the EthnoAtlas UZ static site (zero dependencies, stdlib only).

Published data (data/published_aggregates.json, produced sandboxed by
scripts/extract_published.py from the raw downloads):
  * egov2021 -- data.egov.uz dataset 2-001-1779, 2021 administrative
    estimate (NOT a census), 21 named groups + other, national + 14
    territorial units. Licence CC BY-SA 4.0 + link to data.egov.uz;
    share-alike applies to egov-derived views/downloads.
  * nsc2026 -- NSC Population Census 2026 final results, tables
    2.1/2.3/2.4/2.10, seven named groups + other. Licence CC BY 4.0,
    attribution + link to www.stat.uz.
Historical (1926-1989) series are NOT published: the republishing
archive's (Demoscope Weekly) terms are undocumented, so they are held
pending source permission and shown only as coverage notices, with no
historical counts or shares anywhere on the site.
Missing means "not separately published" and is never rendered as
zero; a reported 0 in a source cell is shown as 0.
No map (no verified boundary geometry), no colour assigned to any
ethnic group (colour/pattern encodes dataset or value only).

Output: static HTML in website/ (relative links; works from file://,
any sub-path, or any static host). No deployment is performed.
"""
import csv
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # website/
DATA_JSON = ROOT / "data" / "published_aggregates.json"
LOCALE = json.loads((ROOT / "locales" / "en.json").read_text(encoding="utf-8"))
DATA = json.loads(DATA_JSON.read_text(encoding="utf-8"))
DS = DATA["datasets"]
EGOV, NSC = DS["egov2021"], DS["nsc2026"]
GROUPS = DATA["groups"]                       # 21 named + other, 2021 order
LABEL = {g["id"]: g["label"] for g in GROUPS}
SLUG = {g["id"]: g["id"].replace("eth_", "") for g in GROUPS}
REGIONS = DATA["regions"]
NAMED_2026 = [g["id"] for g in GROUPS if g["in_nsc2026"]
              and g["id"] != "eth_other"]
SOURCE_DOMAIN = {"egov2021": "data.egov.uz", "nsc2026": "www.stat.uz"}
NSP = '<span class="missing">not separately published</span>'


def fmt(n):
    return f"{n:,}"


def share(v):
    """Adaptive precision so small published shares never read as 0.00."""
    if v is None:
        return "—"
    return f"{v:.2f}" if v >= 0.1 else f"{v:.3f}"


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def esc(s):
    return html.escape(str(s), quote=True)


# -------------------------------------------------------------- charts ----
SEQ = ["#08306b", "#08519c", "#2171b5"]  # ColorBrewer Blues (dark end,
# >=3:1 on the chart surface); shading encodes value only.
BAR = "#2171b5"


def bar_chart(items, aria_label, max_value=None, sequential=False):
    """items: [(label, value_or_None, value_text)]. Linear scale from
    zero. Missing values draw no bar and are labelled, never zero.
    The chart sits in a keyboard-focusable scroll region so labels stay
    legible on narrow screens; the adjacent data table is the text
    alternative."""
    vals = [v for _, v, _ in items if v is not None]
    maxv = max_value or (max(vals) if vals else 1)
    label_w, bar_w, row_h = 205, 400, 30
    width, height = 720, row_h * len(items) + 8
    out = [f'<div class="chart-scroll" tabindex="0" role="region" '
           f'aria-label="Scrollable chart. {esc(aria_label)}">',
           f'<svg viewBox="0 0 {width} {height}" role="img" '
           f'focusable="false" aria-label="{esc(aria_label)}">']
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
    out.append("</svg></div>")
    return "\n".join(out)


def trend_chart():
    """Grouped bars: 2021 administrative estimate (hatched) vs 2026
    census final (solid), for the seven groups named in both. No
    connecting lines: an estimate and a census are not a time series.
    'Other' is excluded because the residual is defined differently
    in the two sources (21 named groups vs 7)."""
    label_w, bar_w, row_h, bar_h = 150, 440, 46, 15
    width, height = 720, row_h * len(NAMED_2026) + 34
    out = ['<div class="chart-scroll" tabindex="0" role="region" '
           'aria-label="Scrollable chart. Grouped bar chart comparing '
           'the 2021 administrative estimate with the 2026 census '
           '(final results) for the seven groups named in both. '
           'Exact values are in the data table below.">',
           '<svg viewBox="0 0 %d %d" role="img" focusable="false" '
           'aria-label="Grouped bar chart comparing the 2021 '
           'administrative estimate (hatched bars) with the 2026 '
           'census final results (solid bars) for the seven groups '
           'named in both sources. An estimate and a census are not '
           'directly comparable as change over time. Exact values '
           'are in the data table below.">' % (width, height),
           '<defs><pattern id="hatch-estimate" width="6" height="6" '
           'patternUnits="userSpaceOnUse"><rect width="6" height="6" '
           'fill="#9ecae1"></rect><path d="M0 6 L6 0" stroke="#08306b" '
           'stroke-width="1.4"></path></pattern></defs>',
           f'<rect x="{label_w}" y="2" width="14" height="14" '
           f'fill="url(#hatch-estimate)"></rect><text x="{label_w + 19}" '
           f'y="14" font-size="13" fill="currentColor">2021 '
           f'administrative estimate</text>',
           f'<rect x="{label_w + 245}" y="2" width="14" height="14" '
           f'fill="#08306b"></rect><text x="{label_w + 264}" y="14" '
           f'font-size="13" fill="currentColor">2026 census (final)'
           f'</text>']
    for i, gid in enumerate(NAMED_2026):
        y0 = 30 + i * row_h
        out.append(f'<text x="{label_w - 8}" y="{y0 + 20}" '
                   f'text-anchor="end" font-size="13" font-weight="bold" '
                   f'fill="currentColor">{esc(LABEL[gid])}</text>')
        for j, ds in enumerate((EGOV, NSC)):
            y = y0 + j * (bar_h + 2)
            value = ds["national"][gid]["share_pct"]
            fill = "url(#hatch-estimate)" if j == 0 else "#08306b"
            w = max(1.5, bar_w * value / 100.0)
            out.append(f'<rect x="{label_w}" y="{y}" width="{w:.1f}" '
                       f'height="{bar_h}" fill="{fill}"></rect>')
            out.append(f'<text x="{label_w + w + 6:.1f}" y="{y + 12}" '
                       f'font-size="12" fill="currentColor">'
                       f'{share(value)}%</text>')
    out.append("</svg></div>")
    return "\n".join(out)


# ------------------------------------------------------- source lines ----
def source_line(key, denominator=None):
    """Attribution + licence + source link + denominator + reference
    date, repeated under every data view (figure and table)."""
    ds = DS[key]
    denom = denominator if denominator is not None else ds["denominator"]
    return (f'<p class="source"><strong>{LOCALE["source"]}:</strong> '
            f'{esc(ds["source"])} — <a href="{esc(ds["source_url"])}">'
            f'{SOURCE_DOMAIN[key]}</a>. '
            f'<strong>Licence:</strong> <a href="{esc(ds["licence_url"])}">'
            f'{esc(ds["licence"])}</a>; {esc(ds["licence_note"])} '
            f'<strong>Dataset type:</strong> {esc(ds["kind_label"])}. '
            f'<strong>{LOCALE["denominator"]}:</strong> {fmt(denom)}. '
            f'<strong>{LOCALE["reference_date"]}:</strong> '
            f'{esc(ds["reference_date"])}.</p>')


def both_source_lines():
    return source_line("egov2021") + source_line("nsc2026")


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
    return (f'<div class="table-scroll" tabindex="0" role="region" '
            f'aria-label="Scrollable table: {esc(caption)}">'
            f'<table><caption>{esc(caption)}</caption><thead><tr>{th}'
            f'</tr></thead><tbody>' + "".join(body)
            + "</tbody></table></div>")


def historical_notice():
    return """<div class="warning" id="historical-coverage">
<strong>Historical series held pending source permission.</strong>
Census ethnic-composition tables for 1926–1989 have been located by
the project in the Demoscope Weekly historical census archive, but
that archive's redistribution terms are undocumented. Until source
permission is confirmed, no historical counts or shares are published
on this site — this section is a coverage notice, not data. The gap
is a rights and verification gap; it is not evidence that any
population or group was absent. When permission and validation allow,
historical series will be added on their own territories and
classifications, never silently harmonised onto modern boundaries.
</div>"""


def district_notice():
    return """<div class="notice" id="district-coverage">
<strong>District data pending release and review.</strong>
No district-level ethnic table is published here. The 2021 estimate
and the 2026 census final tables used on this site stop at the 14
territorial units; district-level 2026 results have not been released
in the sources used, and historical district tables are held pending
source permission plus separate disclosure and data-quality review.
District counts are never inferred from regional shares, and there
are no mahalla-level ethnicity maps.
</div>"""


def coverage_table():
    rows = [
        ["1926–1989 censuses (historical series)",
         "Held pending source permission — not published here",
         "Held pending source permission — not published here",
         "Held pending source permission and disclosure review",
         "No verified boundary geometry in the project yet"],
        ["2021 administrative estimate (data.egov.uz 2-001-1779)",
         "Published here (21 named groups + other)",
         "Published here (14 territorial units)",
         "Not in the source file",
         "No verified boundary geometry in the project yet"],
        ["2026 census, final results (NSC tables 2.1/2.3/2.4/2.10)",
         "Published here (7 named groups + other)",
         "Published here (14 territorial units)",
         "Not released in the sources used — pending release",
         "No verified boundary geometry in the project yet"],
        ["Languages (mother tongue)",
         "Published here in part: share of each named 2026 group "
         "naming its own group's language as mother tongue (table 2.10)",
         "Not published here", "Not published here", "—"],
    ]
    return table("Data coverage of this website",
                 ["Source", "National", "Regional", "District", "Map"],
                 [[esc(c) for c in r] for r in rows])


# ------------------------------------------------------------ template ----
NAV = [("nav_home", ""), ("nav_atlas", "atlas/"),
       ("nav_communities", "communities/"), ("nav_regions", "regions/"),
       ("nav_trends", "trends/"), ("nav_languages", "languages/"),
       ("nav_research", "research/"), ("nav_about", "about/")]


def page(depth, current, title, description, body):
    p = "../" * depth
    nav = "".join(
        f'<li><a href="{p}{path or "./"}"'
        f'{" aria-current=\"page\"" if path == current else ""}>'
        f'{esc(LOCALE[key])}</a></li>' for key, path in NAV)
    langs = " · ".join(
        [f'<strong aria-current="true">{esc(LOCALE["language_en"])}</strong>']
        + [f'<span>{name} ({esc(LOCALE["language_pending"])})</span>'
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
<main id="main" tabindex="-1"><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
<p>{esc(LOCALE['independent_notice'])}</p>
<p>{esc(LOCALE['footer_note'])}</p>
<p>Data licences: 2026 census final results © National Statistics
Committee of the Republic of Uzbekistan, <a
href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>,
via <a href="https://www.stat.uz/">www.stat.uz</a>; 2021 administrative
estimate via <a href="https://data.egov.uz/">data.egov.uz</a>, <a
href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>
(share-alike for egov-derived views and downloads).</p>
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
            f'Shukurov), “{esc(title)}”, accessed [date]. Figures must '
            f'also be cited to their original source under its licence: '
            f'2026 census final results to the National Statistics '
            f'Committee of the Republic of Uzbekistan (CC BY 4.0, '
            f'<a href="https://www.stat.uz/">www.stat.uz</a>); the 2021 '
            f'administrative estimate to '
            f'<a href="https://data.egov.uz/">data.egov.uz</a> '
            f'(CC BY-SA 4.0, share-alike for adaptations).</p>')


# --------------------------------------------------------------- pages ----
def composition_2026():
    nat = NSC["national"]
    order = sorted(nat, key=lambda g: -nat[g]["count"])
    items = [(LABEL[g], nat[g]["share_pct"],
              f"{share(nat[g]['share_pct'])}%") for g in order]
    chart = bar_chart(items, "Horizontal bar chart of the ethnic "
                      "composition of Uzbekistan, 2026 census final "
                      "results: "
                      + "; ".join(f"{LABEL[g]} "
                                  f"{share(nat[g]['share_pct'])} percent"
                                  for g in order)
                      + ". Linear scale. Exact values are in the data "
                        "table below.", max_value=100)
    rows = [[esc(LABEL[g]), fmt(nat[g]["count"]),
             share(nat[g]["share_pct"])] for g in order]
    tbl = table("Ethnic composition of Uzbekistan, 2026 census "
                "(final results, seven named groups + other)",
                [LOCALE["group"], "Count (persons)", LOCALE["share_pct"]],
                rows, numeric_cols=(1, 2))
    return (f'<figure class="chart"><figcaption>Ethnic composition, '
            f'2026 census (final results)</figcaption>{chart}'
            f'{source_line("nsc2026")}</figure>'
            f'<h3>{esc(LOCALE["data_table_for_chart"])}</h3>{tbl}'
            f'{source_line("nsc2026")}'
            f'<p>“Other ethnic groups” is the published residual '
            f'category: every group not among the seven named, '
            f'including groups named in the 2021 administrative '
            f'estimate such as Tatars, Koreans and Ukrainians. Their '
            f'absence as separate lines is a publication truncation, '
            f'not a disappearance, and never a zero.</p>')


def home():
    nat = NSC["national"]
    body = f"""
<h1>Ethnic composition of Uzbekistan</h1>
<p class="lede">An independent historical atlas of who lives in
Uzbekistan, built only from published aggregates — with the dataset
type, territory, classification, licence and gaps stated next to
every figure.</p>
<div class="headline">
  <div class="stat"><span class="value">{fmt(NSC['denominator'])}</span>
  <span class="label">residents counted, 2026 census (final results),
  reference date 15 January 2026</span></div>
  <div class="stat"><span class="value">{share(nat['eth_uzbek']['share_pct'])}%</span>
  <span class="label">Uzbeks ({fmt(nat['eth_uzbek']['count'])} persons),
  share of the 2026 census total (seven named groups + other)</span></div>
  <div class="stat"><span class="value">{fmt(EGOV['denominator'])}</span>
  <span class="label">permanent population in the 2021 administrative
  estimate (not a census; 21 named groups + other) — not directly
  comparable with the census total as change over time</span></div>
</div>
<h2>Ethnic composition, 2026 census (final results)</h2>
{composition_2026()}
<h2>What is — and is not — on this site</h2>
<p>This site publishes two clearly licensed datasets: the 2026 census
final ethnic tables (seven named groups + other, national and
regional) and the 2021 administrative estimate from data.egov.uz
(21 named groups + other, national and regional). Sections without
publishable data are not filled with placeholders: historical census
series are held pending source permission, the
<a href="atlas/">atlas map</a> waits for verified boundary geometry,
and district data wait for release and review. Each such section
states its coverage instead of showing an empty dashboard.</p>
{coverage_table()}
<p class="source"><strong>Coverage statement:</strong> project status
as documented in PROJECT_PROGRESS.md (26 December 2026).</p>
{historical_notice()}
{district_notice()}
<div class="warning"><strong>An estimate is not a census.</strong>
Differences between the 2021 administrative estimate and the 2026
census mix any real change with differences in method, coverage,
reference date and classification (21 named groups in 2021, seven in
2026). This site compares the two side by side, clearly labelled, and
does not present the difference as a measured rate of change.
{esc(LOCALE['missing_not_zero'])}</div>
<h2>Start exploring</h2>
<div class="cards">
  <div class="card"><h3><a href="communities/">Ethnic communities</a></h3>
  <p>One profile per group published in the 2021 estimate and/or the
  2026 census, with counts, shares and regional distribution.</p></div>
  <div class="card"><h3><a href="regions/">Regions</a></h3>
  <p>2021 estimate and 2026 census composition of the 14 territorial
  units, side by side.</p></div>
  <div class="card"><h3><a href="trends/">Trends and comparison</a></h3>
  <p>The 2021 administrative estimate against the 2026 census,
  group by group — and why the difference is not a trend line.</p></div>
  <div class="card"><h3><a href="research/">Research and data</a></h3>
  <p>Sources, licences, methodology, coverage, downloads of the
  published aggregates shown here, and how to cite them.</p></div>
</div>
{cite_block('Ethnic composition of Uzbekistan')}"""
    return write("index.html", page(0, "", "Home",
                 "Historical Ethnodemographic Atlas of Uzbekistan: "
                 "2026 census final ethnic composition and the 2021 "
                 "administrative estimate, with licences and coverage.",
                 body))


def atlas():
    ranked = sorted(REGIONS,
                    key=lambda r: -NSC["regional"][r]["groups"]
                    ["eth_uzbek"]["share_pct"])
    items = [(r, NSC["regional"][r]["groups"]["eth_uzbek"]["share_pct"],
              f"{share(NSC['regional'][r]['groups']['eth_uzbek']['share_pct'])}%")
             for r in ranked]
    chart = bar_chart(items, "Ranked bar chart of the Uzbek share of "
                      "population by territorial unit, 2026 census "
                      "final results, from highest to lowest. Exact "
                      "values are in the data table below. This ranked "
                      "list is the accessible alternative to a map, "
                      "which is not published yet.", max_value=100,
                      sequential=True)
    rows = [[f'<a href="../regions/{slug(r)}/">{esc(r)}</a>',
             share(EGOV["regional"][r]["groups"]["eth_uzbek"]["share_pct"]),
             share(NSC["regional"][r]["groups"]["eth_uzbek"]["share_pct"]),
             fmt(NSC["regional"][r]["denominator"])] for r in ranked]
    tbl = table("Uzbek share of population (%) by territorial unit: "
                "2021 administrative estimate and 2026 census "
                "(final results), ranked by the 2026 share",
                [LOCALE["geography"],
                 "2021 administrative estimate (%)",
                 "2026 census, final (%)",
                 "2026 denominator (persons)"],
                rows, numeric_cols=(1, 2, 3))
    body = f"""
<h1>Atlas</h1>
<div class="warning"><strong>No map is published yet.</strong> The
project does not yet hold verified boundary geometry for any census
vintage, and historical counts must not be drawn on modern boundaries
without a defensible transformation. Rather than an empty dashboard
or a synthetic map, this page states the coverage and gives the
regional figures as a ranked, keyboard-accessible list. A choropleth
will be added only with verified boundaries per census year, a
colourblind-safe sequential palette, missing data visually distinct
from zero, and this list kept as its text alternative.</div>
<h2>Data coverage</h2>
{coverage_table()}
<p class="source"><strong>Coverage statement:</strong> project status
as documented in PROJECT_PROGRESS.md (26 December 2026).</p>
{historical_notice()}
{district_notice()}
<h2>Regional figures available now</h2>
<figure class="chart"><figcaption>Uzbek share of population by
territorial unit, 2026 census (final results) — darker shading means
a higher share; shading encodes value only, never identity
</figcaption>{chart}{source_line("nsc2026")}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>
{tbl}{both_source_lines()}
<p>Full composition of each unit in both datasets is on its
<a href="../regions/">regional profile</a>. The 2021 column is an
administrative estimate, not a census; the two columns are not a
measured change over time.</p>
{cite_block('Atlas — data coverage')}"""
    return write("atlas/index.html", page(1, "atlas/", "Atlas",
                 "Atlas data coverage: no verified boundary geometry "
                 "yet; regional shares as a ranked list.", body))


def community_page(group):
    gid, label = group["id"], group["label"]
    e = EGOV["national"].get(gid)
    n = NSC["national"].get(gid)
    src_label = group["source_labels"]["egov2021"]
    stats = []
    if e:
        stats.append(
            f'<div class="stat"><span class="value">{fmt(e["count"])}</span>'
            f'<span class="label">persons, {share(e["share_pct"])}% of the '
            f'2021 administrative estimate total '
            f'({fmt(EGOV["denominator"])})</span></div>')
    if n:
        stats.append(
            f'<div class="stat"><span class="value">{fmt(n["count"])}</span>'
            f'<span class="label">persons, {share(n["share_pct"])}% of the '
            f'2026 census (final) total '
            f'({fmt(NSC["denominator"])})</span></div>')
    else:
        stats.append(
            f'<div class="stat"><span class="value">Not separately '
            f'published</span><span class="label">in the 2026 census '
            f'final ethnic tables (seven named groups + other); inside '
            f'“other ethnic groups” — a publication truncation, never '
            f'a zero</span></div>')
    rows = [
        ["2021 administrative estimate (not a census)",
         fmt(e["count"]) if e else NSP,
         share(e["share_pct"]) if e else NSP,
         fmt(EGOV["denominator"]), esc(EGOV["reference_date"])],
        ["2026 census (final results)",
         fmt(n["count"]) if n else NSP,
         share(n["share_pct"]) if n else NSP,
         fmt(NSC["denominator"]), esc(NSC["reference_date"])],
    ]
    tbl = table(f"{label}: national count and share, 2021 "
                "administrative estimate and 2026 census (final results)",
                ["Dataset", "Count (persons)", LOCALE["share_pct"],
                 LOCALE["denominator"], LOCALE["reference_date"]],
                rows, numeric_cols=(1, 2, 3))
    items = [("2021 administrative estimate",
              e["share_pct"] if e else None,
              f"{share(e['share_pct'])}%" if e else ""),
             ("2026 census (final results)",
              n["share_pct"] if n else None,
              f"{share(n['share_pct'])}%" if n else "")]
    chart = bar_chart(items, f"Bar chart of the {label} share of the "
                      "national population in the 2021 administrative "
                      "estimate and the 2026 census final results. "
                      "An estimate and a census are not directly "
                      "comparable as change over time. Exact values "
                      "are in the data table below.", max_value=100)
    # regional distribution, both datasets; ranked by 2026 share where
    # published, otherwise by 2021 share
    def rank_key(r):
        if n:
            return -NSC["regional"][r]["groups"][gid]["share_pct"]
        return -EGOV["regional"][r]["groups"][gid]["share_pct"]
    ranked = sorted(REGIONS, key=rank_key)
    rrows = []
    for r in ranked:
        ev = EGOV["regional"][r]["groups"][gid]
        nv = NSC["regional"][r]["groups"].get(gid)
        rrows.append([f'<a href="../../regions/{slug(r)}/">{esc(r)}</a>',
                      fmt(ev["count"]), share(ev["share_pct"]),
                      fmt(nv["count"]) if nv else NSP,
                      share(nv["share_pct"]) if nv else NSP])
    rtbl = table(f"{label}: count and share of population by "
                 "territorial unit, 2021 administrative estimate and "
                 "2026 census (final results), ranked by "
                 + ("the 2026 share" if n else "the 2021 share"),
                 [LOCALE["geography"], "2021 estimate count",
                  "2021 estimate (%)", "2026 census count",
                  "2026 census (%)"], rrows, numeric_cols=(1, 2, 3, 4))
    chart_ds = NSC if n else EGOV
    chart_key = "nsc2026" if n else "egov2021"
    chart_kind = ("2026 census (final results)" if n
                  else "2021 administrative estimate")
    ritems = [(r, chart_ds["regional"][r]["groups"][gid]["share_pct"],
               f"{share(chart_ds['regional'][r]['groups'][gid]['share_pct'])}%")
              for r in ranked]
    rchart = bar_chart(ritems, f"Ranked bar chart of the {label} share "
                       f"of population by territorial unit, {chart_kind}. "
                       "Exact values are in the data table below.",
                       sequential=True)
    extra = ""
    if n:
        sex = NSC["sex_national"][gid]
        urb = NSC["urban_rural_national"][gid]
        erows = [
            ["Men / women (2026 census, table 2.3)",
             f"{fmt(sex['men'])} / {fmt(sex['women'])}",
             f"{share(100 * sex['men'] / sex['total'])}% men"],
            ["Urban / rural (2026 census, table 2.4)",
             f"{fmt(urb['urban'])} / {fmt(urb['rural'])}",
             f"{share(100 * urb['urban'] / urb['total'])}% urban"],
        ]
        tongue = NSC["mother_tongue_own_national"].get(gid)
        if tongue:
            erows.append(
                ["Named own group's language as mother tongue "
                 "(2026 census, table 2.10)",
                 fmt(tongue["mother_tongue_own_language"]),
                 f"{share(100 * tongue['mother_tongue_own_language'] / tongue['total'])}% "
                 f"of the group"])
        etbl = table(f"{label}: sex, urban/rural residence and mother "
                     "tongue, 2026 census (final results), national",
                     ["Measure", "Count (persons)", "Share"],
                     [[esc(a), b, c] for a, b, c in erows],
                     numeric_cols=(1,))
        extra = f"""
<h2>Sex, residence and mother tongue, 2026 census (final)</h2>
{etbl}{source_line("nsc2026")}
<p>Ethnicity and mother tongue are separate census questions; the
mother-tongue line does not redefine the group. See
<a href="../../languages/">Languages</a>.</p>"""
    other_note = ""
    if gid == "eth_other":
        other_note = """<div class="warning">“Other ethnic groups” is a
residual category, not a community, and it is defined differently in
the two sources: in 2021 it excludes the 21 named groups, in 2026 it
excludes only the seven named groups. Its two values are therefore
not comparable with each other. It is profiled here only so the
truncation is explicit.</div>"""
    body = f"""
<h1>{esc(label)}</h1>
<div class="notice"><strong>Notes on use.</strong> Source label in the
2021 administrative estimate: <span lang="uz">{esc(src_label)}</span>.
2021 is an administrative estimate, not a census; 2026 is the census
final result. Differences between them mix any real change with
method, coverage and classification differences (21 named groups in
2021, seven in 2026) and are not a measured rate of change.
{esc(LOCALE['missing_not_zero'])} Historical census series for this
group are <a href="../../trends/#historical-coverage">held pending
source permission</a> and are not shown.</div>
{other_note}
<div class="headline">{''.join(stats)}</div>
<h2>National count and share</h2>
<figure class="chart"><figcaption>{esc(label)} share of the national
population: 2021 administrative estimate and 2026 census (final
results)</figcaption>{chart}{both_source_lines()}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{tbl}{both_source_lines()}
<h2>Regional distribution</h2>
<figure class="chart"><figcaption>{esc(label)} share by territorial
unit, {chart_kind} — darker shading means a higher share</figcaption>
{rchart}{source_line(chart_key)}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{rtbl}{both_source_lines()}
{extra}
<p><a href="../">All ethnic communities</a></p>
{cite_block(label)}"""
    return write(f"communities/{SLUG[gid]}/index.html",
                 page(2, "communities/", label,
                      f"{label} in Uzbekistan: 2021 administrative "
                      "estimate and 2026 census final counts, shares "
                      "and regional distribution.", body))


def communities_index():
    cards = []
    for g in GROUPS:
        gid = g["id"]
        e, n = EGOV["national"][gid], NSC["national"].get(gid)
        status = (f"{fmt(e['count'])} persons ({share(e['share_pct'])}%) "
                  f"in the 2021 administrative estimate; ")
        status += (f"{fmt(n['count'])} ({share(n['share_pct'])}%) in the "
                   f"2026 census (final)." if n else
                   "not separately published in the 2026 census final "
                   "tables — inside “other ethnic groups”, never zero.")
        cards.append(f'<div class="card"><h3><a href="{SLUG[gid]}/">'
                     f'{esc(g["label"])}</a></h3><p>{esc(status)}</p></div>')
    body = f"""
<h1>Ethnic communities</h1>
<p class="lede">Profiles for every group published in the 2021
administrative estimate (21 named groups + other) and/or the 2026
census final tables (seven named groups + other). A group missing
from a table is shown as “not separately published”, never as
zero.</p>
<h2>All community profiles</h2>
<div class="filter"><label for="filter">Filter communities</label>
<input id="filter" type="search" data-filter-input
 aria-describedby="filter-status"
 placeholder="Type a group name" autocomplete="off">
<p id="filter-status" data-filter-status aria-live="polite"></p></div>
<div class="cards" data-filter-list>{''.join(cards)}</div>
{both_source_lines()}
{historical_notice()}
{cite_block('Ethnic communities')}"""
    return write("communities/index.html",
                 page(1, "communities/", "Ethnic communities",
                      "Ethnic community profiles: 2021 administrative "
                      "estimate and 2026 census final results.", body))


def region_page(region):
    ev = EGOV["regional"][region]
    nv = NSC["regional"][region]
    order = sorted(nv["groups"],
                   key=lambda g: -nv["groups"][g]["count"])
    items = [(LABEL[g], nv["groups"][g]["share_pct"],
              f"{share(nv['groups'][g]['share_pct'])}%") for g in order]
    chart = bar_chart(items, f"Bar chart of the ethnic composition of "
                      f"{region}, 2026 census final results: "
                      + "; ".join(
                          f"{LABEL[g]} "
                          f"{share(nv['groups'][g]['share_pct'])} percent"
                          for g in order)
                      + ". Exact values are in the data table below.",
                      max_value=100)
    rows = []
    for g in GROUPS:
        gid = g["id"]
        e = ev["groups"][gid]
        n = nv["groups"].get(gid)
        rows.append([f'<a href="../../communities/{SLUG[gid]}/">'
                     f'{esc(g["label"])}</a>',
                     fmt(e["count"]), share(e["share_pct"]),
                     fmt(n["count"]) if n else NSP,
                     share(n["share_pct"]) if n else NSP])
    tbl = table(f"Ethnic composition of {region}: 2021 administrative "
                "estimate (21 named groups + other) and 2026 census "
                "final results (seven named groups + other)",
                [LOCALE["group"], "2021 estimate count",
                 "2021 estimate (%)", "2026 census count",
                 "2026 census (%)"], rows, numeric_cols=(1, 2, 3, 4))
    f21 = EGOV["diversity"]["regional_fractionalization"][region]
    f26 = NSC["diversity"]["regional_fractionalization"][region]
    body = f"""
<h1>{esc(region)}</h1>
<div class="notice"><strong>Notes on use.</strong> 2021 is an
administrative estimate, not a census; 2026 is the census final
result, seven named groups + other, so every other group — including
Tatars, Koreans and Ukrainians — is inside “other ethnic groups” in
2026. {esc(LOCALE['missing_not_zero'])} Differences between the two
columns mix any real change with method, coverage and classification
differences and are not a measured rate of change. Historical
composition of this unit is
<a href="../../trends/#historical-coverage">held pending source
permission</a>; district data are
<a href="../../atlas/#district-coverage">pending release and
review</a>.</div>
<div class="headline">
  <div class="stat"><span class="value">{fmt(nv['denominator'])}</span>
  <span class="label">residents counted, 2026 census (final),
  reference date 15 January 2026</span></div>
  <div class="stat"><span class="value">{fmt(ev['denominator'])}</span>
  <span class="label">permanent population, 2021 administrative
  estimate (not a census)</span></div>
  <div class="stat"><span class="value">{share(nv['groups']['eth_uzbek']['share_pct'])}%</span>
  <span class="label">Uzbek share, 2026 census (final), vs
  {share(NSC['national']['eth_uzbek']['share_pct'])}% nationally</span></div>
  <div class="stat"><span class="value">{f26:.3f} / {f21:.3f}</span>
  <span class="label">fractionalization F, 2026 census (8 published
  categories) / 2021 estimate (22 categories) — different category
  counts, so the two values are not comparable; F measures
  compositional heterogeneity only</span></div>
</div>
<h2>Composition, 2026 census (final results)</h2>
<figure class="chart"><figcaption>Ethnic composition of
{esc(region)}, 2026 census (final results)</figcaption>{chart}
{source_line("nsc2026", nv["denominator"])}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>
<h2>2021 estimate and 2026 census side by side</h2>
{tbl}
{source_line("egov2021", ev["denominator"])}
{source_line("nsc2026", nv["denominator"])}
<p>Fractionalization is computed by EthnoAtlas UZ from the published
counts above; splitting “other ethnic groups” would raise it
mechanically. National denominators: 2021 estimate
{fmt(EGOV['denominator'])}; 2026 census {fmt(NSC['denominator'])}.</p>
<p><a href="../">All regions</a></p>
{cite_block(region)}"""
    return write(f"regions/{slug(region)}/index.html",
                 page(2, "regions/", region,
                      f"{region}: ethnic composition in the 2021 "
                      "administrative estimate and the 2026 census "
                      "final results.", body))


def regions_index():
    cards = []
    for region in REGIONS:
        nv = NSC["regional"][region]
        top = max(nv["groups"], key=lambda g: nv["groups"][g]["count"])
        cards.append(
            f'<div class="card"><h3><a href="{slug(region)}/">'
            f'{esc(region)}</a></h3><p>Largest published group, 2026 '
            f'census (final): {esc(LABEL[top])}, '
            f'{share(nv["groups"][top]["share_pct"])}%. Denominator '
            f'{fmt(nv["denominator"])}.</p></div>')
    ranked = sorted(REGIONS, key=lambda r: -NSC["diversity"]
                    ["regional_fractionalization"][r])
    rows = [[f'<a href="{slug(r)}/">{esc(r)}</a>',
             fmt(EGOV["regional"][r]["denominator"]),
             fmt(NSC["regional"][r]["denominator"]),
             share(EGOV["regional"][r]["groups"]["eth_uzbek"]["share_pct"]),
             share(NSC["regional"][r]["groups"]["eth_uzbek"]["share_pct"]),
             f"{EGOV['diversity']['regional_fractionalization'][r]:.3f}",
             f"{NSC['diversity']['regional_fractionalization'][r]:.3f}"]
            for r in ranked]
    tbl = table("Territorial units ranked by fractionalization F in "
                "the 2026 census (final results, 8 published "
                "categories), with the 2021 administrative estimate "
                "(22 categories) alongside — F values across the two "
                "datasets are not comparable",
                [LOCALE["geography"], "2021 estimate denominator",
                 "2026 census denominator", "Uzbek share 2021 (%)",
                 "Uzbek share 2026 (%)", "F 2021 estimate",
                 "F 2026 census"], rows,
                numeric_cols=(1, 2, 3, 4, 5, 6))
    body = f"""
<h1>Regions</h1>
<p class="lede">The 14 territorial units published in both the 2021
administrative estimate and the 2026 census final tables, each
profiled side by side.</p>
<h2>All regional profiles</h2>
<div class="filter"><label for="filter">Filter regions</label>
<input id="filter" type="search" data-filter-input
 aria-describedby="filter-status"
 placeholder="Type a region name" autocomplete="off">
<p id="filter-status" data-filter-status aria-live="polite"></p></div>
<div class="cards" data-filter-list>{''.join(cards)}</div>
<h2>Compositional heterogeneity</h2>
{tbl}{both_source_lines()}
<p>Fractionalization F is computed by EthnoAtlas UZ from the
published counts. The 2021 estimate publishes 22 categories and the
2026 census eight, so F is mechanically higher where more categories
are published; the two F columns must not be read as change over
time. F measures compositional heterogeneity only — not harmony,
conflict or integration.</p>
{district_notice()}
{cite_block('Regions')}"""
    return write("regions/index.html",
                 page(1, "regions/", "Regions",
                      "Regional profiles: 2021 administrative estimate "
                      "and 2026 census final ethnic composition of 14 "
                      "territorial units.", body))


def trends():
    rows = []
    for g in GROUPS:
        gid = g["id"]
        e = EGOV["national"][gid]
        n = NSC["national"].get(gid)
        if gid == "eth_other":
            diff = ('<span class="missing">not comparable — residual '
                    'defined differently (21 named groups in 2021, '
                    'seven in 2026)</span>')
        elif n:
            d = n["share_pct"] - e["share_pct"]
            diff = f"{d:+.2f}"
        else:
            diff = NSP
        rows.append([f'<a href="../communities/{SLUG[gid]}/">'
                     f'{esc(g["label"])}</a>',
                     fmt(e["count"]), share(e["share_pct"]),
                     fmt(n["count"]) if n else NSP,
                     share(n["share_pct"]) if n else NSP,
                     diff])
    tbl = table("National ethnic composition: 2021 administrative "
                "estimate (not a census; 21 named groups + other) "
                "against 2026 census final results (seven named "
                "groups + other). The difference column is arithmetic "
                "only and is not a measured rate of change",
                [LOCALE["group"], "2021 estimate count",
                 "2021 estimate (%)", "2026 census count",
                 "2026 census (%)",
                 "Difference in share (percentage points)"],
                rows, numeric_cols=(1, 2, 3, 4, 5))
    f21 = EGOV["diversity"]["national_fractionalization"]
    f26 = NSC["diversity"]["national_fractionalization"]
    div_rows = [
        ["2021 administrative estimate", "22", f"{f21:.3f}"],
        ["2026 census (final results)", "8", f"{f26:.3f}"],
    ]
    div_tbl = table("Fractionalization F on as-published categories — "
                    "not comparable across datasets because the "
                    "category counts differ",
                    ["Dataset", "Published categories (k)",
                     "Fractionalization F"], div_rows,
                    numeric_cols=(1, 2))
    body = f"""
<h1>Trends and comparison</h1>
<p class="lede">The 2021 administrative estimate and the 2026 census
side by side — deliberately not joined by a trend line, because an
estimate and a census do not make a time series.</p>
<div class="warning"><strong>Read the labels first.</strong> 2021 is
an administrative estimate of permanent population (reference date
1 January 2021, inferred — see Research and data), publishing 21
named groups + other. 2026 is the census final result (reference
date 15 January 2026), publishing seven named groups + other.
Differences between them mix any real demographic change with
differences in method, coverage, reference date and classification;
this site does not decompose or allocate causes, and the difference
column below must not be quoted as a rate of change.
{esc(LOCALE['missing_not_zero'])} Groups named in 2021 but not in
2026 — including Tatars, Koreans and Ukrainians — are inside the 2026
“other ethnic groups”: a publication truncation, not a
disappearance.</div>
<h2>2021 administrative estimate vs 2026 census (final)</h2>
<figure class="chart"><figcaption>National ethnic shares for the
seven groups named in both sources: 2021 administrative estimate
(hatched) and 2026 census final results (solid). “Other ethnic
groups” is excluded from the chart because the residual is defined
differently in the two sources.</figcaption>{trend_chart()}
{both_source_lines()}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{tbl}{both_source_lines()}
<h2>Diversity indices, with their caveat</h2>
{div_tbl}{both_source_lines()}
<p>Fractionalization F is computed by EthnoAtlas UZ from the
published counts. With 22 published categories in 2021 and eight in
2026, F is mechanically higher in the estimate; the fall from
{f21:.3f} to {f26:.3f} must not be read as the population becoming
more homogeneous. Diversity indices measure compositional
heterogeneity only.</p>
<h2>Historical series (1926–1989)</h2>
{historical_notice()}
<h2>What is not here yet</h2>
{district_notice()}
<p>No administrative estimate is ever mixed into a census series on
this site, and no series is interpolated across missing years.</p>
{cite_block('Trends and comparison')}"""
    return write("trends/index.html",
                 page(1, "trends/", "Trends and comparison",
                      "2021 administrative estimate against 2026 census "
                      "final results, group by group, with "
                      "comparability caveats and historical coverage "
                      "notice.", body))


def languages():
    tongue = NSC["mother_tongue_own_national"]
    order = sorted(tongue, key=lambda g: -tongue[g]
                   ["mother_tongue_own_language"] / tongue[g]["total"])
    items = [(LABEL[g],
              100 * tongue[g]["mother_tongue_own_language"]
              / tongue[g]["total"],
              f"{share(100 * tongue[g]['mother_tongue_own_language'] / tongue[g]['total'])}%")
             for g in order]
    chart = bar_chart(items, "Ranked bar chart of the share of each "
                      "named ethnic group naming its own group's "
                      "language as mother tongue, 2026 census final "
                      "results, table 2.10. Exact values are in the "
                      "data table below.", max_value=100,
                      sequential=True)
    rows = [[f'<a href="../communities/{SLUG[g]}/">{esc(LABEL[g])}</a>',
             fmt(tongue[g]["total"]),
             fmt(tongue[g]["mother_tongue_own_language"]),
             share(100 * tongue[g]["mother_tongue_own_language"]
                   / tongue[g]["total"])] for g in order]
    tbl = table("Share of each named ethnic group naming its own "
                "group's language as mother tongue, 2026 census "
                "(final results, table 2.10), national",
                [LOCALE["group"], "Group count (persons)",
                 "Named own group's language as mother tongue (persons)",
                 "Share of group (%)"], rows, numeric_cols=(1, 2, 3))
    body = f"""
<h1>Languages</h1>
<p class="lede">Ethnicity, mother tongue, language proficiency,
citizenship and country of birth are separate dimensions and are
never used interchangeably on this site.</p>
<div class="notice"><strong>Coverage.</strong> The 2026 census final
table 2.10 (“Selected ethnic groups by mother tongue”) is published
here in one clean cut: for each of the seven named groups, how many
named their own group's language as mother tongue. The residual
“other ethnic groups” is excluded because “own group's language” has
no single referent for a residual category. No language figure is
published for the 2021 administrative estimate — not a census —
(its file has no
language dimension), and no historical language series is shown:
<a href="../trends/#historical-coverage">historical series are held
pending source permission</a>.</div>
<h2>Mother tongue within each named group, 2026 census (final)</h2>
<figure class="chart"><figcaption>Share naming own group's language
as mother tongue, 2026 census (final results) — darker shading means
a higher share; shading encodes value only</figcaption>{chart}
{source_line("nsc2026")}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{tbl}{source_line("nsc2026")}
<p>A lower share does not make a group “less” itself, and a higher
share does not measure proficiency, daily use or language vitality;
it records one census answer (mother tongue as named by the
respondent). Ethnicity × language cross-tabulations are shown only
where the source itself publishes them — never inferred from ethnic
shares.</p>
<h2>Data coverage</h2>
{coverage_table()}
<p class="source"><strong>Coverage statement:</strong> project status
as documented in PROJECT_PROGRESS.md (26 December 2026). Ethnic
composition figures are on the <a href="../communities/">community</a>,
<a href="../regions/">regional</a> and
<a href="../trends/">trends</a> pages.</p>
{cite_block('Languages')}"""
    return write("languages/index.html",
                 page(1, "languages/", "Languages",
                      "Mother tongue within each named ethnic group, "
                      "2026 census final results table 2.10, with "
                      "coverage caveats.", body))


def research():
    src_rows = []
    for key in ("egov2021", "nsc2026"):
        ds = DS[key]
        src_rows.append([
            esc(ds["kind_label"]),
            f'{esc(ds["source"])} — <a href="{esc(ds["source_url"])}">'
            f'{SOURCE_DOMAIN[key]}</a>',
            f'<a href="{esc(ds["licence_url"])}">{esc(ds["licence"])}</a>; '
            f'{esc(ds["licence_note"])}',
            fmt(ds["denominator"]),
            esc(ds["reference_date"]),
            esc(ds["territory"]),
        ])
    src_tbl = table("Sources and licences of every figure published "
                    "on this site",
                    ["Dataset", LOCALE["source"], "Licence",
                     LOCALE["denominator"], LOCALE["reference_date"],
                     "Territory"], src_rows, numeric_cols=(3,))
    body = f"""
<h1>Research and data</h1>
<p class="lede">How the figures on this site were produced, what they
cover, under what licence they may be reused, and how to reuse them
responsibly.</p>
<h2>Downloads (published aggregates shown on this site)</h2>
<ul class="tight">
<li><a href="../downloads/published_aggregates.csv">published_aggregates.csv</a>
— tidy counts and shares with dataset type, geography, group,
denominator, reference date, source, source link, licence and
licence link on every row.</li>
<li><a href="../data/published_aggregates.json">published_aggregates.json</a>
— the same aggregates plus diversity values, source labels and
provenance, exactly as consumed by the site build.</li>
<li><a href="../downloads/README.txt">README.txt</a> — contents,
licences, caveats and citation for the download bundle. Read it
before reusing the data.</li>
</ul>
<p>Licences travel with the data: rows from the 2026 census final
results are CC BY 4.0 (attribution to the National Statistics
Committee of the Republic of Uzbekistan and a link to
<a href="https://www.stat.uz/">www.stat.uz</a>); rows from the 2021
administrative estimate are CC BY-SA 4.0 (attribution and a link to
<a href="https://data.egov.uz/">data.egov.uz</a>, and adaptations of
egov-derived views or downloads must be shared under CC BY-SA 4.0 —
the share-alike condition). Historical source tables are not in the
bundle: they are held pending source permission.</p>
<h2>Sources and licences</h2>
{src_tbl}
<p>{esc(EGOV['reference_note'])}</p>
<p>{esc(NSC['reference_note'])}</p>
<h2>Methodology in brief</h2>
<ul class="tight">
<li>Census observations, administrative estimates, reconstructions
and projections are always distinguished; the 2021 administrative
estimate is never presented as a census or mixed into a census
series.</li>
<li>Categories are preserved as published, with original source
labels kept in the data file. The 2026 residual “other ethnic
groups” (seven named groups) and the 2021 residual (21 named groups)
are different categories and are never compared as if they were one.</li>
<li>No interpolation of missing ethnicity data, no inferred district
counts, no synthetic ethnic maps, no identification of individuals
or households. District-level publication requires separate
disclosure and quality review; there are no mahalla-level ethnicity
maps.</li>
<li>{esc(LOCALE['missing_not_zero'])} A group inside a residual
“other” category is a publication truncation, not a disappearance.
A reported 0 in a source cell is shown as 0.</li>
<li>Shares use published totals as denominators; counts and shares
are both shown. Diversity indices are computed on as-published
categories and are not comparable across datasets with different
category counts. Indices measure compositional heterogeneity only —
not harmony, conflict or integration.</li>
<li>Colour and pattern encode dataset or value only (colourblind-safe
sequential palette; the estimate is hatched as well as coloured). No
colour is assigned to any ethnic group.</li>
<li>Every published row and column sum was validated exactly against
its published total during extraction; a mismatch aborts the build.</li>
</ul>
<h2>Data coverage</h2>
{coverage_table()}
<p class="source"><strong>Coverage statement:</strong> project status
as documented in PROJECT_PROGRESS.md (26 December 2026).</p>
{historical_notice()}
{district_notice()}
<h2>Reproducibility</h2>
<p>The site is static HTML/CSS with a small progressive-enhancement
script. Raw third-party downloads are parsed only inside a sandbox by
<code>website/scripts/extract_published.py</code>, which writes
<code>website/data/published_aggregates.json</code>;
<code>website/scripts/build.py</code> (Python standard library only)
renders the site from that JSON, and
<code>website/tests/check_site.py</code> checks links, accessibility
basics, attribution/licence labelling, absence of held historical
figures, and data integrity. Interface strings live in
<code>website/locales/</code>: English is the published language;
Uzbek (Latin), Uzbek (Cyrillic) and Russian are unreviewed seed stubs
and Karakalpak is blank until verified — unreviewed text is never
rendered.</p>
<h2>Changelog</h2>
<ul class="tight">
<li>0.2.0 (26 December 2026) — 2026 census final results replace the
earlier table; 2021 administrative estimate (data.egov.uz,
CC BY-SA 4.0) added with 21 named groups; community profiles for all
22 published categories; regional profiles show both datasets;
mother-tongue cut from table 2.10; historical (1926–1989) series
removed from the public site and held pending source permission,
replaced by coverage notices; attribution, licence and source link
on every data view and download row; accessibility audit pass. Not
yet deployed as a public release.</li>
<li>0.1.0 (26 December 2026) — first static skeleton. Superseded by
0.2.0; its historical shares are no longer published.</li>
</ul>
{cite_block('Research and data')}"""
    return write("research/index.html",
                 page(1, "research/", "Research and data",
                      "Sources, licences, methodology, coverage and "
                      "downloads for EthnoAtlas UZ published "
                      "aggregates.", body))


def about():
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
<li>Publish only under a documented licence, with attribution and
source links on every data view. Where terms are undocumented — as
for the historical census archive — the series are held, not shown.</li>
</ul>
<h2>Current limitations</h2>
<ul class="tight">
<li>Historical census series (1926–1989) are held pending source
permission and are not published here; see the
<a href="../trends/#historical-coverage">coverage notice</a>.</li>
<li>The 2026 census final ethnic tables name seven groups + other;
no fuller group list has been located in the final release, so
groups named in 2021 (for example Tatars, Koreans, Ukrainians) fall
inside the 2026 residual.</li>
<li>The 2021 figures are an administrative estimate, not a census,
with an inferred reference date; they are not directly comparable
with the 2026 census as change over time.</li>
<li>No verified boundary geometry and no district-level table yet —
the corresponding sections state their coverage instead of showing
placeholders or synthetic maps.</li>
<li>English is the only published interface language so far. Uzbek
(Latin and Cyrillic) and Russian translations are unreviewed seeds;
Karakalpak labels are blank until verified from reliable sources and
are never invented.</li>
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
                      "ethics, licences and limitations.", body))


# ------------------------------------------------------------ downloads ----
def downloads():
    rows = []

    def add(key, geography, gid, measure, count, denominator):
        ds = DS[key]
        rows.append([key, ds["kind"], ds["kind_label"], geography, gid,
                     LABEL[gid], measure, count,
                     100.0 * count / denominator, denominator,
                     ds["reference_date"], ds["source"],
                     ds["source_url"], ds["licence"],
                     ds["licence_url"], ds["licence_note"]])

    for key in ("egov2021", "nsc2026"):
        ds = DS[key]
        for gid, v in ds["national"].items():
            add(key, "Republic of Uzbekistan", gid, "population",
                v["count"], ds["denominator"])
        for region in REGIONS:
            reg = ds["regional"][region]
            for gid, v in reg["groups"].items():
                add(key, region, gid, "population", v["count"],
                    reg["denominator"])
    for gid, v in NSC["sex_national"].items():
        for measure in ("men", "women"):
            add("nsc2026", "Republic of Uzbekistan", gid, measure,
                v[measure], v["total"])
    for gid, v in NSC["urban_rural_national"].items():
        for measure in ("urban", "rural"):
            add("nsc2026", "Republic of Uzbekistan", gid, measure,
                v[measure], v["total"])
    for gid, v in NSC["mother_tongue_own_national"].items():
        add("nsc2026", "Republic of Uzbekistan", gid,
            "mother_tongue_own_language",
            v["mother_tongue_own_language"], v["total"])

    path = ROOT / "downloads" / "published_aggregates.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["dataset", "dataset_kind", "dataset_label",
                    "geography", "group_id", "group_label", "measure",
                    "count", "share_pct", "denominator",
                    "reference_date", "source", "source_url",
                    "licence", "licence_url", "licence_note"])
        w.writerows(rows)
    readme = """EthnoAtlas UZ — published aggregates download bundle
====================================================

Contents
--------
published_aggregates.csv : tidy counts and shares (%) exactly as
    shown on the website. Every row carries dataset type, geography,
    group, measure, denominator, reference date, source, source link,
    licence, licence link and licence note.
../data/published_aggregates.json : the same aggregates plus
    diversity values, original source labels and provenance, as
    consumed by the site build.

Datasets and licences (attribution required — do not strip)
-----------------------------------------------------------
1. nsc2026 — National Statistics Committee of the Republic of
   Uzbekistan, Population Census 2026 final results, tables 2.1,
   2.3, 2.4 and 2.10 (seven named groups + other; national + 14
   territorial units; reference date 15 January 2026; total
   39,047,321). Licence: CC BY 4.0
   (https://creativecommons.org/licenses/by/4.0/). Reuse with
   attribution to the National Statistics Committee of the Republic
   of Uzbekistan and a link to www.stat.uz (https://www.stat.uz/).
2. egov2021 — data.egov.uz open data portal, dataset 2-001-1779,
   permanent population by ethnic composition (21 named groups +
   other; national + 14 territorial units; total 34,558,891). This
   is a 2021 ADMINISTRATIVE ESTIMATE, not a census; the reference
   date 1 January 2021 is inferred and is not printed in the source
   CSV. Licence: CC BY-SA 4.0
   (https://creativecommons.org/licenses/by-sa/4.0/). Reuse with
   attribution and a link to data.egov.uz (https://data.egov.uz/).
   SHARE-ALIKE: adaptations of egov-derived views or downloads must
   be shared under CC BY-SA 4.0.

Caveats (do not strip these when reusing)
-----------------------------------------
* An estimate is not a census. Differences between egov2021 and
  nsc2026 mix any real change with method, coverage, reference-date
  and classification differences; they are not a measured rate of
  change.
* A group absent from a dataset is "not separately published",
  never zero. In nsc2026 every group outside the seven named —
  including Tatars, Koreans and Ukrainians — is inside "other
  ethnic groups" (publication truncation, not disappearance). The
  2021 and 2026 residuals are defined differently and are not
  comparable.
* Historical census series (1926-1989) are deliberately absent from
  this bundle: the republishing archive's redistribution terms are
  undocumented and the series are held pending source permission.
  District-level data are likewise absent, pending release and
  disclosure review.
* Fractionalization values in the JSON are computed on as-published
  categories (22 in 2021, 8 in 2026) and are not comparable across
  datasets.

Citation
--------
EthnoAtlas UZ (independent research project; principal researcher
Sobir Shukurov), published aggregates bundle, accessed [date].
Figures must also be cited to their original source under its
licence, as named in the source and licence columns of every row.
This project does not imply institutional endorsement.
"""
    (ROOT / "downloads" / "README.txt").write_text(readme,
                                                   encoding="utf-8")
    return ["downloads/published_aggregates.csv", "downloads/README.txt"]


def clean_stale():
    """Remove generated profile directories that no longer correspond
    to a published group/region (e.g. a renamed region), so stale
    pages with superseded figures cannot linger."""
    expected = {"communities": {SLUG[g["id"]] for g in GROUPS},
                "regions": {slug(r) for r in REGIONS}}
    for section, keep in expected.items():
        base = ROOT / section
        if not base.exists():
            continue
        for child in base.iterdir():
            if child.is_dir() and child.name not in keep:
                assert base in child.resolve().parents
                shutil.rmtree(child)
                print(f"Removed stale {section}/{child.name}/")


def main():
    if DATA.get("schema_version") != 2:
        sys.exit("published_aggregates.json is not schema v2; re-run "
                 "scripts/extract_published.py sandboxed (see its "
                 "docstring).")
    clean_stale()
    written = [home(), atlas(), communities_index()]
    written += [community_page(g) for g in GROUPS]
    written.append(regions_index())
    written += [region_page(r) for r in REGIONS]
    written += [trends(), languages(), research(), about()]
    written += downloads()
    pages = [w for w in written if w.endswith(".html")]
    print(f"Built {len(pages)} pages, {len(written)} files:")
    for rel in written:
        print(" ", rel)


if __name__ == "__main__":
    main()
