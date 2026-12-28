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
derived national tables with full attribution and source links
to the Demoscope Weekly historical census archive. On
28 December 2026 editor Kirill Vladimirovich Reshetnikov
confirmed the tables are published under an open licence and
republication is welcome with links to the source pages; no
specific licence name was stated, so the position is recorded
as "open licence (editor's confirmation)". Historical derived
tables are not under the site-content CC BY 4.0 licence and are
not relicensed by this project.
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
SEQ = ["#102A43", "#006D77", "#159E9C"]  # design-system teal-to-navy
# (all >=3:1 on the chart surface); shading encodes value only.
BAR = "#006D77"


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
           'fill="#BFE0DE"></rect><path d="M0 6 L6 0" stroke="#102A43" '
           'stroke-width="1.4"></path></pattern></defs>',
           f'<rect x="{label_w}" y="2" width="14" height="14" '
           f'fill="url(#hatch-estimate)"></rect><text x="{label_w + 19}" '
           f'y="14" font-size="13" fill="currentColor">2021 '
           f'administrative estimate</text>',
           f'<rect x="{label_w + 245}" y="2" width="14" height="14" '
           f'fill="#102A43"></rect><text x="{label_w + 264}" y="14" '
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
            fill = "url(#hatch-estimate)" if j == 0 else "#102A43"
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
MAP_PALETTE = ["#E6F2F2", "#BFE0DE", "#7FBFBF", "#2E8B8B", "#006D77"]
# stroke one step darker than fill: region edges stay visible even
# for the lightest class, internal district borders stay hidden
MAP_STROKE = ["#9FC6C4", "#6FA8A6", "#3E7F7F", "#1F5F63", "#0B3D42"]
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


def _outline_path(rings, prec=1):
    """Outer boundary only: edges shared by two district rings are
    internal and dropped, so candidate district geometry never
    shows internal borders on the regional map. Boundary edges
    are chained into polylines to keep the path compact."""
    from collections import Counter, defaultdict
    edges = Counter()
    for ring in rings:
        pts = [(round(x, 4), round(y, 4)) for x, y in ring]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if a != b:
                edges[tuple(sorted((a, b)))] += 1
    adj = defaultdict(list)
    for (a, b), n in edges.items():
        if n == 1:
            adj[a].append(b)
            adj[b].append(a)
    seen = set()
    out = []
    fmt = "{:.%df},{:.%df}" % (prec, prec)
    for start in list(adj):
        for nxt in adj[start]:
            if tuple(sorted((start, nxt))) in seen:
                continue
            path = [start, nxt]
            seen.add(tuple(sorted((start, nxt))))
            prev, cur = start, nxt
            while True:
                cand = [q for q in adj[cur]
                        if q != prev
                        and tuple(sorted((cur, q))) not in seen]
                if not cand:
                    break
                q = cand[0]
                seen.add(tuple(sorted((cur, q))))
                path.append(q)
                prev, cur = cur, q
                if cur == start:
                    break
            pts = [_xy(*pt) for pt in path]
            out.append("M" + "L".join(fmt.format(x, y)
                                      for x, y in pts))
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


def adaptive_breaks(values, measure="share"):
    """Adaptive breaks for THIS selection only: Fisher-Jenks
    optimal 5-class breaks (minimise within-class variance;
    log scale for counts). Documented on the map; colours are
    not comparable across groups/datasets in adaptive mode
    (fixed mode is)."""
    vals = sorted(_math.log(max(v, 1)) if measure == "count" else v
                  for v in values)
    n, k = len(vals), min(5, len(set(vals)))
    if k < 2:
        return [values[0]] * 4
    def cost(i, j):
        m = sum(vals[i:j + 1]) / (j - i + 1)
        return sum((x - m) ** 2 for x in vals[i:j + 1])
    INF = float("inf")
    dp = [[INF] * n for _ in range(k + 1)]
    cut = [[0] * n for _ in range(k + 1)]
    for j in range(n):
        dp[1][j] = cost(0, j)
    for kk in range(2, k + 1):
        for j in range(kk - 1, n):
            for i in range(kk - 2, j):
                v = dp[kk - 1][i] + cost(i + 1, j)
                if v < dp[kk][j]:
                    dp[kk][j] = v
                    cut[kk][j] = i
    breaks, j = [], n - 1
    for kk in range(k, 1, -1):
        i = cut[kk][j]
        breaks.append((vals[i] + vals[i + 1]) / 2)
        j = i
    breaks = sorted(breaks)
    while len(breaks) < 4:
        breaks.append(breaks[-1])
    if measure == "count":
        return [round(_math.exp(b)) for b in breaks]
    return breaks


def _break_label(v, measure):
    if measure == "share":
        return f"{v:.2f}%" if v >= 0.1 else f"{v:.3f}%"
    return fmt(round(v))


def classification_control(uid):
    return f"""<div><label for="{uid}-classification">Classification</label>
  <select id="{uid}-classification">
    <option value="adaptive" selected>Adaptive (Jenks)</option>
    <option value="fixed">Fixed (comparable)</option>
    <option value="continuous">Continuous gradient</option>
    <option value="quantile">Quantile</option>
    <option value="equal">Equal interval</option>
  </select></div>"""


ADAPTIVE_NOTE = ("Adaptive breaks for this group — colours are not "
                 "comparable across groups or datasets; choose Fixed "
                 "to compare.")
FIXED_NOTE = ("Fixed breaks — colours are comparable across groups "
              "and datasets.")


def _legend_items(values, breaks, measure="share", adaptive=False):
    """Non-overlapping intervals with class counts. Fixed mode uses
    comparable thresholds; adaptive mode uses this selection's
    equal/log intervals (see adaptive_breaks)."""
    counts = [0] * 5
    for v in values:
        counts[_class(v, breaks)] += 1
    if adaptive:
        lo, hi = min(values), max(values)
        edges = [lo] + list(breaks) + [hi]
        labels = [f"{_break_label(edges[i], measure)}–"
                  f"{'≤' if i == 4 else '<'}"
                  f"{_break_label(edges[i + 1], measure)}"
                  for i in range(5)]
    elif measure == "share":
        labels = ["<0.5%", "0.5–<2%", "2–<10%", "10–<50%", "≥50%"]
    else:
        labels = ["<1,000", "1,000–<10,000", "10,000–<100,000",
                  "100,000–<1,000,000", "≥1,000,000"]
    return "".join(
        f'<li><span class="swatch" style="background:'
        f'{MAP_PALETTE[i]}"></span>{labels[i]} (n={counts[i]})</li>'
        for i in range(5))


def map_data_json():
    """Embedded published aggregates for map/panel/compare JS.
    Regional cells [count, share_pct, denominator]; national counts
    for location quotients and share-of-group totals; 2026 national
    sex/urban by group (tables 2.3/2.4 publish no regional split, so
    urban/sex are never mapped by region)."""
    centers = {}
    for r in REGIONS:
        x, y = _xy(*LABEL_POS[r])
        centers[r] = [round(x), round(y)]
    data = {"regions": REGIONS,
            "region_labels": {r: r for r in REGIONS},
            "region_slugs": {r: slug(r) for r in REGIONS},
            "labels": {g["id"]: g["label"] for g in GROUPS},
            "centers": centers,
            "hist_years": [1926, 1939, 1959, 1970, 1979, 1989],
            "datasets": {}}
    for key, ds in DS.items():
        entry = {
            "kind_label": ds["kind_label"],
            "reference_date": ds["reference_date"],
            "denominator": ds["denominator"],
            "national": {gid: ds["national"][gid]["count"]
                         for gid in ds["national"]},
            "groups": {gid: {r: [ds["regional"][r]["groups"][gid]["count"],
                                 round(ds["regional"][r]["groups"][gid]
                                       ["share_pct"], 4),
                                 ds["regional"][r]["denominator"]]
                             for r in REGIONS}
                       for gid in ds["national"]}}
        if key == "nsc2026":
            entry["sex_urban"] = {
                gid: [ds["sex_national"][gid]["men"],
                      ds["sex_national"][gid]["women"],
                      ds["urban_rural_national"][gid]["urban"],
                      ds["sex_national"][gid]["total"]]
                for gid in ds["sex_national"]}
        data["datasets"][key] = entry
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False)


MAP_MODES = [
    ("share", "Share of region (%) — M01"),
    ("count", "Count, proportional circles — M02"),
    ("largest", "Largest published group — M03"),
    ("second", "Second-largest published group — M04"),
    ("fractionalisation", "Fractionalisation F — M05"),
    ("shannon", "Shannon diversity H — M06"),
    ("effective", "Effective number of groups — M07"),
    ("lq", "Location quotient — M08"),
]
MAP_MODES_UNAVAILABLE = [
    ("urban", "Urban share by ethnicity — M09 (national only, not mapped)"),
    ("sex", "Sex ratio — M10 (national only, not mapped)"),
    ("historical", "Historical distribution — M11 (table only, no map)"),
    ("change", "Change over time — M12 (no comparable pair, not mapped)"),
]


def territorial_map(uid, depth):
    """Advanced cartography (Phase 2.4/2.5): uid prefixes element
    ids; depth = page depth for relative links. Server-rendered
    default view (2026 census, Uzbeks, share, adaptive Jenks) is
    complete without JavaScript: regions link to profiles, legend
    and ranked table carry exact values. assets/js/map.js adds
    modes M01-M08, classifications, zoom/pan, region panel,
    downloads and shareable URL state. M09/M10 are national-only
    in the published tables, M11 is table-only (no verified 1939
    geometry) and M12 has no comparable pair (2021 estimate vs
    2026 census are different measurements), so those modes are
    listed disabled with the reason, never drawn."""
    p = "../" * depth
    default = {r: NSC["regional"][r]["groups"]["eth_uzbek"]["share_pct"]
               for r in REGIONS}
    breaks = adaptive_breaks(list(default.values()), "share")
    aral_bed = f'<path class="aral-bed" d="{_path(BOUND["aral"]["dry"])}"/>'
    aral_water = (f'<path class="aral-water" '
                  f'd="{_path(BOUND["aral"]["water"])}"/>')
    shapes, labels, values, circles = [], [], [], []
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
            f'stroke="{MAP_PALETTE[cls]}"/>'
            f'<path class="region-outline" '
            f'd="{_outline_path(rings)}"/></a>')
        cx, cy = _xy(*LABEL_POS[region])
        labels.append(f'<text class="map-label" data-region="{esc(region)}" '
                      f'x="{cx:.0f}" y="{cy:.0f}" '
                      f'text-anchor="middle">{esc(SHORT[region])}</text>')
        values.append(f'<text class="map-value" data-region="{esc(region)}" '
                      f'x="{cx:.0f}" y="{cy + 19:.0f}" text-anchor="middle" '
                      f'hidden>{share(cell["share_pct"])}%</text>')
        circles.append(f'<circle class="prop-circle" '
                       f'data-region="{esc(region)}" cx="{cx:.0f}" '
                       f'cy="{cy:.0f}" r="0" hidden/>')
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
    legend_items = [_legend_items(list(default.values()), breaks, adaptive=True)]
    group_opts = "".join(
        f'<option value="{g["id"]}"'
        f'{" selected" if g["id"] == "eth_uzbek" else ""}>'
        f'{esc(g["label"])}</option>' for g in GROUPS)
    mode_opts = "".join(
        f'<option value="{v}"{" selected" if v == "share" else ""}>'
        f'{esc(t)}</option>' for v, t in MAP_MODES)
    mode_opts += "".join(
        f'<option value="{v}" disabled>{esc(t)}</option>'
        for v, t in MAP_MODES_UNAVAILABLE)
    ranked = sorted(REGIONS, key=lambda r: -default[r])
    rows = [[f'<a href="{p}regions/{slug(r)}/">{esc(r)}</a>',
             share(default[r]),
             fmt(NSC["regional"][r]["groups"]["eth_uzbek"]["count"]),
             fmt(NSC["regional"][r]["denominator"])] for r in ranked]
    tbl = table("Uzbeks by territorial unit, 2026 census (final "
                "results), ranked by share of the unit's population",
                [LOCALE["geography"], "Share (%)", "Count (persons)",
                 "Denominator (persons)"], rows, numeric_cols=(1, 2, 3))
    datalist = "".join(f'<option value="{esc(r)}"></option>'
                       for r in REGIONS)
    callout_rows = "".join(
        f'<li><span>{esc(SHORT[r])}</span>: '
        f'<strong data-callout="{esc(r)}">{share(default[r])}%</strong></li>'
        for r in ("Tashkent city", "Tashkent Region", "Fergana Region"))
    return f"""
<section class="map-block" id="{uid}-block" aria-labelledby="{uid}-h">
<h2 id="{uid}-h">Ethnic composition of Uzbekistan</h2>
<div class="map-controls">
  <div><label for="{uid}-dataset">Dataset</label>
  <select id="{uid}-dataset">
    <option value="nsc2026" selected>2026 census (final results)</option>
    <option value="egov2021">2021 administrative estimate (not a census)</option>
  </select></div>
  <div><label for="{uid}-measure">Indicator</label>
  <select id="{uid}-measure">{mode_opts}</select></div>
  <div><label for="{uid}-group">Ethnic group</label>
  <select id="{uid}-group">{group_opts}</select></div>
  {classification_control(uid)}
</div>
<details class="map-advanced" id="{uid}-advanced">
<summary>Map options</summary>
<div class="map-advanced-grid">
  <div><label for="{uid}-region-search">Find a region</label>
  <input id="{uid}-region-search" type="search" list="{uid}-regions"
   placeholder="Type a region name" autocomplete="off">
  <datalist id="{uid}-regions">{datalist}</datalist></div>
  <div class="map-toggles">
    <label for="{uid}-toggle-legend"><input type="checkbox" id="{uid}-toggle-legend" checked> Legend</label>
    <label for="{uid}-toggle-labels"><input type="checkbox" id="{uid}-toggle-labels" checked> Labels</label>
    <label for="{uid}-toggle-values"><input type="checkbox" id="{uid}-toggle-values"> Exact values</label>
  </div>
  <div class="map-downloads">
    <button type="button" id="{uid}-download-csv">Download CSV</button>
    <button type="button" id="{uid}-download-svg">Download SVG</button>
    <button type="button" id="{uid}-download-png">Download PNG</button>
  </div>
</div>
<p class="map-note">Counts are proportional circles at each region's label point — area encodes the count; this is not a dot-density map and shows no settlement locations. Urban share (M09) and sex ratio (M10) are published nationally only, historical distribution (M11) is a table without verified boundaries, and change (M12) has no comparable pair: the 2021 estimate and 2026 census are different measurements. Those modes are not mapped.</p>
</details>
<figure class="chart map-figure" id="{uid}-figure">
<figcaption id="{uid}-caption">Uzbeks, share of each territorial
unit's population (%), 2026 census (final results)</figcaption>
<div class="map-layout" id="{uid}-layout">
<div class="map-wrap">
<svg class="territorial-map" id="{uid}-svg" viewBox="0 0 960 {MAP_H}" role="group"
 aria-label="Map of the 14 territorial units of Uzbekistan. Each
 region is a link to its profile; exact values are in the ranked
 table below the map.">
{aral_bed}{''.join(shapes)}{aral_water}{marker}<g class="prop-circles">{''.join(circles)}</g>{''.join(labels)}{''.join(values)}
</svg>
<div class="map-zoom" role="group" aria-label="Map zoom">
<button type="button" id="{uid}-zoom-in" aria-label="Zoom in">+</button>
<button type="button" id="{uid}-zoom-out" aria-label="Zoom out">−</button>
<button type="button" id="{uid}-zoom-reset" aria-label="Reset view">⟲</button>
<button type="button" id="{uid}-fullscreen" aria-label="Fullscreen">⛶</button>
</div>
<div class="map-callout" id="{uid}-callout">
<strong>Tashkent and Fergana</strong>
<ul>{callout_rows}</ul>
</div>
<div class="map-tooltip" id="{uid}-tooltip" hidden></div>
</div>
<aside class="region-panel" id="{uid}-panel" hidden
 aria-labelledby="{uid}-panel-title">
<button type="button" class="panel-close" id="{uid}-panel-close"
 aria-label="Close region panel">×</button>
<h3 id="{uid}-panel-title">Region details</h3>
<div id="{uid}-panel-body"></div>
<p class="panel-actions"><a id="{uid}-panel-profile"
 href="{p}regions/">Full profile</a>
<a id="{uid}-panel-compare" href="{p}compare/">Compare</a></p>
</aside>
</div>
<noscript><style>.map-controls,.map-advanced,.map-zoom{{display:none}}</style><p class="map-note">Interactive controls need JavaScript; the map, legend and ranked table below show the default view (2026 census, Uzbeks, share).</p></noscript>
<p class="visually-hidden" role="status" id="{uid}-status"></p>
<ul class="map-legend" id="{uid}-legend" aria-label="Map legend, value classes">
{''.join(legend_items)}
<li class="legend-aral"><span class="swatch aral-water-swatch"></span>Aral Sea water</li>
<li class="legend-aral"><span class="swatch aral-bed-swatch"></span>Exposed Aral bed</li>
</ul>
<p class="map-legend-note" id="{uid}-class-note">{ADAPTIVE_NOTE}</p>
<p class="map-legend-note" id="{uid}-mode-note"></p>
<p class="source">Boundaries: candidate research boundaries, not official administrative boundaries.</p>
<div id="{uid}-source">{source_line("nsc2026", regional=True)}</div>
</figure>
<p class="dataset-note">2026 census (final results) publishes seven named groups + other; groups named only in the 2021 estimate (for example Tatars, Koreans and Ukrainians) are inside “Other ethnic groups” in 2026 — not separately published, never zero. The 2021 estimate and the 2026 census are different measurements; switching dataset is not a trend.</p>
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
    breaks = adaptive_breaks(list(values.values()), "share")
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
            f'stroke="{MAP_PALETTE[cls]}"/>'
            f'<path class="region-outline" '
            f'd="{_outline_path(rings, prec=0)}"/></a>')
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
    legend_items = [_legend_items(list(values.values()), breaks, adaptive=True)]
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
<div class="map-controls">
  {controls_ds}
  <div><label for="{uid}-measure">Show</label>
  <select id="{uid}-measure">
    <option value="share" selected>Share of region (%)</option>
    <option value="count">Count (persons)</option>
  </select></div>
  {classification_control(uid)}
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
<noscript><style>.map-controls{{display:none}}</style><p class="map-note">Interactive controls need JavaScript; the map and list show the default view for this group.</p></noscript>
<p class="visually-hidden" role="status" id="{uid}-status"></p>
<ul class="map-legend" id="{uid}-legend" aria-label="Map legend, value classes">
{''.join(legend_items)}
<li class="legend-aral"><span class="swatch aral-water-swatch"></span>Aral Sea water</li>
<li class="legend-aral"><span class="swatch aral-bed-swatch"></span>Exposed Aral bed</li>
</ul>
</div>
</div>
<p class="map-legend-note" id="{uid}-class-note">{ADAPTIVE_NOTE}</p>
<p class="source">Boundaries: candidate research boundaries, not official administrative boundaries.</p>
<div id="{uid}-source">{source_line(default_key, regional=True)}</div>
</figure>
{csv_link(f"charts/community-{SLUG[gid]}.csv", 2)}
<script type="application/json" id="{uid}-data">{json.dumps(data, separators=(",", ":"), ensure_ascii=False)}</script>
</section>"""

# ---------------------------------------------------------- historical ----
def hist_source_line(census=None, depth=1):
    """Short in-place label only (dataset, denominator, reference
    date, territory). Full citation, attribution and licence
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
              f'y2="{ph - pad_b}" stroke="#8A5A24" stroke-width="1.6" '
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
                      f'y2="{yy2:.1f}" stroke="#006D77" '
                      f'stroke-width="1.6" stroke-dasharray="{dash}">'
                      f'</line>')
        for year, val in pts:
            x, y = xy(year, val)
            el.append(f'<circle class="hist-point" data-year="{year}" '
                      f'data-cx="{x:.1f}" cx="{x:.1f}" cy="{y:.1f}" '
                      f'r="3.6" fill="#102A43"></circle>')
            anchor = "end" if year == 2026 else "middle"
            el.append(f'<text x="{x:.1f}" y="{y - 7:.1f}" '
                      f'text-anchor="{anchor}" font-size="10.5" '
                      f'fill="currentColor">{share(val)}</text>')
        x, y = xy(2021, est)
        el.append(f'<rect class="hist-point hist-point-est" '
                  f'data-year="2021" data-cx="{x:.1f}" x="{x - 4:.1f}" '
                  f'y="{y - 4:.1f}" width="8" height="8" fill="#ffffff" '
                  f'stroke="#102A43" stroke-width="1.8"></rect>')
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


def source_line(key, denominator=None, regional=False):
    """One compact line per visual: source, denominator, reference
    date, link to the full references in About (#sources). Not the
    old citation blocks (Sobir, 2026-12-26). __ABOUT_SOURCES__ is
    resolved to a depth-correct relative href in write()."""
    ds = DS[key]
    denom = denominator if denominator is not None else ds["denominator"]
    if regional:
        # Regional shares use each region's own denominator; the
        # national total is context, not the denominator (external
        # review 2026-12-26, point 2.3).
        return (f'<p class="source"><span>Source: '
                f'{esc(SOURCE_SHORT[key])}</span> · '
                f"<span>Share of each region's population</span> · "
                f'<span>National total</span>: '
                f'<span>{fmt(denom)}</span> · '
                f'<span>{esc(ds["reference_date"])}</span> · '
                f'<a href="__ABOUT_SOURCES__">About</a></p>')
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
licence status). Regional (oblast) historical tables were not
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


def status_chips(depth=1):
    """Compact dataset-status chips linking to About notes,
    replacing repeated warning paragraphs (external review)."""
    p = "../" * depth
    chips = [("1926 · historical boundaries", "notes-on-use"),
             ("1939 · historical classification", "notes-on-use"),
             ("2021 · administrative estimate", "notes-on-use"),
             ("2026 · census, final", "sources")]
    items = "".join(
        f'<li><a class="chip" href="{p}about/#{anchor}">{esc(label)}</a></li>'
        for label, anchor in chips)
    return (f'<ul class="status-chips" aria-label="Dataset status">'
            f'{items}</ul>')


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
         "Regional map on the home page (candidate "
         "research boundaries)"],
        ["2026 census, final results (NSC tables 2.1/2.3/2.4/2.10)",
         "Published here (7 named groups + other)",
         "Published here (14 territorial units)",
         "Not released in the sources used — pending release",
         "Regional map on the home page (candidate "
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
# Six-item navigation (Phase 2.3): every existing route is preserved;
# Regions / Trends / Historical districts 1939 / Languages group under
# Explore Atlas in a dropdown whose links are always in the DOM
# (hover/focus-within on desktop, expanded list in the mobile menu).
NAV = [("Home", "", ()),
       ("Explore Atlas", "atlas/",
        (("Regions", "regions/"),
         ("Compare regions", "compare/"),
         ("Trends and comparison", "trends/"),
         ("Historical explorer", "explorer/"),
         ("Historical districts 1939", "districts-1939/"),
         ("Languages", "languages/"))),
       ("Communities", "communities/", ()),
       ("Analysis", "analysis/", ()),
       ("Research & Data", "research/", ()),
       ("About", "about/", ())]

LAST_VERIFIED = "26 December 2026"

LOGO = ('<svg class="logo" viewBox="0 0 48 48" aria-hidden="true" '
        'focusable="false"><path d="M6 38a18 18 0 0 1 36 0" fill="none" '
        'stroke="#102A43" stroke-width="4"/><path d="M13 38a11 11 0 0 1 '
        '22 0" fill="none" stroke="#006D77" stroke-width="4"/>'
        '<path d="M20 38a4 4 0 0 1 8 0" fill="none" stroke="#159E9C" '
        'stroke-width="4"/><path d="M4 43h40" stroke="#B88942" '
        'stroke-width="3"/></svg>')


def page(depth, current, title, description, body, extra_js=None):
    p = "../" * depth
    items = []
    for label, path, subs in NAV:
        sub_current = any(sp == current for _, sp in subs)
        cls = ' class="has-sub"' if subs else ""
        cur = (' aria-current="page"' if path == current else
               ' class="is-current"' if sub_current else "")
        sub_html = ""
        if subs:
            sub_html = '<ul class="sub">' + "".join(
                f'<li><a href="{p}{sp}"'
                f'{" aria-current=\"page\"" if sp == current else ""}>'
                f'{esc(sl)}</a></li>' for sl, sp in subs) + "</ul>"
        items.append(f'<li{cls}><a href="{p}{path or "./"}"{cur}>'
                     f'{esc(label)}</a>{sub_html}</li>')
    nav = "".join(items)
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
    <a class="brand" href="{p}./">{LOGO}<span class="brand-text"><span class="title">{esc(LOCALE['site_title'])}</span><span class="subtitle">{esc(LOCALE['site_subtitle'])}</span></span></a>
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
    <p class="lang">{langs}</p>
  </div>
  <input class="nav-toggle" type="checkbox" id="nav-toggle">
  <label class="nav-toggle-label" for="nav-toggle">Menu</label>
  <nav class="main" aria-label="{esc(LOCALE['nav_label'])}"><ul>{nav}</ul></nav>
</div></header>
<main id="main" tabindex="-1"><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
<p>{esc(LOCALE['independent_notice'])}</p>
<nav class="footer-links" aria-label="Footer">
<a href="{p}research/#methodology">Methodology</a>
<a href="{p}about/#sources">How to cite</a>
<a href="{p}about/#sources">Sources &amp; licences — About</a>
<a href="{p}research/#corrections">Corrections</a>
<a href="https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ">GitHub</a>
</nav>
<p class="footer-meta">Sobir Shukurov · <a href="https://orcid.org/0000-0002-2561-3589">ORCID 0000-0002-2561-3589</a> · Data last verified: {LAST_VERIFIED}</p>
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
    return (f'<section id="composition" aria-label="Composition today">'
            f'<figure class="chart"><figcaption>Ethnic composition, '
            f'2026 census (final results)</figcaption>{chart}'
            f'{source_line("nsc2026")}</figure>'
            f'{tbl}'
            f'{csv_link("charts/home-composition-2026.csv", 0)}'
            f'<p>“Other ethnic groups” is the published residual '
            f'category: every group not among the seven named, '
            f'including groups named in the 2021 administrative '
            f'estimate such as Tatars, Koreans and Ukrainians. Their '
            f'absence as separate lines is a publication truncation, '
            f'not a disappearance, and never a zero.</p></section>')


def key_stats():
    """Homepage key figures, generated from the published data files
    (never typed in): 2026 census denominator, census span, mapped
    territorial units, 1939 district/city units."""
    years = [c["year"] for c in HIST_CENSUSES] + [2026]
    stats = [
        (fmt(NSC["denominator"]),
         "Population, 2026 census (final results)"),
        (f"{min(years)}–{max(years)}", "Years covered by censuses"),
        (fmt(len(REGIONS)), "Territorial units mapped"),
        (fmt(DIST["units_total"]),
         "Historical districts and cities, 1939"),
    ]
    items = "".join(
        f'<li><span class="value">{esc(v)}</span>'
        f'<span class="label">{esc(label)}</span></li>'
        for v, label in stats)
    return f'<ul class="key-stats" aria-label="Key figures">{items}</ul>'


def discover():
    cards = [
        ("Composition today", "#composition",
         "Seven named groups and the published residual in the 2026 "
         "census final results — and why the residual is not a "
         "disappearance."),
        ("Diversity by region", "analysis/#diversity",
         "Fractionalization and Shannon diversity for the 14 "
         "territorial units, computed separately for each dataset."),
        ("Where groups concentrate", "analysis/#concentration",
         "Location quotients show where each named group is most "
         "concentrated relative to its national share."),
        ("A century of censuses", "trends/",
         "National series from 1926 to 1989 and 2026, with territory "
         "and classification breaks stated, never interpolated."),
        ("Urban and rural", "analysis/#urban-rural",
         "Urban share and sex composition by named group in the 2026 "
         "census final results."),
    ]
    items = "".join(
        f'<div class="card"><h3><a href="{href}">{esc(title)}</a></h3>'
        f'<p>{esc(text)}</p></div>' for title, href, text in cards)
    return (f'<h2>Discover the atlas</h2>'
            f'<div class="discover-grid">{items}</div>')


def census_timeline():
    """Census years as filled markers; the 2021 administrative
    estimate as a hollow gold marker, always labelled not a census."""
    items = []
    for c in HIST_CENSUSES:
        items.append((c["year"], "Census", False))
    items.append((2021, "Administrative estimate (not a census)", True))
    items.append((2026, "Census (final results)", False))
    items.sort()
    lis = "".join(
        f'<li{" class=\"is-estimate\"" if est else ""}>'
        f'<span class="marker" aria-hidden="true"></span>'
        f'<a href="trends/"><span class="year">{year}</span>'
        f'<span class="kind">{esc(kind)}</span></a></li>'
        for year, kind, est in items)
    return (f'<h2>Census timeline</h2>'
            f'<ol class="timeline">{lis}</ol>'
            f'<p class="timeline-note">Census years are observations; '
            f'2021 is an administrative estimate, not a census, and '
            f'is never joined to the census series.</p>')


def featured_findings():
    """Evidence-linked findings computed from the 2026 published
    aggregates; descriptive only, no causal claims."""
    f_by_region = {r: _diversity(NSC, r)[0] for r in REGIONS}
    most = max(f_by_region, key=f_by_region.get)
    least = min(f_by_region, key=f_by_region.get)
    nat_uz = NSC["national"]["eth_uzbek"]["share_pct"]
    kk = NSC["regional"]["Republic of Karakalpakstan"]["groups"]
    majority = sum(
        1 for r in REGIONS
        if NSC["regional"][r]["groups"]["eth_uzbek"]["share_pct"] > 50)
    urb = NSC["urban_rural_national"]
    ru_urb = 100 * urb["eth_russian"]["urban"] / urb["eth_russian"]["total"]
    kg_urb = 100 * urb["eth_kyrgyz"]["urban"] / urb["eth_kyrgyz"]["total"]
    cards = [
        ("Diversity is regional",
         f"{most} is the most diverse territorial unit in the 2026 "
         f"census final results (fractionalization "
         f"F = {f_by_region[most]:.3f} on eight published categories, "
         f"a truncation lower bound); {least} is the least diverse "
         f"(F = {f_by_region[least]:.3f}).",
         "analysis/#diversity", "Regional diversity in Analysis"),
        ("A majority almost everywhere",
         f"Uzbeks are {share(nat_uz)}% of the national population in "
         f"2026 and a majority in {majority} of the 14 territorial "
         f"units; in the Republic of Karakalpakstan they are "
         f"{share(kk['eth_uzbek']['share_pct'])}%, alongside "
         f"Karakalpaks at {share(kk['eth_karakalpak']['share_pct'])}%.",
         "regions/republic-of-karakalpakstan/",
         "Republic of Karakalpakstan profile"),
        ("Urbanisation differs by group",
         f"{share(ru_urb)}% of Russians counted in 2026 lived in "
         f"urban areas, against {share(kg_urb)}% of Kyrgyz.",
         "analysis/#urban-rural", "Urban share in Analysis"),
    ]
    items = "".join(
        f'<div class="card finding"><h3>{esc(title)}</h3>'
        f'<p>{esc(text)}</p>'
        f'<p class="finding-link"><a href="{href}">{esc(link)}</a></p>'
        f'</div>' for title, text, href, link in cards)
    return (f'<h2>Featured findings</h2>'
            f'<div class="findings-grid">{items}</div>'
            f'{source_line("nsc2026")}')


def home():
    body = f"""
<section class="hero">
<h1>A Century of Ethnic Diversity in Uzbekistan</h1>
<p class="hero-slogan">One homeland, many peoples</p>
<p class="hero-support">More than 130 nationalities share one homeland at the heart of the Silk Road. From the 1926 census to the 2026 census final results, presented on 13 November 2026, this atlas traces how its peoples have been counted and named — every figure tied to its source. <a href="about/#introduction">Read the introduction</a></p>
<p class="hero-actions"><a class="btn btn-primary" href="#home-map-block">Explore Atlas</a><a class="btn btn-secondary" href="compare/">Compare Data</a><a class="btn btn-secondary" href="research/#downloads">Download Data</a></p>
</section>
{key_stats()}
{territorial_map("home-map", 0)}
{composition_2026()}
{discover()}
{census_timeline()}
{featured_findings()}
{cite_block('Ethnic composition of Uzbekistan')}"""
    return write("index.html", page(0, "", "Home",
                 "Historical Ethnodemographic Atlas of Uzbekistan: "
                 "historical censuses 1926-1989, 2026 census final "
                 "ethnic composition and the 2021 administrative "
                 "estimate, with licences and coverage.",
                 body, extra_js="map.js"))


def atlas():
    body = f"""
<h1>Explore Atlas</h1>
<p class="lede">Explore ethnic composition by territorial unit:
choose a dataset, indicator and group, then select a region for
its panel. What is mapped, what is not, and why is stated below
the map.</p>
{territorial_map("atlas-map", 1)}
<h2>Data coverage</h2>
{status_chips()}
{coverage_table()}
{historical_notice()}
{district_notice()}
{cite_block('Atlas — territorial map')}"""
    return write("atlas/index.html", page(1, "atlas/", "Atlas",
                 "Interactive territorial map of ethnic composition "
                 "by the 14 territorial units: 2026 census final "
                 "results and the 2021 administrative estimate, "
                 "with coverage and method.",
                 body, extra_js="map.js"))


# ------------------------------------------------- analytics (2.7) ----
# Indices computed only from the published aggregates. F, Shannon H,
# effective number exp(H), HHI = sum(s_i^2) = 1 - F and composition
# concentration CR1/CR3/CR5 describe the as-published category list
# (k stated; 2026 k = 8 is a truncation lower bound, never compared
# with 2021 k = 22). Group concentration CR1/CR3/CR5 is the share of
# the group's national count living in its 1/3/5 largest regions.
# The dissimilarity index D per group compares the group's
# distribution across the 14 territorial units with the distribution
# of everyone else: a distributional measure across large regions,
# NOT neighbourhood segregation. The residual "Other ethnic groups"
# is an aggregated remainder, never a community; where it appears in
# a composition table it is labelled as published.
def _indices(counts):
    """(F, H, effective, HHI, CR1, CR3, CR5, k) from counts."""
    total = sum(counts)
    shares = sorted((c / total for c in counts), reverse=True)
    hhi = sum(x * x for x in shares)
    h = -sum(x * _math.log(x) for x in shares if x > 0)
    return (1 - hhi, h, _math.exp(h), hhi, shares[0],
            sum(shares[:3]), sum(shares[:5]), len(shares))


def _region_indices(ds, region=None):
    if region is None:
        return _indices([v["count"] for v in ds["national"].values()])
    return _indices([v["count"] for v in
                     ds["regional"][region]["groups"].values()])


def _lq(ds, gid, region):
    nat = ds["national"][gid]["share_pct"]
    return ds["regional"][region]["groups"][gid]["share_pct"] / nat


def _group_concentration(ds, gid):
    """CR1/CR3/CR5 of the group's count across regions, dissimilarity
    D vs everyone else across the 14 units, peak-LQ region, leading
    regions by count and by within-region share."""
    total = ds["national"][gid]["count"]
    counts = {r: ds["regional"][r]["groups"][gid]["count"]
              for r in REGIONS}
    ranked_count = sorted(REGIONS, key=lambda r: -counts[r])
    ranked_share = sorted(
        REGIONS,
        key=lambda r: -ds["regional"][r]["groups"][gid]["share_pct"])
    cr = [sum(counts[r] for r in ranked_count[:n]) / total
          for n in (1, 3, 5)]
    rest_total = ds["denominator"] - total
    d = 0.5 * sum(
        abs(counts[r] / total
            - (ds["regional"][r]["denominator"] - counts[r])
            / rest_total) for r in REGIONS)
    peak = max(REGIONS, key=lambda r: _lq(ds, gid, r))
    return {"cr1": cr[0], "cr3": cr[1], "cr5": cr[2], "d": d,
            "peak_region": peak, "peak_lq": _lq(ds, gid, peak),
            "by_count": ranked_count, "by_share": ranked_share,
            "counts": counts, "total": total}


def method_note(interpretation, formula, limitations):
    """One collapsible note per visual: plain interpretation,
    formula, limitations. Source line, denominator and year stay in
    the single source line under the visual itself."""
    return (f'<details class="method-note"><summary>How to read '
            f'this</summary><p>{esc(interpretation)}</p>'
            f'<p><strong>Formula:</strong> {esc(formula)}</p>'
            f'<p><strong>Limitations:</strong> '
            f'{esc(limitations)}</p></details>')


HEAT_SEQ = ["#E6F2F2", "#BFE0DE", "#7FBFBF", "#2E8B8B", "#006D77"]
HEAT_DIV = ["#C98A3D", "#E8DCC0", "#E6F2F2", "#2E8B8B", "#102A43"]


def _heat_cell(value, breaks, palette, text):
    cls = sum(1 for b in breaks if value >= b)
    fg = "#FFFFFF" if cls >= 3 else "#172B4D"
    return (f'<td class="num heat" style="background:'
            f'{palette[cls]};color:{fg}">{text}</td>')


def matrix_table(caption, col_groups, cell_fn):
    """Region x community matrix (heatmap / LQ matrix). cell_fn(gid,
    region) returns the full <td> html. Exact values are the cell
    text; shading encodes value only, no group colours."""
    head = "".join(f'<th scope="col" class="num">{esc(LABEL[g])}</th>'
                   for g in col_groups)
    rows = []
    for r in REGIONS:
        cells = "".join(cell_fn(g, r) for g in col_groups)
        rows.append(f'<tr><th scope="row"><a href="../regions/'
                    f'{slug(r)}/">{esc(r)}</a></th>{cells}</tr>')
    return (f'<div class="table-scroll" tabindex="0" role="region" '
            f'aria-label="Scrollable table: {esc(caption)}">'
            f'<table class="matrix"><caption>{esc(caption)}'
            f'</caption><thead><tr><th scope="col">Territorial unit'
            f'</th>{head}</tr></thead><tbody>{"".join(rows)}'
            f'</tbody></table></div>')


def diversity_choropleth():
    """Static F choropleth, 2026 census (fixed F breaks, the same
    thresholds as map mode M05 fixed classification), linking to the
    interactive atlas map in fractionalisation mode."""
    values = {r: _region_indices(NSC, r)[0] for r in REGIONS}
    breaks = [0.1, 0.2, 0.3, 0.45]
    shapes, labels = [], []
    aral_bed = (f'<path class="aral-bed" '
                f'd="{_path_mini(BOUND["aral"]["dry"])}"/>')
    aral_water = (f'<path class="aral-water" '
                  f'd="{_path_mini(BOUND["aral"]["water"])}"/>')
    for region in REGIONS:
        rings = BOUND["regions"][REGION_CODE[region]]["rings"]
        cls = _class(values[region], breaks)
        title = (f"{region}: fractionalization F "
                 f"{values[region]:.3f}, 2026 census (final "
                 f"results, eight published categories). Open "
                 f"region profile.")
        shapes.append(
            f'<a class="map-region" href="../regions/{slug(region)}/" '
            f'data-region="{esc(region)}" aria-label="{esc(title)}">'
            f'<title>{esc(title)}</title>'
            f'<path d="{_path_mini(rings)}" fill="{MAP_PALETTE[cls]}" '
            f'stroke="{MAP_PALETTE[cls]}"/>'
            f'<path class="region-outline" '
            f'd="{_outline_path(rings, prec=0)}"/></a>')
        cx, cy = _xy(*LABEL_POS[region])
        labels.append(f'<text class="map-label" x="{cx:.0f}" '
                      f'y="{cy:.0f}" text-anchor="middle">'
                      f'{esc(SHORT[region])}</text>')
    counts = [0] * 5
    for v in values.values():
        counts[_class(v, breaks)] += 1
    edges = ["<0.10", "0.10–<0.20", "0.20–<0.30", "0.30–<0.45",
             "≥0.45"]
    legend = "".join(
        f'<li><span class="swatch" style="background:'
        f'{MAP_PALETTE[i]}"></span>{edges[i]} (n={counts[i]})</li>'
        for i in range(5))
    return f"""
<figure class="chart map-figure">
<figcaption>Fractionalization F by territorial unit, 2026 census
(final results, eight published categories — truncation lower
bound)</figcaption>
<div class="map-wrap">
<svg class="territorial-map" viewBox="0 0 960 {MAP_H}" role="group"
 aria-label="Map of fractionalization F by territorial unit, 2026
 census final results. Each region is a link to its profile; exact
 values are in the ranking table above.">
{aral_bed}{''.join(shapes)}{aral_water}{''.join(labels)}
</svg>
</div>
<ul class="map-legend" aria-label="Map legend, value classes">{legend}
<li class="legend-aral"><span class="swatch aral-water-swatch"></span>Aral Sea water</li>
<li class="legend-aral"><span class="swatch aral-bed-swatch"></span>Exposed Aral bed</li>
</ul>
<p class="map-legend-note">Fixed breaks, comparable across selections. Boundaries: candidate research boundaries, not official administrative boundaries.</p>
{source_line("nsc2026", regional=True)}
<p><a href="../atlas/?dataset=nsc2026&amp;mode=fractionalisation">Open this indicator on the interactive atlas map</a></p>
</figure>"""


def concentration_curves():
    """Cumulative concentration curves, 2026 named groups: regions
    ranked by location quotient (descending); x = cumulative share
    of the national population, y = cumulative share of the group.
    The diagonal is a distribution exactly proportional to
    population. Lines differ by dash pattern and direct label only —
    no colour is assigned to any group. The residual is excluded:
    it is an aggregate, not a community."""
    width, height = 720, 440
    pad_l, pad_b, pad_t, pad_r = 52, 44, 18, 150
    pw, ph = width - pad_l - pad_r, height - pad_t - pad_b
    dashes = ["", "7 3", "2 3", "10 3 2 3", "4 2", "12 4", "6 2 2 2"]
    el = []
    for frac in (0, 0.25, 0.5, 0.75, 1.0):
        x = pad_l + pw * frac
        y = pad_t + ph * (1 - frac)
        el.append(f'<line x1="{pad_l}" y1="{y:.0f}" '
                  f'x2="{pad_l + pw}" y2="{y:.0f}" '
                  f'stroke="currentColor" stroke-width="0.5" '
                  f'opacity="0.35"></line>'
                  f'<text x="{pad_l - 6}" y="{y + 4:.0f}" '
                  f'text-anchor="end" font-size="11" '
                  f'fill="currentColor">{int(frac * 100)}</text>'
                  f'<text x="{x:.0f}" y="{pad_t + ph + 18}" '
                  f'text-anchor="middle" font-size="11" '
                  f'fill="currentColor">{int(frac * 100)}</text>')
    el.append(f'<line x1="{pad_l}" y1="{pad_t + ph}" '
              f'x2="{pad_l + pw}" y2="{pad_t}" stroke="#8A5A24" '
              f'stroke-width="1.4" stroke-dasharray="3 3"></line>')
    for i, gid in enumerate(NAMED_2026):
        ranked = sorted(REGIONS, key=lambda r: -_lq(NSC, gid, r))
        total = NSC["national"][gid]["count"]
        pts = [(0.0, 0.0)]
        cx = cy = 0.0
        for r in ranked:
            cx += NSC["regional"][r]["denominator"] / NSC["denominator"]
            cy += (NSC["regional"][r]["groups"][gid]["count"]
                   / total)
            pts.append((cx, cy))
        path = "M" + "L".join(
            f"{pad_l + pw * x:.1f},{pad_t + ph * (1 - y):.1f}"
            for x, y in pts)
        dash = (f' stroke-dasharray="{dashes[i]}"'
                if dashes[i] else "")
        el.append(f'<path d="{path}" fill="none" stroke="#006D77" '
                  f'stroke-width="2"{dash}></path>')
        # direct label at the curve's steepest early point
        lx, ly = pts[1]
        el.append(f'<text x="{pad_l + pw + 8}" '
                  f'y="{pad_t + 14 + i * 20}" font-size="12.5" '
                  f'fill="currentColor">{esc(LABEL[gid])}</text>'
                  f'<line x1="{pad_l + pw + 2}" '
                  f'y1="{pad_t + 10 + i * 20}" '
                  f'x2="{pad_l + pw + 6}" '
                  f'y2="{pad_t + 10 + i * 20}" stroke="#006D77" '
                  f'stroke-width="2"{dash}></line>')
    el.append(f'<text x="{pad_l + pw / 2:.0f}" '
              f'y="{height - 4}" text-anchor="middle" '
              f'font-size="12" fill="currentColor">Cumulative share '
              f'of national population (%)</text>'
              f'<text x="14" y="{pad_t + ph / 2:.0f}" '
              f'text-anchor="middle" font-size="12" '
              f'fill="currentColor" transform="rotate(-90 14 '
              f'{pad_t + ph / 2:.0f})">Cumulative share of group '
              f'(%)</text>')
    return (f'<div class="chart-scroll" tabindex="0" role="region" '
            f'aria-label="Scrollable chart. Concentration curves, '
            f'2026 census final results.">'
            f'<svg viewBox="0 0 {width} {height}" role="img" '
            f'focusable="false" aria-label="Concentration curves '
            f'for the seven groups named in the 2026 census: '
            f'cumulative share of each group against cumulative '
            f'share of the national population, regions ranked by '
            f'location quotient. The dashed diagonal is a '
            f'distribution proportional to population. Exact '
            f'values are in the downloadable data.">'
            + "".join(el) + "</svg></div>")


def stacked_urban_chart():
    """100% stacked urban/rural bars per named group, 2026 national
    (table 2.4). Two shades of the same hue; no group colours."""
    urb = NSC["urban_rural_national"]
    order = sorted(NAMED_2026,
                   key=lambda g: -urb[g]["urban"] / urb[g]["total"])
    label_w, bar_w, row_h = 205, 400, 30
    width, height = 720, row_h * len(order) + 30
    out = [f'<div class="chart-scroll" tabindex="0" role="region" '
           f'aria-label="Scrollable chart. Urban and rural shares '
           f'by group, 2026 census final results.">',
           f'<svg viewBox="0 0 {width} {height}" role="img" '
           f'focusable="false" aria-label="Stacked bars of the '
           f'urban and rural share of each group named in the 2026 '
           f'census, national. Exact values are in the data table '
           f'below.">']
    for i, gid in enumerate(order):
        y = i * row_h + 4
        u = 100 * urb[gid]["urban"] / urb[gid]["total"]
        uw = bar_w * u / 100
        out.append(f'<text x="{label_w - 8}" y="{y + 16}" '
                   f'text-anchor="end" font-size="13" '
                   f'fill="currentColor">{esc(LABEL[gid])}</text>'
                   f'<rect x="{label_w}" y="{y}" width="{uw:.1f}" '
                   f'height="20" fill="#006D77"></rect>'
                   f'<rect x="{label_w + uw:.1f}" y="{y}" '
                   f'width="{bar_w - uw:.1f}" height="20" '
                   f'fill="#BFE0DE"></rect>'
                   f'<text x="{label_w + bar_w + 8}" y="{y + 16}" '
                   f'font-size="13" fill="currentColor">'
                   f'{share(u)}%</text>')
    out.append(f'<rect x="{label_w}" y="{height - 22}" width="14" '
               f'height="12" fill="#006D77"></rect>'
               f'<text x="{label_w + 20}" y="{height - 11}" '
               f'font-size="12" fill="currentColor">Urban</text>'
               f'<rect x="{label_w + 90}" y="{height - 22}" '
               f'width="14" height="12" fill="#BFE0DE"></rect>'
               f'<text x="{label_w + 110}" y="{height - 11}" '
               f'font-size="12" fill="currentColor">Rural</text>')
    out.append("</svg></div>")
    return "".join(out)


def sex_ratio_chart():
    """Women per 100 men by named group, 2026 national (table 2.3),
    with the parity line at 100."""
    sex = NSC["sex_national"]
    order = sorted(NAMED_2026,
                   key=lambda g: -sex[g]["women"] / sex[g]["men"])
    items = [(LABEL[g], 100 * sex[g]["women"] / sex[g]["men"],
              f"{100 * sex[g]['women'] / sex[g]['men']:.1f}")
             for g in order]
    return bar_chart(
        items, "Ranked bar chart of women per 100 men for each "
        "group named in the 2026 census final results, national. "
        "Exact values are in the data table below.",
        max_value=125, sequential=True)


def historical_indices():
    """[(label, year, kind, k, denominator, F, H, eff, HHI)] for
    every published national observation. Historical rows use the
    full published category list; 2021/2026 use as-published lists.
    Values across rows are not comparable (k and territory differ)."""
    out = []
    for census in HIST_CENSUSES:
        idx = _indices([r["count"] for r in census["rows"]])
        out.append((f"{census['year']} census", census["year"],
                    "census", census["categories"],
                    census["denominator"], idx))
    for key, year in (("egov2021", 2021), ("nsc2026", 2026)):
        ds = DS[key]
        out.append((ds["kind_label"], year, ds["kind"],
                    len(ds["national"]), ds["denominator"],
                    _region_indices(ds)))
    return out


def historical_indices_chart():
    """F and H at each published observation: census points joined
    by dashed guide lines only, the 2021 estimate as a separate
    square marker, k printed under every point. Nothing exists
    between observations; nothing is interpolated."""
    rows = historical_indices()
    panels = []
    for pos, name in ((0, "Fractionalization F"),
                      (1, "Shannon diversity H")):
        pw, ph, pad_l, pad_b, pad_t = 720, 260, 48, 52, 26
        vals = [r[5][pos] for r in rows]
        ymax = max(vals) * 1.18
        def xy(year, val):
            x = pad_l + (pw - pad_l - 16) * (year - 1926) / 100
            y = pad_t + (ph - pad_t - pad_b) * (1 - val / ymax)
            return x, y
        el = [f'<text x="{pad_l}" y="16" font-size="14" '
              f'font-weight="bold" fill="currentColor">'
              f'{esc(name)}</text>']
        for frac in (0, 0.5, 1.0):
            val = ymax / 1.18 * frac
            _, gy = xy(1926, val)
            el.append(f'<line x1="{pad_l}" y1="{gy:.1f}" '
                      f'x2="{pw - 16}" y2="{gy:.1f}" '
                      f'stroke="currentColor" stroke-width="0.5" '
                      f'opacity="0.35"></line>'
                      f'<text x="{pad_l - 5}" y="{gy + 4:.1f}" '
                      f'text-anchor="end" font-size="11" '
                      f'fill="currentColor">{val:.2f}</text>')
        census_pts = [(r[1], r[5][pos]) for r in rows
                      if r[2] == "census"]
        for (y1, v1), (y2, v2) in zip(census_pts, census_pts[1:]):
            x1, yy1 = xy(y1, v1)
            x2, yy2 = xy(y2, v2)
            dash = "2 4" if y1 == 1989 else "5 3"
            el.append(f'<line x1="{x1:.1f}" y1="{yy1:.1f}" '
                      f'x2="{x2:.1f}" y2="{yy2:.1f}" '
                      f'stroke="#006D77" stroke-width="1.6" '
                      f'stroke-dasharray="{dash}"></line>')
        for label, year, kind, k, denom, idx in rows:
            x, y = xy(year, idx[pos])
            anchor = "end" if year >= 2021 else "middle"
            if kind == "census":
                el.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" '
                          f'r="4" fill="#102A43"></circle>')
            else:
                el.append(f'<rect x="{x - 4.5:.1f}" '
                          f'y="{y - 4.5:.1f}" width="9" height="9" '
                          f'fill="#ffffff" stroke="#102A43" '
                          f'stroke-width="1.8"></rect>')
            el.append(f'<text x="{x:.1f}" y="{y - 9:.1f}" '
                      f'text-anchor="{anchor}" font-size="11.5" '
                      f'fill="currentColor">{idx[pos]:.3f}</text>'
                      f'<text x="{x:.1f}" y="{ph - pad_b + 17}" '
                      f'text-anchor="{anchor}" font-size="11" '
                      f'fill="currentColor">{year}</text>'
                      f'<text x="{x:.1f}" y="{ph - pad_b + 33}" '
                      f'text-anchor="{anchor}" font-size="10" '
                      f'fill="currentColor">k={k}</text>')
        panels.append(
            f'<div class="chart-scroll" tabindex="0" role="region" '
            f'aria-label="Scrollable chart. {esc(name)} at each '
            f'published observation.">'
            f'<svg viewBox="0 0 {pw} {ph}" role="img" '
            f'focusable="false" aria-label="{esc(name)} at each '
            f'census 1926 to 2026 with the 2021 administrative '
            f'estimate as a separate square marker; published '
            f'category count k under each point. Values are not '
            f'comparable across different k. Exact values are in '
            f'the data table below.">' + "".join(el)
            + "</svg></div>")
    return "".join(panels)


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


def _latest_key(gid):
    """Latest dataset in which the group is separately published:
    2026 census for the seven named groups (+ residual), otherwise
    the 2021 administrative estimate. Never a fabricated 2026
    value for a truncated group."""
    return "nsc2026" if gid in NSC["national"] else "egov2021"


def profile_summary(group):
    gid, label = group["id"], group["label"]
    key = _latest_key(gid)
    ds = DS[key]
    nat = ds["national"][gid]
    conc = _group_concentration(ds, gid)
    stats = [
        (fmt(nat["count"]),
         f"Latest separately published population — "
         f"{ds['kind_label']}"),
        (f"{share(nat['share_pct'])}%",
         "Share of the national population in that dataset"),
        (f"{conc['peak_lq']:.2f}",
         "Peak location quotient (region in the concentration "
         "section below)"),
        (f"{conc['d']:.3f}",
         "Dissimilarity D across the 14 territorial units in "
         "that dataset"),
    ]
    items = "".join(
        f'<li><span class="value">{esc(v)}</span>'
        f'<span class="label">{esc(t)}</span></li>'
        for v, t in stats)
    note = ""
    if key == "egov2021":
        note = ("<p>This group is not separately published in "
                "the 2026 census final ethnic tables (seven named "
                f"groups + other); the latest separately published "
                f"figure is therefore the 2021 administrative "
                f"estimate above. In 2026 they are inside “Other "
                f"ethnic groups” — a publication truncation, never "
                f"zero.</p>")
    elif gid == "eth_other":
        note = ("<p>The figures above describe the published "
                "residual aggregate, not a community.</p>")
    return (f'<ul class="key-stats" aria-label="Profile summary">'
            f'{items}</ul>{note}')


def names_section(group):
    """Documented names only: source labels as published and the
    original historical category labels. Nothing is invented or
    relabelled; a label that was not equated with the group (for
    example «цыгане» for Lyuli) is named as not equated."""
    gid, label = group["id"], group["label"]
    rows = [[esc("Display name on this site"), esc(label)],
            [esc("Source label, 2021 administrative estimate"),
             f'<span lang="uz">{esc(group["source_labels"]["egov2021"])}</span>']]
    if group["source_labels"].get("nsc2026"):
        rows.append([esc("Source label, 2026 census (final results)"),
                     esc(group["source_labels"]["nsc2026"])])
    else:
        rows.append([esc("Source label, 2026 census (final results)"),
                     NSP])
    seen = []
    for census, row in hist_profile_rows(gid):
        if row and row["original_label"] not in seen:
            seen.append(row["original_label"])
            rows.append([
                esc(f"Historical published label, {census['year']} "
                    f"census"),
                f'<span lang="ru">{esc(row["original_label"])}</span>'])
    tbl = table("Names and labels as published",
                ["Label", "As published"], rows)
    extra = ""
    if gid == "eth_lyuli":
        extra = ("<p>No historical label is equated with Lyuli "
                 "here: the historical category «цыгане» is a "
                 "different published category and is not merged "
                 "into this profile.</p>")
    elif gid == "eth_other":
        extra = ("<p>“Other ethnic groups” is the residual label "
                 "of each source, defined by what that source "
                 "named separately; it is not an alternative name "
                 "for any community.</p>")
    elif not seen:
        extra = ("<p>No historical census category is equated "
                 "with this group in the published tables used "
                 "here.</p>")
    return (f"<h2>Names and labels</h2>{tbl}"
            f"<p>Original labels are preserved exactly as "
            f"published. Alternative and historical names are "
            f"shown only where a source used them; categories "
            f"that cannot be matched reliably are never silently "
            f"merged or relabelled.</p>{extra}")


def concentration_section(group):
    gid, label = group["id"], group["label"]
    key = _latest_key(gid)
    ds = DS[key]
    conc = _group_concentration(ds, gid)
    summary = table(
        f"Concentration across the 14 territorial units, "
        f"{ds['kind_label']}",
        ["Measure", "Value"],
        [[esc("Share of the group in its largest territorial "
              "unit (CR1)"), f"{share(100 * conc['cr1'])}%"],
         [esc("Share in its 3 largest territorial units (CR3)"),
          f"{share(100 * conc['cr3'])}%"],
         [esc("Share in its 5 largest territorial units (CR5)"),
          f"{share(100 * conc['cr5'])}%"],
         [esc("Dissimilarity D across the 14 territorial units"),
          f"{conc['d']:.3f}"],
         [esc("Peak location quotient"),
          f"{conc['peak_lq']:.2f}"]],
        numeric_cols=(1,))

    def lead_rows(regions):
        out = []
        for r in regions[:5]:
            cell = ds["regional"][r]["groups"][gid]
            out.append([
                f'<a href="../../regions/{slug(r)}/">{esc(r)}</a>',
                fmt(cell["count"]),
                share(100 * cell["count"] / conc["total"]),
                share(cell["share_pct"]),
                f"{_lq(ds, gid, r):.2f}"])
        return out
    headers = [LOCALE["geography"], "Count (persons)",
               "Share of group (%)", "Share of region (%)",
               "Location quotient"]
    by_count = table(
        f"Leading territorial units by count, "
        f"{ds['kind_label']}", headers,
        lead_rows(conc["by_count"]), numeric_cols=(1, 2, 3, 4))
    by_share = table(
        f"Leading territorial units by share of the region's "
        f"population, {ds['kind_label']}", headers,
        lead_rows(conc["by_share"]), numeric_cols=(1, 2, 3, 4))
    residual = ""
    if gid == "eth_other":
        residual = ("<p>These figures describe where the "
                    "aggregated residual is counted, not the "
                    "geography of any one community inside "
                    "it.</p>")
    return f"""
<h2>Concentration, {esc(ds['kind_label'])}</h2>
{summary}
<h3>Leading regions by count</h3>
{by_count}
<h3>Leading regions by share</h3>
{by_share}
{source_line(key, regional=True)}
<p>Dissimilarity D compares this group's distribution across the
14 territorial units with the distribution of everyone else; it is
a distributional measure across large regions, not neighbourhood
segregation. A location quotient above 1 means the group's share
in that region is above its national share. Formulas and the full
matrix are in <a href="../../analysis/#concentration">Analysis</a>.</p>
{residual}"""


def references_section(group):
    gid = group["id"]
    return f"""
<h2>References and downloads</h2>
<ul class="tight">
<li>Full source references, licences and the Demoscope Weekly
attribution and licence status: <a href="../../about/#sources">About — Sources and licences</a>.</li>
<li>Every published observation for this group, with comparability
status: <a href="../../explorer/">Historical explorer</a>.</li>
<li>Methods, formulas and classification notes:
<a href="../../research/#methodology">Research and data — Methodology</a>.</li>
</ul>
{csv_link(f"charts/community-{SLUG[gid]}.csv", 2)}"""



def community_page(group):
    gid, label = group["id"], group["label"]
    e = EGOV["national"].get(gid)
    n = NSC["national"].get(gid)
    src_label = group["source_labels"]["egov2021"]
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
            ["Women per 100 men (2026 census, table 2.3)",
             f"{100 * sex['women'] / sex['men']:.1f}", ""],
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
        tongue_note = ""
        if gid == "eth_other":
            tongue_note = ("<p>No mother-tongue line is published "
                           "for the residual: table 2.10 names the "
                           "seven groups only, and the residual is "
                           "not a language community.</p>")
        extra = f"""
<h2>Sex, residence and mother tongue, 2026 census (final)</h2>
{etbl}{source_line("nsc2026")}
{tongue_note}
<p>Ethnicity and mother tongue are separate census questions; the
mother-tongue line does not redefine the group. See
<a href="../../languages/">Languages</a>.</p>"""
    else:
        extra = f"""
<h2>Sex, residence and mother tongue</h2>
<p>This group is not separately published in the 2026 census
final tables by sex (table 2.3), urban/rural residence (table 2.4)
or mother tongue (table 2.10), and the 2021 administrative estimate
file contains no sex, urban/rural or language split. Those
characteristics are therefore shown as not separately published —
never as zero and never estimated from other groups. Ethnicity and
mother tongue are separate dimensions wherever both are published;
see <a href="../../languages/">Languages</a>.</p>
{source_line("nsc2026")}"""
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
<p class="source">Source label in the 2021 administrative estimate:
<span lang="uz">{esc(src_label)}</span></p>
{other_note}
{profile_summary(group)}
{names_section(group)}
<h2>National count and share</h2>
<figure class="chart"><figcaption>{esc(label)} share of the national
population: 2021 administrative estimate and 2026 census (final
results)</figcaption>{chart}</figure>
{tbl}{both_source_lines()}
{historical_profile_section(gid, label)}
<h2>Regional distribution</h2>
{mini_map(group)}
{rtbl}{both_source_lines()}
{concentration_section(group)}
{extra}
{references_section(group)}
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
        cards.append(f'<div class="card"><h2><a href="{SLUG[gid]}/">'
                     f'{esc(g["label"])}</a></h2><p>{esc(status)}</p></div>')
    body = f"""
<h1>Ethnic communities</h1>
<p class="lede">Profiles for every group published in the 2021
administrative estimate (21 named groups + other) and/or the 2026
census final tables (seven named groups + other), each with its
historical national series from the 1926–1989 censuses where the
category was published. A group missing from a table is shown as
“not separately published”, never as zero.</p>
<noscript><style>.filter{{display:none}}</style></noscript><div class="filter"><label for="filter">Filter communities</label>
<input id="filter" type="search" data-filter-input
 aria-describedby="filter-status"
 placeholder="Type a group name" autocomplete="off">
<p id="filter-status" data-filter-status aria-live="polite"></p></div>
<div class="cards" data-filter-list>{''.join(cards)}</div>
{both_source_lines()}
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
<h2>Composition, 2026 census (final results)</h2>
<figure class="chart"><figcaption>Ethnic composition of
{esc(region)}, 2026 census (final results)</figcaption>{chart}
{source_line("nsc2026", nv["denominator"])}</figure>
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
            f'<div class="card"><h2><a href="{slug(region)}/">'
            f'{esc(region)}</a></h2><p>Largest published group, 2026 '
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
    compare_block = """
<h2>Compare regions</h2>
<p>Side-by-side composition, diversity and location quotients for
two to four regions within one dataset at a time are in the
<a href="../compare/">comparison workspace</a>. The 2026 census
and the 2021 administrative estimate are different measurements
and are never compared with each other as change.</p>
"""
    body = f"""
<h1>Regions</h1>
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
{cite_block('Regions')}"""
    return write("regions/index.html",
                 page(1, "regions/", "Regions",
                      "Regional profiles: 2021 administrative estimate "
                      "and 2026 census final ethnic composition of 14 "
                      "territorial units.", body,
                 ))



def _compare_summary_cards(regions, key="nsc2026"):
    ds = DS[key]
    cards = []
    for r in regions:
        reg = ds["regional"][r]
        ranked = sorted(reg["groups"].items(),
                        key=lambda kv: -kv[1]["count"])
        f, h, eff, k = _diversity(ds, r)
        top_gid, top = ranked[0]
        cards.append(
            f'<div class="card compare-card"><h2>'
            f'<a href="../regions/{slug(r)}/">{esc(r)}</a></h2>'
            f'<p>Population: {fmt(reg["denominator"])}<br>'
            f'Largest published group: {esc(LABEL[top_gid])}, '
            f'{share(top["share_pct"])}%<br>'
            f'Fractionalisation F: {f:.3f} · Shannon H: {h:.3f} · '
            f'Effective number: {eff:.2f} ({k} categories)</p></div>')
    return "".join(cards)


def _compare_bars(regions, key="nsc2026"):
    """Grouped horizontal bars: share (%) per published group,
    one bar per region. Sequential teal-navy shades distinguish
    regions (never ethnic groups); exact values in the table."""
    ds = DS[key]
    gids = list(ds["national"])
    maxv = max(ds["regional"][r]["groups"][g]["share_pct"]
               for r in regions for g in gids) or 1
    label_w, bar_w, bar_h = 170, 400, 13
    group_h = bar_h * len(regions) + 12
    width, height = 720, group_h * len(gids) + 30
    out = ['<div class="chart-scroll" tabindex="0" role="region" '
           'aria-label="Scrollable chart. Grouped bar chart of '
           'ethnic composition shares for the compared regions. '
           'Exact values are in the data table below.">',
           f'<svg viewBox="0 0 {width} {height}" role="img" '
           f'focusable="false" aria-label="Grouped bar chart of '
           f'ethnic composition shares for the compared regions, '
           f'{esc(ds["kind_label"])}. Exact values are in the '
           f'data table below.">']
    for i, r in enumerate(regions):
        x = label_w + i * 170
        out.append(f'<rect x="{x}" y="2" width="14" height="14" '
                   f'fill="{SEQ[i % len(SEQ)]}"></rect>'
                   f'<text x="{x + 19}" y="14" font-size="13" '
                   f'fill="currentColor">{esc(SHORT[r])}</text>')
    for gi, gid in enumerate(gids):
        y0 = 30 + gi * group_h
        out.append(f'<text x="{label_w - 8}" y="{y0 + 14}" '
                   f'text-anchor="end" font-size="13" '
                   f'font-weight="bold" fill="currentColor">'
                   f'{esc(LABEL[gid])}</text>')
        for i, r in enumerate(regions):
            v = ds["regional"][r]["groups"][gid]["share_pct"]
            w = max(1.5, bar_w * v / maxv)
            y = y0 + i * (bar_h + 2)
            out.append(f'<rect x="{label_w}" y="{y}" width="{w:.1f}" '
                       f'height="{bar_h}" fill="{SEQ[i % len(SEQ)]}">'
                       f'</rect><text x="{label_w + w + 6:.1f}" '
                       f'y="{y + 11}" font-size="12" '
                       f'fill="currentColor">{share(v)}%</text>')
    out.append("</svg></div>")
    return "\n".join(out)


def compare_page():
    """Dedicated comparison workspace (Phase 2.6): 2-4 regions,
    one dataset at a time. Incompatible comparisons are prevented
    by construction: a single dataset selector governs every
    panel, so the 2021 estimate is never compared with the 2026
    census as change, and groups truncated in 2026 read 'not
    separately published', never zero. Urban/sex are national
    only in the published tables and are shown as national
    context, not as regional values. Default pair server-rendered."""
    a0, b0 = REGIONS[0], REGIONS[13]

    def opts(selected=None, optional=False):
        out = ('<option value="">— none —</option>' if optional
               else "")
        out += "".join(
            f'<option value="{esc(r)}"'
            f'{" selected" if r == selected else ""}>{esc(r)}</option>'
            for r in REGIONS)
        return out

    def comp_rows(regions, key):
        ds = DS[key]
        rows = []
        for g in GROUPS:
            gid = g["id"]
            cells = [esc(g["label"])]
            for r in regions:
                v = ds["regional"][r]["groups"].get(gid)
                cells.append(share(v["share_pct"]) if v else NSP)
            for r in regions:
                v = ds["regional"][r]["groups"].get(gid)
                cells.append(fmt(v["count"]) if v else NSP)
            rows.append(cells)
        return rows

    regions0 = [a0, b0]
    headers = ([LOCALE["group"]]
               + [f"{r} (%)" for r in regions0]
               + [f"{r} count" for r in regions0])
    comp_tbl = table(
        f"{a0} compared with {b0}, 2026 census (final results): "
        "share of each region's population (%) and counts",
        headers, comp_rows(regions0, "nsc2026"),
        numeric_cols=tuple(range(1, 1 + 2 * len(regions0))))
    # diversity / LQ / urban / sex indicator table (default pair)
    ind_rows = []
    for label, fn in (
            ("Population (denominator)",
             lambda r: fmt(NSC["regional"][r]["denominator"])),
            ("Fractionalisation F",
             lambda r: f"{_diversity(NSC, r)[0]:.3f}"),
            ("Shannon diversity H",
             lambda r: f"{_diversity(NSC, r)[1]:.3f}"),
            ("Effective number of groups",
             lambda r: f"{_diversity(NSC, r)[2]:.2f}")):
        ind_rows.append([label] + [fn(r) for r in regions0])
    for gid in NSC["national"]:
        nat = NSC["national"][gid]["share_pct"]
        ind_rows.append(
            [f"Location quotient, {LABEL[gid]}"] +
            [f"{NSC['regional'][r]['groups'][gid]['share_pct'] / nat:.2f}"
             for r in regions0])
    ind_tbl = table(
        "Diversity and location quotients for the compared "
        "regions, 2026 census (final results, 8 published "
        "categories). LQ above 1 means the group is more "
        "concentrated in the region than nationally.",
        ["Indicator"] + regions0, ind_rows,
        numeric_cols=tuple(range(1, 1 + len(regions0))))
    sex, urb = NSC["sex_national"], NSC["urban_rural_national"]
    su_rows = [[esc(LABEL[g]),
                f"{100 * sex[g]['women'] / sex[g]['men']:.1f}",
                share(100 * urb[g]["urban"] / urb[g]["total"])]
               for g in sorted(sex, key=lambda g: -sex[g]["total"])]
    su_tbl = table(
        "Sex ratio and urban share by ethnic group, 2026 census "
        "(final results), national only — no regional split is "
        "published, so these are not regional values",
        [LOCALE["group"], "Women per 100 men",
         "Urban share of group (%)"], su_rows,
        numeric_cols=(1, 2))
    body = f"""
<h1>Compare regions</h1>
<p class="lede">Compare two to four territorial units within one
dataset at a time. The 2026 census and the 2021 administrative
estimate are different measurements and are never compared with
each other as change.</p>
<div class="map-controls compare-controls">
  <div><label for="compare-dataset">Dataset</label>
  <select id="compare-dataset">
    <option value="nsc2026" selected>2026 census (final results)</option>
    <option value="egov2021">2021 administrative estimate (not a census)</option>
  </select></div>
  <div><label for="compare-r1">First region</label>
  <select id="compare-r1">{opts(a0)}</select></div>
  <div><label for="compare-r2">Second region</label>
  <select id="compare-r2">{opts(b0)}</select></div>
  <div><label for="compare-r3">Third region</label>
  <select id="compare-r3">{opts(optional=True)}</select></div>
  <div><label for="compare-r4">Fourth region</label>
  <select id="compare-r4">{opts(optional=True)}</select></div>
</div>
<noscript><style>.compare-controls{{display:none}}</style><p class="map-note">Interactive comparison needs JavaScript; the tables below compare the default pair in the 2026 census.</p></noscript>
<p class="map-note" id="compare-message" role="status"></p>
<div class="cards compare-cards" id="compare-summary">{_compare_summary_cards(regions0)}</div>
<figure class="chart"><figcaption id="compare-caption">Ethnic composition of the compared regions, 2026 census (final results)</figcaption>
<div id="compare-chart">{_compare_bars(regions0)}</div>
<div id="compare-source">{source_line("nsc2026")}</div></figure>
<div id="compare-table">{comp_tbl}</div>
<div id="compare-indicators">{ind_tbl}</div>
<p><button type="button" id="compare-download">Download comparison (CSV)</button></p>
<h2>Urban share and sex ratio: national context</h2>
<p>Tables 2.3 and 2.4 of the 2026 census final results publish sex
and urban/rural composition by ethnic group nationally only. No
regional split is published, so no regional urban or sex values are
shown or compared here; the 2021 estimate file has no urban/rural
or sex split at all.</p>
<div id="compare-sexurban">{su_tbl}</div>
{cite_block('Compare regions')}
<script type="application/json" id="compare-data">{map_data_json()}</script>
"""
    return write("compare/index.html",
                 page(1, "compare/", "Compare regions",
                      "Compare two to four territorial units of "
                      "Uzbekistan within one dataset: composition, "
                      "diversity, location quotients, with "
                      "downloadable table and shareable URL.",
                      body, extra_js="compare.js"))


# ------------------------------------------------- explorer (2.9) ----
# Historical explorer over every published national observation
# (1926-1989 censuses, 2021 administrative estimate, 2026 census)
# plus the documented 1897 gap. Three modes: original observations
# as published; harmonised classification (only the defensibly
# aligned profile groups, exact original-label matching, every
# observation carrying a comparability status); harmonised
# geography, disabled with its reason because no verified historical
# boundary geometry exists and no transformation is defensible.
# Mother tongue is a separate dimension and is never merged into
# these ethnicity observations (1897 recorded mother tongue, not
# nationality, which is one reason it stays a documented gap).
EXPLORER_YEARS = [1897, 1926, 1939, 1959, 1970, 1979, 1989, 2021,
                  2026]


def comparability_status(gid, year):
    """(status, original_label_or_None, count_or_None,
    share_pct_or_None) for one harmonised observation.
    direct: exact published category on a broadly continuing
    Uzbek SSR territory. partial: published value whose territory,
    definition or measurement differs (1926 territory, 1959 Tatar
    and Jewish aggregates, 2021 administrative estimate, 2026
    modern-territory census against the historical series).
    incompatible: no defensible alignment (residual across
    classifications, Lyuli against «цыгане»). insufficient: not
    separately published (inside a residual) or, for 1897, no
    verified data at all. Missing is never zero."""
    if year == 1897:
        return ("insufficient", None, None, None)
    if gid == "eth_other":
        if year in (2021, 2026):
            ds = EGOV if year == 2021 else NSC
            v = ds["national"][gid]
            return ("incompatible",
                    ds["national"][gid] and
                    [g for g in GROUPS
                     if g["id"] == gid][0]["source_labels"]
                    ["egov2021" if year == 2021 else "nsc2026"],
                    v["count"], v["share_pct"])
        return ("incompatible", None, None, None)
    if gid == "eth_lyuli" and year < 2021:
        return ("incompatible", None, None, None)
    if year in (2021, 2026):
        ds = EGOV if year == 2021 else NSC
        v = ds["national"].get(gid)
        if v is None:
            return ("insufficient", None, None, None)
        label = [g for g in GROUPS if g["id"] == gid][0][
            "source_labels"]["egov2021" if year == 2021
                             else "nsc2026"]
        return ("partial", label, v["count"], v["share_pct"])
    row = hist_series_value(gid, year)
    if row is None:
        return ("insufficient", None, None, None)
    if year == 1926:
        status = "partial"
    elif (gid, year) in (("eth_tatar", 1959),
                         ("eth_jewish", 1959)):
        status = "partial"
    else:
        status = "direct"
    return (status, row["original_label"], row["count"],
            row["share_pct"])


def _explorer_year_meta():
    meta = [{"year": 1897, "kind": "gap",
             "label": "1897 census — documented gap",
             "kind_label": "1897 census (documented gap)",
             "reference_date": "9 February 1897 (28 January, old "
                               "style)",
             "territory": "Russian Turkestan oblasts; the "
                          "Bukhara Emirate and Khiva Khanate "
                          "were enumerated for the Russian "
                          "population only — not modern "
                          "Uzbekistan",
             "denominator": None, "categories": None,
             "warning": "No verified 1897 table is held in this "
                        "project, so no values are shown. The "
                        "1897 census asked mother tongue, not "
                        "nationality, and its categories (for "
                        "example Sart, and Kyrgyz/Kazakh usage of "
                        "the period) are not comparable with "
                        "later nationality classifications. "
                        "Mother tongue is a separate dimension "
                        "and is never relabelled as ethnicity "
                        "here."}]
    for census in HIST_CENSUSES:
        meta.append({"year": census["year"], "kind": "census",
                     "label": f"{census['year']} census",
                     "kind_label": f"{census['year']} census",
                     "reference_date": census["reference_date"],
                     "territory": census["territory"],
                     "denominator": census["denominator"],
                     "categories": census["categories"],
                     "warning": census["caveat"]})
    for key, year in (("egov2021", 2021), ("nsc2026", 2026)):
        ds = DS[key]
        meta.append({"year": year, "kind": ds["kind"],
                     "label": ds["kind_label"],
                     "kind_label": ds["kind_label"],
                     "reference_date": ds["reference_date"],
                     "territory": ds["territory"],
                     "denominator": ds["denominator"],
                     "categories": len(ds["national"]),
                     "warning": ds["reference_note"]})
    return meta


def _explorer_data():
    labels = {g["id"]: g["label"] for g in GROUPS}
    labels.update({
        "ui_original_label": "Original published label",
        "ui_count": "Count (persons)",
        "ui_share": "Share (%)",
        "ui_year": "Year",
        "ui_status": "Comparability",
        "ui_denominator": "Denominator",
        "ui_nsp": "not separately published",
        "ui_no_values": "No values are shown for this "
                        "observation.",
        "ui_reference_date": "Reference date",
        "ui_territory": "Territory",
        "ui_categories": "Published categories (k)",
        "status_direct": "Direct",
        "status_partial": "Partial",
        "status_incompatible": "Incompatible",
        "status_insufficient": "Insufficient",
        "ui_caption_original": "Original observations as "
                               "published",
        "ui_caption_harmonised": "Harmonised classification "
                                 "series",
    })
    harmonised = {}
    for g in GROUPS:
        gid = g["id"]
        harmonised[gid] = {}
        for year in EXPLORER_YEARS:
            status, orig, count, share_pct = \
                comparability_status(gid, year)
            harmonised[gid][str(year)] = [
                count,
                round(share_pct, 4) if share_pct is not None
                else None, status, orig]
    # original observations: [original label, aligned group id or
    # None, count, share]. Alignment is exact-label only, the same
    # mapping as the harmonised mode; unaligned categories stay
    # unaligned.
    original = {}
    for census in HIST_CENSUSES:
        year = census["year"]
        aligned = {}
        for gid in harmonised:
            orig = harmonised[gid][str(year)][3]
            if orig:
                aligned[orig.lower()] = gid
        original[str(year)] = [
            [r["original_label"],
             aligned.get(r["original_label"].lower()),
             r["count"], round(r["share_pct"], 4)]
            for r in census["rows"]]
    for key, year in (("egov2021", 2021), ("nsc2026", 2026)):
        ds = DS[key]
        src = {g["id"]: g["source_labels"][key] for g in GROUPS}
        original[str(year)] = [
            [src[gid], gid, ds["national"][gid]["count"],
             round(ds["national"][gid]["share_pct"], 4)]
            for gid in ds["national"]]
    original["1897"] = []
    labels["ui_group"] = "Ethnic group"
    return {"labels": labels, "order": [g["id"] for g in GROUPS],
            "years": _explorer_year_meta(),
            "original": original, "harmonised": harmonised}


def boundary_register_table():
    """Site summary of reports/boundary_research_register.md,
    built from the geography registries. No unverified geometry is
    published; fields the registries do not record say so."""
    rows = [
        ["Modern territorial units (14)",
         "Registry names in English, Uzbek (Latin and Cyrillic) "
         "and Russian; Karakalpak names mostly blank, never "
         "invented",
         "Country, then autonomous republic / regions / capital "
         "city", "Contemporary (2026)",
         "Candidate polygons aggregated from district boundaries "
         "(OpenStreetMap, HDX COD-AB, pdlpad/SOATO) via the Ochiq "
         "Tuman project",
         "Not recorded; geometry simplified to about 0.015 "
         "degrees",
         "Vendored candidate polygons; Aral outlines from "
         "Natural Earth",
         "Candidate research boundaries, not official",
         "Derivative database offered under ODbL 1.0; source "
         "licences in About",
         "Names identified, not verified against an official "
         "code list"],
        ["1939 oblasts, districts and cities (141 leaf units)",
         "Original Russian labels as published",
         "Uzbek SSR, then six oblasts, then districts and "
         "cities", "1939",
         "Demoscope Weekly 1939 district/city workbook (labels "
         "and structure)",
         "Not recorded", "No geometry published — table only",
         "Labels verified as published; modern equivalence not "
         "assessed",
         "Attribution and source link required; open licence "
         "(editor's confirmation, 28 December 2026); not under "
         "the site licence",
         "Modern mapping unresolved for every unit"],
        ["1926 census territory",
         "Uzbek SSR including the Tajik ASSR, excluding "
         "Karakalpakstan",
         "Republic including an autonomous republic",
         "1926",
         "1926 census tables via the Demoscope Weekly archive",
         "Not recorded", "No geometry published",
         "Territory stated in the source; boundary geometry not "
         "verified",
         "Attribution and source link required; open licence "
         "(editor's confirmation, 28 December 2026); not under "
         "the site licence",
         "Not comparable with modern territory"],
        ["1897 census territories",
         "Russian Turkestan oblasts; Bukhara Emirate and Khiva "
         "Khanate (Russian population only)",
         "Empire, then oblasts and protectorates",
         "1897",
         "Published census volumes and Demoscope 1897 tables "
         "identified, not yet verified",
         "Not recorded", "No geometry published",
         "Identified, not verified",
         "To verify before any use",
         "Documented gap — no values shown"],
        ["Boundary changes, 1924–1938",
         "Delimitation, Karakalpak transfers, Tajik SSR "
         "separation, oblast division",
         "Republic and oblast level",
         "1924–1938",
         "Secondary summaries recorded in the project boundary "
         "change log",
         "Not applicable", "No geometry published",
         "Mixed: some events verified in secondary sources, "
         "others identified, not verified",
         "Project research notes",
         "Exact decree texts still to archive"],
        ["Aral Sea outlines",
         "Water and exposed bed",
         "Natural feature, cross-border, unclipped",
         "Contemporary",
         "Natural Earth lakes and historic lakes",
         "Not recorded", "Vendored outlines",
         "Reference outlines only",
         "Public domain (Natural Earth)",
         "Shown for orientation, not as a boundary"],
    ]
    return table(
        "Boundary research register (summary): what geometry and "
        "geography this project holds, and what it does not "
        "publish",
        ["Unit", "Names", "Hierarchy", "Year", "Source", "Scale",
         "Georeferencing", "Confidence", "Licence",
         "Verification"],
        [[esc(c) for c in r] for r in rows])


def explorer():
    data = _explorer_data()
    meta = {m["year"]: m for m in data["years"]}
    # server-rendered default: original observations, 2026 census
    src26 = {g["id"]: g["source_labels"]["nsc2026"]
             for g in GROUPS}
    default_rows = [[esc(src26[gid]), esc(LABEL[gid]),
                     fmt(NSC["national"][gid]["count"]),
                     share(NSC["national"][gid]["share_pct"])]
                    for gid in NSC["national"]]
    default_tbl = table(
        "Original observations as published, 2026 census (final "
        "results)",
        ["Original published label", "Ethnic group",
         "Count (persons)", LOCALE["share_pct"]], default_rows,
        numeric_cols=(2, 3))
    year_options = "".join(
        f'<option value="{y}"{" selected" if y == 2026 else ""}>'
        f'{esc(meta[y]["label"])}</option>'
        for y in EXPLORER_YEARS)
    group_options = "".join(
        f'<option value="{g["id"]}"'
        f'{" selected" if g["id"] == "eth_uzbek" else ""}>'
        f'{esc(g["label"])}</option>' for g in GROUPS)
    status_tbl = table(
        "Comparability status of every harmonised observation",
        ["Status", "Meaning"],
        [[esc("Direct"),
          esc("Exact published category on a broadly continuing "
              "Uzbek SSR territory (1939–1989). Boundary and "
              "classification context still travels with the "
              "value.")],
         [esc("Partial"),
          esc("A published value whose territory, definition or "
              "measurement differs: 1926 territory, the 1959 "
              "Tatar and Jewish aggregates, the 2021 "
              "administrative estimate, and the 2026 census "
              "against the historical series.")],
         [esc("Incompatible"),
          esc("No defensible alignment: the residual across "
              "different classifications, and Lyuli against the "
              "historical category «цыгане», which is not "
              "equated with Lyuli here.")],
         [esc("Insufficient"),
          esc("Not separately published (inside a residual), or "
              "no verified data held, as for 1897. Shown as not "
              "separately published, never as zero.")]])
    # static harmonised matrix (no-JS complete)
    head = [LOCALE["group"]] + [str(y) for y in EXPLORER_YEARS]
    matrix_rows = []
    for g in GROUPS:
        gid = g["id"]
        cells = [f'<a href="../communities/{SLUG[gid]}/">'
                 f'{esc(g["label"])}</a>']
        for year in EXPLORER_YEARS:
            status, orig, count, share_pct = \
                comparability_status(gid, year)
            if share_pct is None:
                cells.append(f'{NSP} (<span>{esc(status)}</span>)')
            else:
                cells.append(f"<span>{share(share_pct)}</span> "
                             f"(<span>{esc(status)}</span>)")
        matrix_rows.append(cells)
    matrix_tbl = table(
        "Harmonised classification: share of the published "
        "denominator (%) and comparability status of every "
        "observation, 1897–2026. Only defensibly aligned "
        "categories are aligned; everything else states its "
        "status instead of a value",
        head, matrix_rows,
        numeric_cols=tuple(range(1, len(head))))
    # harmonised mapping documentation
    map_rows = []
    specials = {
        "eth_kazakh": "1926 is the period label «Казаки»; "
                      "preserved, not merged with any other "
                      "category.",
        "eth_tatar": "1959 is the aggregate «татары и татары "
                     "крымские»; shown as published, never "
                     "split.",
        "eth_jewish": "1959 includes Central Asian and other "
                      "Jewish subcategories that later censuses "
                      "list separately; not on the same "
                      "definition as 1970–1989.",
        "eth_estonian": "1926 is the period label «Эсты».",
        "eth_belarusian": "1926 spelling «Белоруссы» as "
                          "published.",
        "eth_azerbaijani": "No 1926 category is equated with "
                           "Azerbaijanis; «тюрки» is not merged "
                           "into this group.",
        "eth_lyuli": "No historical category is equated with "
                     "Lyuli; «цыгане» is a different published "
                     "category.",
        "eth_other": "Residual in each source, defined by what "
                     "that source named separately; never a "
                     "community and never one series.",
    }
    for g in GROUPS:
        gid = g["id"]
        labels_seen = []
        for year in EXPLORER_YEARS:
            _, orig, _, _ = comparability_status(gid, year)
            if orig and orig not in labels_seen:
                labels_seen.append(orig)
        map_rows.append([
            f'<a href="../communities/{SLUG[gid]}/">'
            f'{esc(g["label"])}</a>',
            esc(", ".join(labels_seen)) if labels_seen else NSP,
            esc(specials.get(
                gid,
                "Exact published label match in each census "
                "where the category appears."))])
    mapping_tbl = table(
        "Harmonised classification: the original published labels "
        "aligned to each group, and the exceptions",
        [LOCALE["group"], "Original published labels aligned",
         "Alignment note"], map_rows)
    body = f"""
<h1>Historical explorer</h1>
<p class="lede">Every published national observation from the 1926
census to the 2026 census final results, with the 2021
administrative estimate marked as an estimate and 1897 as a
documented gap. Step through the years, switch between the
original published categories and the harmonised classification,
and see the comparability status of every value. Nothing is
interpolated between observations.</p>
{status_chips()}
<h2>Explore the observations</h2>
<noscript><style>.explorer-controls{{display:none}}</style><p class="map-note">Explorer controls need JavaScript; the 2026 original observations are shown below and the full harmonised matrix follows.</p></noscript>
<div class="filter explorer-controls">
<fieldset class="mode-fieldset"><legend>Mode</legend>
<label for="explorer-mode-original"><input type="radio" id="explorer-mode-original" name="explorer-mode" value="original" checked> Original observations</label>
<label for="explorer-mode-harmonised"><input type="radio" id="explorer-mode-harmonised" name="explorer-mode" value="harmonised"> Harmonised classification</label>
<label for="explorer-mode-geography"><input type="radio" id="explorer-mode-geography" name="explorer-mode" value="geography" disabled> Harmonised geography (not available)</label>
</fieldset>
<button type="button" id="explorer-prev">← Previous</button>
<label for="explorer-year">Year</label>
<select id="explorer-year">{year_options}</select>
<button type="button" id="explorer-next" disabled>Next →</button>
<label for="explorer-group">Ethnic group</label>
<select id="explorer-group">{group_options}</select>
<label for="explorer-comparable"><input type="checkbox" id="explorer-comparable"> Comparable only (direct)</label>
<label for="explorer-search">Search original labels</label>
<input id="explorer-search" type="search" placeholder="Type an original label" autocomplete="off">
<p id="explorer-status" role="status" aria-live="polite"></p>
</div>
<ul class="tight">
<li><strong>Original observations:</strong> the category list
exactly as published for the selected year, original labels
preserved, shares recomputed on the published denominator.</li>
<li><strong>Harmonised classification:</strong> only the
defensibly aligned profile groups, matched by exact original
label, with the comparability status of every observation.
Categories that cannot be matched reliably are not aligned.</li>
<li><strong>Harmonised geography:</strong> not available. No
verified historical boundary geometry is held in this project,
the 1939 district table is published table-only, and historical
counts are never drawn on modern boundaries or transformed
without a defensible method. The boundary research register
below states what is held and what is missing.</li>
</ul>
<div id="explorer-readout">
<h3>{esc(meta[2026]["label"])}</h3>
<p>Reference date: {esc(meta[2026]["reference_date"])}. Territory:
{esc(meta[2026]["territory"])}. Denominator:
{fmt(meta[2026]["denominator"])} persons.</p>
{default_tbl}
{source_line("nsc2026")}
</div>
{csv_link("charts/explorer-harmonised.csv", 1)}
<div class="notice"><strong>1897 is a documented gap, not a data
point.</strong> {esc(meta[1897]["warning"])} Mother tongue in 2026
is published separately on the <a href="../languages/">Languages</a>
page and is never merged with ethnicity.</div>
<h2>Comparability status</h2>
{status_tbl}
<p>Filter with “Comparable only (direct)” above to keep only
direct observations. Partial values are published values with a
stated break; incompatible and insufficient observations are
never filled, split, interpolated or shown as zero.</p>
<details><summary>Harmonised matrix, all groups and years</summary>
{matrix_tbl}
<p class="source"><span>Source: Demoscope Weekly, censuses 1926–1989 (derived); data.egov.uz 2021 administrative estimate (not a census); NSC Census 2026 (final)</span> · <span>Denominators per observation in the explorer above</span> · <a href="__ABOUT_SOURCES__">About</a></p>
</details>
<details><summary>Harmonised classification mapping</summary>
{mapping_tbl}
</details>
<h2>Boundary research register</h2>
<p>Summary of the project register
(<code>reports/boundary_research_register.md</code> in the
repository), built from the geography registries. No unverified
geometry is published anywhere on this site.</p>
{boundary_register_table()}
{hist_source_line()}
<script type="application/json" id="explorer-data">{json.dumps(data, separators=(",", ":"), ensure_ascii=False)}</script>
{cite_block('Historical explorer')}"""
    return write("explorer/index.html",
                 page(1, "explorer/", "Historical explorer",
                      "Historical census observations 1926-1989, "
                      "the 2021 administrative estimate and the "
                      "2026 census final results: original "
                      "categories, harmonised classification with "
                      "comparability status, the documented 1897 "
                      "gap and the boundary research register.",
                      body, extra_js="explorer.js"))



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
<p><a href="../explorer/">Open these observations in the Historical explorer</a></p>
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
{status_chips()}
<p class="map-note">Historical rows use their own territories and classifications; 2021 is an administrative estimate, not a census; 2026 publishes seven named groups + other. Nothing is interpolated between censuses. {esc(LOCALE['missing_not_zero'])}</p>
<h2>Seven groups across a century of censuses</h2>
<figure class="chart"><figcaption>Share of population (%) for the
seven groups named in the 2026 census: census points 1926–1989 and
2026 (●), 2021 administrative estimate as a separate unconnected
marker (□). Each panel has its own y-scale with ticks; slopes are not comparable between panels.</figcaption>
{census_stepper()}
{historical_chart()}{hist_source_line()}{source_line("nsc2026")}
{source_line("egov2021")}</figure>
{long_tbl}
<p>Headlines, with their breaks: the Uzbek share was 65.9% in 1926
(incl. Tajik ASSR) and 65.1% in 1939, 62.2% in 1959, 71.4% in 1989
and 89.4% in the 2026 census; the Russian share peaked at 13.5% in
1959 and was 1.6% in 2026. The Tajik share (18.4% in 1926, 5.1% in
1939) and Karakalpak share (0.5% in 1926, 2.9% in 1939) move with
the territory itself and must not be read as population change
alone.</p>
{csv_link("charts/trends-seven-groups.csv", 1)}
<h2>Full historical tables, census by census</h2>
{csv_link("historical_national.csv", 1)}
{''.join(full)}
<h2>2021 administrative estimate vs 2026 census (final)</h2>
<figure class="chart"><figcaption>National ethnic shares for the
seven groups named in both sources: 2021 administrative estimate
(hatched) and 2026 census final results (solid). “Other ethnic
groups” is excluded from the chart because the residual is defined
differently in the two sources.</figcaption>{trend_chart()}
{both_source_lines()}</figure>
{tbl}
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
{div_tbl}
{cite_block('Trends and comparison')}"""
    return write("trends/index.html",
                 page(1, "trends/", "Trends and comparison",
                      "Historical censuses 1926-1989 and 2026, the "
                      "2021 administrative estimate marked "
                      "separately, full published category tables "
                      "with Demoscope Weekly attribution and "
                      "comparability caveats.", body,
                      extra_js="trends.js"))


def _diversity(ds, region=None):
    """F, Shannon H, effective number exp(H) on as-published
    categories. Returns (F, H, eff, k)."""
    if region is None:
        shares = [v["count"] / ds["denominator"]
                  for v in ds["national"].values()]
    else:
        reg = ds["regional"][region]
        shares = [v["count"] / reg["denominator"]
                  for v in reg["groups"].values()]
    f = 1 - sum(x * x for x in shares)
    h = -sum(x * _math.log(x) for x in shares if x > 0)
    return f, h, _math.exp(h), len(shares)


def _ranking_table(key, ds):
    rows_data = [(r, _region_indices(ds, r)) for r in REGIONS]
    rows_data.sort(key=lambda x: -x[1][0])
    headers = ["Territorial unit", "Fractionalization F",
               "Shannon H", "Effective number of groups", "HHI",
               "CR1 (%)", "CR3 (%)", "CR5 (%)"]
    th = "".join(
        f'<th scope="col"{" class=num" if i else ""}>'
        f'<button type="button" class="sort-btn" '
        f'data-sort-table="rank-table-{key}" data-sort-col="{i}" '
        f'aria-label="Sort by {esc(h)}">{esc(h)}</button></th>'
        for i, h in enumerate(headers))
    body = []
    for r, idx in rows_data:
        cells = [f"{idx[0]:.3f}", f"{idx[1]:.3f}", f"{idx[2]:.2f}",
                 f"{idx[3]:.3f}", share(100 * idx[4]),
                 share(100 * idx[5]), share(100 * idx[6])]
        body.append(
            f'<tr data-region="{esc(r)}"><th scope="row">'
            f'<a href="../regions/{slug(r)}/">{esc(r)}</a></th>'
            + "".join(f'<td class="num">{c}</td>' for c in cells)
            + "</tr>")
    caption = (f"Regional diversity and composition concentration, "
               f"{ds['kind_label']} ({len(ds['national'])} published "
               f"categories), ranked by fractionalization F")
    return (f'<div class="table-scroll" tabindex="0" role="region" '
            f'aria-label="Scrollable table: {esc(caption)}">'
            f'<table id="rank-table-{key}"><caption>{esc(caption)}'
            f'</caption><thead><tr>{th}</tr></thead><tbody>'
            + "".join(body) + "</tbody></table></div>")


def _concentration_table(key, ds):
    rows = []
    for gid in ds["national"]:
        c = _group_concentration(ds, gid)
        rows.append([
            f'<a href="../communities/{SLUG[gid]}/">'
            f'{esc(LABEL[gid])}</a>',
            share(100 * c["cr1"]), share(100 * c["cr3"]),
            share(100 * c["cr5"]), f"{c['d']:.3f}",
            f'<a href="../regions/{slug(c["peak_region"])}/">'
            f'{esc(c["peak_region"])}</a>',
            f"{c['peak_lq']:.2f}"])
    return table(
        f"Concentration and dissimilarity by group, "
        f"{ds['kind_label']}: CR1/CR3/CR5 are the share of the "
        f"group's national count in its 1, 3 and 5 largest "
        f"territorial units; D is the dissimilarity index across "
        f"the 14 territorial units",
        [LOCALE["group"], "CR1 (%)", "CR3 (%)", "CR5 (%)",
         "Dissimilarity D", "Peak location quotient in",
         "Peak LQ"], rows, numeric_cols=(1, 2, 3, 4, 6))


def analysis():
    # Analytical workspace (Phase 2.7). Every index is computed from
    # the published aggregates, each dataset separately (k differs;
    # never compared across datasets). Each visual carries one
    # source line (source, denominator, reference date), a method
    # note (interpretation, formula, limitations) and a CSV.
    nat26 = _region_indices(NSC)
    nat21 = _region_indices(EGOV)
    nat_rows = []
    for ds, idx in ((NSC, nat26), (EGOV, nat21)):
        nat_rows.append([esc(ds["kind_label"]), str(idx[7]),
                         f"{idx[0]:.3f}", f"{idx[1]:.3f}",
                         f"{idx[2]:.2f}", f"{idx[3]:.3f}",
                         share(100 * idx[4]), share(100 * idx[5]),
                         share(100 * idx[6]),
                         fmt(ds["denominator"])])
    nat_tbl = table(
        "National diversity and composition concentration, each "
        "dataset on its as-published categories — the two rows are "
        "not comparable with each other",
        ["Dataset", "Published categories (k)",
         "Fractionalization F", "Shannon H",
         "Effective number of groups", "HHI", "CR1 (%)", "CR3 (%)",
         "CR5 (%)", LOCALE["denominator"]], nat_rows,
        numeric_cols=(1, 2, 3, 4, 5, 6, 7, 8, 9))
    sections = []
    for key in ("nsc2026", "egov2021"):
        ds = DS[key]
        rows = sorted(((r, _region_indices(ds, r)) for r in REGIONS),
                      key=lambda x: -x[1][0])
        chart = bar_chart(
            [(SHORT[r], idx[0], f"{idx[0]:.3f}")
             for r, idx in rows],
            f"Ranked bar chart of fractionalization F by territorial "
            f"unit, {ds['kind_label']}. Exact values are in the data "
            f"table below.", max_value=1, sequential=True)
        anchor = ' id="diversity"' if key == "nsc2026" else ""
        options = "".join(
            f'<option value="{v}"{" selected" if v == "f" else ""}>'
            f'{esc(t)}</option>' for v, t in (
                ("f", "Fractionalization F"), ("h", "Shannon H"),
                ("eff", "Effective number of groups"), ("hhi", "HHI"),
                ("cr1", "CR1 (%)"), ("cr3", "CR3 (%)"),
                ("cr5", "CR5 (%)")))
        sections.append(f"""
<h2{anchor}>Regional diversity, {esc(ds['kind_label'])}</h2>
<div class="filter"><label for="rank-indicator-{key}">Ranking indicator</label>
<select id="rank-indicator-{key}" data-rank-indicator="{key}">{options}</select></div>
<noscript><style>.filter{{display:none}}</style><p class="map-note">Ranking controls need JavaScript; the chart and table below are ranked by fractionalization F and every value is shown.</p></noscript>
<figure class="chart"><figcaption>Regional ranking, {esc(ds['kind_label'])}</figcaption>
<div id="rank-chart-{key}">{chart}</div>
{source_line(key, regional=True)}</figure>
{_ranking_table(key, ds)}
{method_note(
    "Regions near the top of the F ranking have their population spread across more of the published categories; CR1 is the largest published group's share of the region, so a high CR1 and a low F describe the same concentration from opposite sides. HHI is the sum of squared shares: it rises towards 1 as one category dominates.",
    "F = 1 − Σs_i²; H = −Σs_i ln s_i; effective number = exp(H); HHI = Σs_i² = 1 − F; CRn = sum of the n largest shares s_i, where s_i is a published category's share of the region (or of the country).",
    "All values describe the as-published category list only. The 2026 list (seven named groups + other, k = 8) folds every unnamed group into the residual, so 2026 diversity is a truncation lower bound and must never be compared directly with 2021 (k = 22) or with historical values. Indices measure composition only — not harmony, conflict or integration.")}
{csv_link(f"charts/analysis-diversity-{key}.csv", 1)}""")
    # region x community share heatmap + LQ matrix, each dataset
    def share_cell(ds):
        def fn(gid, r):
            v = ds["regional"][r]["groups"][gid]["share_pct"]
            return _heat_cell(v, [0.5, 2, 10, 50], HEAT_SEQ,
                              share(v))
        return fn

    def lq_cell(ds):
        def fn(gid, r):
            v = _lq(ds, gid, r)
            return _heat_cell(v, [0.5, 0.8, 1.25, 2], HEAT_DIV,
                              f"{v:.2f}")
        return fn
    heat26 = matrix_table(
        "Share of each territorial unit's population (%) by "
        "published group, 2026 census (final results)",
        list(NSC["national"]), share_cell(NSC))
    heat21 = matrix_table(
        "Share of each territorial unit's population (%) by "
        "published group, 2021 administrative estimate (not a "
        "census)", list(EGOV["national"]), share_cell(EGOV))
    lq26 = matrix_table(
        "Location quotient by territorial unit and published "
        "group, 2026 census (final results): regional share "
        "divided by national share",
        list(NSC["national"]), lq_cell(NSC))
    lq21 = matrix_table(
        "Location quotient by territorial unit and published "
        "group, 2021 administrative estimate (not a census): "
        "regional share divided by national share",
        list(EGOV["national"]), lq_cell(EGOV))
    # strongest LQ concentrations (2026), as before
    lq_rows = []
    for gid in NSC["national"]:
        for r in REGIONS:
            lq_rows.append((_lq(NSC, gid, r), gid, r,
                            NSC["regional"][r]["groups"][gid]
                            ["share_pct"],
                            NSC["national"][gid]["share_pct"]))
    top = sorted(lq_rows, reverse=True)[:20]
    lq_tbl = table(
        "Strongest concentrations, 2026 census (final results): "
        "location quotient LQ = regional share / national share",
        [LOCALE["group"], "Territorial unit", "Regional share (%)",
         "National share (%)", "Location quotient"],
        [[f'<a href="../communities/{SLUG[gid]}/">{esc(LABEL[gid])}</a>',
          f'<a href="../regions/{slug(r)}/">{esc(r)}</a>',
          share(rs), share(ns), f"{lq:.2f}"]
         for lq, gid, r, rs, ns in top],
        numeric_cols=(2, 3, 4))
    # sex ratio + urban share by group, 2026 national
    sex, urb = NSC["sex_national"], NSC["urban_rural_national"]
    order = sorted(sex, key=lambda g: -sex[g]["total"])
    su_rows = [[f'<a href="../communities/{SLUG[g]}/">{esc(LABEL[g])}</a>',
                fmt(sex[g]["men"]), fmt(sex[g]["women"]),
                f"{100 * sex[g]['women'] / sex[g]['men']:.1f}",
                share(100 * urb[g]["urban"] / urb[g]["total"])]
               for g in order]
    su_tbl = table(
        "Sex composition and urban share by ethnic group, 2026 "
        "census (final results, tables 2.3 and 2.4), national",
        [LOCALE["group"], "Men", "Women",
         "Women per 100 men", "Urban share of group (%)"],
        su_rows, numeric_cols=(1, 2, 3, 4))
    # historical observation indices
    hist_rows = historical_indices()
    hist_tbl = table(
        "Diversity at each published national observation, on the "
        "as-published category list (k stated): values in different "
        "rows are not comparable, and the 2026 value is a "
        "truncation lower bound",
        ["Dataset", "Published categories (k)",
         "Fractionalization F", "Shannon H",
         "Effective number of groups", "HHI",
         LOCALE["denominator"]],
        [[esc(label), str(k), f"{idx[0]:.3f}", f"{idx[1]:.3f}",
          f"{idx[2]:.2f}", f"{idx[3]:.3f}", fmt(denom)]
         for label, year, kind, k, denom, idx in hist_rows],
        numeric_cols=(1, 2, 3, 4, 5, 6))
    data = {"regions": REGIONS,
            "region_labels": {r: SHORT[r] for r in REGIONS},
            "labels": {"f": "Fractionalization F", "h": "Shannon H",
                       "eff": "Effective number of groups",
                       "hhi": "HHI", "cr1": "CR1 (%)",
                       "cr3": "CR3 (%)", "cr5": "CR5 (%)"},
            "datasets": {}}
    for key, ds in DS.items():
        data["datasets"][key] = {
            "kind_label": ds["kind_label"],
            "denominator": ds["denominator"],
            "national": {g: ds["national"][g]["count"]
                         for g in ds["national"]},
            "regional": {r: {g: ds["regional"][r]["groups"][g]
                             ["count"] for g in ds["national"]}
                         for r in REGIONS}}
    body = f"""
<h1>Analysis</h1>
<p class="lede">Diversity, concentration, sex composition and
urbanisation, computed only from the published aggregates on this
site. Formulas are stated in plain language; every figure can be
downloaded and recomputed.</p>
{status_chips()}
<h2>How to read these indices</h2>
<p><strong>Fractionalization</strong> F = 1 − Σs<sub>i</sub><sup>2</sup>
is the probability that two people drawn at random belong to
different published categories. <strong>Shannon diversity</strong>
H = −Σs<sub>i</sub> ln s<sub>i</sub> gives more weight to smaller
categories; the <strong>effective number of groups</strong> is
exp(H) — the number of equally sized groups with the same
diversity. <strong>HHI</strong> = Σs<sub>i</sub><sup>2</sup> = 1 − F
rises as one category dominates. <strong>CR1, CR3 and CR5</strong>
are the combined share of the 1, 3 and 5 largest published
categories. A <strong>location quotient</strong> above 1 means a
group is more concentrated in a region than nationally; 2 means
twice the national share. The <strong>dissimilarity index</strong>
D for a group compares where its members live across the 14
territorial units with where everyone else lives: D is the share
of the group that would have to move between these large regions
for the two distributions to match. It is a distributional measure
across regions, not a measure of neighbourhood segregation.
Indices measure composition only — not harmony, conflict or
integration.</p>
<p><strong>Classification warning:</strong> the 2026 census
publishes seven named groups + other (k = 8), so its diversity
values are a truncation lower bound; the 2021 estimate publishes
21 named groups + other (k = 22). Values from the two datasets
are shown separately and must never be compared directly.</p>
<h2>National indices</h2>
{nat_tbl}
<p>Validation (2026 census, eight published categories, unrounded
counts): F = <span>{nat26[0]:.6f}</span>, H =
<span>{nat26[1]:.6f}</span>, effective number =
<span>{nat26[2]:.6f}</span>, HHI = <span>{nat26[3]:.6f}</span>.</p>
{source_line("nsc2026")}
{source_line("egov2021")}
{csv_link("charts/analysis-diversity-nsc2026.csv", 1)}
{''.join(sections)}
{diversity_choropleth()}
{method_note(
    "Darker regions are more diverse on the eight published 2026 categories. The map and the ranking table above show the same values; the interactive atlas map adds the other indicators and classifications.",
    "F = 1 − Σs_i² per territorial unit, fixed breaks at 0.10, 0.20, 0.30 and 0.45.",
    "2026 diversity is a truncation lower bound (k = 8): groups inside the residual do not raise F here. Boundaries are candidate research boundaries, not official administrative boundaries, and shading encodes the value only — no colour belongs to any group.")}
<h2 id="matrix">Composition matrix</h2>
<figure class="chart"><figcaption>Share of each territorial unit's
population (%) by published group, 2026 census (final
results)</figcaption>{heat26}
{source_line("nsc2026", regional=True)}</figure>
{method_note(
    "Each row is one territorial unit and sums to 100 across the published groups; each cell is that group's weight inside the region, not where most of the group lives.",
    "Cell = 100 × group count in the region / region population. Shading uses fixed share breaks at 0.5, 2, 10 and 50 percent.",
    "Groups named only in 2021 are inside “Other ethnic groups” in 2026 — not separately published, never zero. The residual is an aggregate, not a community.")}
{csv_link("charts/analysis-heatmap-share-nsc2026.csv", 1)}
<details><summary>Composition matrix, 2021 administrative estimate (not a census)</summary>
<figure class="chart"><figcaption>Share of each territorial unit's
population (%) by published group, 2021 administrative estimate
(not a census)</figcaption>{heat21}
{source_line("egov2021", regional=True)}</figure>
{csv_link("charts/analysis-heatmap-share-egov2021.csv", 1)}</details>
<h2 id="concentration">Where groups are concentrated, 2026 census (final)</h2>
<figure class="chart"><figcaption>Location quotient by territorial
unit and published group, 2026 census (final results)</figcaption>{lq26}
{source_line("nsc2026", regional=True)}</figure>
{method_note(
    "A location quotient of 1 means the group's share in the region equals its national share; 2 means twice the national share, 0.5 means half. Read across a row for a region's profile, down a column for a group's geography.",
    "LQ = regional share / national share for the same group and dataset. Shading is centred near 1 with breaks at 0.5, 0.8, 1.25 and 2.",
    "A high LQ for a small group can rest on a small count; the composition matrix above gives the shares themselves. LQ alone is not a measure of segregation.")}
{csv_link("charts/analysis-location-quotients-2026.csv", 1)}
<details><summary>Location quotient matrix, 2021 administrative estimate (not a census)</summary>
<figure class="chart"><figcaption>Location quotient by territorial
unit and published group, 2021 administrative estimate (not a
census)</figcaption>{lq21}
{source_line("egov2021", regional=True)}</figure>
{csv_link("charts/analysis-location-quotients-2021.csv", 1)}</details>
{lq_tbl}
{source_line("nsc2026", regional=True)}
<h2>Concentration and dissimilarity by group</h2>
{_concentration_table("nsc2026", NSC)}
{source_line("nsc2026")}
{method_note(
    "CR3 = 90 means nine tenths of the group's counted members live in its three largest territorial units. D near 0 means the group is spread across the 14 units much like everyone else; D near 1 means it is concentrated where few others live.",
    "CRn = share of the group's national count in its n largest territorial units. D = ½ Σ |g_r/G − (P_r − g_r)/(P − G)| over the 14 units, where g_r is the group in region r, G its national count, P_r the region population and P the national population.",
    "D here compares distributions across 14 large regions only. It says nothing about neighbourhoods, streets or schools inside a region and must not be read as residential segregation. “Other ethnic groups” is an aggregated residual, not a community; its row describes the remainder, not a people.")}
{csv_link("charts/analysis-concentration-nsc2026.csv", 1)}
<details><summary>Concentration and dissimilarity by group, 2021 administrative estimate (not a census)</summary>
{_concentration_table("egov2021", EGOV)}
{source_line("egov2021")}
{csv_link("charts/analysis-concentration-egov2021.csv", 1)}</details>
<figure class="chart"><figcaption>Concentration curves, seven groups
named in the 2026 census (final results)</figcaption>
{concentration_curves()}
{source_line("nsc2026")}</figure>
{method_note(
    "Regions are added from the group's highest location quotient downwards. A curve bowing far above the diagonal belongs to a group concentrated in a few regions; a curve near the diagonal is spread in proportion to population. The point where a curve crosses 50 percent on the vertical axis shows how much of the country's population contains half the group.",
    "For each group, regions ranked by LQ descending; x = cumulative share of the national population, y = cumulative share of the group's count.",
    "The residual “Other ethnic groups” is excluded because it is an aggregate, not a community. Curves use the 14 territorial units only; concentration inside a region is not shown.")}
{csv_link("charts/analysis-concentration-curves-2026.csv", 1)}
<h2 id="urban-rural">Sex composition and urbanisation, 2026 census (final)</h2>
<figure class="chart"><figcaption>Urban and rural share of each
group named in the 2026 census (final results), national</figcaption>
{stacked_urban_chart()}
{source_line("nsc2026")}</figure>
{method_note(
    "Each bar is one group's counted members split by urban and rural residence. Groups are ordered by urban share; the bar length is always 100 percent, so it compares residence patterns, not group sizes.",
    "Urban share = 100 × urban count / group total (NSC table 2.4, national).",
    "Tables 2.3 and 2.4 publish national cuts only: no regional urban or sex split exists in the sources used, so neither is mapped by region. Groups named only in 2021 have no separately published 2026 urban or sex figures — never zero.")}
<figure class="chart"><figcaption>Women per 100 men, groups named in
the 2026 census (final results), national</figcaption>
{sex_ratio_chart()}
{source_line("nsc2026")}</figure>
{method_note(
    "100 means equal numbers of women and men. Values above 100 mean more women than men were counted in the group; below 100, more men.",
    "Sex ratio = 100 × women / men (NSC table 2.3, national).",
    "A national ratio mixes age structure, mortality and migration; it is not by itself evidence about any one of them. No regional split is published in the sources used.")}
{su_tbl}
{source_line("nsc2026")}
{csv_link("charts/analysis-sex-urban-2026.csv", 1)}
<h2>Diversity at each published observation</h2>
<figure class="chart"><figcaption>Fractionalization F and Shannon H
at each census 1926–2026, with the 2021 administrative estimate as
a separate marker; published category count k under each
point</figcaption>
{historical_indices_chart()}
<p class="source"><span>Source: Demoscope Weekly, censuses 1926–1989 (derived); data.egov.uz 2021 administrative estimate (not a census); NSC Census 2026 (final)</span> · <span>Denominators and k per observation in the table below</span> · <a href="__ABOUT_SOURCES__">About</a></p></figure>
{method_note(
    "Each point is one published observation on its own category list and territory. The 2026 point sits low partly because only eight categories are published: it is a truncation lower bound, not evidence that diversity fell. The 2021 square is an administrative estimate and is never joined to the census points.",
    "F = 1 − Σs_i² and H = −Σs_i ln s_i over the full published category list of each observation, including the residual as published.",
    "F and H depend mechanically on k and on how the residual is defined, and territories differ (1926 includes the Tajik ASSR and excludes Karakalpakstan). Never compare 2021 with 2026 diversity directly, and do not read the dashed guide lines as values between censuses: nothing is interpolated.")}
{hist_tbl}
{csv_link("charts/analysis-historical-indices.csv", 1)}
<p>Group-by-group historical observations, with comparability
status for every value, are in the
<a href="../explorer/">Historical explorer</a>.</p>
<script type="application/json" id="analysis-data">{json.dumps(data, separators=(",", ":"), ensure_ascii=False)}</script>
{cite_block('Analysis')}"""
    return write("analysis/index.html",
                 page(1, "analysis/", "Analysis",
                      "Regional diversity (fractionalization, "
                      "Shannon, effective number), location "
                      "quotients, sex composition and urbanisation "
                      "from published aggregates, with formulas "
                      "and classification warnings.", body,
                      extra_js="analysis.js"))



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
{tbl}
<p>A lower share does not make a group “less” itself, and a higher
share does not measure proficiency, daily use or language vitality;
it records one census answer (mother tongue as named by the
respondent). Ethnicity × language cross-tabulations are shown only
where the source itself publishes them — never inferred from ethnic
shares.</p>
{csv_link("charts/languages-mother-tongue.csv", 1)}
{cite_block('Languages')}"""
    return write("languages/index.html",
                 page(1, "languages/", "Languages",
                      "Mother tongue within each named ethnic group, "
                      "2026 census final results table 2.10, with "
                      "coverage caveats.", body))


def dataset_metadata():
    """Per-dataset provenance table (external review checklist):
    status, publication/reference dates, original title/table,
    direct URL, revision history, verification date."""
    rows = [
        ["2026 census, ethnic composition",
         "Final results",
         "13 November 2026",
         "15 January 2026",
         "Population and Agricultural Census 2026 — final data "
         "(yakuniy natijalar); tables 2.1, 2.3, 2.4, 2.10",
         '<a href="https://stat.uz/census2026/index.html">'
         "stat.uz/census2026</a>",
         "Preliminary volume 30 June 2026 carried identical ethnic "
         "figures (120/120 cells); final tables ingested and "
         "supersede it. Verified 26 December 2026."],
        ["2021 ethnic composition",
         "Administrative estimate (not a census)",
         "Dataset 2-001-1779, accessed 26 December 2026",
         "1 January 2021 (inferred)",
         "Permanent population by ethnic composition, national + "
         "14 territorial units, 21 named groups + other",
         '<a href="https://data.egov.uz/eng/data/'
         '6117a05996188a0f14ac917b">data.egov.uz 2-001-1779</a>',
         "No revision known. Verified 26 December 2026."],
        ["Historical censuses 1926–1989 (national)",
         "Historical census tables, derived",
         "Archive accessed 26 December 2026",
         "Each census date (see Trends)",
         "Demoscope Weekly historical census archive, Uzbek SSR "
         "national tables (per-census URLs in About)",
         '<a href="https://www.demoscope.ru/weekly/ssp/">'
         "demoscope.ru/weekly/ssp</a>",
         "Open licence confirmed by the Demoscope Weekly editor "
         "28 December 2026; republication welcome with links to "
         "the source pages (per-census URLs in About). Verified "
         "28 December 2026."],
        ["1939 districts and cities",
         "Historical census table, derived, disclosure-reviewed",
         "Archive accessed 26 December 2026",
         "17 January 1939",
         "ussr_nac_39_ra.xls (RGAE fond 1562, opis 336); 141 leaf "
         "units published, subunits held",
         '<a href="https://www.demoscope.ru/weekly/ssp/'
         'ussr_nac_39_ra.xls">ussr_nac_39_ra.xls</a>',
         "Disclosure review 26 December 2026. Open licence "
         "confirmed by the Demoscope Weekly editor 28 December "
         "2026; republication welcome with a link to the source "
         "workbook. Verified 28 December 2026."],
        ["Region boundaries",
         "Candidate research boundaries (not official)",
         "Vendored 26 December 2026",
         "Contemporary 14 territorial units",
         "OpenStreetMap admin boundaries + HDX COD-AB + "
         "pdlpad/SOATO, aggregated and simplified",
         '<a href="https://www.openstreetmap.org/">'
         "openstreetmap.org</a>",
         "ODbL derivative; see About. Verified "
         "26 December 2026."],
    ]
    return table(
        "Dataset metadata: status, dates, original title and "
        "table, source, revision history and verification",
        ["Dataset", "Status", "Published", "Reference date",
         "Original title / table", "Source",
         "Revision history · verified"],
        rows)


def corrections_section():
    return """<h2 id="corrections">Corrections register</h2>
<p>Corrections to published figures or wording are recorded here,
newest first. No figure is changed silently.</p>
<ul class="tight">
<li><strong>28 December 2026</strong> — Demoscope Weekly licence
status corrected: editor Kirill Vladimirovich Reshetnikov
confirmed the historical tables are published under an open
licence and republication is welcome with links to the source
pages. Earlier wording about the then-unanswered request was
replaced throughout; no specific licence name was stated, so none is
claimed for the Demoscope tables.</li>
<li><strong>26 December 2026</strong> — Estonians in 1926 restored
(original label «Эсты», 216 persons; previously shown as not
separately published). Jewish series definition break between
1959 and 1970 stated explicitly. Map classification: adaptive
and fixed modes added after external review; denominator caption
on regional maps corrected to each region's own population.</li>
<li><strong>26 December 2026</strong> — 2026 census status
confirmed as final results (13 November 2026); the preliminary
volume of 30 June 2026 carried identical ethnic figures.</li>
</ul>
<p>To report an error, cite the original published table through
the <a href="https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ">project
repository</a>.</p>"""


def citation_formats():
    return """<h3>Citation formats</h3>
<p><strong>Plain text:</strong> Shukurov, Sobir (2026).
EthnoAtlas UZ — Historical Ethnodemographic Atlas of Uzbekistan
(independent research project), version 0.7.0.
https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/ (accessed
[date]). ORCID: <a href="https://orcid.org/0000-0002-2561-3589">0000-0002-2561-3589</a>.</p>
<p><strong>APA:</strong> Shukurov, S. (2026). <em>EthnoAtlas UZ:
Historical Ethnodemographic Atlas of Uzbekistan</em> (Version
0.7.0) [Data set]. https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/</p>
<pre class="citation">@misc{shukurov2026ethnoatlas,
  author       = {Shukurov, Sobir},
  title        = {EthnoAtlas UZ: Historical Ethnodemographic
                  Atlas of Uzbekistan},
  year         = {2026},
  version      = {0.7.0},
  url          = {https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/},
  note         = {Independent project;
                  ORCID 0000-0002-2561-3589}
}</pre>"""


# ------------------------------------------------- research centre (2.12) ----
def _file_size(rel):
    f = ROOT / rel
    if not f.exists():
        return "—"
    n = f.stat().st_size
    return f"{n / 1024:.0f} KB" if n < 1024 * 1024 else f"{n / 1048576:.1f} MB"


def dataset_catalogue():
    """Dataset catalogue: every published dataset, its formats and
    licence/status in one table (replaces the old download list)."""
    def links(*pairs):
        return " · ".join(
            f'<a href="../{rel}">{label}</a>'
            for label, rel in pairs
            if (ROOT / rel).exists() or rel.endswith((".csv", ".json")))
    rows = [
        ["Published aggregates: 2026 census + 2021 estimate",
         links(("CSV", "downloads/published_aggregates.csv"),
               ("JSON", "data/published_aggregates.json")),
         "2026 rows CC BY 4.0 (NSC); 2021 rows CC BY-SA 4.0 "
         "(data.egov.uz). Licence on every row."],
        ["Historical national tables 1926–1989 (derived)",
         links(("CSV", "downloads/historical_national.csv"),
               ("JSON", "data/historical_national.json")),
         "Not CC BY. Demoscope Weekly attribution and source "
         "links; open licence (editor's confirmation, "
         "28 December 2026)."],
        ["1939 districts and cities (derived, disclosure-reviewed)",
         links(("CSV", "downloads/districts_1939.csv"),
               ("JSON", "data/districts_1939.json")),
         "Not CC BY. Demoscope Weekly attribution and source "
         "links; open licence (editor's confirmation, "
         "28 December 2026)."],
        ["Candidate region boundaries (14 territorial units)",
         links(("GeoJSON", "downloads/region_boundaries.geojson"),
               ("JSON", "data/region_boundaries.json")),
         "ODbL 1.0 derivative database; © OpenStreetMap "
         "contributors, HDX COD-AB (CC BY-IGO), pdlpad/SOATO "
         "(CC BY 4.0). Candidate research boundaries, not official."],
        ["Data dictionary",
         links(("CSV", "downloads/data_dictionary.csv")),
         "CC BY 4.0 (project documentation)."],
        ["Classification correspondence summary",
         links(("CSV", "downloads/classification_correspondence.csv")),
         "CC BY 4.0 (project compilation); underlying category "
         "lists keep their source terms."],
        ["Per-chart data (every chart and table on the site)",
         "CSV link under each visual",
         "Same licence as the dataset shown; attribution header "
         "in every file."],
        ["Download bundle notes",
         links(("README.txt", "downloads/README.txt")),
         "Read before reusing the data."],
    ]
    return table("Dataset catalogue: published datasets, formats "
                 "and licences",
                 ["Dataset", "Formats", "Licence and status"], rows)


def _crosswalk_rows():
    path = ROOT.parent / "data" / "metadata" / "ethnicity_crosswalk.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def correspondence_section():
    """Classification correspondence (crosswalk) summary: counts by
    relation and mapping status, computed from the project crosswalk
    at build time. Unresolved categories stay explicit."""
    rows = _crosswalk_rows()
    if not rows:
        return ""
    def n(pred):
        return fmt(sum(1 for r in rows if pred(r)))
    summary = [
        ["Correspondence rows in the project crosswalk", fmt(len(rows))],
        ["Same published label", n(lambda r: r["relation"] ==
                                   "same published label")],
        ["Not named in the 2026 published-7 table (inside the "
         "residual, not disappeared)",
         n(lambda r: r["relation"] ==
           "not named in 2026 published-7 table")],
        ["Resolved to the published residual only",
         n(lambda r: r["mapping_status"] ==
           "resolved_to_published_residual_only")],
        ["Candidate renamed category, unverified",
         n(lambda r: r["mapping_status"] ==
           "candidate_name_variant_unverified")],
        ["Unresolved (absent, residual or consolidation)",
         n(lambda r: r["mapping_status"].startswith("unresolved"))],
    ]
    tbl = table("Classification correspondence summary: how "
                "published categories relate across censuses",
                ["Correspondence", "Rows"], summary, numeric_cols=(1,))
    return f"""<h2 id="correspondence">Classification correspondence</h2>
<p>Ethnic categories are preserved as published in each census; the
project crosswalk records how each published category relates to
later classifications. A category that a later table does not name
separately is inside that table's residual — it has not disappeared.
Unresolved and candidate correspondences are stated, never guessed,
and aggregates are never split.</p>
{tbl}
<p><a href="../downloads/classification_correspondence.csv">classification_correspondence.csv</a>
— this summary as data, with the full relation and mapping-status
breakdown.</p>"""


def revision_register():
    rows = [
        ["28 December 2026", "—",
         "Demoscope Weekly licence status updated: editor "
         "confirmed the historical tables are under an open "
         "licence and republication is welcome with source "
         "links; earlier unanswered-request wording removed."],
        ["26 December 2026", "0.7.0",
         "Phase 2 website: advanced map, comparison, analysis "
         "workspace, community profiles, historical explorer, "
         "research centre. Data unchanged from the verified "
         "extraction of the same date."],
        ["26 December 2026", "—",
         "2026 census confirmed as final results (presented "
         "13 November 2026); preliminary volume carried identical "
         "ethnic figures (120/120 cells) and is superseded."],
        ["26 December 2026", "—",
         "Historical national tables 1926–1989 and the 1939 "
         "district/city table published with Demoscope Weekly "
         "attribution and source links; permission requested "
         "the same day (open licence confirmed 28 December "
         "2026)."],
    ]
    return table("Revision register: dataset and site revisions, "
                 "newest first",
                 ["Date", "Version", "Revision"], rows)


def url_parameters():
    rows = [
        ["dataset", "nsc2026 · egov2021",
         "Map, Compare regions"],
        ["group", "stable group id, for example eth_korean",
         "Map, Historical explorer"],
        ["mode", "share · count · largest · second · fractionalisation "
         "· shannon · effective · lq (map); original · harmonised "
         "(explorer)", "Map, Historical explorer"],
        ["classification", "adaptive · fixed · continuous · quantile "
         "· equal", "Map"],
        ["region / regions", "region slug; comma-separated slugs "
         "(two to four)", "Map, Compare regions"],
        ["year", "1897 · 1926 · 1939 · 1959 · 1970 · 1979 · 1989 "
         "· 2021 · 2026", "Historical explorer"],
        ["comparable", "1 (comparable observations only)",
         "Historical explorer"],
        ["rank_nsc2026 / rank_egov2021",
         "f · h · eff · hhi · cr1 · cr3 · cr5", "Analysis"],
        ["legend / labels / values", "1 · 0 (map option toggles)",
         "Map"],
    ]
    return table("Shareable URL parameters: stable ids, identical "
                 "in every language",
                 ["Parameter", "Values", "Page"], rows)


def citation_generator():
    return """<h2 id="cite">Citation generator</h2>
<p>Choose a dataset and a format; the citation is generated in
your browser. No DOI has been registered for this project, so no
DOI is shown — cite the URL and your access date. Figures must
also be cited to their original source under its licence.</p>
<div class="cite-controls">
<label for="cite-dataset">Dataset</label>
<select id="cite-dataset">
<option value="atlas">Whole atlas</option>
<option value="nsc2026">2026 census ethnic composition</option>
<option value="egov2021">2021 ethnic composition (estimate)</option>
<option value="historical">Historical tables 1926–1989</option>
<option value="districts1939">1939 districts and cities</option>
</select>
<label for="cite-format">Format</label>
<select id="cite-format">
<option value="apa">APA</option>
<option value="bibtex">BibTeX</option>
<option value="ris">RIS</option>
</select>
<label for="cite-accessed">Access date</label>
<input id="cite-accessed" type="date">
</div>
<label class="visually-hidden" for="cite-output">Generated citation</label>
<textarea id="cite-output" rows="7" readonly></textarea>
<p><button type="button" id="cite-copy">Copy citation</button>
<button type="button" id="cite-download">Download citation</button></p>
<noscript><p>The generator needs JavaScript; ready-made plain,
APA and BibTeX citations are in About, under Sources and
licences.</p></noscript>"""


def publications_section():
    path = ROOT.parent / "literature" / "literature_master.csv"
    total = verified = 0
    if path.exists():
        with path.open(encoding="utf-8") as fh:
            lit = list(csv.DictReader(fh))
        total = len(lit)
        verified = sum(1 for r in lit
                       if r["verification_status"].startswith("verified"))
    rows = [["Literature records catalogued", fmt(total)],
            ["Bibliographically verified", fmt(verified)],
            ["Identified, not yet verified", fmt(total - verified)]]
    tbl = table("Literature catalogue: verification status",
                ["Literature", "Records"], rows, numeric_cols=(1,))
    return f"""<h2 id="publications">Publications and literature</h2>
<p>The project literature catalogue records the scholarship this
atlas builds on, with verification status per record; unverified
records are labelled as such and are never cited as read. Search
the site header for an author or title to find a record.</p>
{tbl}
<p>Full catalogue: <a href="https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ/blob/main/literature/literature_master.csv">literature_master.csv</a>
in the project repository.</p>"""


def research_exports():
    """Phase 2.12 exports beyond the canonical CSV/JSON: GeoJSON
    boundaries with ODbL attribution, data dictionary and
    correspondence summary CSVs. No XLSX: binary files cannot be
    pushed through the repository's UTF-8-only push route, so the
    site must never link one (the CSVs open directly in spreadsheet
    software); stale .xlsx files are removed so local state cannot
    mask a broken link that CI would catch. Parquet needs pyarrow,
    which is not installed in the build environment, so no Parquet
    file is produced or claimed (documented on the Research
    page)."""
    written = []
    dl = ROOT / "downloads"
    dl.mkdir(parents=True, exist_ok=True)
    fields = [
        ("dataset", "Stable dataset id (nsc2026, egov2021, "
         "historical_national, districts_1939)"),
        ("dataset_kind", "census / administrative_estimate / "
         "historical census table — never mixed"),
        ("geography", "Territorial unit or district/city as published"),
        ("group_id", "Stable group id (eth_*); identical in every "
         "language, never a translated label"),
        ("group_label / original_label", "Display label / label "
         "exactly as published in the source"),
        ("measure", "population, men, women, urban, rural or "
         "mother_tongue_own_language"),
        ("count", "Published count; empty means not separately "
         "published, never zero; a reported 0 stays 0"),
        ("share_pct", "Percent of the stated denominator, recomputed "
         "on the published total"),
        ("denominator", "Explicit base of every share"),
        ("reference_date", "Date the count refers to, as published"),
        ("source / source_url", "Original publisher and direct link"),
        ("licence / licence_url / licence_note",
         "Terms that travel with the row; Demoscope-derived rows "
         "are not CC BY — open licence (editor's confirmation, "
         "28 December 2026), attribution and source links "
         "required"),
        ("value_status", "reported (including genuine zero) / "
         "missing / suppressed / not_applicable — never conflated"),
        ("comparability_status", "direct / partial / incompatible / "
         "insufficient, with the reason on the Historical explorer"),
    ]
    with (dl / "data_dictionary.csv").open("w", newline="",
                                           encoding="utf-8") as fh:
        fh.write("# EthnoAtlas UZ data dictionary (CC BY 4.0, "
                 "project documentation). Full schema: "
                 "docs/data_dictionary.md in the repository.\n")
        w = csv.writer(fh)
        w.writerow(["field", "meaning"])
        w.writerows(fields)
    written.append("downloads/data_dictionary.csv")
    rows = _crosswalk_rows()
    if rows:
        from collections import Counter
        with (dl / "classification_correspondence.csv").open(
                "w", newline="", encoding="utf-8") as fh:
            fh.write("# EthnoAtlas UZ classification correspondence "
                     "summary (CC BY 4.0 project compilation). "
                     "Counts of crosswalk rows by relation and "
                     "mapping status; unresolved stays explicit, "
                     "aggregates are never split.\n")
            w = csv.writer(fh)
            w.writerow(["dimension", "value", "rows"])
            for dim in ("relation", "mapping_status",
                        "from_classification", "to_classification"):
                for value, count in sorted(
                        Counter(r[dim] for r in rows).items()):
                    w.writerow([dim, value, count])
        written.append("downloads/classification_correspondence.csv")
    bpath = ROOT / "data" / "region_boundaries.json"
    if bpath.exists():
        bounds = json.loads(bpath.read_text(encoding="utf-8"))
        features = []
        for code, region in sorted(bounds["regions"].items()):
            polys = []
            for ring in region["rings"]:
                pts = [list(pt) for pt in ring]
                if pts and pts[0] != pts[-1]:
                    pts.append(pts[0])
                if len(pts) >= 4:
                    polys.append([pts])
            features.append({
                "type": "Feature",
                "properties": {
                    "soato_prefix": code,
                    "name_en": region["name_en"],
                    "boundary_status": "candidate research "
                    "boundaries, not official administrative "
                    "boundaries",
                    "geometry_note": "undissolved candidate rings "
                    "aggregated to the territorial unit, simplified "
                    "about 0.015 degrees; internal edges retained — "
                    "dissolve before area analysis",
                    "attribution": "© OpenStreetMap contributors; "
                    "HDX COD-AB (OCHA); pdlpad/SOATO",
                    "licence": "ODbL 1.0 derivative database "
                    "(https://opendatacommons.org/licenses/odbl/)"},
                "geometry": {"type": "MultiPolygon",
                             "coordinates": polys}})
        geojson = {"type": "FeatureCollection",
                   "name": "ethnoatlas_uz_candidate_region_boundaries",
                   "attribution": bounds.get("licence", ""),
                   "provenance": bounds.get("provenance", ""),
                   "features": features}
        (dl / "region_boundaries.geojson").write_text(
            json.dumps(geojson, ensure_ascii=False,
                       separators=(",", ":")) + "\n",
            encoding="utf-8")
        written.append("downloads/region_boundaries.geojson")
    for stale in dl.glob("*.xlsx"):
        stale.unlink()
    return written


def research():
    body = f"""
<h1>Research and data</h1>
{status_chips()}
<h2>Dataset metadata</h2>
{dataset_metadata()}
<h2 id="downloads">Dataset catalogue and downloads</h2>
{dataset_catalogue()}
<p>CSV and JSON are the canonical exports; the CSV files open
directly in spreadsheet software (Excel, LibreOffice Calc, Google
Sheets) with the same rows, licence columns and attribution notes.
Map figures download as SVG or PNG
from the map options on the home page; any page prints to PDF
through the print stylesheet (navigation and controls are hidden,
tables and charts are not clipped). Parquet is not offered: the
build environment has no Parquet library, and an unverified export
is worse than a stated gap — the CSV files import directly into
DuckDB, pandas and R.</p>
{correspondence_section()}
<h2 id="boundaries">Boundary documentation</h2>
<p>Modern maps use candidate research boundaries aggregated to the
14 territorial units — not official administrative boundaries. The
GeoJSON export keeps the undissolved candidate rings with ODbL
attribution in every feature; dissolve before area analysis. No
verified historical boundary geometry is held, so historical
counts are never drawn on modern polygons. The full boundary
research register (unit, names, hierarchy, year, source, scale,
georeferencing, confidence, licence, verification) is summarised
on the <a href="../explorer/">Historical explorer</a> and kept in
the project repository.</p>
{publications_section()}
<h2 id="revisions">Revision register</h2>
{revision_register()}
{corrections_section()}
{citation_generator()}
<h2 id="url-parameters">Shareable links</h2>
<p>Map, comparison, explorer and analysis selections are stored in the URL with stable ids, identical in every language, so a link opens the same view for every reader and the language switcher carries the selection across.</p>
{url_parameters()}
<h2 id="methodology">Methodology in brief</h2>
<ul class="tight">
<li>Census observations, administrative estimates, reconstructions and projections are always distinguished and never mixed into one series.</li>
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
<li>A reported 0 in a source cell is shown as 0.</li>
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
Uzbek (Latin, latest orthography Ö Ğ Ş Ç), Uzbek (Cyrillic),
Russian and Karakalpak. The Karakalpak version is a
machine-assisted translation pending native-speaker review and is
labelled as such; the Uzbek (Cyrillic) version is a
transliteration of the Uzbek (Latin) text.</p>
{cite_block('Research and data')}"""
    return write("research/index.html",
                 page(1, "research/", "Research and data",
                      "Sources, licences, methodology, coverage and "
                      "downloads for EthnoAtlas UZ published "
                      "aggregates.", body, extra_js="research.js"))



def sources_section():
    """The one authoritative references section (About #sources):
    every dataset + geometry, licence, denominator, reference
    date, territory, licence status, and how to cite. Data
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
        'attribution wording and licence status (open licence, '
        'confirmed by the Demoscope Weekly editor on '
        '28 December 2026; republication welcome with links to '
        'the source pages; no specific licence name stated, so '
        'not CC BY and not relicensed here) are given in full '
        'in the next section.</li>')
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
            f'<p>{esc(EGOV["reference_note"])}</p>'
            f'<p>{esc(NSC["reference_note"])}</p>'
            '<p>Original site text and compilations are CC BY 4.0 '
            '(attribute EthnoAtlas UZ / Sobir Shukurov); code is '
            'MIT. The carve-outs above keep their own terms. '
            'Download files carry source, licence and attribution '
            'on every row.</p>'
            f'<h3>{esc(LOCALE["how_to_cite"])}</h3>'
            '<p>Shukurov, Sobir (2026). EthnoAtlas UZ (independent '
            'research project), version 0.7.0, '
            '<a href="https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/">'
            'sobirbe.github.io/Ochiq-EthnoAtlas-UZ</a>, accessed on '
            'the date you viewed it. Figures must also be cited to '
            'their original source under its licence, as listed '
            'above.</p>'
            '<p>Principal researcher: Sobir Shukurov, '
            '<a href="https://orcid.org/0000-0002-2561-3589">'
            'ORCID 0000-0002-2561-3589</a>.</p>'
            + citation_formats())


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
<p>Today, representatives of more than 130 nationalities and ethnic groups call Uzbekistan their homeland. Its Constitution promises respect for every language, custom and tradition; children learn in seven languages; some 140 national cultural centres keep songs, crafts and memories alive. As President Mirziyoyev put it, “our main wealth is our great multinational people, who consider Uzbekistan their only Homeland.”</p>
<p>This atlas is an invitation to meet them. Through a century of censuses, from 1926 to 2026, it follows Uzbeks, Karakalpaks, Tajiks, Kazakhs, Russians, Tatars, Koreans and many others — where they live, how their communities grew and moved, and how together they became one people of 39 million.</p>
<p>Explore the maps. Meet the communities. Discover an open country where many peoples share one home — and one future.</p>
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
controls and neutral terminology. The Demoscope-derived
historical tables are republished with attribution and links to
the source pages: on 28 December 2026 the Demoscope Weekly
editor confirmed they are published under an open licence and
republication is welcome with source links (see below). No
specific licence name was stated, so none is claimed for those
tables.</li>
<li>Human approval precedes any final academic publication.
District-level publication requires separate disclosure and
data-quality review (completed for the 1939 district/city table
on 26 December 2026).</li>
</ul>
<h2>Current limitations</h2>
<ul class="tight">
<li>Historical national tables (1926–1989) and the 1939
district/city table are published with attribution and links to
the Demoscope Weekly source pages, under an open licence
confirmed by its editor on 28 December 2026 — see the reference
below. Regional historical tables are not published (none openly
acquired for 1959–1989); see the
<a href="../atlas/#historical-coverage">coverage notice</a>.</li>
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
orthography Ö Ğ Ş Ç), Uzbek (Cyrillic), Russian and Karakalpak.
The Karakalpak version is a machine-assisted translation pending
native-speaker review; region and group names follow the forms
used on the project owner's other sites where attested. The Uzbek
(Cyrillic) version is a transliteration of the Uzbek (Latin)
text.</li>
</ul>
<h2 id="notes-on-use">Notes on use</h2>
<p>2021 is an administrative estimate, not a census; 2026 is the
census final result, seven named groups + other, so every other
group — including Tatars, Koreans and Ukrainians — is inside
“other ethnic groups” in 2026. A missing value means “not
separately published in the source table used here”. It never
means zero. Differences between 2021 and 2026 mix any real change
with method, coverage and classification differences (21 named
groups in 2021, seven in 2026) and are not a measured rate of
change. Historical composition of a modern region is not published
here: no open regional historical table has been acquired; national
historical tables are on the <a href="../trends/">Trends</a> page,
community-profile historical series use original published labels,
and the 1939 district/city table, on 1939 boundaries that do not
correspond to modern units, is on the
<a href="../districts-1939/">1939 districts</a> page.</p>
{sources_section()}
<h2 id="demoscope-reference">Historical census tables: source
reference and licence status</h2>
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
<p><strong>Licence status:</strong> a written permission request
was sent to the Demoscope Weekly editors on 26 December 2026.
On 28 December 2026, editor <strong>Kirill Vladimirovich
Reshetnikov</strong> confirmed that these tables are published
under an <strong>open licence</strong> and that republication is
welcome, asking that links to the source be included. The
per-census source links above are therefore part of the
attribution, and anyone reusing the derived tables should keep
them. No specific licence name was stated in the confirmation,
so this project records the position as <strong>“open licence
(editor's confirmation)”</strong> and does not claim a named
Creative Commons licence for the Demoscope tables. They are
<strong>not</strong> covered by the site-content CC BY 4.0
licence and are not relicensed by this project.</p>
<h2>Contact and code</h2>
<p>Principal researcher: Sobir Shukurov,
<a href="https://orcid.org/0000-0002-2561-3589">ORCID 0000-0002-2561-3589</a>.
Project repository:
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
        fh.write("# Attribution and source links required; NOT "
                 "under CC BY. Open licence (editor's "
                 "confirmation, 28 December 2026): Demoscope "
                 "Weekly editor Kirill Vladimirovich Reshetnikov "
                 "confirmed the tables are published under an "
                 "open licence and republication is welcome with "
                 "links to the source pages; no specific licence "
                 "name was stated.\n")
        fh.write("# Counts as published, original Russian labels "
                 "preserved, shares recomputed on the published "
                 "denominator. 1926 territory incl. Tajik ASSR, "
                 "excl. Karakalpakstan. Missing category = not "
                 "separately published, never zero; reported 0 "
                 "shown as 0. The 1939 district/city table is "
                 "in districts_1939.csv.\n")
        fh.write("# Cite: EthnoAtlas UZ (independent research "
                 "project; principal researcher Sobir Shukurov), "
                 "historical national tables 1926-1989, version 0.7.0, "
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
        fh.write("# Attribution and source link required; NOT "
                 "under CC BY. Open licence (editor's "
                 "confirmation, 28 December 2026): Demoscope "
                 "Weekly editor Kirill Vladimirovich Reshetnikov "
                 "confirmed the tables are published under an "
                 "open licence and republication is welcome with "
                 "links to the source pages; no specific licence "
                 "name was stated. Published after disclosure "
                 "review on 26 December 2026.\n")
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
                 "1939 district/city table, version 0.7.0, accessed on the date you viewed it; "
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
The CSV files open directly in spreadsheet software (Excel,
LibreOffice Calc, Google Sheets); no separate spreadsheet-format
copies are published, so the CSV rows, licence columns and
attribution notes are the single canonical version.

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
   original materials, with links to the Demoscope Weekly source
   pages, is required. Open licence (editor's confirmation,
   28 December 2026): editor Kirill Vladimirovich Reshetnikov
   confirmed the tables are published under an open licence and
   republication is welcome with source links; no specific
   licence name was stated, so none is claimed here. Counts as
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
            "(demoscope.ru/weekly/ssp/); original materials incl. "
            "RGAE fond 1562, opis 336. Attribution and source "
            "links required; NOT CC BY. Open licence (editor's "
            "confirmation, 28 December 2026); republication "
            "welcome with links to the source pages.\n"}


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
                         ds["denominator"], ds["reference_date"],
                         "", 1.0 if nat else ""])
            for r in REGIONS:
                v = ds["regional"][r]["groups"].get(gid)
                rows.append([key, r, gid, LABEL[gid],
                             v["count"] if v else "",
                             round(v["share_pct"], 6) if v else "",
                             ds["regional"][r]["denominator"],
                             ds["reference_date"],
                             round(_lq(ds, gid, r), 6)
                             if v and nat else "",
                             round(v["count"] / nat["count"], 6)
                             if v and nat else ""])
        for census, row in hist_profile_rows(gid):
            status = comparability_status(gid, census["year"])[0]
            rows.append([f"census{census['year']}",
                         census["territory"], gid, LABEL[gid],
                         row["count"] if row else "",
                         round(row["share_pct"], 6) if row else "",
                         census["denominator"],
                         census["reference_date"], "", status])
        out.append(_write_csv(
            f"charts/community-{SLUG[gid]}.csv",
            ATTR["nsc2026"] + ATTR["egov2021"] + ATTR["hist"] +
            "# Empty count = not separately published, never "
            "zero. Historical rows carry the comparability "
            "status in share_of_group_or_status.\n",
            cols + ["location_quotient",
                    "share_of_group_or_status"], rows))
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
    # analysis: regional diversity per dataset (separate k)
    for key in ("nsc2026", "egov2021"):
        ds = DS[key]
        rows = []
        nat = _region_indices(ds)
        rows.append([key, "Republic of Uzbekistan", nat[7],
                     round(nat[0], 6), round(nat[1], 6),
                     round(nat[2], 6), round(nat[3], 6),
                     round(nat[4], 6), round(nat[5], 6),
                     round(nat[6], 6), ds["reference_date"]])
        for r in REGIONS:
            idx = _region_indices(ds, r)
            rows.append([key, r, idx[7], round(idx[0], 6),
                         round(idx[1], 6), round(idx[2], 6),
                         round(idx[3], 6), round(idx[4], 6),
                         round(idx[5], 6), round(idx[6], 6),
                         ds["reference_date"]])
        out.append(_write_csv(
            f"charts/analysis-diversity-{key}.csv",
            ATTR[key] + "# F=1-sum(s_i^2); H=-sum(s_i ln s_i); "
            "effective=exp(H); HHI=sum(s_i^2)=1-F; CRn=sum of n "
            "largest shares; k=published categories. 2026 k=8 "
            "is a truncation lower bound; never compare across k.\n",
            ["dataset", "geography", "categories_k",
             "fractionalization_F", "shannon_H",
             "effective_number_groups", "hhi", "cr1", "cr3",
             "cr5", "reference_date"], rows))
    # analysis: location quotients 2026, every group x region
    rows = []
    for gid in NSC["national"]:
        ns = NSC["national"][gid]["share_pct"]
        for r in REGIONS:
            cell = NSC["regional"][r]["groups"][gid]
            rows.append(["nsc2026", r, gid, LABEL[gid],
                         round(cell["share_pct"], 6), round(ns, 6),
                         round(cell["share_pct"] / ns, 6),
                         NSC["reference_date"]])
    out.append(_write_csv(
        "charts/analysis-location-quotients-2026.csv",
        ATTR["nsc2026"] + "# LQ = regional share / national share.\n",
        ["dataset", "geography", "group_id", "group_label",
         "regional_share_pct", "national_share_pct",
         "location_quotient", "reference_date"], rows))
    # analysis: sex + urban 2026
    rows = []
    for gid in NSC["sex_national"]:
        sx = NSC["sex_national"][gid]
        ub = NSC["urban_rural_national"][gid]
        rows.append(["nsc2026", gid, LABEL[gid], sx["total"],
                     sx["men"], sx["women"],
                     round(100 * sx["women"] / sx["men"], 4),
                     ub["urban"], ub["rural"],
                     round(100 * ub["urban"] / ub["total"], 6),
                     NSC["reference_date"]])
    out.append(_write_csv(
        "charts/analysis-sex-urban-2026.csv", ATTR["nsc2026"],
        ["dataset", "group_id", "group_label", "total", "men",
         "women", "women_per_100_men", "urban", "rural",
         "urban_share_pct", "reference_date"], rows))
    # analysis (2.7): composition matrices, LQ 2021, group
    # concentration/dissimilarity, concentration curves,
    # historical observation indices; explorer (2.9) harmonised
    # observations with comparability status
    for key in ("nsc2026", "egov2021"):
        ds = DS[key]
        rows = []
        for r in REGIONS:
            for gid in ds["national"]:
                cell = ds["regional"][r]["groups"][gid]
                rows.append([key, r, gid, LABEL[gid],
                             cell["count"],
                             round(cell["share_pct"], 6),
                             ds["regional"][r]["denominator"],
                             ds["reference_date"]])
        out.append(_write_csv(
            f"charts/analysis-heatmap-share-{key}.csv", ATTR[key],
            cols, rows))
        rows = []
        for gid in ds["national"]:
            c = _group_concentration(ds, gid)
            rows.append([key, gid, LABEL[gid],
                         round(c["cr1"], 6), round(c["cr3"], 6),
                         round(c["cr5"], 6), round(c["d"], 6),
                         c["peak_region"],
                         round(c["peak_lq"], 6),
                         ds["reference_date"]])
        out.append(_write_csv(
            f"charts/analysis-concentration-{key}.csv",
            ATTR[key] + "# CRn = share of the group's national "
            "count in its n largest territorial units. D = "
            "dissimilarity index across the 14 territorial units "
            "(distributional, not neighbourhood segregation). "
            "Other ethnic groups is an aggregated residual, not "
            "a community.\n",
            ["dataset", "group_id", "group_label", "cr1", "cr3",
             "cr5", "dissimilarity_D", "peak_lq_region",
             "peak_lq", "reference_date"], rows))
    rows = []
    for gid in EGOV["national"]:
        ns = EGOV["national"][gid]["share_pct"]
        for r in REGIONS:
            cell = EGOV["regional"][r]["groups"][gid]
            rows.append(["egov2021", r, gid, LABEL[gid],
                         round(cell["share_pct"], 6), round(ns, 6),
                         round(cell["share_pct"] / ns, 6),
                         EGOV["reference_date"]])
    out.append(_write_csv(
        "charts/analysis-location-quotients-2021.csv",
        ATTR["egov2021"] + "# LQ = regional share / national "
        "share. 2021 is an administrative estimate, not a "
        "census.\n",
        ["dataset", "geography", "group_id", "group_label",
         "regional_share_pct", "national_share_pct",
         "location_quotient", "reference_date"], rows))
    rows = []
    for gid in NAMED_2026:
        ranked = sorted(REGIONS, key=lambda r: -_lq(NSC, gid, r))
        total = NSC["national"][gid]["count"]
        cx = cy = 0.0
        rows.append(["nsc2026", gid, LABEL[gid], 0, "", 0.0, 0.0,
                     NSC["reference_date"]])
        for i, r in enumerate(ranked, 1):
            cx += (NSC["regional"][r]["denominator"]
                   / NSC["denominator"])
            cy += (NSC["regional"][r]["groups"][gid]["count"]
                   / total)
            rows.append(["nsc2026", gid, LABEL[gid], i, r,
                         round(cx, 6), round(cy, 6),
                         NSC["reference_date"]])
    out.append(_write_csv(
        "charts/analysis-concentration-curves-2026.csv",
        ATTR["nsc2026"] + "# Regions ranked by location quotient "
        "descending; x = cumulative share of national "
        "population, y = cumulative share of the group. "
        "Residual excluded (aggregate, not a community).\n",
        ["dataset", "group_id", "group_label", "rank",
         "territorial_unit", "cumulative_population_share",
         "cumulative_group_share", "reference_date"], rows))
    rows = []
    for label, year, kind, k, denom, idx in historical_indices():
        rows.append([year, kind, label, k, round(idx[0], 6),
                     round(idx[1], 6), round(idx[2], 6),
                     round(idx[3], 6), denom])
    out.append(_write_csv(
        "charts/analysis-historical-indices.csv",
        ATTR["hist"] + ATTR["egov2021"] + ATTR["nsc2026"] +
        "# F/H/effective/HHI on as-published categories (k "
        "stated). Values across rows are not comparable; 2026 "
        "k=8 is a truncation lower bound; never compare 2021 "
        "with 2026 diversity directly. Nothing interpolated.\n",
        ["year", "kind", "dataset", "categories_k",
         "fractionalization_F", "shannon_H",
         "effective_number_groups", "hhi", "denominator"], rows))
    rows = []
    meta = {m["year"]: m for m in _explorer_year_meta()}
    for g in GROUPS:
        gid = g["id"]
        for year in EXPLORER_YEARS:
            status, orig, count, share_pct = \
                comparability_status(gid, year)
            rows.append([year, meta[year]["kind"], gid,
                         LABEL[gid], orig or "",
                         count if count is not None else "",
                         round(share_pct, 6)
                         if share_pct is not None else "",
                         meta[year]["denominator"] or "",
                         status, meta[year]["reference_date"],
                         meta[year]["territory"]])
    out.append(_write_csv(
        "charts/explorer-harmonised.csv",
        ATTR["hist"] + ATTR["egov2021"] + ATTR["nsc2026"] +
        "# Harmonised classification: exact original-label "
        "matching only. Status direct/partial/incompatible/"
        "insufficient per observation; empty count = not "
        "separately published or no verified data (1897), "
        "never zero. Mother tongue is a separate dimension.\n",
        ["year", "kind", "group_id", "group_label",
         "original_label", "count", "share_pct", "denominator",
         "comparability_status", "reference_date", "territory"],
        rows))
    return out


# ------------------------------------------------------- search ----
REGION_ALIASES = {
    "Republic of Karakalpakstan": ["Karakalpakstan", "Qoraqalpoğiston",
        "Qoraqalpogiston", "Qaraqalpaqstan", "Каракалпакстан", "Қорақалпоғистон",
        "Республика Каракалпакстан"],
    "Andijan Region": ["Andijan", "Andijon", "Андижан", "Андижон"],
    "Bukhara Region": ["Bukhara", "Buxoro", "Бухара", "Бухоро"],
    "Jizzakh Region": ["Jizzakh", "Jizzax", "Джизак", "Жиззах"],
    "Kashkadarya Region": ["Kashkadarya", "Qashqadaryo", "Кашкадарья", "Қашқадарё"],
    "Navoi Region": ["Navoi", "Navoiy", "Nawayı", "Навои", "Навоий"],
    "Namangan Region": ["Namangan", "Наманган"],
    "Samarkand Region": ["Samarkand", "Samarqand", "Самарканд", "Самарқанд"],
    "Surkhandarya Region": ["Surkhandarya", "Surxondaryo",
        "Сурхандарья", "Сурхондарё"],
    "Syrdarya Region": ["Syrdarya", "Sirdaryo", "Сырдарья", "Сирдарё"],
    "Tashkent Region": ["Tashkent Region", "Toshkent viloyati",
        "Toşkent viloyati", "Ташкентская область",
        "Тошкент вилояти"],
    "Fergana Region": ["Fergana", "Farg'ona", "Farğona", "Фергана", "Фарғона"],
    "Khorezm Region": ["Khorezm", "Xorazm", "Xorezm", "Хорезм", "Хоразм"],
    "Tashkent city": ["Tashkent", "Toshkent", "Toşkent", "Ташкент",
        "Tashkent qalası", "Toşkent şahri", "Тошкент шаҳри"]}


def search_index():
    """Static client-side search index (lazy-loaded by search.js).
    Titles localized from the strings dictionaries; aliases carry
    old/new Uzbek spellings, Russian labels, transliterations."""
    dicts = {lang: json.loads((ROOT / "locales" /
             f"strings_{lang}.json").read_text(encoding="utf-8"))
             for lang in ("uz", "uz-cyrl", "ru", "kaa")}
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from make_uz_cyrl import translit as uz_cyrl

    def titles(en):
        return {"en": en,
                **{lang: dicts[lang].get(en, en) for lang in dicts}}

    entries = []
    pages = [("Home", "", ["map", "explore"]),
             ("Atlas — coverage and method", "atlas/", ["atlas", "map"]),
             ("Ethnic communities", "communities/", ["groups"]),
             ("Regions", "regions/", ["territorial units"]),
             ("Compare regions", "compare/",
              ["compare", "comparison", "side by side"]),
             ("Trends and comparison", "trends/",
              ["history", "censuses", "stepper"]),
             ("Historical districts 1939", "districts-1939/",
              ["1939 districts", "район"]),
             ("Historical explorer", "explorer/",
              ["history", "comparability", "1897", "harmonised"]),
             ("Analysis", "analysis/",
              ["diversity", "fractionalization", "location quotient"]),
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
    # Community aliases: source labels as published plus every
    # documented historical published label for the group (exact
    # original-label matching only; a label that was not equated
    # with the group, e.g. «цыгане» for Lyuli, is NOT an alias).
    hist_labels = {}
    for census in HIST_CENSUSES:
        for row in census["rows"]:
            hist_labels.setdefault(row["group_id"], [])
            if row["original_label"] not in hist_labels[row["group_id"]]:
                hist_labels[row["group_id"]].append(row["original_label"])
    for g in GROUPS:
        aliases = [v for v in g["source_labels"].values() if v]
        aliases += hist_labels.get(g["id"], [])
        entries.append({"type": "community",
                        "url": f"communities/{SLUG[g['id']]}/",
                        "t": titles(g["label"]),
                        "a": sorted(set(aliases))})
    # Indicators (stable ids M01-M08 + analysis indices)
    indicators = [
        ("Share of region (%) — M01", "",
         ["M01", "share", "ulush", "доля"]),
        ("Count, proportional circles — M02", "",
         ["M02", "count", "son", "численность"]),
        ("Largest published group — M03", "", ["M03", "largest"]),
        ("Second-largest published group — M04", "",
         ["M04", "second largest"]),
        ("Fractionalisation F — M05", "analysis/",
         ["M05", "fractionalization", "fractionalisation", "F",
          "fraksionallashuv", "фракционализация"]),
        ("Shannon diversity H — M06", "analysis/",
         ["M06", "Shannon", "H", "entropy", "Шеннон"]),
        ("Effective number of groups — M07", "analysis/",
         ["M07", "effective number", "effektiv"]),
        ("Location quotient — M08", "analysis/",
         ["M08", "LQ", "location quotient", "joylashuv",
          "коэффициент локализации"]),
        ("Dissimilarity D", "analysis/",
         ["dissimilarity", "D", "nomutanosiblik",
          "индекс несходства"]),
        ("Concentration CR1 CR3 CR5", "analysis/",
         ["CR1", "CR3", "CR5", "concentration", "konsentratsiya"]),
        ("Mother tongue", "languages/",
         ["mother tongue", "ona tili", "родной язык"]),
    ]
    for title, url, aliases in indicators:
        entries.append({"type": "indicator", "url": url,
                        "t": titles(title), "a": aliases})
    # Publications from the literature catalogue (original titles;
    # verification status stays on the Research page summary)
    lit_path = ROOT.parent / "literature" / "literature_master.csv"
    if lit_path.exists():
        with lit_path.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                title = (r["translated_title"] or
                         r["original_title"]).strip()
                if not title:
                    continue
                entries.append({
                    "type": "publication",
                    "url": "research/#publications",
                    "t": {"en": f"{r['authors'].split(';')[0].strip()} "
                                f"({r['year']}) — {title}",
                          "uz": f"{r['authors'].split(';')[0].strip()} "
                                f"({r['year']}) — {title}",
                          "uz-cyrl": uz_cyrl(
                              f"{r['authors'].split(';')[0].strip()} "
                              f"({r['year']}) — {title}"),
                          "ru": f"{r['authors'].split(';')[0].strip()} "
                                f"({r['year']}) — "
                                f"{r['original_title'].strip()}",
                          "kaa": f"{r['authors'].split(';')[0].strip()} "
                                 f"({r['year']}) — {title}"},
                    "a": [r["authors"], r["original_title"],
                          r["translated_title"], r["year"],
                          r["journal_or_publisher"]]})
    for o in DIST["oblasts"]:
        for u in o["units"]:
            entries.append({
                "type": "district1939", "url": "districts-1939/",
                "t": {"en": f"{u['name_translit']} ({o['label_en']}, 1939)",
                      "uz": f"{u['name_translit']} (1939)",
                      "uz-cyrl": uz_cyrl(
                          f"{u['name_translit']} (1939)"),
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
    written = downloads() + research_exports() + chart_csvs()
    written += [home(), atlas(), communities_index()]
    written += [community_page(g) for g in GROUPS]
    written.append(regions_index())
    written.append(compare_page())
    written += [region_page(r) for r in REGIONS]
    written += [trends(), analysis(), explorer(),
                districts_1939(), languages(), research(), about()]
    written += search_index()
    pages = [w for w in written if w.endswith(".html")]
    # Phase 10: Uzbek (Latin) / Uzbek (Cyrillic) / Russian /
    # Karakalpak mirrors + language switcher and hreflang on every
    # page (build_i18n.py; dictionaries in
    # website/locales/strings_{uz,uz-cyrl,ru,kaa}.json).
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_i18n
    written += build_i18n.generate()
    # sitemap (all languages, absolute URLs), robots, 404, favicon
    urls = []
    for rel in pages:
        urls.append(SITE_URL + rel.replace("index.html", ""))
        for lang in ("uz", "uz-cyrl", "ru", "kaa"):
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
        " · <a href=\"/Ochiq-EthnoAtlas-UZ/uz-cyrl/\">Ўзбек</a>"
        " · <a href=\"/Ochiq-EthnoAtlas-UZ/ru/\">Русский</a> · "
        "<a href=\"/Ochiq-EthnoAtlas-UZ/kaa/\">Qaraqalpaqsha</a>."
        "</p></div></main></body></html>\n", encoding="utf-8")
    written += ["sitemap.xml", "robots.txt", "404.html"]
    print(f"Built {len(pages)} EN pages, {len(written)} files:")
    for rel in written:
        print(" ", rel)


if __name__ == "__main__":
    main()
