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
Historical national series (1926-1989) ARE published
(data/historical_national.json, produced by
scripts/extract_historical.py from the validated processed dataset):
derived national tables with full attribution to the Demoscope
Weekly historical census archive, on the project owner's explicit
decision of 26 December 2026. A permission request was sent to the
editors that day; a reply is pending and permission is NOT claimed.
Historical derived tables are not under the site-content CC BY 4.0 licence.
The 1939 district/city table (141 leaf units, oblast-selected
nationalities + residual) is published table-only after the
disclosure review of 26 December 2026
(reports/district_1939_disclosure_review.md); subunits, extra named
cells overlapping the residual, and regional historical tables
remain held. No 1939 map: no verified historical boundary geometry.
Missing means "not separately published" and is never rendered as
zero; a reported 0 in a source cell is shown as 0.
Interactive territorial map of the 14 units (candidate research
boundaries, ODbL/HDX/pdlpad; Aral outlines Natural Earth public
domain); no colour assigned to any ethnic group (single-hue
sequential shading encodes value only).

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
HIST = json.loads((ROOT / "data" / "historical_national.json")
                  .read_text(encoding="utf-8"))
HIST_CENSUSES = HIST["censuses"]
DIST = json.loads((ROOT / "data" / "districts_1939.json")
                  .read_text(encoding="utf-8"))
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
    return f"{v:.2f}" if v >= 0.1 else (f"{v:.3f}" if v >= 0.01 else f"{v:.4f}")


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


# ---------------------------------------------------------------- map ----
# Interactive territorial map (Stats NZ / ONS style): the map is the
# primary navigation for a first-time visitor. One dataset, one group,
# one measure at a time; single-hue sequential shading encodes value
# only, never identity. Geometry: data/region_boundaries.json
# (candidate research boundaries aggregated from district polygons;
# provenance/licence in that file and DATA_SOURCES.md). The default
# view (2026 census, Uzbeks, share) is server-rendered, so the map,
# legend and ranked table are complete with JavaScript disabled;
# assets/js/map.js only re-shades and re-ranks on control changes.
import math as _math
BOUND = json.loads((ROOT / "data" / "region_boundaries.json")
                   .read_text(encoding="utf-8"))
# site region name -> SOATO region code (SIAT classifier; verified
# against district_names.json region rows in extract_boundaries.py)
REGION_CODE = {
    "Republic of Karakalpakstan": "1735", "Andijan Region": "1703",
    "Bukhara Region": "1706", "Jizzakh Region": "1708",
    "Kashkadarya Region": "1710", "Navoi Region": "1712",
    "Namangan Region": "1714", "Samarkand Region": "1718",
    "Surkhandarya Region": "1722", "Syrdarya Region": "1724",
    "Tashkent Region": "1727", "Fergana Region": "1730",
    "Khorezm Region": "1733", "Tashkent city": "1726"}
SHORT = {"Republic of Karakalpakstan": "Karakalpakstan",
         "Tashkent city": "Tashkent city"}
for _r in REGIONS:
    SHORT.setdefault(_r, _r.replace(" Region", ""))
LABEL_POS = {
    "Republic of Karakalpakstan": (58.6, 42.9), "Khorezm Region": (60.9, 41.55),
    "Navoi Region": (64.3, 41.9), "Bukhara Region": (63.6, 39.6),
    "Kashkadarya Region": (66.1, 38.75), "Surkhandarya Region": (67.5, 38.15),
    "Samarkand Region": (66.6, 39.85), "Jizzakh Region": (67.85, 40.35),
    "Syrdarya Region": (68.65, 40.7), "Tashkent Region": (70.05, 41.75),
    "Tashkent city": (68.95, 41.42), "Namangan Region": (71.35, 41.25),
    "Andijan Region": (72.45, 40.8), "Fergana Region": (71.35, 40.3)}
MAP_PALETTE = ["#eff3ff", "#bdd7e7", "#6baed6", "#3182bd", "#08519c"]
# stroke one step darker than fill: region edges stay visible even
# for the lightest class, internal district borders stay hidden
MAP_STROKE = ["#b9c9dd", "#8fb0cf", "#4a86b8", "#1f639e", "#063a63"]
_LON0, _LAT1, _KX = 55.7, 46.95, _math.cos(_math.radians(41.5))
_SCALE = 960.0 / ((73.4 - _LON0) * _KX)
MAP_H = round((_LAT1 - 36.95) * _SCALE)


def _xy(lon, lat):
    return ((lon - _LON0) * _KX * _SCALE, (_LAT1 - lat) * _SCALE)


def _path(rings):
    out = []
    for ring in rings:
        pts = [_xy(x, y) for x, y in ring]
        out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
    return "".join(out)


def _centroid(rings):
    def area_c(r):
        a = cx = cy = 0.0
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
            f = x1 * y2 - x2 * y1
            a += f; cx += (x1 + x2) * f; cy += (y1 + y2) * f
        return a / 2, (cx / (3 * a) if a else 0, cy / (3 * a) if a else 0)
    ring = max(rings, key=lambda r: abs(area_c(r)[0]))
    return _xy(*area_c(ring)[1])


SHARE_BREAKS = [0.5, 2, 10, 50]
COUNT_BREAKS = [1000, 10000, 100000, 1000000]


def _class(value, breaks):
    return sum(1 for b in breaks if value >= b)


def _legend_items(values, breaks, measure="share"):
    """Fixed, comparable thresholds (same for every dataset/group/
    measure selection), non-overlapping intervals, class counts."""
    counts = [0] * 5
    for v in values:
        counts[_class(v, breaks)] += 1
    if measure == "share":
        labels = ["<0.5%", "0.5–<2%", "2–<10%", "10–<50%", "≥50%"]
    else:
        labels = ["<1,000", "1,000–<10,000", "10,000–<100,000",
                  "100,000–<1,000,000", "≥1,000,000"]
    return "".join(
        f'<li><span class="swatch" style="background:'
        f'{MAP_PALETTE[i]}"></span>{labels[i]} (n={counts[i]})</li>'
        for i in range(5))


def map_data_json():
    data = {"regions": REGIONS,
            "region_labels": {r: r for r in REGIONS},
            "region_slugs": {r: slug(r) for r in REGIONS},
            "labels": {g["id"]: g["label"] for g in GROUPS},
            "datasets": {}}
    for key, ds in DS.items():
        data["datasets"][key] = {
            "kind_label": ds["kind_label"],
            "reference_date": ds["reference_date"],
            "groups": {gid: {r: [ds["regional"][r]["groups"][gid]["count"],
                                 round(ds["regional"][r]["groups"][gid]
                                       ["share_pct"], 4),
                                 ds["regional"][r]["denominator"]]
                             for r in REGIONS}
                       for gid in ds["national"]}}
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False)


def territorial_map(uid, depth):
    """uid prefixes element ids; depth = page depth for relative links."""
    p = "../" * depth
    default = {r: NSC["regional"][r]["groups"]["eth_uzbek"]["share_pct"]
               for r in REGIONS}
    breaks = SHARE_BREAKS
    # Aral basemap context (Natural Earth, public domain), drawn above
    # region fills, cross-border unclipped; never a data value.
    # Exposed bed under the region fills (so it never masks a data
    # value; the cross-border part stays visible), water above.
    aral_bed = f'<path class="aral-bed" d="{_path(BOUND["aral"]["dry"])}"/>'
    aral_water = (f'<path class="aral-water" '
                  f'd="{_path(BOUND["aral"]["water"])}"/>')
    shapes, labels = [], []
    for region in REGIONS:
        rings = BOUND["regions"][REGION_CODE[region]]["rings"]
        cls = _class(default[region], breaks)
        cell = NSC["regional"][region]["groups"]["eth_uzbek"]
        title = (f'{region}: Uzbeks {share(cell["share_pct"])}% '
                 f'({fmt(cell["count"])} of '
                 f'{fmt(NSC["regional"][region]["denominator"])}) — '
                 f'2026 census (final results). Open region profile.')
        shapes.append(
            f'<a class="map-region" href="{p}regions/{slug(region)}/" '
            f'data-region="{esc(region)}" aria-label="{esc(title)}">'
            f'<title>{esc(title)}</title>'
            f'<path d="{_path(rings)}" fill="{MAP_PALETTE[cls]}" '
            f'stroke="{MAP_STROKE[cls]}"/></a>')
        cx, cy = _xy(*LABEL_POS[region])
        labels.append(f'<text class="map-label" x="{cx:.0f}" y="{cy:.0f}" '
                      f'text-anchor="middle">{esc(SHORT[region])}</text>')
    # Tashkent city is too small to tap at national scale: marker dot
    # with a generous hit circle, same link and data as the polygon.
    tc = BOUND["regions"][REGION_CODE["Tashkent city"]]["rings"]
    cx, cy = _centroid(tc)
    cell = NSC["regional"]["Tashkent city"]["groups"]["eth_uzbek"]
    title = (f'Tashkent city: Uzbeks {share(cell["share_pct"])}% '
             f'({fmt(cell["count"])} of '
             f'{fmt(NSC["regional"]["Tashkent city"]["denominator"])}) — '
             f'2026 census (final results). Open region profile.')
    marker = (f'<a class="map-region map-marker" tabindex="-1" aria-hidden="true" '
              f'href="{p}regions/tashkent-city/" '
              f'data-region="Tashkent city" aria-label="{esc(title)}">'
              f'<title>{esc(title)}</title>'
              f'<circle class="hit" cx="{cx:.0f}" cy="{cy:.0f}" r="40"/>'
              f'<circle class="dot" cx="{cx:.0f}" cy="{cy:.0f}" r="8" '
              f'fill="{MAP_PALETTE[_class(default["Tashkent city"], breaks)]}"/>'
              f'</a>')
    legend_items = [_legend_items(list(default.values()), breaks)]
    group_opts = "".join(
        f'<option value="{g["id"]}"'
        f'{" selected" if g["id"] == "eth_uzbek" else ""}>'
        f'{esc(g["label"])}</option>' for g in GROUPS)
    ranked = sorted(REGIONS, key=lambda r: -default[r])
    rows = [[f'<a href="{p}regions/{slug(r)}/">{esc(r)}</a>',
             share(default[r]),
             fmt(NSC["regional"][r]["groups"]["eth_uzbek"]["count"]),
             fmt(NSC["regional"][r]["denominator"])] for r in ranked]
    tbl = table("Uzbeks by territorial unit, 2026 census (final "
                "results), ranked by share of the unit's population",
                [LOCALE["geography"], "Share (%)", "Count (persons)",
                 "Denominator (persons)"], rows, numeric_cols=(1, 2, 3))
    return f"""
<section class="map-block" id="{uid}-block" aria-labelledby="{uid}-h">
<h2 id="{uid}-h">Explore the map</h2>
<p class="lede">Choose a dataset and an ethnic group, then tap a
region to open its profile. Darker shading means a higher value;
shading encodes the value only, never the group.</p>
<div class="map-controls">
  <div><label for="{uid}-dataset">Dataset</label>
  <select id="{uid}-dataset">
    <option value="nsc2026" selected>2026 census (final results)</option>
    <option value="egov2021">2021 administrative estimate (not a census)</option>
  </select></div>
  <div><label for="{uid}-group">Ethnic group</label>
  <select id="{uid}-group">{group_opts}</select></div>
  <div><label for="{uid}-measure">Show</label>
  <select id="{uid}-measure">
    <option value="share" selected>Share of region (%)</option>
    <option value="count">Count (persons)</option>
  </select></div>
</div>
<p class="map-note" id="{uid}-note">2026 census (final results)
publishes seven named groups + other; groups named only in the 2021
estimate (for example Tatars, Koreans and Ukrainians) are inside
“Other ethnic groups” in 2026 — not separately published, never
zero. The 2021 estimate and the 2026 census are different
measurements; switching dataset is not a trend.</p>
<figure class="chart map-figure">
<figcaption id="{uid}-caption">Uzbeks, share of each territorial
unit's population (%), 2026 census (final results)</figcaption>
<div class="map-wrap">
<svg class="territorial-map" viewBox="0 0 960 {MAP_H}" role="group"
 aria-label="Map of the 14 territorial units of Uzbekistan. Each
 region is a link to its profile; exact values are in the ranked
 table below the map.">
{aral_bed}{''.join(shapes)}{aral_water}{marker}{''.join(labels)}
</svg>
<div class="map-tooltip" id="{uid}-tooltip" hidden></div>
</div>
<p class="map-legend-note">Fixed colour thresholds, the same for
every dataset, group and measure, so shades are comparable between
selections (the datasets themselves are different measurements).
Class counts (n) show how many of the 14 units fall in each class.</p>
<noscript><style>.map-controls{{display:none}}</style><p class="map-note">Interactive controls need JavaScript; the map, legend and ranked table below show the default view (2026 census, Uzbeks, share).</p></noscript>
<p class="visually-hidden" role="status" id="{uid}-status"></p>
<ul class="map-legend" id="{uid}-legend" aria-label="Map legend, value classes">
{''.join(legend_items)}
<li class="legend-aral"><span class="swatch aral-water-swatch"></span>Aral Sea water</li>
<li class="legend-aral"><span class="swatch aral-bed-swatch"></span>Exposed Aral bed</li>
</ul>
<p class="source">Boundaries: candidate research boundaries, not official administrative boundaries.</p>
<div id="{uid}-source">{source_line("nsc2026")}</div>
</figure>
<h3>Ranked list (same figures as the map)</h3>
<div id="{uid}-table">{tbl}</div>
{csv_link("charts/map-regional.csv", depth)}
<script type="application/json" id="{uid}-data">{map_data_json()}</script>
</section>"""


def _simplify_ring(pts, tol=2.4):
    """Douglas-Peucker on projected points (mini-map geometry only;
    the full map keeps the vendored precision)."""
    if len(pts) <= 4:
        return pts
    def dist(pt, a, b):
        (x, y), (x1, y1), (x2, y2) = pt, a, b
        dx, dy = x2 - x1, y2 - y1
        if dx == dy == 0:
            return _math.hypot(x - x1, y - y1)
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy)
                         / (dx * dx + dy * dy)))
        return _math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))
    def dp(seq):
        if len(seq) <= 2:
            return seq
        d, i = max((dist(pt, seq[0], seq[-1]), i)
                   for i, pt in enumerate(seq[1:-1], 1))
        if d <= tol:
            return [seq[0], seq[-1]]
        return dp(seq[:i + 1])[:-1] + dp(seq[i:])
    return dp(pts)


def _path_mini(rings):
    out = []
    for ring in rings:
        pts = _simplify_ring([_xy(x, y) for x, y in ring])
        if len(pts) < 3:
            continue
        out.append("M" + "L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
                   + "Z")
    return "".join(out)


def mini_map(group):
    """Per-community mini-map: this group's regional pattern only.
    Reuses the vendored geometry (simplified paths, integer coords,
    so each profile stays light) and assets/js/map.js. Groups
    truncated in 2026 get the 2021 estimate view only — no 2026
    shading is ever drawn for them. Default view server-rendered."""
    gid, label = group["id"], group["label"]
    uid = "mini-map"
    in_2026 = gid in NSC["national"]
    default_key = "nsc2026" if in_2026 else "egov2021"
    ds = DS[default_key]
    values = {r: ds["regional"][r]["groups"][gid]["share_pct"]
              for r in REGIONS}
    breaks = SHARE_BREAKS
    aral_bed = f'<path class="aral-bed" d="{_path_mini(BOUND["aral"]["dry"])}"/>'
    aral_water = (f'<path class="aral-water" '
                  f'd="{_path_mini(BOUND["aral"]["water"])}"/>')
    shapes, labels = [], []
    for region in REGIONS:
        rings = BOUND["regions"][REGION_CODE[region]]["rings"]
        cls = _class(values[region], breaks)
        cell = ds["regional"][region]["groups"][gid]
        title = (f'{region}: {label} {share(cell["share_pct"])}% '
                 f'({fmt(cell["count"])} of '
                 f'{fmt(ds["regional"][region]["denominator"])}) — '
                 f'{ds["kind_label"]}. Open region profile.')
        shapes.append(
            f'<a class="map-region" href="../../regions/{slug(region)}/" '
            f'data-region="{esc(region)}" aria-label="{esc(title)}">'
            f'<title>{esc(title)}</title>'
            f'<path d="{_path_mini(rings)}" fill="{MAP_PALETTE[cls]}" '
            f'stroke="{MAP_STROKE[cls]}"/></a>')
        cx, cy = _xy(*LABEL_POS[region])
        labels.append(f'<text class="map-label" x="{cx:.0f}" y="{cy:.0f}" '
                      f'text-anchor="middle">{esc(SHORT[region])}</text>')
    tc = BOUND["regions"][REGION_CODE["Tashkent city"]]["rings"]
    cx, cy = _centroid(tc)
    cell = ds["regional"]["Tashkent city"]["groups"][gid]
    title = (f'Tashkent city: {label} {share(cell["share_pct"])}% '
             f'({fmt(cell["count"])} of '
             f'{fmt(ds["regional"]["Tashkent city"]["denominator"])}) — '
             f'{ds["kind_label"]}. Open region profile.')
    marker = (f'<a class="map-region map-marker" tabindex="-1" aria-hidden="true" '
              f'href="../../regions/tashkent-city/" '
              f'data-region="Tashkent city" aria-label="{esc(title)}">'
              f'<title>{esc(title)}</title>'
              f'<circle class="hit" cx="{cx:.0f}" cy="{cy:.0f}" r="40"/>'
              f'<circle class="dot" cx="{cx:.0f}" cy="{cy:.0f}" r="8" '
              f'fill="{MAP_PALETTE[_class(values["Tashkent city"], breaks)]}"/>'
              f'</a>')
    legend_items = [_legend_items(list(values.values()), breaks)]
    ranked = sorted(REGIONS, key=lambda r: -values[r])
    top5 = "".join(
        f'<li><a href="../../regions/{slug(r)}/">{esc(r)}</a> — '
        f'{share(values[r])}% ({fmt(ds["regional"][r]["groups"][gid]["count"])})</li>'
        for r in ranked[:5])
    if in_2026:
        controls_ds = f"""<div><label for="{uid}-dataset">Dataset</label>
  <select id="{uid}-dataset">
    <option value="nsc2026" selected>2026 census (final results)</option>
    <option value="egov2021">2021 administrative estimate (not a census)</option>
  </select></div>"""
        note = ("Switching dataset is not a trend: the 2021 "
                "administrative estimate and the 2026 census are "
                "different measurements.")
    else:
        controls_ds = ""
        note = (f"{label} are not separately published in the 2026 "
                "census final ethnic tables (seven named groups + "
                "other); they are inside “Other ethnic groups” in "
                "2026 — a publication truncation, never zero — so "
                "this map shows the 2021 administrative estimate "
                "only and no 2026 shading.")
    data = {"regions": REGIONS,
            "region_labels": {r: r for r in REGIONS},
            "region_slugs": {r: slug(r) for r in REGIONS},
            "labels": {gid: label},
            "fixed_group": gid, "default_dataset": default_key,
            "datasets": {}}
    for key in (["nsc2026", "egov2021"] if in_2026 else ["egov2021"]):
        d = DS[key]
        data["datasets"][key] = {
            "kind_label": d["kind_label"],
            "reference_date": d["reference_date"],
            "groups": {gid: {r: [d["regional"][r]["groups"][gid]["count"],
                                 round(d["regional"][r]["groups"][gid]
                                       ["share_pct"], 4),
                                 d["regional"][r]["denominator"]]
                             for r in REGIONS}}}
    return f"""
<section class="map-block mini-map" id="{uid}-block"
 data-prefix="../../" aria-labelledby="{uid}-h">
<h3 id="{uid}-h">{esc(label)} as a share of each region’s population</h3>
<p class="lede">Tap a region to open its profile. Darker shading
means a higher value; shading encodes the value only, never the
group.</p>
<div class="map-controls">
  {controls_ds}
  <div><label for="{uid}-measure">Show</label>
  <select id="{uid}-measure">
    <option value="share" selected>Share of region (%)</option>
    <option value="count">Count (persons)</option>
  </select></div>
</div>
<p class="map-note">{esc(note)}</p>
<figure class="chart map-figure">
<figcaption id="{uid}-caption">{esc(label)} as a share of each
territorial unit's population (%), {esc(ds["kind_label"])} — this
shows the group's weight inside each region, not where most of the
group lives</figcaption>
<div class="mini-map-layout">
<div class="map-wrap">
<svg class="territorial-map" viewBox="0 0 960 {MAP_H}" role="group"
 aria-label="Map of the 14 territorial units of Uzbekistan showing
 {esc(label)} as a share of each unit's population. Each region is
 a link to its profile; exact values are in the highest-shares list
 beside the map and the data table below.">
{aral_bed}{''.join(shapes)}{aral_water}{marker}{''.join(labels)}
</svg>
<div class="map-tooltip" id="{uid}-tooltip" hidden></div>
</div>
<div class="mini-top">
<h4>Highest shares</h4>
<div id="{uid}-table"><ol class="top-list">{top5}</ol></div>
<p class="map-legend-note">Fixed colour thresholds, the same for
every dataset and measure, so shades are comparable between
selections. Class counts (n) show how many of the 14 units fall in
each class.</p>
<noscript><style>.map-controls{{display:none}}</style><p class="map-note">Interactive controls need JavaScript; the map and list show the default view for this group.</p></noscript>
<p class="visually-hidden" role="status" id="{uid}-status"></p>
<ul class="map-legend" id="{uid}-legend" aria-label="Map legend, value classes">
{''.join(legend_items)}
<li class="legend-aral"><span class="swatch aral-water-swatch"></span>Aral Sea water</li>
<li class="legend-aral"><span class="swatch aral-bed-swatch"></span>Exposed Aral bed</li>
</ul>
</div>
</div>
<p class="source">Boundaries: candidate research boundaries, not official administrative boundaries.</p>
<div id="{uid}-source">{source_line(default_key)}</div>
</figure>
<p class="national-marker"><span>National benchmark:</span>
{share(ds["national"][gid]["share_pct"])}%
<span>of the national population in this dataset — compare each
region's share with that marker.</span></p>
{csv_link(f"charts/community-{SLUG[gid]}.csv", 2)}
<script type="application/json" id="{uid}-data">{json.dumps(data, separators=(",", ":"), ensure_ascii=False)}</script>
</section>"""

# ---------------------------------------------------------- historical ----
def hist_source_line(census=None, depth=1):
    """Short in-place label only (dataset, denominator, reference
    date, territory). Full citation, attribution and permission
    status live once in About (#sources / #demoscope-reference);
    Sobir instruction 2026-12-26: do not repeat reference blocks
    under every figure."""
    if census is not None:
        return (f'<p class="source"><span>Source: Demoscope '
                f'Weekly, {census["year"]} census (derived)</span> · '
                f'<span>{LOCALE["denominator"]}</span>: '
                f'<span>{fmt(census["denominator"])}</span> · '
                f'<span>{esc(census["reference_date"])}</span> · '
                f'<span>{esc(census["territory"])}</span> · '
                f'<a href="__ABOUT_SOURCES__">About</a></p>')
    return ('<p class="source"><span>Source: Demoscope Weekly, '
            'censuses 1926–1989 (derived); denominators and '
            'reference dates per census in the tables below</span> · '
            '<a href="__ABOUT_SOURCES__">About</a></p>')

def hist_about_href(depth):
    return "../" * depth + "about/#demoscope-reference"


def hist_profile_rows(gid):
    """[(census, row_or_None)] for a community profile, exact
    original-label matching only (see extract_historical.py)."""
    labels = HIST["profile_labels"].get(gid, [])
    out = []
    for census in HIST_CENSUSES:
        match = None
        for row in census["rows"]:
            if row["original_label"].lower() in labels:
                match = row
                break
        out.append((census, match))
    return out


def hist_series_value(gid, year):
    for census, row in hist_profile_rows(gid):
        if census["year"] == year:
            return row
    return None


def historical_chart():
    """Small multiples: share (%) of the seven groups named in 2026,
    census points 1926-1989 + 2026, with the 2021 administrative
    estimate as a separate unconnected marker. Dashed connectors
    join census points only; nothing is interpolated and no values
    exist between censuses. Each panel has its own labelled scale.
    No colour is assigned to any group (single blue, marker shape
    encodes dataset type)."""
    years = [c["year"] for c in HIST_CENSUSES] + [2026]
    panels = []
    pw, ph, pad_l, pad_b, pad_t = 340, 190, 44, 34, 30
    for gid in NAMED_2026:
        pts = []
        for census, row in hist_profile_rows(gid):
            if row:
                pts.append((census["year"], row["share_pct"]))
        pts.append((2026, NSC["national"][gid]["share_pct"]))
        est = EGOV["national"][gid]["share_pct"]
        ymax = max([v for _, v in pts] + [est]) * 1.15
        def xy(year, val):
            x = pad_l + (pw - pad_l - 12) * (year - 1926) / (2026 - 1926)
            y = pad_t + (ph - pad_t - pad_b) * (1 - val / ymax)
            return x, y
        el = [f'<line class="hist-guide" x1="{xy(2026, 0)[0]:.1f}" '
              f'y1="{pad_t - 6}" x2="{xy(2026, 0)[0]:.1f}" '
              f'y2="{ph - pad_b}" stroke="#b45309" stroke-width="1.6" '
              f'stroke-dasharray="3 3"></line>',
              f'<text x="{pad_l}" y="16" font-size="14" '
              f'font-weight="bold" fill="currentColor">'
              f'{esc(LABEL[gid])}</text>',
              f'<text x="{pw - 12}" y="16" text-anchor="end" '
              f'font-size="11" fill="currentColor">max '
              f'{share(ymax / 1.15)}%</text>']
        # y-axis ticks (0, half, max) + gridlines; per-panel scale
        for frac in (0, 0.5, 1.0):
            val = ymax / 1.15 * frac
            _, gy = xy(1926, val)
            el.append(f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{pw - 12}" '
                      f'y2="{gy:.1f}" stroke="currentColor" '
                      f'stroke-width="0.5" opacity="0.35"></line>'
                      f'<text x="{pad_l - 4}" y="{gy + 3:.1f}" '
                      f'text-anchor="end" font-size="9.5" '
                      f'fill="currentColor">{share(val)}</text>')
        # axis + year ticks
        el.append(f'<line x1="{pad_l}" y1="{ph - pad_b}" x2="{pw - 12}" '
                  f'y2="{ph - pad_b}" stroke="currentColor" '
                  f'stroke-width="1"></line>')
        for year in years + [2021]:
            x, _ = xy(year, 0)
            anchor = "end" if year in (2021, 2026) else "middle"
            dx = -3 if year == 2021 else 0
            el.append(f'<text x="{x + dx:.0f}" y="{ph - pad_b + 15}" '
                      f'text-anchor="{anchor}" font-size="10" '
                      f'fill="currentColor">{year}</text>')
        # dashed census connectors; 1989->2026 segment lighter (gap)
        for (y1, v1), (y2, v2) in zip(pts, pts[1:]):
            x1, yy1 = xy(y1, v1); x2, yy2 = xy(y2, v2)
            dash = "2 4" if y1 == 1989 else "5 3"
            el.append(f'<line x1="{x1:.1f}" y1="{yy1:.1f}" x2="{x2:.1f}" '
                      f'y2="{yy2:.1f}" stroke="#2171b5" '
                      f'stroke-width="1.6" stroke-dasharray="{dash}">'
                      f'</line>')
        for year, val in pts:
            x, y = xy(year, val)
            el.append(f'<circle class="hist-point" data-year="{year}" '
                      f'data-cx="{x:.1f}" cx="{x:.1f}" cy="{y:.1f}" '
                      f'r="3.6" fill="#08306b"></circle>')
            anchor = "end" if year == 2026 else "middle"
            el.append(f'<text x="{x:.1f}" y="{y - 7:.1f}" '
                      f'text-anchor="{anchor}" font-size="10.5" '
                      f'fill="currentColor">{share(val)}</text>')
        x, y = xy(2021, est)
        el.append(f'<rect class="hist-point hist-point-est" '
                  f'data-year="2021" data-cx="{x:.1f}" x="{x - 4:.1f}" '
                  f'y="{y - 4:.1f}" width="8" height="8" fill="#ffffff" '
                  f'stroke="#08306b" stroke-width="1.8"></rect>')
        el.append(f'<text x="{x - 6:.1f}" y="{y + 4:.1f}" '
                  f'text-anchor="end" font-size="10.5" '
                  f'font-style="italic" fill="currentColor">'
                  f'{share(est)}</text>')
        panels.append(f'<svg viewBox="0 0 {pw} {ph}" role="img" '
                      f'focusable="false" aria-label="{esc(LABEL[gid])} '
                      f'share of population at each census 1926 to '
                      f'2026, with the 2021 administrative estimate '
                      f'as a separate marker. Exact values are in '
                      f'the data table below.">'
                      + "".join(el) + "</svg>")
    grid = "".join(f'<div class="hist-panel">{p}</div>' for p in panels)
    return ('<div class="hist-grid">' + grid + "</div>"
            '<p class="source">● census point (1926–1989 historical '
            'censuses; 2026 census final results). □ 2021 '
            'administrative estimate — not a census, shown '
            'unconnected. Dashed lines join census points only to '
            'guide the eye: no values exist between censuses and '
            'nothing is interpolated. The 1989→2026 segment spans a '
            '37-year census gap. 1926 territory includes the Tajik '
            'ASSR and excludes Karakalpakstan; the 1926 Kazakh '
            'point is the category published as «Казаки» (period '
            'label for Kazakhs in this table; original label '
            'preserved in the tables). Each panel has its own '
            'scale (y-axis ticks at 0, half and maximum in each panel), so slopes are not comparable between panels.</p>')


# ------------------------------------------------------- source lines ----
SOURCE_SHORT = {"nsc2026": "NSC Census 2026 (final)",
                "egov2021": "data.egov.uz 2021 administrative estimate "
                            "(not a census)"}


def source_line(key, denominator=None):
    """One compact line per visual: source, denominator, reference
    date, link to the full references in About (#sources). Not the
    old citation blocks (Sobir, 2026-12-26). __ABOUT_SOURCES__ is
    resolved to a depth-correct relative href in write()."""
    ds = DS[key]
    denom = denominator if denominator is not None else ds["denominator"]
    return (f'<p class="source"><span>Source: '
            f'{esc(SOURCE_SHORT[key])}</span> · '
            f'<span>{LOCALE["denominator"]}</span>: '
            f'<span>{fmt(denom)}</span> · '
            f'<span>{esc(ds["reference_date"])}</span> · '
            f'<a href="__ABOUT_SOURCES__">About</a></p>')


def csv_link(rel, depth):
    """Per-chart CSV download link (one short line)."""
    return (f'<p class="csv-download"><a href="{"../" * depth}'
            f'downloads/{rel}" download>Download this data (CSV)</a></p>')

def both_source_lines():
    return source_line("egov2021") + source_line("nsc2026")


def table(caption, headers, rows, numeric_cols=(), row_attrs=None):
    th = "".join(
        f'<th scope="col"{" class=num" if i in numeric_cols else ""}>'
        f'{esc(h)}</th>' for i, h in enumerate(headers))
    body = []
    for ri, row in enumerate(rows):
        cells = []
        for i, cell in enumerate(row):
            cls = ' class="num"' if i in numeric_cols else ""
            if i == 0:
                cells.append(f'<th scope="row">{cell}</th>')
            else:
                cells.append(f'<td{cls}>{cell}</td>')
        attr = f" {row_attrs[ri]}" if row_attrs else ""
        body.append(f"<tr{attr}>" + "".join(cells) + "</tr>")
    return (f'<div class="table-scroll" tabindex="0" role="region" '
            f'aria-label="Scrollable table: {esc(caption)}">'
            f'<table><caption>{esc(caption)}</caption><thead><tr>{th}'
            f'</tr></thead><tbody>' + "".join(body)
            + "</tbody></table></div>")


def historical_notice(depth=1):
    """What remains held: regional historical tables. National
    historical tables and the 1939 district/city table (table
    only) are published."""
    return """<div class="notice" id="historical-coverage">
<strong>Historical national tables and the 1939 district/city
table published; regional historical tables held.</strong> National
ethnic-composition tables for the 1926, 1939, 1959, 1970, 1979 and
1989 censuses are published on the <a href="{trends}">Trends</a>
page and in the community profiles, and the 1939 district/city
table (141 districts and cities) is published table-only on the
<a href="{districts}">1939 districts</a> page, both derived from
the Demoscope Weekly historical census archive with full
attribution (see <a href="{about}">About</a> for the reference and
permission status). Regional (oblast) historical tables were not
openly available in that archive for 1959–1989 and are not
published here. Historical counts are never drawn on modern
boundaries and district counts are never inferred from regional or
national shares.
</div>""".replace("{trends}", "../" * depth + "trends/").replace(
        "{districts}", "../" * depth + "districts-1939/").replace(
        "{about}", "../" * depth + "about/#demoscope-reference")


def district_notice(depth=1):
    return """<div class="notice" id="district-coverage">
<strong>District data: 1939 published as a table; modern district
data pending release.</strong>
The 1939 census district/city table (141 whole districts and
cities in the six 1939 oblasts) is published on the
<a href="{districts}">1939 districts</a> page after disclosure and
data-quality review — table only, because 1939 boundary geometry
is not yet verified and historical counts are never drawn on
modern boundaries. The 2021 estimate and the 2026 census final
tables used on this site stop at the 14 territorial units;
district-level 2026 results have not been released in the sources
used (<strong>2021 administrative estimate (not a census)</strong>).
Pre-census district-level ethnic data from current statistical
accounting are not openly available (author correspondence, 2026).
District counts are never inferred from regional shares, and
there are no mahalla-level ethnicity maps.
</div>""".replace("{districts}",
                   "../" * depth + "districts-1939/")


def coverage_table():
    rows = [
        ["1926–1989 censuses (historical series)",
         "Published here (national tables as ingested, with stated exclusions, "
         "with Demoscope Weekly attribution)",
         "Not published here — no open regional historical table "
         "acquired for 1959–1989",
         "1939 district/city table published here, table only "
         "(141 districts and cities; other years not acquired)",
         "Not mapped: no verified historical boundary geometry; "
         "historical counts are not drawn on modern boundaries"],
        ["2021 administrative estimate (data.egov.uz 2-001-1779)",
         "Published here (21 named groups + other)",
         "Published here (14 territorial units)",
         "Not in the source file",
         "Regional map on the home and atlas pages (candidate "
         "research boundaries)"],
        ["2026 census, final results (NSC tables 2.1/2.3/2.4/2.10)",
         "Published here (7 named groups + other)",
         "Published here (14 territorial units)",
         "Not released in the sources used — pending release",
         "Regional map on the home and atlas pages (candidate "
         "research boundaries)"],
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
       ("nav_trends", "trends/"),
       ("nav_districts1939", "districts-1939/"),
       ("nav_languages", "languages/"),
       ("nav_research", "research/"), ("nav_about", "about/")]


def page(depth, current, title, description, body, extra_js=None):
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
    js_files = (["search.js"] + ([extra_js] if isinstance(extra_js, str)
                else list(extra_js or [])))
    js_tags = "".join(f'<script src="{p}assets/js/{j}" defer></script>'
                      for j in js_files)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — {esc(LOCALE['site_title'])}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="__CANONICAL__">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)} — {esc(LOCALE['site_title'])}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="__CANONICAL__">
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{p}assets/css/site.css">
</head>
<body>
<a class="skip" href="#main">{esc(LOCALE['skip_to_content'])}</a>
<header class="site"><div class="wrap">
  <div class="masthead">
    <div class="masthead-text">
      <a class="title" href="{p}./">{esc(LOCALE['site_title'])}</a>
      <span class="subtitle">{esc(LOCALE['site_subtitle'])}</span>
    </div>
    <div class="site-search" data-site-search>
      <label class="visually-hidden" for="site-search-input">Search the atlas</label>
      <input id="site-search-input" type="search" autocomplete="off"
       placeholder="Search regions, groups, districts, years"
       role="combobox" aria-expanded="false" aria-controls="site-search-results"
       aria-autocomplete="list">
      <div class="search-results" id="site-search-results" role="listbox"
       aria-label="Search results" hidden></div>
      <noscript><p class="search-noscript">Search needs JavaScript; use the navigation below.</p></noscript>
    </div>
  </div>
  <p class="independent">{esc(LOCALE['independent_notice'])}</p>
  <nav class="main" aria-label="{esc(LOCALE['nav_label'])}"><ul>{nav}</ul></nav>
  <p class="lang">{esc(LOCALE['language_label'])}: {langs}</p>
</div></header>
<main id="main" tabindex="-1"><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
<p>{esc(LOCALE['independent_notice'])}</p>
<p>{esc(LOCALE['footer_note'])}</p>
<p><a href="{p}about/#sources">Sources &amp; licences — About</a></p>
</div></footer>
<script src="{p}assets/js/site.js" defer></script>{js_tags}
</body>
</html>
"""


SITE_URL = "https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/"


def write(rel, content):
    depth = rel.count("/")
    content = content.replace("__ABOUT_SOURCES__",
                              "../" * depth + "about/#sources")
    if "__CANONICAL__" in content:
        url = SITE_URL + rel.replace("index.html", "")
        content = content.replace("__CANONICAL__", url)
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return rel


def cite_block(title):
    """Per-page citation blocks removed (Sobir, 2026-12-26):
    citation guidance lives once in About (#sources)."""
    return ""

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
            f'{csv_link("charts/home-composition-2026.csv", 0)}'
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
<p class="lede">Who lives where, 1926–2026 — explore the map, or
search above for a region, group, district or census year.</p>
<h2>One homeland, many peoples</h2>
<p class="lede">Some countries are built by one people. Uzbekistan was built by many — more than 130 nationalities (official figure) sharing one homeland at the heart of the Silk Road. This atlas invites you to meet them, through a century of censuses from 1926 to 2026.</p>
<p class="lede"><a href="about/#introduction">Read the introduction</a></p>
{territorial_map("home-map", 0)}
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
<p>This site publishes four dataset families: the 2026 census final
ethnic tables (seven named groups + other, national and regional),
the 2021 administrative estimate (21 named groups + other, national
and regional), and derived national tables for the historical
censuses of 1926, 1939, 1959, 1970, 1979 and 1989 and the 1939
district/city table. Sources and licences: see
<a href="about/#sources">About</a>.
Sections without publishable data are not filled with placeholders:
regional historical tables are held and modern district data wait
for release; the <a href="atlas/">atlas map</a> shows the
two published regional datasets on candidate research boundaries.
Each such section states its coverage instead of showing an empty
dashboard.</p>
{coverage_table()}
{historical_notice(0)}
{district_notice(0)}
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
  <p>Historical censuses 1926–1989, the 2021 administrative
  estimate and the 2026 census, group by group — with territory,
  classification and truncation breaks stated.</p></div>
  <div class="card"><h3><a href="districts-1939/">1939 districts</a></h3>
  <p>Ethnic composition of 141 districts and cities in the 1939
  census, by 1939 oblast — table only, no modern-boundary map.</p></div>
  <div class="card"><h3><a href="research/">Research and data</a></h3>
  <p>Sources, licences, methodology, coverage, downloads of the
  published aggregates shown here, and how to cite them.</p></div>
</div>
{cite_block('Ethnic composition of Uzbekistan')}"""
    return write("index.html", page(0, "", "Home",
                 "Historical Ethnodemographic Atlas of Uzbekistan: "
                 "historical censuses 1926-1989, 2026 census final "
                 "ethnic composition and the 2021 administrative "
                 "estimate, with licences and coverage.",
                 body, extra_js="map.js"))


def atlas():
    body = f"""
<h1>Atlas — coverage and method</h1>
<p class="lede">What is mapped, what is not, and why. For exploring,
start from the <a href="../">home map</a>; this page states the
coverage and method behind it.</p>
<h2>Data coverage</h2>
{coverage_table()}
{historical_notice()}
{district_notice()}
<h2>The territorial map</h2>
<p>The two published regional datasets on candidate research
boundaries. Historical national tables are on the
<a href="../trends/">Trends</a> page and the 1939 district/city
table on the <a href="../districts-1939/">1939 districts</a> page;
neither is mapped — 1939 boundary geometry is not yet verified
and historical counts are never drawn on modern boundaries.</p>
{territorial_map("atlas-map", 1)}
<p>Full composition of each unit in both datasets is on its
<a href="../regions/">regional profile</a>. The 2021 administrative
estimate is not a census; switching between the two datasets on the
map is not a measured change over time.</p>
{cite_block('Atlas — territorial map')}"""
    return write("atlas/index.html", page(1, "atlas/", "Atlas",
                 "Interactive territorial map of ethnic composition "
                 "by the 14 territorial units: 2026 census final "
                 "results and the 2021 administrative estimate.",
                 body, extra_js="map.js"))


def historical_profile_section(gid, label):
    """Historical national series for one community profile:
    exact original-label matching; a census with no matching
    category reads 'not separately published', never zero."""
    if gid == "eth_other":
        return """<h2>Historical censuses, 1926–1989 (national)</h2>
<p>No historical series is shown for “other ethnic groups”: it is a
residual whose definition changes with every classification (173
published categories in 1926, eight in 2026), so its values are not
one series. The full published category list for each historical
census is on the <a href="../../trends/">Trends</a> page.</p>
""" + hist_source_line(depth=2)
    if gid == "eth_lyuli":
        note = ("<p>Historical census tables do not publish Lyuli as "
                "a separate category under that label; the category "
                "«цыгане» in those tables is not equated with Lyuli "
                "here, so no historical series is shown rather than "
                "a relabelled one. The published category list "
                "for each census is on the "
                '<a href="../../trends/">Trends</a> page.</p>')
        return ("<h2>Historical censuses, 1926–1989 (national)</h2>"
                + note + hist_source_line(depth=2))
    rows = []
    for census, row in hist_profile_rows(gid):
        if row:
            rows.append([f"{census['year']} census",
                         f'<span lang="ru">{esc(row["original_label"])}'
                         f'</span>',
                         fmt(row["count"]), share(row["share_pct"]),
                         fmt(census["denominator"]),
                         esc(census["reference_date"])])
        else:
            rows.append([f"{census['year']} census", NSP, NSP, NSP,
                         fmt(census["denominator"]),
                         esc(census["reference_date"])])
    tbl = table(f"{label}: historical national count and share, "
                "censuses 1926-1989, original published label "
                "preserved; territory and classification differ "
                "between censuses (see notes)",
                ["Census", "Original published label",
                 "Count (persons)", LOCALE["share_pct"],
                 LOCALE["denominator"], LOCALE["reference_date"]],
                rows, numeric_cols=(2, 3, 4))
    notes = []
    if gid == "eth_kazakh":
        notes.append("1926: the category is published as «Казаки», "
                     "the period label for Kazakhs in this table "
                     "(no separate «казахи» row exists in 1926); "
                     "the original label is preserved above and the "
                     "count is not merged with any other category.")
    if gid == "eth_tatar":
        notes.append("1959: published only as the aggregate "
                     "«татары и татары крымские» (Tatars and "
                     "Crimean Tatars combined); shown as published, "
                     "never split. Other censuses list Crimean "
                     "Tatars separately in the full table.")
    if gid == "eth_jewish":
        notes.append("Definition break: the 1959 figure (94,344) is "
                     "an aggregate that includes Central Asian and "
                     "other Jewish subcategories, while 1970 and "
                     "later «евреи» rows exclude the subcategories "
                     "listed separately in the full table. The 1959 "
                     "value is therefore not on the same definition "
                     "as 1970–1989 and the series must not be read "
                     "as a continuous decline. Subcategories are "
                     "never added into the «евреи» row here.")
    if gid == "eth_estonian":
        notes.append("1926: published as «Эсты» (216 persons), the "
                     "period label; the original label is preserved "
                     "above.")
    if gid == "eth_azerbaijani":
        notes.append("1926: no «азербайджанцы» category is "
                     "published in the Uzbek SSR table (the 1926 "
                     "category «тюрки» is not equated with "
                     "Azerbaijanis here).")
    notes.append("1926 territory includes the Tajik ASSR and "
                 "excludes Karakalpakstan; denominators are the "
                 "published ethnic-table totals (1970/1989 differ "
                 "from present-population totals in other tables). "
                 "A missing row means not separately published in "
                 "that census table, never zero.")
    return ("<h2>Historical censuses, 1926–1989 (national)</h2>"
            + tbl + hist_source_line(depth=2)
            + "".join(f"<p>{esc(n)}</p>" for n in notes))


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
                      share(EGOV["national"][gid]["share_pct"]),
                      fmt(nv["count"]) if nv else NSP,
                      share(nv["share_pct"]) if nv else NSP,
                      share(NSC["national"][gid]["share_pct"])
                      if gid in NSC["national"] else NSP])
    rtbl = table(f"{label}: count and share of population by "
                 "territorial unit, 2021 administrative estimate and "
                 "2026 census (final results), ranked by "
                 + ("the 2026 share" if n else "the 2021 share"),
                 [LOCALE["geography"], "2021 estimate count",
                  "2021 estimate (%)", "National share 2021 (%)",
                  "2026 census count", "2026 census (%)",
                  "National share 2026 (%)"], rrows,
                 numeric_cols=(1, 2, 3, 4, 5, 6))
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
{esc(LOCALE['missing_not_zero'])} The historical census series for
this group (1926–1989, national tables) is shown below with its
original published labels.</div>
{other_note}
<div class="headline">{''.join(stats)}</div>
<h2>National count and share</h2>
<figure class="chart"><figcaption>{esc(label)} share of the national
population: 2021 administrative estimate and 2026 census (final
results)</figcaption>{chart}{both_source_lines()}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{tbl}{both_source_lines()}
{historical_profile_section(gid, label)}
<h2>Regional distribution</h2>
{mini_map(group)}
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{rtbl}{both_source_lines()}
{extra}
<p><a href="../">All ethnic communities</a></p>
{cite_block(label)}"""
    return write(f"communities/{SLUG[gid]}/index.html",
                 page(2, "communities/", label,
                      f"{label} in Uzbekistan: 2021 administrative "
                      "estimate and 2026 census final counts, shares "
                      "and regional distribution.", body,
                      extra_js="map.js"))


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
census final tables (seven named groups + other), each with its
historical national series from the 1926–1989 censuses where the
category was published. A group missing from a table is shown as
“not separately published”, never as zero.</p>
<h2>All community profiles</h2>
<noscript><style>.filter{{display:none}}</style></noscript><div class="filter"><label for="filter">Filter communities</label>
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
    comp_rows = []
    for g in GROUPS:
        gid = g["id"]
        e, n = ev["groups"][gid], nv["groups"].get(gid)
        en, nn = EGOV["national"][gid], NSC["national"].get(gid)
        def diff(a, b):
            return f"{a - b:+.2f}"
        comp_rows.append([
            f'<a href="../../communities/{SLUG[gid]}/">'
            f'{esc(g["label"])}</a>',
            share(n["share_pct"]) if n else NSP,
            share(nn["share_pct"]) if nn else NSP,
            diff(n["share_pct"], nn["share_pct"]) if n and nn else NSP,
            share(e["share_pct"]), share(en["share_pct"]),
            diff(e["share_pct"], en["share_pct"])])
    comp_tbl = table(
        f"{region} compared with Uzbekistan: group share of the "
        "population (%) in the region, nationally, and the "
        "difference in percentage points, 2026 census and 2021 "
        "estimate shown separately",
        [LOCALE["group"], "Region 2026 (%)", "Uzbekistan 2026 (%)",
         "Difference 2026 (pp)", "Region 2021 (%)",
         "Uzbekistan 2021 (%)", "Difference 2021 (pp)"],
        comp_rows, numeric_cols=(1, 2, 3, 4, 5, 6))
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
composition of this unit is not published here (no open regional
historical table acquired; national historical tables are on the
<a href="../../trends/">Trends</a> page and the 1939 district/city
table, on 1939 boundaries that do not correspond to this unit, is
on the <a href="../../districts-1939/">1939 districts</a>
page).</div>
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
{csv_link(f"charts/region-{slug(region)}.csv", 2)}
<h2>Compared with Uzbekistan</h2>
<p>Each group's share in this region against its national share,
within the same dataset only. The 2026 census and the 2021
estimate are different measurements; their columns are not a
change over time.</p>
{comp_tbl}
{source_line("nsc2026", nv["denominator"])}
{source_line("egov2021", ev["denominator"])}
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
    opts_a = "".join(
        f'<option value="{esc(r)}"'
        f'{" selected" if i == 0 else ""}>{esc(r)}</option>'
        for i, r in enumerate(REGIONS))
    opts_b = "".join(
        f'<option value="{esc(r)}"'
        f'{" selected" if i == 13 else ""}>{esc(r)}</option>'
        for i, r in enumerate(REGIONS))
    def compare_rows(a, b, key):
        ds = DS[key]
        rows = []
        for g in GROUPS:
            gid = g["id"]
            va = ds["regional"][a]["groups"].get(gid)
            vb = ds["regional"][b]["groups"].get(gid)
            rows.append([
                esc(g["label"]),
                share(va["share_pct"]) if va else NSP,
                share(vb["share_pct"]) if vb else NSP,
                f"{va['share_pct'] - vb['share_pct']:+.2f}"
                if va and vb else NSP,
                fmt(va["count"]) if va else NSP,
                fmt(vb["count"]) if vb else NSP])
        return rows
    a0, b0 = REGIONS[0], REGIONS[13]
    comp_tbl = table(
        f"{a0} compared with {b0}, 2026 census (final results): "
        "share of each region's population (%), difference in "
        "percentage points, and counts",
        [LOCALE["group"], f"{a0} (%)", f"{b0} (%)",
         "Difference (pp)", f"{a0} count", f"{b0} count"],
        compare_rows(a0, b0, "nsc2026"),
        numeric_cols=(1, 2, 3, 4, 5))
    compare_block = f"""
<h2>Compare two regions</h2>
<p>Side-by-side composition within one dataset at a time. The
2026 census and the 2021 administrative estimate are different
measurements and are never compared with each other as change.</p>
<div class="map-controls compare-controls">
  <div><label for="compare-a">First region</label>
  <select id="compare-a">{opts_a}</select></div>
  <div><label for="compare-b">Second region</label>
  <select id="compare-b">{opts_b}</select></div>
  <div><label for="compare-dataset">Dataset</label>
  <select id="compare-dataset">
    <option value="nsc2026" selected>2026 census (final results)</option>
    <option value="egov2021">2021 administrative estimate (not a census)</option>
  </select></div>
</div>
<noscript><style>.compare-controls{{display:none}}</style><p class="map-note">Interactive comparison needs JavaScript; the table below compares the default pair in the 2026 census.</p></noscript>
<div id="compare-table">{comp_tbl}</div>
<div id="compare-source">{source_line("nsc2026")}</div>
<script type="application/json" id="compare-data">{map_data_json()}</script>
"""
    body = f"""
<h1>Regions</h1>
<p class="lede">The 14 territorial units published in both the 2021
administrative estimate and the 2026 census final tables, each
profiled side by side.</p>
<h2>All regional profiles</h2>
<noscript><style>.filter{{display:none}}</style></noscript><div class="filter"><label for="filter">Filter regions</label>
<input id="filter" type="search" data-filter-input
 aria-describedby="filter-status"
 placeholder="Type a region name" autocomplete="off">
<p id="filter-status" data-filter-status aria-live="polite"></p></div>
<div class="cards" data-filter-list>{''.join(cards)}</div>
{compare_block}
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
                      "territorial units.", body,
                 extra_js="compare.js"))



def districts_1939():
    """1939 district/city table (141 leaf units), published after
    the disclosure review of 26 December 2026. Table only: no
    verified 1939 boundary geometry, never drawn on modern
    boundaries. Oblast-selected nationalities + residual; a group
    not distributed in an oblast is inside its residual, never
    zero; counts of 1-4 flagged with a dagger, never altered."""
    summary_rows = []
    for o in DIST["oblasts"]:
        summary_rows.append([
            f"{esc(o['label_en'])} ({esc(o['label_ru'])})",
            str(len(o["units"])), fmt(o["total"]),
            esc(", ".join(g["label_en"] for g in o["groups"]))])
    summary = table(
        "1939 oblasts: leaf units, totals and distributed "
        "nationalities",
        ["Oblast (1939)", "Districts and cities", "Total",
         "Distributed nationalities"],
        summary_rows, numeric_cols=(1, 2))
    options = ['<option value="">All oblasts</option>'] + [
        f'<option value="{esc(o["slug"])}">'
        f'{esc(o["label_en"])}</option>' for o in DIST["oblasts"]]
    sections = []
    for o in DIST["oblasts"]:
        headers = ["District or city (original label)", "Type",
                   "Total"] + [g["label_en"] for g in o["groups"]]
        rows, attrs = [], []
        for u in o["units"]:
            cells = [esc(u["name_ru"]),
                     "City" if u["level"] == "city" else "District",
                     fmt(u["total"])]
            for c in u["cells"]:
                flag = "†" if c["flag_small_count"] else ""
                cells.append(f"{fmt(c['count'])}{flag} "
                             f"({share(c['share_pct'])}%)")
            rows.append(cells)
            attrs.append(
                f'data-search="{esc(u["name_ru"])} '
                f'{esc(u["name_translit"])} '
                f'{esc(o["label_ru"])} {esc(o["label_en"])}"')
        subtotal = [f"<strong>{esc(o['label_en'])} total</strong>",
                    "", f"<strong>{fmt(o['total'])}</strong>"] + [
            f"<strong>{fmt(g['count'])} "
            f"({share(g['share_pct'])}%)</strong>"
            for g in o["groups"]]
        rows.append(subtotal)
        attrs.append('class="subtotal"')
        tbl = table(
            f"Ethnic composition of districts and cities, "
            f"{o['label_en']} ({o['label_ru']}), 1939 census: "
            f"count (share of the district or city total, %)",
            headers, rows,
            numeric_cols=tuple(range(2, len(headers))),
            row_attrs=attrs)
        sections.append(
            f'<section data-oblast-section="{esc(o["slug"])}">'
            f"<h2>{esc(o['label_en'])} ({esc(o['label_ru'])})</h2>"
            f"{tbl}</section>")
    body = f"""
<h1>Districts and cities, 1939 census</h1>
<p class="lede">Ethnic composition of the 141 whole districts and
cities of the Uzbek SSR in the 1939 census — 116 districts and 25
cities in the six 1939 oblasts, republic total
{fmt(DIST['denominator'])}. This is a historical section: the
table is on 1939 territories and is not comparable
district-by-district with modern districts. Table only: 1939
boundary geometry is not yet verified, so nothing here is drawn
on modern boundaries.</p>
<div class="notice"><strong>Read the labels first.</strong> Each
oblast distributed only a few nationalities (see the summary
table); everyone else is in that oblast's residual, “Other (partial
distribution)”, whose composition therefore differs between
oblasts. A group not distributed in an oblast is inside its
residual — not zero, and never shown as 0. A reported 0 is shown as
0. Counts of 1–4 are flagged †: tiny figures from an 87-year-old
census, published as printed after disclosure review, never
altered. District and city names are the original Russian labels;
1939 districts do not correspond to modern districts.</div>
<h2>1939 oblasts</h2>
{summary}
<p class="source"><span>Source: Demoscope Weekly, 1939 census district/city table (derived)</span> · <span>Denominator</span>: <span>{fmt(DIST['denominator'])}</span> · <span>{esc(DIST['reference_date'])}</span> · <span>{esc(DIST['territory'])}</span> · <a href="__ABOUT_SOURCES__">About</a></p>
<h2>District and city tables</h2>
<noscript><style>.filter{{display:none}}</style><p class="map-note">Filtering and search need JavaScript; all district tables are shown below.</p></noscript>
<div class="filter">
<label for="district-oblast">Oblast (1939)</label>
<select id="district-oblast" data-district-oblast>
{''.join(options)}
</select>
<label for="district-search">Search districts and cities</label>
<input id="district-search" type="search" data-district-search
 aria-describedby="district-status"
 placeholder="District or city name" autocomplete="off">
<p id="district-status" data-district-status aria-live="polite"></p>
</div>
{''.join(sections)}
<p>Republic total (six oblasts): <strong>{fmt(DIST['denominator'])}
</strong>, matching the published 1939 national table. District
and city rows sum exactly to each oblast subtotal, and the oblast
subtotals sum exactly to the republic total.</p>
<h2>Methodology and disclosure note</h2>
<ul class="tight">
<li>Leaf units only: whole districts and whole cities. The 210
subunits in the source workbook (district centres, other villages,
intra-city districts) are not published.</li>
<li>Only the nationalities distributed for each oblast, plus the
residual, are shown. Extra named cells in the workbook that
overlap the residual are not published, because adding them would
double count.</li>
<li>Shares are recomputed on each district, city or oblast total.
Counts are reproduced as published; original Russian labels are
preserved.</li>
<li>Disclosure review (26 December 2026): district aggregates
from a census taken 87 years ago, smallest unit 8,470 people,
ethnicity the only attribute — no individual or household can be
identified. Counts of 1–4 (64 cells) are flagged †, not
suppressed: suppression would be exactly derivable from the
totals and residual, and the source table is already public.
Reported zeros: 22 cells, shown as 0.</li>
<li>Disclosure reasoning, including its limits: holding the 210
subunits is a clarity choice, not disclosure control — they remain
in the public source workbook. Republishing in searchable form
does amplify access to the smallest cells, and the † flag draws
the eye to them; both were weighed against the age of the census
and the absence of any other attribute. Sensitivity is not uniform:
for example the Korean cells date from two years after the 1937
deportation of Koreans to Central Asia, and small counts there
record a recently displaced population. The full review, with
these holes stated, is in the repository
(reports/district_1939_disclosure_review.md).</li>
<li>No map: 1939 boundary geometry is not yet verified in this
project, and historical counts are never drawn on modern
boundaries. No district-to-modern-district equivalence is
asserted.</li>
</ul>
<p>Downloads: <a href="../downloads/districts_1939.csv">
districts_1939.csv</a> — every published cell with oblast,
district/city, group, count, share, denominator, small-count flag,
source, attribution and licence status;
<a href="../data/districts_1939.json">districts_1939.json</a> —
the same aggregates as consumed by the site build.</p>
{district_notice()}
{cite_block('Districts and cities, 1939 census')}"""
    return write("districts-1939/index.html",
                 page(1, "districts-1939/",
                      "Districts and cities, 1939 census",
                      "Ethnic composition of 141 districts and "
                      "cities of the Uzbek SSR in the 1939 census, "
                      "by 1939 oblast, table only with Demoscope "
                      "Weekly attribution.",
                      body, extra_js="districts.js"))



def census_stepper():
    """Discrete census-year stepper for Trends. Stops are ONLY the
    published datasets (censuses 1926-1989, the 2021 administrative
    estimate as a distinct square stop, 2026 census final). It snaps
    between stops; nothing is interpolated and no values exist
    between censuses. Server-rendered default stop: 2026 census.
    assets/js/trends.js moves the highlight/readout/table row."""
    stops = []
    for census in HIST_CENSUSES:
        warn = census["caveat"]
        if census["year"] == 1926:
            warn = ("Territory includes the Tajik ASSR and excludes "
                    "Karakalpakstan — not modern Uzbekistan; the "
                    "Kazakh figure is the category published as "
                    "«Казаки» (original label preserved). " + warn)
        stops.append({
            "year": census["year"], "kind": "census",
            "label": f"{census['year']} census",
            "reference_date": census["reference_date"],
            "territory": census["territory"],
            "denominator": census["denominator"],
            "warning": warn,
            "groups": {gid: [hist_series_value(gid, census["year"])["count"],
                             round(hist_series_value(gid, census["year"])
                                   ["share_pct"], 4)]
                       if hist_series_value(gid, census["year"]) else None
                       for gid in NAMED_2026}})
    stops.append({
        "year": 2021, "kind": "estimate",
        "label": "2021 administrative estimate — not a census",
        "reference_date": EGOV["reference_date"],
        "territory": "Republic of Uzbekistan (14 territorial units)",
        "denominator": EGOV["denominator"],
        "warning": ("Administrative estimate, not a census (21 named "
                    "groups + other). Shown as a separate square "
                    "stop; it is not part of the census series and "
                    "the difference from any census is not a "
                    "measured rate of change."),
        "groups": {gid: [EGOV["national"][gid]["count"],
                         round(EGOV["national"][gid]["share_pct"], 4)]
                   for gid in NAMED_2026}})
    stops.append({
        "year": 2026, "kind": "census",
        "label": "2026 census (final results)",
        "reference_date": NSC["reference_date"],
        "territory": "Republic of Uzbekistan (14 territorial units)",
        "denominator": NSC["denominator"],
        "warning": ("Seven named groups + other only: Tatars, "
                    "Koreans, Ukrainians and every other group are "
                    "inside “Other ethnic groups” — a publication "
                    "truncation, not a disappearance, and never a "
                    "zero."),
        "groups": {gid: [NSC["national"][gid]["count"],
                         round(NSC["national"][gid]["share_pct"], 4)]
                   for gid in NAMED_2026}})
    data = {"labels": {gid: LABEL[gid] for gid in NAMED_2026},
            "order": NAMED_2026, "stops": stops}
    last = stops[-1]
    ticks = "".join(
        f'<li class="{"is-estimate" if st["kind"] == "estimate" else ""}">'
        f'{"□ " if st["kind"] == "estimate" else "● "}{st["year"]}</li>'
        for st in stops)
    readout_rows = "".join(
        f'<tr><th scope="row">{esc(LABEL[gid])}</th>'
        f'<td class="num">{share(last["groups"][gid][1])}%</td>'
        f'<td class="num">{fmt(last["groups"][gid][0])}</td></tr>'
        for gid in NAMED_2026)
    return f"""
<div class="stepper" id="census-stepper">
<p class="stepper-intro"><strong>Step through the censuses.</strong>
The slider stops only at published datasets — ● census, □ 2021
administrative estimate (not a census). It snaps from stop to stop:
no values exist between censuses and nothing is interpolated.</p>
<noscript><style>.stepper-controls{{display:none}}</style><p class="map-note">The census stepper needs JavaScript; the readout below shows the 2026 census and the full table follows.</p></noscript>
<div class="stepper-controls">
<button type="button" id="stepper-prev">← Previous</button>
<div class="stepper-slider">
<label for="stepper-range">Census year</label>
<input type="range" id="stepper-range" min="0" max="{len(stops) - 1}"
 step="1" value="{len(stops) - 1}"
 aria-valuetext="{esc(last['label'])}">
<ol class="stepper-ticks" aria-hidden="true">{ticks}</ol>
</div>
<button type="button" id="stepper-next" disabled>Next →</button>
<button type="button" id="stepper-play"
 aria-pressed="false">▶ Play</button>
</div>
<p class="visually-hidden" role="status" id="stepper-status"></p>
<div class="stepper-readout" id="stepper-readout">
<h3>{esc(last['label'])}</h3>
<p>Reference date: {esc(last['reference_date'])}. Territory:
{esc(last['territory'])}. Denominator: {fmt(last['denominator'])}
persons.</p>
<p class="stepper-warning">{esc(last['warning'])}</p>
<div class="table-scroll" tabindex="0" role="region"
 aria-label="Scrollable table: seven groups, {esc(last['label'])}">
<table><caption>Seven groups named in the 2026 census,
{esc(last['label'])}</caption>
<thead><tr><th scope="col">Ethnic group</th>
<th scope="col" class="num">Share (%)</th>
<th scope="col" class="num">Count (persons)</th></tr></thead>
<tbody>{readout_rows}</tbody></table></div>
</div>
<script type="application/json" id="stepper-data">{json.dumps(data, separators=(",", ":"), ensure_ascii=False)}</script>
</div>"""

def trends():
    # seven-group long table: historical censuses + 2021 estimate
    # (marked) + 2026 census
    head = ["Census / dataset"] + [LABEL[g] for g in NAMED_2026]
    rows = []
    for census in HIST_CENSUSES:
        cells = [f"{census['year']} census "
                 f"({esc(census['reference_date'])}; denominator "
                 f"{fmt(census['denominator'])})"]
        for gid in NAMED_2026:
            row = hist_series_value(gid, census["year"])
            cells.append(f"{share(row['share_pct'])}% "
                         f"({fmt(row['count'])})" if row else NSP)
        rows.append(cells)
    cells = [f"2021 administrative estimate — not a census "
             f"(denominator {fmt(EGOV['denominator'])})"]
    for gid in NAMED_2026:
        v = EGOV["national"][gid]
        cells.append(f"{share(v['share_pct'])}% ({fmt(v['count'])})")
    rows.append(cells)
    cells = [f"2026 census (final results; denominator "
             f"{fmt(NSC['denominator'])})"]
    for gid in NAMED_2026:
        v = NSC["national"][gid]
        cells.append(f"{share(v['share_pct'])}% ({fmt(v['count'])})")
    rows.append(cells)
    long_tbl = table(
        "Share and count of the seven groups named in the 2026 "
        "census, at each census 1926-1989 and 2026, with the 2021 "
        "administrative estimate marked separately. Territory, "
        "classification and category counts differ between rows; "
        "1926 includes the Tajik ASSR and excludes Karakalpakstan, "
        "and its Kazakh figure is the category published as "
        "«Казаки»",
        head, rows, numeric_cols=tuple(range(1, 8)),
        row_attrs=[f'data-year="{y}"' for y in
                   [c["year"] for c in HIST_CENSUSES] + [2021, 2026]])
    # 2021 vs 2026 comparison table (existing)
    rows2 = []
    for g in GROUPS:
        gid = g["id"]
        e = EGOV["national"][gid]
        n = NSC["national"].get(gid)
        rows2.append([f'<a href="../communities/{SLUG[gid]}/">'
                      f'{esc(g["label"])}</a>',
                      fmt(e["count"]), share(e["share_pct"]),
                      fmt(n["count"]) if n else NSP,
                      share(n["share_pct"]) if n else NSP])
    tbl = table("National ethnic composition: 2021 administrative "
                "estimate (not a census; 21 named groups + other) "
                "against 2026 census final results (seven named "
                "groups + other). No difference column is shown: "
                "the two measurements are not comparable as change",
                [LOCALE["group"], "2021 estimate count",
                 "2021 estimate (%)", "2026 census count",
                 "2026 census (%)"],
                rows2, numeric_cols=(1, 2, 3, 4))
    # fractionalization across all datasets, k stated
    div_rows = []
    for census in HIST_CENSUSES:
        div_rows.append([f"{census['year']} census",
                         str(census["categories"]),
                         f"{census['fractionalization']:.3f}"])
    div_rows.append(["2021 administrative estimate (not a census)",
                     "22",
                     f"{EGOV['diversity']['national_fractionalization']:.3f}"])
    div_rows.append(["2026 census (final results)", "8",
                     f"{NSC['diversity']['national_fractionalization']:.3f}"])
    div_tbl = table("Fractionalization F on as-published categories, "
                    "with the published category count k — F is not "
                    "comparable across rows with different k, and "
                    "the 2026 value is a truncation lower bound "
                    "(seven named groups + other)",
                    ["Dataset", "Published categories (k)",
                     "Fractionalization F"], div_rows,
                    numeric_cols=(1, 2))
    # full per-census tables in details elements
    full = []
    for census in HIST_CENSUSES:
        frows = [[f'<span lang="ru">{esc(r["original_label"])}</span>',
                  fmt(r["count"]), share(r["share_pct"])]
                 for r in census["rows"]]
        ftbl = table(
            f"Ethnic composition, {census['year']} census, national "
            f"table as published ({census['categories']} categories; "
            f"denominator {fmt(census['denominator'])}; reference "
            f"date {census['reference_date']}). "
            f"{census['reconciliation']}",
            ["Original published label", "Count (persons)",
             LOCALE["share_pct"]], frows, numeric_cols=(1, 2))
        full.append(
            f"<details><summary>{census['year']} census — published "
            f"category list ({census['categories']} "
            f"categories, denominator "
            f"{fmt(census['denominator'])})</summary>"
            f"<p><strong>Territory:</strong> "
            f"{esc(census['territory'])} "
            f"<strong>Classification:</strong> "
            f"{esc(census['classification'])} "
            f"<strong>Caveat:</strong> {esc(census['caveat'])}</p>"
            f"{ftbl}{hist_source_line(census)}</details>")
    body = f"""
<h1>Trends and comparison</h1>
<p class="lede">A century of censuses — 1926, 1939, 1959, 1970,
1979, 1989 and 2026 — with the 2021 administrative estimate marked
separately and every territory, classification and truncation break
stated next to the figures.</p>
<div class="warning"><strong>Read the labels first.</strong> The
historical rows are censuses on their own territories and
classifications: 1926 includes the Tajik ASSR and excludes
Karakalpakstan; later Soviet censuses use Uzbek SSR boundaries;
denominators are the published ethnic-table totals (1970 and 1989
differ from present-population totals in other tables — do not
splice). 2021 is an administrative estimate, not a census (21 named
groups + other), and 2026 is the census final result publishing
only seven named groups + other, so Tatars, Koreans, Ukrainians and
every other group sit inside the 2026 residual — a publication
truncation, not a disappearance, and never a zero. Nothing is
interpolated between censuses, and no cause is allocated to any
change on this page. {esc(LOCALE['missing_not_zero'])}</div>
<h2>Seven groups across a century of censuses</h2>
<figure class="chart"><figcaption>Share of population (%) for the
seven groups named in the 2026 census: census points 1926–1989 and
2026 (●), 2021 administrative estimate as a separate unconnected
marker (□). Each panel has its own y-scale with ticks; slopes are not comparable between panels.</figcaption>
{census_stepper()}
{historical_chart()}{hist_source_line()}{source_line("nsc2026")}
{source_line("egov2021")}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{long_tbl}
{hist_source_line()}{both_source_lines()}
<p>Headlines, with their breaks: the Uzbek share was 65.9% in 1926
(incl. Tajik ASSR) and 65.1% in 1939, 62.2% in 1959, 71.4% in 1989
and 89.4% in the 2026 census; the Russian share peaked at 13.5% in
1959 and was 1.6% in 2026. The Tajik share (18.4% in 1926, 5.1% in
1939) and Karakalpak share (0.5% in 1926, 2.9% in 1939) move with
the territory itself and must not be read as population change
alone.</p>
{csv_link("charts/trends-seven-groups.csv", 1)}
<h2>Full historical tables, census by census</h2>
<p>Categories as ingested from the published tables (stated exclusions: 1926 Georgian sub-rows are not double-counted; 1959 is the 88-category aggregate as published), original Russian label preserved,
counts as published, shares recomputed on the published
denominator. Reported zeros are shown as 0. Downloadable derived
CSV: <a href="../downloads/historical_national.csv">historical_national.csv</a>
(see <a href="../research/">Research and data</a> and the full
reference in <a href="../about/#demoscope-reference">About</a>).</p>
{''.join(full)}
<h2>2021 administrative estimate vs 2026 census (final)</h2>
<figure class="chart"><figcaption>National ethnic shares for the
seven groups named in both sources: 2021 administrative estimate
(hatched) and 2026 census final results (solid). “Other ethnic
groups” is excluded from the chart because the residual is defined
differently in the two sources.</figcaption>{trend_chart()}
{both_source_lines()}</figure>
<h3>{esc(LOCALE['data_table_for_chart'])}</h3>{tbl}{both_source_lines()}
<p><strong>Scale of the 2021–2026 coverage break:</strong> the
published denominator rises from 34,558,891 (2021 estimate) to
39,047,321 (2026 census), +13.0% in five years — far above plausible
natural increase alone, which is itself evidence that coverage and
method differ; some units move far more (Tashkent Region +26.5%).
Share differences between the two therefore cannot be read as
demographic change, which is why no difference column is shown.</p>
<h2>Diversity indices, with their caveat</h2>
<p><strong>What F means, in plain terms:</strong> fractionalization
F = 1 − Σs<sub>i</sub><sup>2</sup>, where s<sub>i</sub> is each
published category's share. It is the probability that two people
drawn at random from the published categories belong to different
categories. F = 0 if everyone is in one category; it rises towards
1 as the population spreads across more, more even categories.
Because splitting a category mechanically raises F, values computed
on different category counts (k) are not comparable.</p>
{div_tbl}{hist_source_line()}{both_source_lines()}
<p>Fractionalization F is computed by EthnoAtlas UZ from the
published counts on as-published categories. Category counts range
from 173 (1926) to eight (2026): splitting a residual raises F
mechanically, so the 2026 value is a truncation lower bound and the
fall across the table must not be read as the population becoming
more homogeneous. Diversity indices measure compositional
heterogeneity only — not harmony, conflict or integration.</p>
<h2>What is not here yet</h2>
{historical_notice()}
{district_notice()}
<p>No administrative estimate is ever mixed into a census series on
this site, and no series is interpolated across missing years.</p>
{cite_block('Trends and comparison')}"""
    return write("trends/index.html",
                 page(1, "trends/", "Trends and comparison",
                      "Historical censuses 1926-1989 and 2026, the "
                      "2021 administrative estimate marked "
                      "separately, full published category tables "
                      "with Demoscope Weekly attribution and "
                      "comparability caveats.", body,
                      extra_js="trends.js"))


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
language dimension), and no historical language series is shown
(historical national ethnic tables are on the
<a href="../trends/">Trends</a> page).</div>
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
{csv_link("charts/languages-mother-tongue.csv", 1)}
<p>Data coverage for the whole site is stated on the <a href="../research/">Research and data</a> page.</p>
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
    for census in HIST_CENSUSES:
        src_rows.append([
            f"{census['year']} census (national table, derived)",
            f'Demoscope Weekly historical census archive, table '
            f'<a href="{esc(census["table_url"])}">'
            f'{esc(census["table"])}</a> — '
            f'<a href="https://www.demoscope.ru/">demoscope.ru</a>; '
            f'original: {esc(census["original_source"])}',
            "Not CC BY — attribution required, rights remain with "
            "the source; permission request sent 26 December 2026, "
            "reply pending (see About)",
            fmt(census["denominator"]),
            esc(census["reference_date"]),
            esc(census["territory"]),
        ])
    src_rows.append([
        "1939 census (district/city table, derived)",
        'Demoscope Weekly historical census archive, table '
        f'<a href="{esc(DIST["source_url"])}">ussr_nac_39_ra.xls</a>'
        ' — <a href="https://www.demoscope.ru/">demoscope.ru</a>; '
        f'original: {esc(DIST["original_source"])}',
        "Not CC BY — attribution required, rights remain with "
        "the source; permission request sent 26 December 2026, "
        "reply pending (see About)",
        fmt(DIST["denominator"]),
        esc(DIST["reference_date"]),
        esc(DIST["territory"]),
    ])
    src_tbl = table("Sources and licences of the datasets and geometry published "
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
<li><a href="../downloads/historical_national.csv">historical_national.csv</a>
— derived national ethnic-composition tables for the 1926, 1939,
1959, 1970, 1979 and 1989 censuses (category lists as ingested, with stated exclusions,
original labels, counts, recomputed shares, denominators, territory
and classification notes, source and attribution on every row).
<strong>Not CC BY</strong> — see below.</li>
<li><a href="../data/historical_national.json">historical_national.json</a>
— the same historical aggregates with per-census provenance, as
consumed by the site build.</li>
<li><a href="../downloads/districts_1939.csv">districts_1939.csv</a>
— derived 1939 district/city table (141 whole districts and
cities, oblast-selected nationalities plus residual, counts,
recomputed shares, small-count flags, source and attribution on
every row). <strong>Not CC BY</strong> — see below.</li>
<li><a href="../data/districts_1939.json">districts_1939.json</a>
— the same 1939 district aggregates with provenance, as consumed
by the site build.</li>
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
the share-alike condition). Historical derived tables
(1926–1989) are <strong>not</strong> under the site-content CC BY 4.0 licence:
attribution to the Demoscope Weekly historical census archive and
the original census materials is required and rights remain with
the source. They are published on the project owner's decision of
26 December 2026 with full attribution; a permission request was
sent to the editors on 26 December 2026 and a reply is pending —
permission has not been granted or claimed. Full reference:
<a href="../about/#demoscope-reference">About</a>.</p>
<h2>Sources and licences</h2>
{src_tbl}
<p><strong>Geometry:</strong> candidate region boundaries are a
derivative database of © OpenStreetMap contributors data, offered
under <a href="https://opendatacommons.org/licenses/odbl/">ODbL
1.0</a>, with HDX COD-AB material (OCHA, CC BY-IGO), pdlpad/SOATO
(CC BY 4.0) and Natural Earth Aral outlines (public domain);
simplified to about 0.015° (roughly 1.7 km). <strong>Changes made
by EthnoAtlas UZ</strong> (indication of changes for CC-licensed
material): shares recomputed on published denominators, fixed
choropleth classes, fractionalization F computed on as-published
categories, tables reformatted and translated. <strong>Mixed
artefacts:</strong> views and downloads that incorporate
egov-derived (CC BY-SA) material — including side-by-side
comparisons — are offered under CC BY-SA 4.0 for the egov-derived
portion; this does not relicense the NSC, Demoscope or geometry
components, which keep their own terms above. Original site text
and compilations are CC BY 4.0 (attribute EthnoAtlas UZ / Sobir
Shukurov) with those carve-outs.</p>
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
disclosure and quality review — completed for the 1939
district/city table on 26 December 2026 (leaf units only, small
counts flagged, subunits held, table only); there are no
mahalla-level ethnicity maps.</li>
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
its published total during extraction; a mismatch aborts the build.
Historical category sums reconcile exactly with each published
denominator (1926: categories 5,267,658 USSR citizens + 5,143
foreigners = 5,272,801).</li>
<li>Historical categories are preserved as published, original
Russian labels included — including the 1926 category «Казаки»
(period label for Kazakhs in that table, not merged with any other
category) and aggregates such as 1959 «татары и татары крымские»,
which are never split. Community-profile historical series match
original labels exactly; labels that are not the same category
(e.g. historical «цыгане» vs Lyuli) are not equated.</li>
</ul>
<h2>Data coverage</h2>
{coverage_table()}
{historical_notice()}
{district_notice()}
<h2>Reproducibility</h2>
<p>The site is static HTML/CSS with a small progressive-enhancement
script. Raw third-party downloads are parsed only inside a sandbox by
<code>website/scripts/extract_published.py</code>, which writes
<code>website/data/published_aggregates.json</code>;
<code>website/scripts/build.py</code> (Python standard library only)
renders the site from that JSON, and
<code>website/data/historical_national.json</code> is produced by
<code>website/scripts/extract_historical.py</code> from the
validated processed dataset (national rows only);
<code>website/data/districts_1939.json</code> is produced by
<code>website/scripts/extract_districts1939.py</code> from the
1939 district workbook after disclosure review, and
<code>website/tests/check_site.py</code> checks links, accessibility
basics, attribution/licence labelling, historical and 1939
district values against the extracted data, absence of held
subunit data, and data integrity. Interface strings live in
<code>website/locales/</code>: the site is published in English,
Uzbek (Latin, latest orthography Ö Ğ Ş Ç), Russian and Karakalpak.
The Karakalpak version is a machine-assisted translation pending
native-speaker review and is labelled as such; Uzbek (Cyrillic) is
deferred until a reviewed transliteration can be checked.</p>
<h2>Changelog</h2>
<ul class="tight">
<li>0.6.0 (26 December 2026) — critical-review fixes: interactive
maps repaired in Uzbek/Russian/Karakalpak; fixed comparable
choropleth thresholds replacing equal-count classes; mini-maps
retitled to share-within-region; licence architecture stated with
carve-outs; Estonian 1926 («Эсты») and Jewish definition-break
corrections; Trends difference column removed; sitemap, canonical
URLs and 404 page added.</li>
<li>0.5.0 (26 December 2026) — 1939 district/city table published
table-only after disclosure review (141 districts and cities,
oblast-selected nationalities plus residual, small counts flagged,
subunits held, no modern-boundary map), in all four languages,
with downloadable derived CSV.</li>
<li>0.4.0 (26 December 2026) — full Uzbek (Latin, latest
orthography Ö Ğ Ş Ç), Russian and Karakalpak versions of all 44
pages with a language switcher; the Karakalpak version is
machine-assisted and pending native-speaker review. Uzbek
(Cyrillic) deferred.</li>
<li>0.3.0 (26 December 2026) — interactive territorial map (home +
atlas; 2026 census / 2021 estimate, group and share/count controls,
candidate research boundaries with attribution); historical national
tables 1926–1989 published on Trends and in community profiles with
full Demoscope Weekly attribution on the project owner's decision
(permission request sent 26 December 2026, reply pending; not CC
BY), downloadable derived CSV; regional historical tables and the
1939 district table still held at that version.</li>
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



def sources_section():
    """The one authoritative references section (About #sources):
    every dataset + geometry, licence, denominator, reference
    date, territory, permission status, and how to cite. Data
    pages carry only short dataset labels and link here from the
    footer (Sobir instruction 2026-12-26)."""
    items = []
    for key in ("nsc2026", "egov2021"):
        ds = DS[key]
        items.append(
            f'<li><strong>{esc(ds["kind_label"])}</strong> — '
            f'{esc(ds["source"])} — <a href="{esc(ds["source_url"])}">'
            f'{SOURCE_DOMAIN[key]}</a>. <strong>Licence:</strong> '
            f'<a href="{esc(ds["licence_url"])}">{esc(ds["licence"])}</a>; '
            f'{esc(ds["licence_note"])} '
            f'<strong>{LOCALE["denominator"]}:</strong> '
            f'{fmt(ds["denominator"])}. '
            f'<strong>{LOCALE["reference_date"]}:</strong> '
            f'{esc(ds["reference_date"])}. '
            f'<strong>Territory:</strong> {esc(ds["territory"])}</li>')
    items.append(
        '<li><strong>Historical censuses 1926–1989 and the 1939 '
        'district/city table</strong> — Demoscope Weekly historical '
        'census archive (<a href="https://www.demoscope.ru/">'
        'demoscope.ru</a>), derived national and district/city '
        'tables; denominators, reference dates, territories, '
        'original sources (incl. RGAE fond 1562, opis 336), '
        'attribution wording and permission status (request sent '
        '26 December 2026, reply pending, permission not granted '
        'or claimed; not CC BY, rights remain with the source) '
        'are given in full in the next section.</li>')
    items.append(
        '<li><strong>Geometry</strong> — candidate region '
        'boundaries are a derivative database of © OpenStreetMap '
        'contributors data, offered under '
        '<a href="https://opendatacommons.org/licenses/odbl/">ODbL '
        '1.0</a>, with HDX COD-AB material (OCHA, CC BY-IGO), '
        'pdlpad/SOATO (CC BY 4.0) and Natural Earth Aral outlines '
        '(public domain); aggregated to the 14 territorial units '
        'and simplified to about 0.015° (roughly 1.7 km). '
        'Candidate research boundaries, not official '
        'administrative boundaries.</li>')
    return ('<h2 id="sources">Sources and licences</h2>'
            '<p>Full references for every dataset and geometry used '
            'on this site are collected here, once. Data pages '
            'show only the dataset label, denominator and '
            'reference date needed to read each figure.</p>'
            '<ul class="tight">' + "".join(items) + '</ul>'
            '<p>Original site text and compilations are CC BY 4.0 '
            '(attribute EthnoAtlas UZ / Sobir Shukurov); code is '
            'MIT. The carve-outs above keep their own terms. '
            'Download files carry source, licence and attribution '
            'on every row.</p>'
            f'<h3>{esc(LOCALE["how_to_cite"])}</h3>'
            '<p>Shukurov, Sobir (2026). EthnoAtlas UZ (independent '
            'research project), version 0.6.0, '
            '<a href="https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/">'
            'sobirbe.github.io/Ochiq-EthnoAtlas-UZ</a>, accessed on '
            'the date you viewed it. Figures must also be cited to '
            'their original source under its licence, as listed '
            'above.</p>')


def about():
    body = f"""
<h1>About EthnoAtlas UZ</h1>
<p class="lede">The Historical Ethnodemographic Atlas of Uzbekistan:
an independent, open-access research platform on the ethnic
composition and geographical distribution of Uzbekistan's population,
principally 1926–2026.</p>
<h2 id="introduction">One homeland, many peoples</h2>
<p>Some countries are built by one people. Uzbekistan was built by many — and that is its strength.</p>
<p>Stand in a Tashkent mahalla, a Samarkand bazaar, a Nukus street, and you hear it at once: Uzbek and Russian, Tajik and Karakalpak, Kazakh, Tatar, Korean — languages that have shared these streets, courtyards and tables for centuries. At the heart of the Silk Road, caravans brought not only silk and spices, but people; and the people stayed, married, worked, celebrated and grieved together, until difference became not a problem to solve but the very fabric of home.</p>
<p>Today, by official figures, representatives of more than 130 nationalities and ethnic groups call Uzbekistan their homeland. Its Constitution promises respect for every language, custom and tradition; children learn in seven languages; some 140 national cultural centres keep songs, crafts and memories alive. As President Mirziyoyev put it, “our main wealth is our great multinational people, who consider Uzbekistan their only Homeland.”</p>
<p>This atlas is an invitation to meet them. Through a century of censuses, from 1926 to 2026, it follows Uzbeks, Karakalpaks, Tajiks, Kazakhs, Russians, Tatars, Koreans and many others — where they live, how their communities grew and moved, and how together they became one people of 39 million.</p>
<p>Explore the maps. Meet the communities. Discover an open country where many peoples share one home — and one future.</p>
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
<li>Only appropriately aggregated statistics, with disclosure
controls and neutral terminology. One stated exception to the
"legally accessible" standard: the Demoscope-derived historical
tables, whose archive terms are undocumented — published on the
project owner's decision with attribution while a permission
request is pending (see below); attribution is not a licence, and
the project will comply with any rights-holder request.</li>
<li>Licences: original site text and compilations are CC BY 4.0
(attribute EthnoAtlas UZ / Sobir Shukurov); code is MIT. Carve-outs
keep their own terms: NSC 2026 CC BY 4.0, egov 2021 CC BY-SA 4.0
(share-alike for egov-derived material, including mixed artefacts),
Demoscope-derived tables not CC BY (rights remain with the source),
boundary geometry ODbL 1.0 (© OpenStreetMap contributors) with HDX
COD-AB CC BY-IGO and pdlpad/SOATO CC BY 4.0, Natural Earth public
domain. No community is
characterised as inherently superior, inferior, threatening or
economically predisposed.</li>
<li>Human approval precedes any final academic publication.
District-level publication requires separate disclosure and
data-quality review (completed for the 1939 district/city table
on 26 December 2026).</li>
<li>State the licence position honestly per dataset in the
references below — including where, as for the historical census
archive, terms are undocumented and publication rests on the
project owner's decision with a permission request pending.</li>
</ul>
<h2>Current limitations</h2>
<ul class="tight">
<li>Historical national tables (1926–1989) and the 1939
district/city table are published with attribution on the project
owner's decision; Demoscope Weekly permission was requested on
26 December 2026 and a reply is pending — see the reference
below. Regional historical tables are not published (none openly
acquired for 1959–1989); see the
<a href="../trends/#historical-coverage">coverage notice</a>.</li>
<li>The 2026 census final ethnic tables name seven groups + other;
no fuller group list has been located in the final release, so
groups named in 2021 (for example Tatars, Koreans, Ukrainians) fall
inside the 2026 residual.</li>
<li>The 2021 figures are an administrative estimate, not a census,
with an inferred reference date; they are not directly comparable
with the 2026 census as change over time.</li>
<li>No verified historical boundary geometry yet — the 1939
district/city table is therefore published table-only, and the
corresponding sections state their coverage instead of showing
placeholders or synthetic maps.</li>
<li>The site is published in English, Uzbek (Latin, latest
orthography Ö Ğ Ş Ç), Russian and Karakalpak. The Karakalpak
version is a machine-assisted translation pending native-speaker
review; region and group names follow the forms used on the
project owner's other sites where attested. Uzbek (Cyrillic) is
deferred until a reviewed transliteration can be checked.</li>
</ul>
{sources_section()}
<h2 id="demoscope-reference">Historical census tables: source
reference and permission status</h2>
<p>The historical national ethnic-composition tables for 1926, 1939,
1959, 1970, 1979 and 1989 published on this site (Trends page,
community profiles and the
<a href="../downloads/historical_national.csv">historical_national.csv</a>
download), and the 1939 district/city table (1939 districts page
and the
<a href="../downloads/districts_1939.csv">districts_1939.csv</a>
download), are derived from the <strong>Demoscope Weekly historical
census archive</strong> (<a href="https://www.demoscope.ru/">demoscope.ru</a>,
appendix tables at demoscope.ru/weekly/ssp/), which transcribes the
original Soviet census materials. Accessed 26 December 2026. Tables used, per census:</p>
<ul class="tight">
<li>1926 — <a href="https://www.demoscope.ru/weekly/ssp/ussr_nac_26.php?reg=6">ussr_nac_26.php?reg=6</a>
(Uzbek SSR incl. Tajik ASSR, excl. Karakalpakstan; denominator
5,272,801). Original: 1926 All-Union census published tables.</li>
<li>1939 — <a href="https://www.demoscope.ru/weekly/ssp/sng_nac_39.php?reg=8">sng_nac_39.php?reg=8</a>
(denominator 6,271,269) and Excel workbook
<a href="https://www.demoscope.ru/weekly/ssp/ussr_nac_39_ra.xls">ussr_nac_39_ra.xls</a>
(districts, cities and large villages; Uzbek SSR leaf units —
116 whole districts and 25 whole cities — published table-only
after disclosure review on 26 December 2026; subunits held).
Original: 1939 census materials, Russian State Archive of the
Economy (RGAE), fond 1562, opis 336, as cited by Demoscope
Weekly.</li>
<li>1959 — <a href="https://www.demoscope.ru/weekly/ssp/sng_nac_59.php?reg=13">sng_nac_59.php?reg=13</a>
and Excel file sng_nac_59.xls (denominator 8,105,704). Original:
RGAE fond 1562, opis 336, ed. 1566a–1566d, Tables 3–4.</li>
<li>1970 — <a href="https://www.demoscope.ru/weekly/ssp/sng_nac_70.php?reg=4">sng_nac_70.php?reg=4</a>
and sng_nac_70.xls (denominator 11,959,582, ethnic-table total).
Original: RGAE fond 1562, opis 336, ed. 3998–4185, Table 7s.</li>
<li>1979 — <a href="https://www.demoscope.ru/weekly/ssp/sng_nac_79.php?reg=4">sng_nac_79.php?reg=4</a>
and sng_nac_79.xls (denominator 15,389,307). Original: RGAE fond
1562, opis 336, ed. 6174–6238, Table 9s.</li>
<li>1989 — <a href="https://www.demoscope.ru/weekly/ssp/sng_nac_89.php?reg=4">sng_nac_89.php?reg=4</a>
and sng_nac_89.xls (denominator 19,810,077, ethnic-table total).
Original: Goskomstat working archive, Table 9s (nationality by
mother tongue).</li>
</ul>
<p><strong>Transformations by EthnoAtlas UZ:</strong> counts are
reproduced as published and original Russian category labels are
preserved; shares are recomputed on each published denominator;
fractionalization is computed on as-published categories with the
category count stated; community-profile series match original
labels exactly (aggregates such as 1959 «татары и татары крымские»
are shown as published and never split; the 1926 category «Казаки»,
the period label for Kazakhs in that table, is preserved and not
merged with any other category). For the 1939 district/city
table, only leaf units (whole districts and cities) and the
oblast-selected nationalities plus the partial-distribution
residual are published; subunits and extra named cells overlapping
the residual are held, counts of 1–4 are flagged † and never
altered, and no map is drawn because 1939 boundary geometry is
not yet verified. No interpolation, no district inference, no
mapping of historical counts onto modern boundaries.</p>
<p><strong>Attribution wording:</strong> “Source: Demoscope Weekly
historical census archive (demoscope.ru), Uzbek SSR national
ethnic-composition tables 1926–1989 and 1939 district/city table;
original census materials as cited per census (incl. RGAE fond
1562, opis 336). Derived tables by EthnoAtlas UZ.”</p>
<p><strong>Permission status, stated plainly:</strong> no reuse
terms for the Demoscope Weekly archive were found documented. A
written permission request was sent to the Demoscope Weekly editors
(demoscope@demoscope.ru) on 26 December 2026; <strong>a reply is
pending and permission has not been granted or claimed</strong>.
The historical derived tables are published on the explicit
decision of the project owner, Sobir Shukurov (26 December 2026),
with the full attribution above. They are <strong>not</strong>
covered by the site-content CC BY 4.0 licence; attribution is required and
rights remain with the source. If the rights holders ask for
changes or removal, the project will comply — contact via the
repository below.</p>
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
                     round(100.0 * count / denominator, 6), denominator,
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
        fh.write("# EthnoAtlas UZ - published aggregates (2021 "
                 "administrative estimate + 2026 census final)\n")
        fh.write("# Licences travel with the rows: nsc2026 rows CC "
                 "BY 4.0 (attribute National Statistics Committee "
                 "of the Republic of Uzbekistan, link "
                 "www.stat.uz); egov2021 rows CC BY-SA 4.0 "
                 "(attribute data.egov.uz; adaptations of "
                 "egov-derived material, including mixed "
                 "artefacts, under CC BY-SA 4.0 for the "
                 "egov-derived portion). Shares recomputed on "
                 "published denominators (indication of changes). "
                 "2021 is an administrative estimate, not a "
                 "census; absent group = not separately "
                 "published, never zero.\n")
        w = csv.writer(fh)
        w.writerow(["dataset", "dataset_kind", "dataset_label",
                    "geography", "group_id", "group_label", "measure",
                    "count", "share_pct", "denominator",
                    "reference_date", "source", "source_url",
                    "licence", "licence_url", "licence_note"])
        w.writerows(rows)
    # historical derived CSV (national only; district held)
    hpath = ROOT / "downloads" / "historical_national.csv"
    with hpath.open("w", newline="", encoding="utf-8") as fh:
        fh.write("# EthnoAtlas UZ - historical national ethnic-"
                 "composition tables, censuses 1926-1989 (derived)\n")
        fh.write("# Source: Demoscope Weekly historical census "
                 "archive (demoscope.ru), Uzbek SSR national tables; "
                 "original census materials as cited per census "
                 "(incl. RGAE fond 1562, opis 336).\n")
        fh.write("# Attribution required; NOT under CC BY - rights "
                 "remain with the source. Published on the project "
                 "owner's decision of 26 December 2026; permission "
                 "request sent to the Demoscope Weekly editors on "
                 "26 December 2026, reply pending - permission has "
                 "not been granted or claimed.\n")
        fh.write("# Counts as published, original Russian labels "
                 "preserved, shares recomputed on the published "
                 "denominator. 1926 territory incl. Tajik ASSR, "
                 "excl. Karakalpakstan. Missing category = not "
                 "separately published, never zero; reported 0 "
                 "shown as 0. The 1939 district/city table is "
                 "in districts_1939.csv.\n")
        fh.write("# Cite: EthnoAtlas UZ (independent research "
                 "project; principal researcher Sobir Shukurov), "
                 "historical national tables 1926-1989, version 0.6.0, "
                 "accessed on the date you viewed it; figures also to Demoscope Weekly "
                 "(demoscope.ru) and the original materials cited "
                 "in the source columns.\n")
        w = csv.writer(fh)
        w.writerow(["dataset", "dataset_kind", "census_year",
                    "reference_date", "geography", "territory",
                    "classification", "group_id", "original_label",
                    "count", "share_pct", "denominator",
                    "value_status", "source", "source_table",
                    "source_url", "original_source", "attribution",
                    "licence_status"])
        for census in HIST_CENSUSES:
            for r in census["rows"]:
                w.writerow([
                    "historical_national", "census", census["year"],
                    census["reference_date"],
                    "Uzbek SSR (national table)",
                    census["territory"], census["classification"],
                    r["group_id"], r["original_label"], r["count"],
                    round(r["share_pct"], 6), census["denominator"],
                    r["value_status"],
                    "Demoscope Weekly historical census archive",
                    census["table"], census["table_url"],
                    census["original_source"],
                    HIST["attribution"], HIST["licence_status"]])
    # 1939 district/city derived CSV (leaf units only, after
    # disclosure review 2026-12-26; subunits held)
    dpath = ROOT / "downloads" / "districts_1939.csv"
    with dpath.open("w", newline="", encoding="utf-8") as fh:
        fh.write("# EthnoAtlas UZ - 1939 census district/city "
                 "ethnic-composition table, Uzbek SSR (derived)\n")
        fh.write("# Source: Demoscope Weekly historical census "
                 "archive (demoscope.ru), workbook "
                 "ussr_nac_39_ra.xls; original census materials "
                 "RGAE fond 1562, opis 336.\n")
        fh.write("# Attribution required; NOT under CC BY - rights "
                 "remain with the source. Published on the project "
                 "owner's decision of 26 December 2026 after "
                 "disclosure review; permission request sent to "
                 "the Demoscope Weekly editors on 26 December "
                 "2026, reply pending - permission has not been "
                 "granted or claimed.\n")
        fh.write("# Leaf units only: 116 whole districts + 25 whole "
                 "cities in the six 1939 oblasts. Each oblast "
                 "distributed only a few nationalities; everyone "
                 "else is in that oblast's residual 'Other "
                 "(partial distribution)', whose composition "
                 "differs between oblasts. A group with no row "
                 "for an oblast was not distributed there (inside "
                 "the residual), never zero. Reported 0 shown as "
                 "0. Counts of 1-4 flagged in flag_small_count, "
                 "never altered. Subunits (district centres, "
                 "villages, intra-city districts) are not in this "
                 "file. 1939 districts do not correspond to "
                 "modern districts; no map is published because "
                 "1939 boundary geometry is not yet verified.\n")
        fh.write("# Cite: EthnoAtlas UZ (independent research "
                 "project; principal researcher Sobir Shukurov), "
                 "1939 district/city table, version 0.6.0, accessed on the date you viewed it; "
                 "figures also to Demoscope Weekly "
                 "(demoscope.ru) and RGAE fond 1562, opis 336.\n")
        w = csv.writer(fh)
        w.writerow(["dataset", "dataset_kind", "census_year",
                    "reference_date", "oblast_1939", "oblast_label_ru",
                    "district_or_city", "district_or_city_translit",
                    "unit_type", "group_label_en", "original_label",
                    "count", "share_pct", "denominator",
                    "flag_small_count", "value_status", "source",
                    "source_table", "source_url", "original_source",
                    "attribution", "licence_status"])
        for o in DIST["oblasts"]:
            for u in o["units"]:
                for c in u["cells"]:
                    w.writerow([
                        "districts_1939", "census", 1939,
                        DIST["reference_date"], o["label_en"],
                        o["label_ru"], u["name_ru"],
                        u["name_translit"], u["level"],
                        c["label_en"], c["label_ru"], c["count"],
                        round(c["share_pct"], 6), u["total"],
                        str(c["flag_small_count"]).lower(),
                        "reported", DIST["source"],
                        DIST["source_table"], DIST["source_url"],
                        DIST["original_source"],
                        DIST["attribution"],
                        DIST["licence_status"]])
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
historical_national.csv : derived national ethnic-composition
    tables for the 1926, 1939, 1959, 1970, 1979 and 1989 censuses
    (category lists as ingested, with stated exclusions; attribution header at the top
    of the file; source/attribution/licence-status columns on
    every row).
../data/historical_national.json : the same historical aggregates
    with per-census provenance, as consumed by the site build.
districts_1939.csv : derived 1939 census district/city table
    (141 whole districts and cities, oblast-selected nationalities
    plus residual; attribution header at the top of the file;
    source/attribution/licence-status columns on every row).
../data/districts_1939.json : the same 1939 district aggregates
    with provenance, as consumed by the site build.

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
3. historical_national and districts_1939 — Demoscope Weekly
   historical census archive (demoscope.ru), Uzbek SSR national
   ethnic-composition tables 1926, 1939, 1959, 1970, 1979, 1989
   and the 1939 district/city workbook ussr_nac_39_ra.xls;
   original census materials as
   cited per census (incl. Russian State Archive of the Economy,
   RGAE fond 1562, opis 336; 1989 Goskomstat working archive,
   Table 9s). NOT CC BY: attribution to Demoscope Weekly and the
   original materials is required and rights remain with the
   source. Published on the project owner's decision of
   26 December 2026 with full attribution; a permission request
   was sent to the Demoscope Weekly editors
   (demoscope@demoscope.ru) on 26 December 2026 and a reply is
   pending - permission has not been granted or claimed. Counts as
   published, original Russian labels preserved (incl. 1926
   «Казаки», period label for Kazakhs, not merged), shares
   recomputed on the published denominator.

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
* Historical national tables (1926-1989) are in
  historical_national.csv under the attribution/rights terms
  above - not CC BY. Territory and classification differ between
  censuses (1926 incl. Tajik ASSR, excl. Karakalpakstan; a total
  of 4,565,432 excl. Tajik ASSR appears in 1939 comparisons);
  denominators are ethnic-table totals (1970/1989 differ from
  present-population totals - do not splice). Regional historical
  tables are absent (none openly acquired for 1959-1989). The
  1939 district/city table is published table-only after
  disclosure review (leaf units only; subunits held; each oblast
  distributed only a few nationalities, the rest is in its
  residual; counts of 1-4 flagged, never altered; 1939 districts
  do not correspond to modern districts and no map is published).
  Modern district-level data are otherwise absent, pending
  release.
* Fractionalization values in the JSON are computed on as-published
  categories (173 in 1926 down to 8 in 2026) and are not
  comparable across datasets; the 2026 value is a truncation
  lower bound.

Citation
--------
EthnoAtlas UZ (independent research project; principal researcher
Sobir Shukurov), published aggregates bundle, accessed [date].
Figures must also be cited to their original source under its
licence/attribution terms, as named in the source and licence
columns of every row; historical figures to Demoscope Weekly
(demoscope.ru) and the original materials cited per census.
This project does not imply institutional endorsement.
"""
    (ROOT / "downloads" / "README.txt").write_text(readme,
                                                   encoding="utf-8")
    return ["downloads/published_aggregates.csv",
            "downloads/historical_national.csv",
            "downloads/districts_1939.csv",
            "downloads/README.txt"]


# ------------------------------------------------- per-chart CSVs ----
ATTR = {
    "nsc2026": "# Source: National Statistics Committee of the "
               "Republic of Uzbekistan, Population Census 2026 final "
               "results (www.stat.uz). Licence CC BY 4.0; attribute "
               "the Committee and link www.stat.uz.\n",
    "egov2021": "# Source: data.egov.uz dataset 2-001-1779, 2021 "
                "administrative estimate (not a census). Licence "
                "CC BY-SA 4.0; attribute data.egov.uz, adaptations "
                "of egov-derived material under CC BY-SA 4.0.\n",
    "hist": "# Source: Demoscope Weekly historical census archive "
            "(demoscope.ru); original materials incl. RGAE fond "
            "1562, opis 336. Attribution required; NOT CC BY, "
            "rights remain with the source; permission request "
            "sent 26 December 2026, reply pending.\n"}


def _write_csv(rel, header_comment, columns, rows):
    path = ROOT / "downloads" / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        fh.write("# EthnoAtlas UZ (independent research project; "
                 "principal researcher Sobir Shukurov) - chart data, "
                 "values exactly as shown on the website. Missing "
                 "group = not separately published, never zero.\n")
        fh.write(header_comment)
        w = csv.writer(fh)
        w.writerow(columns)
        w.writerows(rows)
    return f"downloads/{rel}"


def chart_csvs():
    out = []
    cols = ["dataset", "geography", "group_id", "group_label",
            "count", "share_pct", "denominator", "reference_date"]
    # home composition 2026
    out.append(_write_csv(
        "charts/home-composition-2026.csv", ATTR["nsc2026"], cols,
        [["nsc2026", "Republic of Uzbekistan", g, LABEL[g],
          NSC["national"][g]["count"],
          round(NSC["national"][g]["share_pct"], 6),
          NSC["denominator"], NSC["reference_date"]]
         for g in NSC["national"]]))
    # map data: every dataset x group x region (current-view data)
    rows = []
    for key in ("nsc2026", "egov2021"):
        ds = DS[key]
        for r in REGIONS:
            for g, v in ds["regional"][r]["groups"].items():
                rows.append([key, r, g, LABEL[g], v["count"],
                             round(v["share_pct"], 6),
                             ds["regional"][r]["denominator"],
                             ds["reference_date"]])
    out.append(_write_csv("charts/map-regional.csv",
                          ATTR["nsc2026"] + ATTR["egov2021"],
                          cols, rows))
    # region profiles
    for r in REGIONS:
        rows = []
        for key in ("nsc2026", "egov2021"):
            ds = DS[key]
            for g in GROUPS:
                gid = g["id"]
                v = ds["regional"][r]["groups"].get(gid)
                nat = ds["national"].get(gid)
                rows.append([key, r, gid, LABEL[gid],
                             v["count"] if v else "",
                             round(v["share_pct"], 6) if v else "",
                             ds["regional"][r]["denominator"],
                             round(nat["share_pct"], 6) if nat else "",
                             ds["reference_date"]])
        out.append(_write_csv(
            f"charts/region-{slug(r)}.csv",
            ATTR["nsc2026"] + ATTR["egov2021"],
            cols[:7] + ["national_share_pct", "reference_date"], rows))
    # community profiles
    for g in GROUPS:
        gid = g["id"]
        rows = []
        for key in ("nsc2026", "egov2021"):
            ds = DS[key]
            nat = ds["national"].get(gid)
            rows.append([key, "Republic of Uzbekistan", gid,
                         LABEL[gid],
                         nat["count"] if nat else "",
                         round(nat["share_pct"], 6) if nat else "",
                         ds["denominator"], ds["reference_date"]])
            for r in REGIONS:
                v = ds["regional"][r]["groups"].get(gid)
                rows.append([key, r, gid, LABEL[gid],
                             v["count"] if v else "",
                             round(v["share_pct"], 6) if v else "",
                             ds["regional"][r]["denominator"],
                             ds["reference_date"]])
        out.append(_write_csv(
            f"charts/community-{SLUG[gid]}.csv",
            ATTR["nsc2026"] + ATTR["egov2021"], cols, rows))
    # trends seven groups across censuses + estimate
    rows = []
    for census in HIST_CENSUSES:
        by_gid = {r["group_id"]: r for r in census["rows"]}
        for gid in NAMED_2026:
            r = by_gid.get(gid)
            rows.append([f"census{census['year']}", census["year"],
                         gid, LABEL[gid],
                         r["count"] if r else "",
                         round(r["share_pct"], 6) if r else "",
                         census["denominator"],
                         census["reference_date"],
                         census["territory"]])
    for key in ("egov2021", "nsc2026"):
        ds = DS[key]
        year = 2021 if key == "egov2021" else 2026
        for gid in NAMED_2026:
            v = ds["national"][gid]
            rows.append([key, year, gid, LABEL[gid], v["count"],
                         round(v["share_pct"], 6),
                         ds["denominator"], ds["reference_date"],
                         ds["territory"]])
    out.append(_write_csv(
        "charts/trends-seven-groups.csv",
        ATTR["hist"] + ATTR["egov2021"] + ATTR["nsc2026"] +
        "# 2021 is an administrative estimate, not a census; "
        "territory/classification differ between rows.\n",
        ["dataset", "year", "group_id", "group_label", "count",
         "share_pct", "denominator", "reference_date", "territory"],
        rows))
    # languages mother tongue
    tongue = NSC["mother_tongue_own_national"]
    out.append(_write_csv(
        "charts/languages-mother-tongue.csv", ATTR["nsc2026"],
        ["dataset", "group_id", "group_label", "group_count",
         "named_own_language_mother_tongue", "share_of_group_pct",
         "reference_date"],
        [["nsc2026", g, LABEL[g], v["total"],
          v["mother_tongue_own_language"],
          round(100 * v["mother_tongue_own_language"] / v["total"], 6),
          NSC["reference_date"]] for g, v in tongue.items()]))
    return out


# ------------------------------------------------------- search ----
REGION_ALIASES = {
    "Republic of Karakalpakstan": ["Karakalpakstan", "Qoraqalpoğiston",
        "Qoraqalpogiston", "Qaraqalpaqstan", "Каракалпакстан",
        "Республика Каракалпакстан"],
    "Andijan Region": ["Andijan", "Andijon", "Андижан"],
    "Bukhara Region": ["Bukhara", "Buxoro", "Бухара"],
    "Jizzakh Region": ["Jizzakh", "Jizzax", "Джизак"],
    "Kashkadarya Region": ["Kashkadarya", "Qashqadaryo", "Кашкадарья"],
    "Navoi Region": ["Navoi", "Navoiy", "Nawayı", "Навои"],
    "Namangan Region": ["Namangan", "Наманган"],
    "Samarkand Region": ["Samarkand", "Samarqand", "Самарканд"],
    "Surkhandarya Region": ["Surkhandarya", "Surxondaryo",
        "Сурхандарья"],
    "Syrdarya Region": ["Syrdarya", "Sirdaryo", "Сырдарья"],
    "Tashkent Region": ["Tashkent Region", "Toshkent viloyati",
        "Toşkent viloyati", "Ташкентская область"],
    "Fergana Region": ["Fergana", "Farg'ona", "Farğona", "Фергана"],
    "Khorezm Region": ["Khorezm", "Xorazm", "Xorezm", "Хорезм"],
    "Tashkent city": ["Tashkent", "Toshkent", "Toşkent", "Ташкент",
        "Tashkent qalası", "Toşkent şahri"]}


def search_index():
    """Static client-side search index (lazy-loaded by search.js).
    Titles localized from the strings dictionaries; aliases carry
    old/new Uzbek spellings, Russian labels, transliterations."""
    dicts = {lang: json.loads((ROOT / "locales" /
             f"strings_{lang}.json").read_text(encoding="utf-8"))
             for lang in ("uz", "ru", "kaa")}

    def titles(en):
        return {"en": en,
                **{lang: dicts[lang].get(en, en) for lang in dicts}}

    entries = []
    pages = [("Home", "", ["map", "explore"]),
             ("Atlas — coverage and method", "atlas/", ["atlas", "map"]),
             ("Ethnic communities", "communities/", ["groups"]),
             ("Regions", "regions/", ["compare two regions"]),
             ("Trends and comparison", "trends/",
              ["history", "censuses", "stepper"]),
             ("Historical districts 1939", "districts-1939/",
              ["1939 districts", "район"]),
             ("Languages", "languages/", ["mother tongue"]),
             ("Research and data", "research/",
              ["downloads", "csv", "methodology"]),
             ("About", "about/", ["sources", "licences", "references"])]
    for title, url, aliases in pages:
        entries.append({"type": "page", "url": url,
                        "t": titles(title), "a": aliases})
    for r in REGIONS:
        entries.append({"type": "region",
                        "url": f"regions/{slug(r)}/",
                        "t": titles(r),
                        "a": REGION_ALIASES.get(r, []) + [SHORT[r]]})
    for g in GROUPS:
        aliases = [g["source_labels"].get("egov2021", "")]
        entries.append({"type": "community",
                        "url": f"communities/{SLUG[g['id']]}/",
                        "t": titles(g["label"]),
                        "a": [a for a in aliases if a]})
    for o in DIST["oblasts"]:
        for u in o["units"]:
            entries.append({
                "type": "district1939", "url": "districts-1939/",
                "t": {"en": f"{u['name_translit']} ({o['label_en']}, 1939)",
                      "uz": f"{u['name_translit']} (1939)",
                      "ru": f"{u['name_ru']} ({o['label_ru']}, 1939)",
                      "kaa": f"{u['name_translit']} (1939)"},
                "a": [u["name_ru"], u["name_translit"],
                      o["label_ru"], o["label_en"]]})
    for year in (1926, 1939, 1959, 1970, 1979, 1989, 2021, 2026):
        kind = "estimate" if year == 2021 else "census"
        entries.append({"type": "census", "url": "trends/",
                        "t": titles(f"{year} {kind}"),
                        "a": [str(year), kind]})
    path = ROOT / "assets" / "search-index.json"
    path.write_text(json.dumps({"entries": entries},
                               ensure_ascii=False,
                               separators=(",", ":")),
                    encoding="utf-8")
    return ["assets/search-index.json"]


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
    written += [trends(), districts_1939(), languages(),
                research(), about()]
    written += downloads()
    written += chart_csvs()
    written += search_index()
    pages = [w for w in written if w.endswith(".html")]
    # Phase 10: Uzbek (Latin) / Russian / Karakalpak mirrors +
    # language switcher and hreflang on every page (build_i18n.py;
    # dictionaries in website/locales/strings_{uz,ru,kaa}.json).
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_i18n
    written += build_i18n.generate()
    # sitemap (all languages, absolute URLs), robots, 404, favicon
    urls = []
    for rel in pages:
        urls.append(SITE_URL + rel.replace("index.html", ""))
        for lang in ("uz", "ru", "kaa"):
            urls.append(SITE_URL + lang + "/" +
                        rel.replace("index.html", ""))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/'
          'sitemap/0.9">']
    sm += [f"<url><loc>{u}</loc></url>" for u in sorted(urls)]
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n",
                                      encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + SITE_URL +
        "sitemap.xml\n", encoding="utf-8")
    (ROOT / "404.html").write_text(
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset="
        "\"utf-8\"><meta name=\"viewport\" content=\"width=device-"
        "width, initial-scale=1\"><title>Page not found — "
        "EthnoAtlas UZ</title><link rel=\"stylesheet\" href=\""
        "/Ochiq-EthnoAtlas-UZ/assets/css/site.css\"></head><body>"
        "<main id=\"main\"><div class=\"wrap\"><h1>Page not found"
        "</h1><p>The page you asked for is not on EthnoAtlas UZ. "
        "Start from the <a href=\"/Ochiq-EthnoAtlas-UZ/\">home "
        "page</a> · <a href=\"/Ochiq-EthnoAtlas-UZ/uz/\">Özbek</a>"
        " · <a href=\"/Ochiq-EthnoAtlas-UZ/ru/\">Русский</a> · "
        "<a href=\"/Ochiq-EthnoAtlas-UZ/kaa/\">Qaraqalpaqsha</a>."
        "</p></div></main></body></html>\n", encoding="utf-8")
    written += ["sitemap.xml", "robots.txt", "404.html"]
    print(f"Built {len(pages)} EN pages, {len(written)} files:")
    for rel in written:
        print(" ", rel)


if __name__ == "__main__":
    main()
