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
from site_config import SITE_URL, SITE_PATH, publish_links
import hashlib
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
    """Displayed share/percentage: one decimal place site-wide
    (owner instruction 2026-12-28). A nonzero share below 0.05%
    reads "<0.1" (never a misleading 0.0); 0.0 is a true zero
    only. Counts are unchanged and downloads keep full
    precision; methodology/validation formulas keep theirs.
    The "<" is escaped to &lt; at write() time."""
    if v is None:
        return "—"
    if v == 0:
        return "0.0"
    if 0 < v < 0.05:
        return "<0.1"
    return f"{v:.1f}"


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
# Label points spread to reduce collisions in the crowded east
# and south (external review 2026-12-28); also the proportional-
# circle centres in count mode and keyboard-navigation centres.
LABEL_POS = {
    "Republic of Karakalpakstan": (58.6, 42.9), "Khorezm Region": (61.05, 41.3),
    "Navoi Region": (64.3, 41.9), "Bukhara Region": (63.5, 39.55),
    "Kashkadarya Region": (65.8, 38.85), "Surkhandarya Region": (67.65, 37.95),
    "Samarkand Region": (66.35, 39.8), "Jizzakh Region": (67.8, 40.3),
    "Syrdarya Region": (68.6, 40.62), "Tashkent Region": (70.15, 41.85),
    "Tashkent city": (69.0, 41.35), "Namangan Region": (71.45, 41.32),
    "Andijan Region": (72.5, 40.92), "Fergana Region": (71.25, 40.18)}
# Eastern inset (Tashkent/Fergana callout): the same dissolved
# geometry re-drawn at a cropped viewBox so the small eastern
# units stay legible and clickable; map.js shades every
# .map-region[data-region] copy, so the inset tracks the main map.
INSET_REGIONS = ("Jizzakh Region", "Syrdarya Region",
                 "Tashkent Region", "Tashkent city",
                 "Namangan Region", "Andijan Region", "Fergana Region")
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
    """Region outline: data/region_boundaries.json rings are
    dissolved region boundaries (districts dissolved before
    simplification, shared arcs simplified once — see
    extract_boundaries.py), so every ring segment is boundary
    and is drawn exactly once; check_site.py guards that no
    segment is interior and that the outline segment count
    equals the ring segment count. Edges are chained into
    polylines to keep the path compact."""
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


def legend_edges(edges, measure):
    """Keep adjacent breaks distinct even below a tenth of a percent."""
    if measure != "share":
        return [fmt(round(v)) for v in edges]
    for digits in range(1, 10):
        labels = [f"{v:.{digits}f}%" for v in edges]
        if (len(set(labels)) == len(set(edges))
                and all(v == 0 or float(t[:-1]) for v, t in zip(edges, labels))):
            return labels
    raise ValueError("Map thresholds cannot be distinguished")


def classification_control(uid):
    return f"""<div><label for="{uid}-classification">Classification</label>
  <select id="{uid}-classification" title="Automatic">
    <option value="adaptive" selected>Automatic</option>
    <option value="fixed">Fixed (comparable)</option>
    <option value="continuous">Smooth shading</option>
    <option value="quantile">Equal number of regions</option>
    <option value="equal">Equal steps</option>
  </select></div>"""


ADAPTIVE_NOTE = "Colours compare regions within this selection only."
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
        bounds = legend_edges(edges, measure)
        labels = [f"{bounds[i]}–"
                  f"{'≤' if i == 4 else '<'}"
                  f"{bounds[i + 1]}"
                  for i in range(5)]
    elif measure == "share":
        labels = ["<0.5%", "0.5–<2.0%", "2.0–<10.0%",
                  "10.0–<50.0%", "≥50.0%"]
    else:
        labels = ["<1,000", "1,000–<10,000", "10,000–<100,000",
                  "100,000–<1,000,000", "≥1,000,000"]
    return "".join(
        f'<li><span class="swatch" style="background:'
        f'{MAP_PALETTE[i]}"></span>{esc(labels[i])} (n={counts[i]})</li>'
        for i in range(5))


def map_data_json(ui_labels=None):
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
    if ui_labels:
        data["ui_labels"] = ui_labels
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


# Plain-language indicator names (3.0): internal mode ids stay
# stable for URL state, but no M-codes are shown to readers.
MAP_MODES = [
    ("share", "Population share"),
    ("count", "Population count"),
    ("largest", "Largest ethnic group"),
    ("second", "Second-largest ethnic group"),
    ("fractionalisation", "Ethnic diversity"),
    ("shannon", "Diversity index — Shannon"),
    ("effective", "Effective number of groups"),
    ("lq", "Relative concentration"),
]
MAP_MODES_UNAVAILABLE = [
    ("urban", "Urban share by ethnicity (national only, not mapped)"),
    ("sex", "Sex ratio (national only, not mapped)"),
    ("historical", "Historical distribution (table only, no map)"),
    ("change", "Change over time (no comparable pair, not mapped)"),
]


def national_panel_body(depth):
    """Server-rendered default panel (3.0): the national summary is
    visible before any selection, so the map+panel layout never
    starts empty. assets/js/map.js re-renders the same summary for
    the chosen dataset/group and replaces it with a region summary
    on selection; closing a region returns here. Structured label/
    value nodes keep every string translatable without embedding
    numbers in sentences."""
    nat = NSC["national"]
    counts = [nat[g]["count"] for g in nat]
    f, h, eff, _hhi, _c1, _c3, _c5, k = _indices(counts)
    leading = sorted(nat, key=lambda g: -nat[g]["count"])[:3]
    items = "".join(
        f'<li><span>{esc("Other ethnic groups (aggregated)" if g == "eth_other" else LABEL[g])}</span>'
        f' — {share(nat[g]["share_pct"])}% ({fmt(nat[g]["count"])})</li>'
        for g in leading)
    uz = nat["eth_uzbek"]
    return f"""<dl class="panel-facts">
<div><dt>Population</dt><dd>{fmt(NSC["denominator"])}</dd></div>
<div><dt>Reference date</dt><dd>{esc(NSC["reference_date"])}</dd></div>
<div><dt><span>Selected group</span>: <span>Uzbeks</span></dt><dd>{fmt(uz["count"])} ({share(uz["share_pct"])}%)</dd></div>
<div><dt>Chance two residents differ in ethnicity</dt><dd>{share(100 * f)}%<details class="measures"><summary aria-label="F, H, k">ⓘ</summary><span>F {f:.3f} · H {h:.3f} · {eff:.2f} (k={k})</span></details></dd></div>
</dl>
<h4>Leading published communities</h4>
<ol class="top-list">{items}</ol>
<p class="panel-hint">Select a region on the map for its summary.</p>"""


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
        f'<option value="{v}" disabled hidden>{esc(t)}</option>'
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
    # Eastern inset inside the callout: duplicate shapes/labels/
    # circles for the seven small eastern units at a cropped
    # viewBox. Duplicates are aria-hidden and out of the tab
    # order (the main map carries the accessible links, as with
    # the Tashkent city marker); map.js re-shades, re-labels and
    # re-sizes every [data-region] copy, and clicks open the
    # same region panel. No new user-facing strings: the title
    # and short region names are existing dictionary keys.
    inset_shapes, inset_labels, inset_circles = [], [], []
    for region in INSET_REGIONS:
        rings = BOUND["regions"][REGION_CODE[region]]["rings"]
        cls = _class(default[region], breaks)
        cell = NSC["regional"][region]["groups"]["eth_uzbek"]
        title = (f'{region}: Uzbeks {share(cell["share_pct"])}% '
                 f'({fmt(cell["count"])} of '
                 f'{fmt(NSC["regional"][region]["denominator"])}) — '
                 f'2026 census (final results). Open region profile.')
        inset_shapes.append(
            f'<a class="map-region" tabindex="-1" aria-hidden="true" '
            f'href="{p}regions/{slug(region)}/" '
            f'data-region="{esc(region)}" aria-label="{esc(title)}">'
            f'<title>{esc(title)}</title>'
            f'<path d="{_path(rings)}" fill="{MAP_PALETTE[cls]}" '
            f'stroke="{MAP_PALETTE[cls]}"/>'
            f'<path class="region-outline" '
            f'd="{_outline_path(rings)}"/></a>')
        # inset-only label points: Jizzakh/Syrdarya labels would
        # clip at the crop's west edge at their main-map points
        _ipos = {"Jizzakh Region": (68.35, 40.22),
                 "Syrdarya Region": (68.95, 40.6),
                 "Tashkent city": (69.15, 41.28),
                 "Tashkent Region": (70.35, 41.95),
                 "Namangan Region": (71.7, 41.38),
                 "Andijan Region": (72.6, 40.85),
                 "Fergana Region": (71.25, 40.05)}.get(
                     region, LABEL_POS[region])
        cx, cy = _xy(*_ipos)
        inset_labels.append(
            f'<text class="map-label inset-label" '
            f'data-region="{esc(region)}" x="{cx:.0f}" y="{cy:.0f}" '
            f'text-anchor="middle">{esc(SHORT[region])}</text>')
        _ccx, _ccy = _xy(*LABEL_POS[region])
        inset_circles.append(
            f'<circle class="prop-circle inset-circle" '
            f'data-region="{esc(region)}" '
            f'cx="{_ccx:.0f}" cy="{_ccy:.0f}" r="0" hidden/>')
    _ix0, _iy0 = _xy(67.55, 42.4)
    _ix1, _iy1 = _xy(73.3, 39.85)
    inset_svg = (
        f'<svg class="territorial-map inset-map" '
        f'viewBox="{_ix0:.0f} {_iy0:.0f} {_ix1 - _ix0:.0f} '
        f'{_iy1 - _iy0:.0f}" role="group" '
        f'aria-label="Tashkent and Fergana">'
        f"{''.join(inset_shapes)}"
        f'<g class="prop-circles">{"".join(inset_circles)}</g>'
        f"{''.join(inset_labels)}</svg>")
    return f"""
<section class="map-block" id="{uid}-block" aria-labelledby="{uid}-h">
<h2 id="{uid}-h">Ethnic composition of Uzbekistan</h2>
<div class="map-controls">
  <div><label for="{uid}-dataset">Dataset</label>
  <select id="{uid}-dataset" title="2026 census (final results)">
    <option value="nsc2026" selected>2026 census (final results)</option>
    <option value="egov2021">2021 administrative estimate (not a census)</option>
  </select></div>
  <div><label for="{uid}-measure">Indicator</label>
  <select id="{uid}-measure" title="Population share">{mode_opts}</select></div>
  <div><label for="{uid}-group">Ethnic group</label>
  <select id="{uid}-group" title="Uzbeks">{group_opts}</select></div>
</div>
<div class="map-missing" id="{uid}-unavailable" hidden>
<p role="status" id="{uid}-unavailable-label"></p>
<button type="button" id="{uid}-restore">View 2021 estimate</button>
</div>
<details class="map-advanced" id="{uid}-advanced">
<summary>Map settings</summary>
<div class="map-advanced-grid">
  {classification_control(uid)}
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
<p class="map-note">Counts are proportional circles at each region's label point — area encodes the count; this is not a dot-density map and shows no settlement locations. Urban share and sex ratio are published nationally only, historical distribution is a table without verified boundaries, and change over time has no comparable pair: the 2021 estimate and 2026 census are different measurements. Those indicators are not mapped.</p>
<p class="map-note">Keyboard: Tab to a region, arrow keys move between regions, Enter opens its summary, Esc returns to the national summary.</p>
</details>
<div id="{uid}-output">
<figure class="chart map-figure" id="{uid}-figure">
<figcaption id="{uid}-caption">Uzbeks, Population share, 2026 census (final results)</figcaption>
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
<button type="button" class="inset-toggle" id="{uid}-inset-toggle" aria-expanded="false" aria-controls="{uid}-callout" hidden>Tashkent and Fergana</button>
<div class="map-callout map-inset" id="{uid}-callout">
<strong>Tashkent and Fergana</strong>
{inset_svg}
<ul>{callout_rows}</ul>
</div>
<div class="map-tooltip" id="{uid}-tooltip" hidden></div>
</div>
<aside class="region-panel" id="{uid}-panel"
 aria-labelledby="{uid}-panel-title">
<button type="button" class="panel-close" id="{uid}-panel-close" hidden
 aria-label="Show national summary">×</button>
<h3 id="{uid}-panel-title">Uzbekistan</h3>
<div id="{uid}-panel-body">{national_panel_body(depth)}</div>
<p class="panel-actions"><a id="{uid}-panel-profile"
 href="{p}regions/">All regions</a>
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
<ol class="map-rank" id="{uid}-rank"></ol>
<p class="map-legend-note" id="{uid}-class-note">{ADAPTIVE_NOTE}</p>
<p class="map-legend-note" id="{uid}-mode-note"></p>
<p class="source">Boundaries: candidate research boundaries, not official administrative boundaries.</p>
<div id="{uid}-source">{source_line("nsc2026", regional=True)}</div>
</figure>
<p class="comparison-note">The 2021 estimate (not a census) and the 2026 census use different methods. The difference between them does not measure population change.</p>
{('<details class="home-fold"><summary>Regional rankings and data notes</summary>' if depth == 0 else '')}
<p class="dataset-note">2026 census (final results) publishes seven named groups + other; groups named only in the 2021 estimate (for example Tatars, Koreans and Ukrainians) are inside “Other ethnic groups” in 2026 — not separately published, never zero. The 2021 estimate and the 2026 census are different measurements; switching dataset is not a trend.</p>
<div id="{uid}-table">{tbl}</div>
{csv_link("charts/map-regional.csv", depth)}
{('</details><p class="atlas-link"><a href="atlas/" id="home-map-atlas-link">Interactive Atlas</a></p>' if depth == 0 else '')}
</div>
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
  <select id="{uid}-dataset" title="2026 census (final results)">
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
  <select id="{uid}-measure" title="Share of region (%)">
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
        return (f'<p class="source"><span>{census["year"]} Census'
                f' · Historical boundaries</span> · '
                f'<span>{LOCALE["denominator"]}</span>: '
                f'<span>{fmt(census["denominator"])}</span> · '
                f'<a href="__ABOUT_SOURCES__">About</a></p>')
    return ('<p class="source"><span>Censuses 1926–1989 · '
            'Historical boundaries</span> · '
            '<span>Denominators per census in the tables below</span>'
            ' · <a href="__ABOUT_SOURCES__">About</a></p>')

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


def historical_chart(discrete=False):
    """Small multiples: share (%) of the seven groups named in 2026,
    census points 1926-1989 + 2026, with the 2021 administrative
    estimate as a separate unconnected marker. Dashed connectors
    join census points only; nothing is interpolated and no values
    exist between censuses. Each panel has its own labelled scale.
    No colour is assigned to any group (single blue, marker shape
    encodes dataset type). discrete=True (home page): markers
    only, no connectors at all, so nothing is joined across the
    1926 territory break, the 2021 estimate or the 2026
    truncation; those three observations carry distinct marker
    shapes (ring, hollow square, double ring)."""
    years = [c["year"] for c in HIST_CENSUSES] + [2026]
    panels = []
    pw, ph, pad_l, pad_b, pad_t = 340, 202, 44, 46, 30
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
            # 2021/2026 ticks are 5 years apart on a century
            # scale: stagger the 2021 label to a second row
            dy = 27 if year == 2021 else 15
            el.append(f'<text x="{x + dx:.0f}" y="{ph - pad_b + dy}" '
                      f'text-anchor="{anchor}" font-size="10" '
                      f'fill="currentColor">{year}</text>')
        # dashed census connectors; 1989->2026 segment lighter (gap)
        for (y1, v1), (y2, v2) in ([] if discrete
                                   else zip(pts, pts[1:])):
            x1, yy1 = xy(y1, v1); x2, yy2 = xy(y2, v2)
            dash = "2 4" if y1 == 1989 else "5 3"
            el.append(f'<line x1="{x1:.1f}" y1="{yy1:.1f}" x2="{x2:.1f}" '
                      f'y2="{yy2:.1f}" stroke="#006D77" '
                      f'stroke-width="1.6" stroke-dasharray="{dash}">'
                      f'</line>')
        for year, val in pts:
            x, y = xy(year, val)
            if discrete and year == 1926:
                # territory break: hollow ring, not a solid point
                el.append(f'<circle class="hist-point hist-point-break" '
                          f'data-year="{year}" data-cx="{x:.1f}" '
                          f'cx="{x:.1f}" cy="{y:.1f}" r="4.4" '
                          f'fill="#ffffff" stroke="#102A43" '
                          f'stroke-width="2"></circle>')
            elif discrete and year == 2026:
                # publication truncation: double ring
                el.append(f'<circle class="hist-point hist-point-trunc" '
                          f'data-year="{year}" data-cx="{x:.1f}" '
                          f'cx="{x:.1f}" cy="{y:.1f}" r="6" '
                          f'fill="none" stroke="#8A5A24" '
                          f'stroke-width="1.6"></circle>'
                          f'<circle class="hist-point" '
                          f'data-year="{year}" data-cx="{x:.1f}" '
                          f'cx="{x:.1f}" cy="{y:.1f}" r="3.6" '
                          f'fill="#102A43"></circle>')
            else:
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
        # estimate value below its hollow square in the discrete
        # home chart, so it cannot collide with the 2026 label
        ey = y + 17 if discrete else y + 4
        el.append(f'<text x="{x - 6:.1f}" y="{ey:.1f}" '
                  f'text-anchor="end" font-size="10.5" '
                  f'font-style="italic" fill="currentColor">'
                  f'{share(est)}</text>')
        aria = (f'{LABEL[gid]} share of the published national '
                f'total at each observation, 1926 to 2026, '
                f'markers only, with the 2021 administrative '
                f'estimate as a hollow marker. Exact values are '
                f'in the downloadable CSV.' if discrete else
                f'{LABEL[gid]} share of population at each census '
                f'1926 to 2026, with the 2021 administrative '
                f'estimate as a separate marker. Exact values are '
                f'in the data table below.')
        panels.append(f'<svg viewBox="0 0 {pw} {ph}" role="img" '
                      f'focusable="false" aria-label="{esc(aria)}">'
                      + "".join(el) + "</svg>")
    grid = "".join(f'<div class="hist-panel">{p}</div>' for p in panels)
    if discrete:
        return ('<div class="hist-grid">' + grid + "</div>"
                '<p class="source">● census point. ○ 1926 census on '
                'a different territory (including the Tajik ASSR, '
                'excluding Karakalpakstan). □ 2021 administrative '
                'estimate — not a census, shown as a hollow '
                'marker. ◎ 2026 census final results, which name '
                'only seven groups plus “other ethnic groups” '
                '(publication truncation). Each panel has its own '
                'scale, so slopes are not comparable between '
                'panels.</p>')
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
SOURCE_SHORT = {"nsc2026": "2026 Census (final) · 15 Jan 2026",
                "egov2021": "2021 Administrative Estimate "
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
        return (f'<p class="source"><span>'
                f'{esc(SOURCE_SHORT[key])}</span> · '
                f"<span>Share of each region's population</span> · "
                f'<span>National total</span>: '
                f'<span>{fmt(denom)}</span> · '
                f'<a href="__ABOUT_SOURCES__">About</a></p>')
    return (f'<p class="source"><span>'
            f'{esc(SOURCE_SHORT[key])}</span> · '
            f'<span>{LOCALE["denominator"]}</span>: '
            f'<span>{fmt(denom)}</span> · '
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
    """Compact coverage label only; the full source, licence and
    coverage account lives once in About (3.0 P8)."""
    return """<div class="notice" id="historical-coverage">
<strong>Historical national tables and the 1939 district/city
table published; regional historical tables held.</strong>
<a href="{about}">About</a></div>""".replace(
        "{about}", "../" * depth + "about/#demoscope-reference")


def district_notice(depth=1):
    """Compact label only (3.0 P8); detail in About."""
    return """<div class="notice" id="district-coverage">
<strong>District data: 1939 published as a table; modern district
data pending release.</strong>
<a href="{districts}">1939 districts</a> ·
<a href="{about}">About</a></div>""".replace(
        "{districts}", "../" * depth + "districts-1939/").replace(
        "{about}", "../" * depth + "about/#notes-on-use")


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
# Eight-item navigation (3.0 P1): Home / Interactive Atlas /
# Communities / History / Compare / Analysis / Research & Data /
# About, single row on desktop. Every existing route/URL is
# preserved; dropdowns only where a route would otherwise orphan
# (Regions + Languages under Interactive Atlas; Trends + 1939
# districts under History, whose landing is the historical
# explorer). Dropdown links are always in the DOM
# (hover/focus-within on desktop, expanded list in the mobile menu).
NAV = [("Home", "", ()),
       ("Interactive Atlas", "atlas/",
        (("Regions", "regions/"),
         ("Languages", "languages/"))),
       ("Communities", "communities/", ()),
       ("History", "explorer/",
        (("Trends and comparison", "trends/"),
         ("Historical districts 1939", "districts-1939/"))),
       ("Compare", "compare/", ()),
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


CITATION_RE = re.compile(r'<p class="source">(?:(?!</p>).)*</p>', re.S)
CITATION_MARKS = ("Historical boundaries", "Denominator", "National total",
                  "Boundaries: candidate")
METHOD_RE = re.compile(
    r'(?:<p><strong>(?:Formula|Limitations):</strong>(?:(?!</p>).)*</p>\s*)+'
    r'|(?:<p><strong>Territory:</strong>(?:(?!</p>).)*</p>\s*)+', re.S)


def tidy(body, current, p):
    """Less clutter (owner instruction 2026-12-31): the citation is
    given once, at the foot of the page, with details in About;
    formulas, limitations and territory notes are folded."""
    found = []

    def drop(m):
        t = m.group(0)
        if any(mark in t for mark in CITATION_MARKS) \
                and not any(c in t for c in "●○□"):
            found.append(t)
            return ""
        return t

    def fold(m):
        head = ("Territory and classification"
                if m.group(0).startswith("<p><strong>Territory")
                else "Method and limits")
        return (f'<details class="method"><summary>{head}</summary>'
                f'{m.group(0)}</details>')

    body = METHOD_RE.sub(fold, CITATION_RE.sub(drop, body))
    if found and not current.startswith(("about", "research")):
        estimate = ('<span>2021 figures are an estimate, not a census.'
                    '</span> ' if "2021" in body
                    and "not a census" not in body else "")
        body += ('<p class="source"><span>Data: official statistics and '
                 'census records. Map borders are not official.</span> '
                 f'{estimate}<a href="{p}about/#sources">About the sources</a></p>')
    return body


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
    # Compact language dropdown + theme toggle (3.0 P9/P10); the
    # dropdown links are (re)generated per language by build_i18n.
    langs = ('<details class="lang-menu"><summary aria-label="Language">'
             + esc(LOCALE["language_en"]) + '<span aria-hidden="true"> ▾</span></summary>'
             '<ul class="lang-list"><li><strong aria-current="true">'
             + esc(LOCALE["language_en"]) + '</strong></li></ul>'
             '</details>')
    js_files = (["search.js"] + ([extra_js] if isinstance(extra_js, str)
                else list(extra_js or [])))
    js_tags = "".join(f'<script src="{p}assets/js/{j}" defer></script>'
                      for j in js_files)
    root_attr = ' data-root-home="1"' if depth == 0 and not current else ""
    return f"""<!DOCTYPE html>
<html lang="en"{root_attr}>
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
<meta property="og:image" content="{SITE_URL}assets/og-map.svg">
<meta property="og:image:type" content="image/svg+xml">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Map of the fourteen territorial units of Uzbekistan">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)} — {esc(LOCALE['site_title'])}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{SITE_URL}assets/og-map.svg">
<meta name="twitter:image:alt" content="Map of the fourteen territorial units of Uzbekistan">
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
<script>try{{var t=localStorage.getItem("ethno-theme");if(t==="dark"||t==="light")document.documentElement.dataset.theme=t;}}catch(e){{}}</script>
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
    <div class="header-tools">{langs}<button type="button" class="theme-toggle" data-theme-toggle aria-pressed="false" aria-label="Toggle dark mode">Dark mode</button></div>
  </div>
  <input class="nav-toggle" type="checkbox" id="nav-toggle">
  <label class="nav-toggle-label" for="nav-toggle">Menu</label>
  <nav class="main" aria-label="{esc(LOCALE['nav_label'])}"><ul>{nav}</ul></nav>
</div></header>
<main id="main" tabindex="-1"><div class="wrap">
{tidy(body, current, p)}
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




def write(rel, content):
    # Floor/legend labels ("<0.1%", "<0.5%") are plain text, not
    # markup: escape the "<" so pages and the i18n text-node pass
    # see a text node (dictionary keys unescape back to "<0.1%").
    content = content.replace("<0.", "&lt;0.")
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
def key_stats():
    """Homepage key figures (max four), generated from the published
    data files, never typed in. Population itself sits in the map
    panel, so it is not repeated here."""
    years = [c["year"] for c in HIST_CENSUSES] + [2026]
    stats = [
        (f"{min(years)}–{max(years)}", "Years covered by censuses"),
        (fmt(len(REGIONS)), "Territorial units mapped"),
        (fmt(len(GROUPS)), "Community profiles"),
        (fmt(DIST["units_total"]),
         "Historical districts and cities, 1939"),
    ]
    items = "".join(
        f'<li><span class="value">{esc(v)}</span>'
        f'<span class="label">{esc(label)}</span></li>'
        for v, label in stats)
    return f'<ul class="key-stats" aria-label="Key figures">{items}</ul>'


def discover():
    """Three Discover pathways (3.0): region, community, history.
    Each card is one route and one sentence; deeper entry points
    live in the nav, not repeated here."""
    cards = [
        ("Explore by region", "regions/",
         "Fourteen territorial units, each with its composition "
         "and comparison with the national picture."),
        ("Meet the communities", "communities/",
         "Community profiles with regional distribution, "
         "concentration and historical series where published."),
        ("Trace a century of censuses", "explorer/",
         "From 1926 to 2026, with territory and classification "
         "breaks stated — never interpolated."),
    ]
    items = "".join(
        f'<div class="card"><h3><a href="{href}">{esc(title)}</a></h3>'
        f'<p>{esc(text)}</p></div>' for title, href, text in cards)
    return (f'<h2>Discover the atlas</h2>'
            f'<div class="discover-grid discover-pathways">{items}</div>')


def featured_findings():
    """Five featured findings (3.0 + mother tongue, Task C),
    each generated from the
    published aggregates and linked to its evidence. Descriptive
    only, no causal claims. Text is built from translatable
    fragments with values in separate nodes, so no number is ever
    typed into a sentence. Similarity is Bray-Curtis composition
    similarity, 1 - half the sum of absolute share differences,
    on the eight published 2026 categories. The share-change
    finding compares only groups named in both the 1989 and 2026
    censuses; territory/classification breaks are stated in
    History, and the 2021 estimate is never used as a census."""
    import itertools
    f_by_region = {r: _diversity(NSC, r)[0] for r in REGIONS}
    most = max(f_by_region, key=f_by_region.get)
    least = min(f_by_region, key=f_by_region.get)
    # concentration extreme: highest relative concentration (LQ)
    # of any named group (residual excluded) in any region, 2026
    lq_best = max(
        ((_lq(NSC, gid, r), gid, r) for gid in NAMED_2026
         for r in REGIONS))
    lq_val, lq_gid, lq_region = lq_best
    lq_cell = NSC["regional"][lq_region]["groups"][lq_gid]
    # largest share change, groups named in both 1989 and 2026
    c1989 = max(HIST_CENSUSES, key=lambda c: c["year"])
    share_1989 = {row["group_id"]: row["share_pct"]
                  for row in c1989["rows"]}
    changes = [(NSC["national"][gid]["share_pct"] - share_1989[gid],
                gid) for gid in NAMED_2026 if gid in share_1989]
    ch_val, ch_gid = max(changes, key=lambda t: abs(t[0]))
    # most similar pair of regions by composition, 2026
    def comp(r):
        reg = NSC["regional"][r]
        return {g: reg["groups"][g]["count"] / reg["denominator"]
                for g in reg["groups"]}
    sim_best = max(
        ((1 - 0.5 * sum(abs(comp(a)[g] - comp(b)[g])
                        for g in comp(a)), a, b)
         for a, b in itertools.combinations(REGIONS, 2)))
    sim_val, sim_a, sim_b = sim_best
    tongue = NSC["mother_tongue_own_national"]
    def tongue_pct(gid):
        v = tongue[gid]
        return 100 * v["mother_tongue_own_language"] / v["total"]
    lq_nat = NSC["national"][lq_gid]["share_pct"]
    cards = [
        ("Most diverse region",
         f'<span>{esc(most)}</span>: <span>the most ethnically mixed '
         f'region in 2026.</span> <strong>F = {f_by_region[most]:.3f}'
         f'</strong>. <span>Least mixed:</span> <span>{esc(least)}</span> '
         f'<strong>F = {f_by_region[least]:.3f}</strong>.',
         "analysis/#diversity", "Regional diversity in Analysis"),
        ("Strongest concentration",
         f'<span>{esc(LABEL[lq_gid])}</span> — '
         f'<span>{esc(lq_region)}</span>: <strong>'
         f'{share(lq_cell["share_pct"])}%</strong>. '
         f'<span>National share:</span> <strong>{share(lq_nat)}%</strong>. '
         f'<span>Times the national share:</span> '
         f'<strong>{lq_val:.2f}</strong>.',
         "analysis/#concentration",
         "Where groups concentrate in Analysis"),
        ("Largest share change between censuses",
         f'<span>{esc(LABEL[ch_gid])}</span>, 1989–2026: '
         f'<strong>{share(share_1989[ch_gid])}% → '
         f'{share(NSC["national"][ch_gid]["share_pct"])}% '
         f'({ch_val:+.1f}</strong> <span>percentage points</span>'
         f'<strong>)</strong>.',
         "trends/", "Census series in History"),
        ("Most similar regions",
         f'<span>{esc(sim_a)}</span> — <span>{esc(sim_b)}</span>: '
         f'<span>the most similar ethnic mix (1 means identical):</span> '
         f'<strong>{sim_val:.3f}</strong>.',
         f"compare/?regions={slug(sim_a)},{slug(sim_b)}",
         "Compare these regions"),
        ("Mother tongue and ethnic group",
         f'<span>Own group language as mother tongue, 2026:</span> '
         f'<span>{esc(LABEL["eth_tajik"])}</span> '
         f'<strong>{share(tongue_pct("eth_tajik"))}%</strong>, '
         f'<span>{esc(LABEL["eth_kyrgyz"])}</span> '
         f'<strong>{share(tongue_pct("eth_kyrgyz"))}%</strong>.',
         "languages/", "Mother tongue in Languages"),
    ]
    items = [
        f'<div class="card finding"><h3>{esc(title)}</h3>'
        f'<p>{body}</p>'
        f'<p class="finding-link"><a href="{href}">{esc(link)}</a></p>'
        f'</div>' for title, body, href, link in cards]
    return ('<h2>Featured findings</h2>'
            f'<div class="findings-grid lead-findings">{"".join(items[i] for i in (1, 3, 4))}</div>'
            '<details class="home-fold"><summary>More findings</summary>'
            f'<div class="findings-grid">{items[0]}{items[2]}</div></details>')


def headlines():
    """Three headline figures above the Home map, each a link to
    its evidence. Values are computed from the published data."""
    c1989 = max(HIST_CENSUSES, key=lambda c: c["year"])
    ru_1989 = next(r["share_pct"] for r in c1989["rows"]
                   if r["group_id"] == "eth_russian")
    most = max(REGIONS, key=lambda r: _diversity(NSC, r)[0])
    cards = [
        (f'{share(NSC["national"]["eth_uzbek"]["share_pct"])}%',
         "Uzbeks in the 2026 census", "communities/uzbek/"),
        (f'{share(ru_1989)}% → '
         f'{share(NSC["national"]["eth_russian"]["share_pct"])}%',
         "Russian share, 1989 to 2026", "trends/"),
        (esc(most), "Most diverse region, 2026", "analysis/#diversity"),
    ]
    items = "".join(
        f'<li><a href="{href}"><strong>{value}</strong>'
        f'<span>{esc(label)}</span></a></li>'
        for value, label, href in cards)
    return f'<ul class="headlines">{items}</ul>'


def home():
    body = f"""
<section class="hero">
<h1>A Century of Ethnic Diversity in Uzbekistan</h1>
<p class="hero-subtitle">Explore how Uzbekistan's ethnic composition has been counted and named since 1926.</p>
<p class="hero-slogan">One homeland, many peoples</p>
</section>
{headlines()}
{territorial_map("home-map", 0)}
{featured_findings()}
{key_stats()}
{discover()}
<details class="home-history" id="home-history">
<summary>National shares, 1926–2026</summary>
<p>Share of the published national total for the seven groups
named in the 2026 census, at each published observation. Markers
only: nothing is joined across territory, classification or
measurement breaks, and nothing is interpolated between
observations.</p>
{historical_chart(discrete=True)}
<p class="source"><span>Censuses 1926–1989 · Historical boundaries</span>; <span>2021 Administrative Estimate (not a census)</span>; <span>2026 Census (final) · 15 Jan 2026</span> · <span>Denominators per observation in the downloadable CSV</span> · <a href="__ABOUT_SOURCES__">About</a></p>
{csv_link("charts/trends-seven-groups.csv", 0)}
<p><a href="trends/">Census series in History</a></p>
</details>
{cite_block('Ethnic composition of Uzbekistan')}"""
    return write("index.html", page(0, "", "Home",
                 "Historical Ethnodemographic Atlas of Uzbekistan: "
                 "historical censuses 1926-1989, 2026 census final "
                 "ethnic composition and the 2021 administrative "
                 "estimate, with licences and coverage.",
                 body, extra_js="map.js"))


def atlas():
    body = f"""
<h1>Interactive Atlas</h1>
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

def _shares(ds, region=None):
    """Published-category shares (fractions) in dataset order.
    The residual stays one published category, as published."""
    if region is None:
        return {g: v["count"] / ds["denominator"]
                for g, v in ds["national"].items()}
    reg = ds["regional"][region]
    return {g: v["count"] / reg["denominator"]
            for g, v in reg["groups"].items()}


def _similarity(p, q):
    """Composition similarity (overlap / Bray-Curtis similarity):
    1 - half the sum of absolute share differences. 1 = identical
    published-category shares, 0 = no overlap."""
    return 1 - 0.5 * sum(abs(p[g] - q[g]) for g in p)


def _jsd(p, q):
    """Jensen-Shannon divergence in nats: 0 = identical shares,
    ln 2 = maximally different. Symmetric; no direction."""
    def kl(a, m):
        return sum(a[g] * _math.log(a[g] / m[g])
                   for g in a if a[g] > 0)
    m = {g: (p[g] + q[g]) / 2 for g in p}
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def _pair_rows(ds):
    """[(similarity, jsd, region_a, region_b)] for all 91 pairs."""
    import itertools
    comp = {r: _shares(ds, r) for r in REGIONS}
    return [(_similarity(comp[a], comp[b]), _jsd(comp[a], comp[b]),
             a, b)
            for a, b in itertools.combinations(REGIONS, 2)]


def _pp_rows():
    """1989 -> 2026 national share change in percentage points,
    groups named in both censuses only. The 2021 estimate is
    never used here: an estimate-to-census difference is not
    demographic change."""
    c1989 = max(HIST_CENSUSES, key=lambda c: c["year"])
    share_1989 = {row["group_id"]: row["share_pct"]
                  for row in c1989["rows"] if row.get("group_id")}
    return [(gid, share_1989[gid],
             NSC["national"][gid]["share_pct"],
             NSC["national"][gid]["share_pct"] - share_1989[gid])
            for gid in NAMED_2026 if gid in share_1989]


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
            + history_marker_chart(gid)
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
         '<span>Peak relative concentration (location quotient)'
         '</span> — <span>' + esc(conc["peak_region"])
         + "</span>"),
        (f"{conc['d']:.3f}",
         "Dissimilarity D across the 14 territorial units in "
         "that dataset"),
    ]
    items = "".join(
        f'<li><span class="value">{esc(v)}</span>'
        f'<span class="label">{t if t.startswith("<span>") else esc(t)}</span></li>'
        for v, t in stats)
    rank = 1 + sum(1 for v in ds["national"].values()
                   if v["count"] > nat["count"])
    rank_line = ('<p class="map-note"><span>Rank by population '
                 'among the published categories in that dataset'
                 '</span>: <strong>' + str(rank) + "</strong> "
                 "/ <strong>"
                 + str(len(ds["national"])) + "</strong></p>")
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
            f'{items}</ul>{rank_line}{note}')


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
    count_bars = ranking_bars(
        [(r, ds["regional"][r]["groups"][gid]["count"],
          fmt(ds["regional"][r]["groups"][gid]["count"]))
         for r in conc["by_count"][:5]],
        "Ranking bars: territorial units with the largest counts "
        "of this group in the latest separately published "
        "dataset. Exact values are in the table below.")
    share_bars = ranking_bars(
        [(r, ds["regional"][r]["groups"][gid]["share_pct"],
          share(ds["regional"][r]["groups"][gid]["share_pct"])
          + "%") for r in conc["by_share"][:5]],
        "Ranking bars: territorial units where this group is "
        "the largest share of the regional population, with the "
        "national share as a dashed benchmark line. Exact "
        "values are in the table below.",
        benchmark=(ds["national"][gid]["share_pct"],
                   "National share"))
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
<figure class="chart">{count_bars}</figure>
{by_count}
<h3>Leading regions by share</h3>
<figure class="chart">{share_bars}</figure>
{by_share}
{source_line(key, regional=True)}
<p>Dissimilarity D compares this group's distribution across the
14 territorial units with the distribution of everyone else; it is
a distributional measure across large regions, not neighbourhood
segregation. A location quotient above 1 means the group's share
in that region is above its national share. Formulas and the full
matrix are in <a href="../../analysis/#concentration">Analysis</a>.</p>
{residual}"""



def history_marker_chart(gid):
    """Discrete observation markers for one profile: share (%) at
    each published observation only (1926-1989 censuses, the 2021
    administrative estimate as a hollow square, the 2026 census).
    Markers are equally spaced by observation, never connected:
    no line, no interpolation, no value between observations.
    A year with no separately published category shows no marker.
    Returns "" where fewer than two observations are published
    (the residual is not a series; Lyuli has one published point).
    """
    if gid in ("eth_other", "eth_lyuli"):
        return ""
    obs = []
    for census, row in hist_profile_rows(gid):
        obs.append((str(census["year"]), "census",
                    row["share_pct"] if row else None))
    e = EGOV["national"].get(gid)
    obs.append(("2021", "estimate", e["share_pct"] if e else None))
    n = NSC["national"].get(gid)
    obs.append(("2026", "census", n["share_pct"] if n else None))
    vals = [v for _, _, v in obs if v is not None]
    if len(vals) < 2:
        return ""
    ymax = max(vals) * 1.18 or 1
    width, height = 720, 230
    pad_l, pad_r, pad_t, pad_b = 52, 16, 26, 34
    pw, ph = width - pad_l - pad_r, height - pad_t - pad_b
    el = []
    for frac in (0, 0.5, 1):
        y = pad_t + ph * (1 - frac)
        el.append(f'<line x1="{pad_l}" y1="{y:.1f}" '
                  f'x2="{pad_l + pw}" y2="{y:.1f}" '
                  f'stroke="currentColor" stroke-opacity="0.25">'
                  f'</line><text x="{pad_l - 6}" y="{y + 4:.1f}" '
                  f'text-anchor="end" font-size="12" '
                  f'fill="currentColor">{share(ymax * frac)}</text>')
    for i, (year, kind, v) in enumerate(obs):
        x = pad_l + pw * (i + 0.5) / len(obs)
        el.append(f'<text x="{x:.1f}" y="{height - 12}" '
                  f'text-anchor="middle" font-size="12.5" '
                  f'fill="currentColor">{year}</text>')
        if v is None:
            el.append(f'<text x="{x:.1f}" y="{pad_t + ph - 6}" '
                      f'text-anchor="middle" font-size="13" '
                      f'fill="currentColor">—</text>')
            continue
        y = pad_t + ph * (1 - v / ymax)
        if kind == "estimate":
            el.append(f'<rect x="{x - 6:.1f}" y="{y - 6:.1f}" '
                      f'width="12" height="12" fill="none" '
                      f'stroke="#8A5A24" stroke-width="2.4"></rect>')
        else:
            el.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" '
                      f'fill="#006D77"></circle>')
        el.append(f'<text x="{x:.1f}" y="{y - 12:.1f}" '
                  f'text-anchor="middle" font-size="12" '
                  f'fill="currentColor">{share(v)}%</text>')
    return ('<figure class="chart"><figcaption>'
            '<span>Share of the national population (%) at each '
            'published observation — discrete markers only</span>'
            '</figcaption>'
            '<div class="chart-scroll" tabindex="0" role="region" '
            'aria-label="Scrollable chart. Discrete markers: share '
            'of the national population at each published '
            'observation. Census observations are filled circles; '
            'the 2021 administrative estimate is a hollow square; '
            'a dash means not separately published. Markers are '
            'not connected and nothing is interpolated. Exact '
            'values are in the tables below.">'
            f'<svg viewBox="0 0 {width} {height}" role="img" '
            'focusable="false" aria-label="Discrete markers: share '
            'of the national population at each published '
            'observation, not connected, nothing interpolated. '
            'Exact values are in the tables below.">'
            + "".join(el) + "</svg></div>"
            '<p class="map-note"><span>● census · □ 2021 '
            'administrative estimate (not a census) · — not '
            'separately published. Markers are equally spaced by '
            'observation and are never connected: territory and '
            'classification differ between observations, so the '
            'gaps carry no values.</span></p></figure>')


def ranking_bars(items, aria_label, benchmark=None):
    """Top-five ranking bars. items: [(region, value, text)].
    benchmark: optional (value, static label) drawn as a dashed
    national-benchmark line on the same scale."""
    vals = [v for _, v, _ in items]
    maxv = max(vals + ([benchmark[0]] if benchmark else [])) or 1
    label_w, bar_w, row_h = 205, 400, 30
    width = 720
    height = row_h * len(items) + (34 if benchmark else 8)
    out = [f'<div class="chart-scroll" tabindex="0" role="region" '
           f'aria-label="Scrollable chart. {esc(aria_label)}">',
           f'<svg viewBox="0 0 {width} {height}" role="img" '
           f'focusable="false" aria-label="{esc(aria_label)}">']
    for i, (label, value, text) in enumerate(items):
        y = i * row_h + 4
        out.append(f'<text x="{label_w - 8}" y="{y + 16}" '
                   f'text-anchor="end" font-size="13" '
                   f'fill="currentColor">{esc(label)}</text>')
        w = max(1.5, bar_w * value / maxv)
        out.append(f'<rect x="{label_w}" y="{y + 3}" '
                   f'width="{w:.1f}" height="18" '
                   f'fill="#006D77"></rect>')
        out.append(f'<text x="{label_w + w + 6:.1f}" y="{y + 16}" '
                   f'font-size="13" fill="currentColor">'
                   f'{esc(text)}</text>')
    if benchmark:
        bx = label_w + bar_w * benchmark[0] / maxv
        out.append(f'<line x1="{bx:.1f}" y1="2" x2="{bx:.1f}" '
                   f'y2="{row_h * len(items)}" stroke="#8A5A24" '
                   f'stroke-width="2" stroke-dasharray="5 4">'
                   f'</line><text x="{bx:.1f}" '
                   f'y="{row_h * len(items) + 20}" '
                   f'text-anchor="middle" font-size="12.5" '
                   f'fill="currentColor">{esc(benchmark[1])}'
                   f'</text>')
    out.append("</svg></div>")
    return "\n".join(out)


def _distribution_similarity(gid, other):
    """Overlap of two groups' regional distributions in the 2021
    administrative estimate (the one dataset naming all 21 groups
    + other): 1 - half the sum of absolute differences between
    each region's share of the group. 1 = identical distribution
    across the 14 units. Distribution only: it says nothing
    about language, culture or relatedness."""
    def dist(g):
        total = EGOV["national"][g]["count"]
        return [EGOV["regional"][r]["groups"][g]["count"] / total
                for r in REGIONS]
    a, b = dist(gid), dist(other)
    return 1 - 0.5 * sum(abs(x - y) for x, y in zip(a, b))


def related_section(group):
    """Related communities by one transparent, evidence-only
    criterion: closest regional distribution in the 2021
    administrative estimate. The residual is excluded on both
    sides; no cultural or linguistic relatedness is claimed."""
    gid = group["id"]
    if gid == "eth_other":
        return ("<h2>Related communities</h2><p>No related "
                "communities are listed for the residual: it is "
                "an aggregate of unnamed groups, not a community "
                "with a distribution of its own.</p>")
    ranked = sorted(
        (( _distribution_similarity(gid, g["id"]), g)
         for g in GROUPS
         if g["id"] not in (gid, "eth_other")),
        key=lambda t: -t[0])[:3]
    items = "".join(
        f'<li><a href="../{SLUG[g["id"]]}/">{esc(g["label"])}</a>'
        f' — {sim:.3f}</li>' for sim, g in ranked)
    return f"""<h2>Related communities</h2>
<p><span>Closest regional distributions in the 2021 administrative
estimate — the one dataset that names every group here. The number
is the overlap of the two groups' distributions across the 14
territorial units (1 would mean identical distributions). It
compares where counted members live, nothing else: it is not a
claim of linguistic, cultural or historical relatedness, and the
residual “other ethnic groups” is excluded.</span></p>
<ol class="top-list">{items}</ol>"""


def group_aliases(group):
    """Documented aliases only: source labels as published plus
    historical labels actually aligned with the group. A label
    never equated with the group (e.g. «цыгане» for Lyuli) is
    not an alias."""
    gid = group["id"]
    out = [v for v in group["source_labels"].values() if v]
    for census, row in hist_profile_rows(gid):
        if row and row["original_label"].lower() not in \
                [a.lower() for a in out]:
            out.append(row["original_label"])
    return out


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
<p><span>Download: every published observation for this group
(national, regional and historical), with location quotients and
comparability status; empty cells mean not separately published,
never zero.</span></p>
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
            ["National benchmark: women per 100 men, all groups "
             "(2026 census, table 2.3)",
             f"{100 * sum(v['women'] for v in NSC['sex_national'].values()) / sum(v['men'] for v in NSC['sex_national'].values()):.1f}",
             ""],
            ["National benchmark: urban share, all groups "
             "(2026 census, table 2.4)",
             f"{share(100 * sum(v['urban'] for v in NSC['urban_rural_national'].values()) / NSC['denominator'])}%",
             ""],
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
{other_note}
{profile_summary(group)}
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
{names_section(group)}
{related_section(group)}
{references_section(group)}
{cite_block(label)}"""
    return write(f"communities/{SLUG[gid]}/index.html",
                 page(2, "communities/", label,
                      f"{label} in Uzbekistan: 2021 administrative "
                      "estimate and 2026 census final counts, shares "
                      "and regional distribution.", body,
                      extra_js="map.js"))


def communities_index():
    """Community directory (3.0 P5): search over names and
    documented aliases, sort alphabetical / by latest separately
    published population, filters for historical availability and
    peak relative concentration. Cards carry the data attributes
    assets/js/communities.js needs; without JavaScript every card
    is visible in alphabetical order and the controls are hidden.
    Latest populations mix datasets (2026 census for the seven
    named groups, 2021 estimate for the rest) and each card says
    which, so the sort is never read as one ranking."""
    cards = []
    for g in sorted(GROUPS, key=lambda g: g["label"]):
        gid = g["id"]
        e, n = EGOV["national"][gid], NSC["national"].get(gid)
        key = _latest_key(gid)
        ds = DS[key]
        conc = _group_concentration(ds, gid)
        hist_years = [c["year"] for c, row in hist_profile_rows(gid)
                      if row]
        hist_attr = ("series" if hist_years else "none")
        latest_attr = "2026" if n else "2021"
        if conc["peak_lq"] >= 5:
            conc_attr = "high"
        elif conc["peak_lq"] >= 2:
            conc_attr = "medium"
        else:
            conc_attr = "low"
        aliases = group_aliases(g)
        status = (f"{fmt(e['count'])} persons ({share(e['share_pct'])}%) "
                  f"in the 2021 administrative estimate; ")
        status += (f"{fmt(n['count'])} ({share(n['share_pct'])}%) in the "
                   f"2026 census (final)." if n else
                   "not separately published in the 2026 census final "
                   "tables — inside “other ethnic groups”, never zero.")
        alias_line = ""
        if aliases:
            alias_line = ('<p class="card-aliases"><span>Also '
                          'published as</span>: '
                          + ", ".join(
                              f"<span>{esc(a)}</span>"
                              for a in aliases) + "</p>")
        hist_line = ('<p><span>Historical census series</span>: '
                     + (esc(", ".join(str(y) for y in hist_years))
                        if hist_years else
                        "<span>none separately published</span>")
                     + "</p>")
        peak_line = ('<p><span>Peak relative concentration</span>: '
                     f"{conc['peak_lq']:.2f} — "
                     f"<span>{esc(conc['peak_region'])}</span></p>")
        search_text = esc(" ".join(
            [g["label"]] + aliases).lower())
        cards.append(
            f'<div class="card" data-community-card '
            f'data-name="{esc(g["label"].lower())}" '
            f'data-population="{ds["national"][gid]["count"]}" '
            f'data-latest="{latest_attr}" '
            f'data-history="{hist_attr}" '
            f'data-concentration="{conc_attr}" '
            f'data-search="{search_text}">'
            f'<h2><a href="{SLUG[gid]}/">'
            f'{esc(g["label"])}</a></h2><p>{esc(status)}</p>'
            f'{alias_line}{hist_line}{peak_line}</div>')
    body = f"""
<h1>Ethnic communities</h1>
<p class="lede">Profiles for every group published in the 2021
administrative estimate (21 named groups + other) and/or the 2026
census final tables (seven named groups + other), each with its
historical national series from the 1926–1989 censuses where the
category was published. A group missing from a table is shown as
“not separately published”, never as zero.</p>
<noscript><style>.filter{{display:none}}</style></noscript>
<div class="filter" id="community-controls">
<div><label for="community-search">Search communities and aliases</label>
<input id="community-search" type="search"
 aria-describedby="community-status"
 placeholder="Type a group name or published alias"
 autocomplete="off"></div>
<div><label for="community-sort">Sort</label>
<select id="community-sort">
<option value="alpha" selected>Alphabetical</option>
<option value="population">Latest separately published population</option>
</select></div>
<div><label for="community-history">Historical availability</label>
<select id="community-history">
<option value="all" selected>All communities</option>
<option value="series">Historical census series published</option>
<option value="none">No historical series separately published</option>
<option value="2026">Named in the 2026 census</option>
<option value="2021">Latest figure is the 2021 estimate</option>
</select></div>
<div><label for="community-concentration">Peak relative concentration</label>
<select id="community-concentration">
<option value="all" selected>All concentrations</option>
<option value="high">High (peak location quotient at least 5)</option>
<option value="medium">Medium (peak location quotient 2 to 5)</option>
<option value="low">Low (peak location quotient below 2)</option>
</select></div>
<p id="community-status" aria-live="polite"></p>
<p class="map-note"><span>Sorting by population uses each group's
latest separately published figure — the 2026 census for the seven
named groups, the 2021 administrative estimate for the rest — so
it mixes two measurements and is not a single ranking. Peak
relative concentration is the group's highest regional location
quotient in that same latest dataset.</span></p>
</div>
<div class="cards" id="community-list">{''.join(cards)}</div>
{both_source_lines()}
{cite_block('Ethnic communities')}"""
    return write("communities/index.html",
                 page(1, "communities/", "Ethnic communities",
                      "Ethnic community profiles: 2021 administrative "
                      "estimate and 2026 census final results.",
                      body, extra_js="communities.js"))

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
            return signed(a - b)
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
<p class="comparison-note">The 2021 estimate (not a census) and the 2026 census use different methods. The difference between them does not measure population change.</p>
{tbl}
{source_line("egov2021", ev["denominator"])}
{source_line("nsc2026", nv["denominator"])}
{csv_link(f"charts/region-{slug(region)}.csv", 2)}
<h2>Compared with Uzbekistan</h2>

{comp_tbl}
<p><a class="button-link" href="../../compare/?regions={slug(region)}&amp;national=1">How does my region compare with Uzbekistan?</a></p>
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




COMPARE_UI = {
    "second_largest": "Second-largest published group",
    "similarity_national": "Composition similarity with "
                           "Uzbekistan",
    "similarity_caption": "Composition similarity between the "
                          "compared regions and with Uzbekistan "
                          "(1 = identical published-category "
                          "shares)",
    "pp_caption": "Difference in share from the first region "
                  "(percentage points)",
    "pp_note": "Each value is that region's share minus the "
               "first region's share, within the selected "
               "dataset only.",
    "national_caption": "Region compared with Uzbekistan: share "
                        "of population (%), difference in "
                        "percentage points and relative "
                        "concentration",
    "region_share": "Region (%)",
    "national_share": "Uzbekistan (%)",
    "difference_pp": "Difference (pp)",
    "relative_concentration": "Relative concentration",
    "uzbekistan": "Uzbekistan",
    "first_region": "First region",
    "diff_2126_caption": "2021 administrative estimate and 2026 "
                         "census side by side",
    "diff_2126_note": "The 2021 estimate and the 2026 census "
                      "are different measurements with "
                      "different coverage and category lists. "
                      "A difference between them is not measured "
                      "demographic change, so no difference "
                      "column is shown.",
    "estimate_2021": "2021 estimate (%)",
    "census_2026": "2026 census (%)",
    "largest": "Largest published group",
    "diversity": "Diversity",
    "categories": "categories",
}


def _largest_two(ds, region=None):
    """[(gid, share_pct), ...] largest and second-largest
    published categories (the residual counts as published and
    is labelled aggregated wherever it appears)."""
    if region is None:
        vals = [(gid, v["share_pct"])
                for gid, v in ds["national"].items()]
    else:
        vals = [(gid, v["share_pct"]) for gid, v in
                ds["regional"][region]["groups"].items()]
    return sorted(vals, key=lambda t: -t[1])[:2]


def _group_display(gid):
    return ("Other ethnic groups (aggregated)"
            if gid == "eth_other" else LABEL[gid])


def _compare_similarity_html(regions, key="nsc2026"):
    ds = DS[key]
    comp = {r: _shares(ds, r) for r in regions}
    nat = _shares(ds)
    rows = []
    for r in regions:
        cells = [f'<a href="../regions/{slug(r)}/">{esc(r)}</a>']
        for other in regions:
            cells.append("—" if other == r else
                         f"{_similarity(comp[r], comp[other]):.3f}")
        cells.append(f"{_similarity(comp[r], nat):.3f}")
        rows.append(cells)
    return table(
        COMPARE_UI["similarity_caption"],
        [LOCALE["geography"]] + regions + [COMPARE_UI["uzbekistan"]],
        rows, numeric_cols=tuple(range(1, len(regions) + 2)))


def _compare_pp_html(regions, key="nsc2026"):
    ds = DS[key]
    first = regions[0]
    rows = []
    for g in GROUPS:
        gid = g["id"]
        base = ds["regional"][first]["groups"].get(gid)
        cells = [esc(_group_display(gid))]
        for r in regions[1:]:
            v = ds["regional"][r]["groups"].get(gid)
            cells.append(signed(v['share_pct'] - base['share_pct'])
                         if v and base else NSP)
        rows.append(cells)
    intro = ('<p><span>' + COMPARE_UI["first_region"]
             + '</span>: <strong>' + esc(first)
             + '</strong>. <span>' + COMPARE_UI["pp_note"]
             + "</span></p>")
    return intro + table(
        COMPARE_UI["pp_caption"],
        [LOCALE["group"]] + regions[1:], rows,
        numeric_cols=tuple(range(1, len(regions))))


def _compare_national_html(region, key="nsc2026"):
    ds = DS[key]
    rows = []
    for g in GROUPS:
        gid = g["id"]
        v = ds["regional"][region]["groups"].get(gid)
        nat = ds["national"].get(gid)
        rows.append([
            esc(_group_display(gid)),
            share(v["share_pct"]) if v else NSP,
            share(nat["share_pct"]) if nat else NSP,
            signed(v['share_pct'] - nat['share_pct'])
            if v and nat else NSP,
            f"{v['share_pct'] / nat['share_pct']:.2f}"
            if v and nat else NSP])
    sim = _similarity(_shares(ds, region), _shares(ds))
    top_r = _largest_two(ds, region)
    top_n = _largest_two(ds)
    f_r = _region_indices(ds, region)
    f_n = _region_indices(ds)
    summary = (
        '<p><span>' + COMPARE_UI["similarity_national"]
        + '</span>: <strong>' + f"{sim:.3f}" + '</strong> · '
        '<span>' + COMPARE_UI["largest"] + '</span>: <strong>'
        + esc(_group_display(top_r[0][0])) + '</strong> '
        + share(top_r[0][1]) + '% · <span>'
        + COMPARE_UI["second_largest"] + '</span>: <strong>'
        + esc(_group_display(top_r[1][0])) + '</strong> '
        + share(top_r[1][1]) + '% · <span>'
        + COMPARE_UI["diversity"] + '</span>: F '
        + f"{f_r[0]:.3f}" + ' / F '
        + f"{f_n[0]:.3f}" + ' (k='
        + str(f_r[7]) + ' <span>' + COMPARE_UI["categories"]
        + '</span>)</p>')
    head = ('<h3><span>' + esc(region) + '</span> <span>compared '
            'with Uzbekistan</span></h3>')
    return head + summary + table(
        COMPARE_UI["national_caption"],
        [LOCALE["group"], COMPARE_UI["region_share"],
         COMPARE_UI["national_share"],
         COMPARE_UI["difference_pp"],
         COMPARE_UI["relative_concentration"]],
        rows, numeric_cols=(1, 2, 3, 4))


def signed(x):
    """One-decimal signed difference; never "-0.0" or "+0.0"."""
    t = f"{x:+.1f}"
    return "0.0" if t[1:] == "0.0" else t


def _compare_2126_html(regions):
    rows = []
    for r in regions:
        for g in GROUPS:
            gid = g["id"]
            e = EGOV["regional"][r]["groups"][gid]
            n = NSC["regional"][r]["groups"].get(gid)
            rows.append([
                f'<a href="../regions/{slug(r)}/">{esc(r)}</a>',
                esc(_group_display(gid)),
                share(e["share_pct"]),
                share(n["share_pct"]) if n else NSP])
    return ('<p><span>' + COMPARE_UI["diff_2126_note"]
            + "</span></p>" + table(
        COMPARE_UI["diff_2126_caption"],
        [LOCALE["geography"], LOCALE["group"],
         COMPARE_UI["estimate_2021"], COMPARE_UI["census_2026"]],
        rows, numeric_cols=(2, 3)))


def _compare_summary_cards(regions, key="nsc2026"):
    ds = DS[key]
    cards = []
    for r in regions:
        reg = ds["regional"][r]
        ranked = sorted(reg["groups"].items(),
                        key=lambda kv: -kv[1]["count"])
        f, h, eff, k = _diversity(ds, r)
        top_gid, top = ranked[0]
        second_gid, second = ranked[1]
        sim = _similarity(_shares(ds, r), _shares(ds))
        cards.append(
            f'<div class="card compare-card"><h2>'
            f'<a href="../regions/{slug(r)}/">{esc(r)}</a></h2>'
            f'<p>Population: {fmt(reg["denominator"])}<br>'
            f'Largest published group: <span>'
            f'{esc(_group_display(top_gid))}</span>, '
            f'{share(top["share_pct"])}%<br>'
            f'<span>{COMPARE_UI["second_largest"]}</span>: <span>'
            f'{esc(_group_display(second_gid))}</span>, '
            f'{share(second["share_pct"])}%<br>'
            f'<span>{COMPARE_UI["similarity_national"]}</span>: '
            f'{sim:.3f}<br>'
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
<p class="compare-national-action"><button type="button" id="compare-national-btn"
 aria-expanded="false" aria-controls="compare-national">How does my region compare with Uzbekistan?</button></p>
<noscript><style>.compare-controls{{display:none}}</style><p class="map-note">Interactive comparison needs JavaScript; the tables below compare the default pair in the 2026 census.</p></noscript>
<p class="map-note" id="compare-message" role="status"></p>
<div class="cards compare-cards" id="compare-summary">{_compare_summary_cards(regions0)}</div>
<figure class="chart"><figcaption id="compare-caption">Ethnic composition of the compared regions, 2026 census (final results)</figcaption>
<div id="compare-chart">{_compare_bars(regions0)}</div>
<div id="compare-source">{source_line("nsc2026")}</div></figure>
<div id="compare-table">{comp_tbl}</div>
<div id="compare-indicators">{ind_tbl}</div>
<h2>Similarity</h2>
<div id="compare-similarity">{_compare_similarity_html(regions0)}</div>
<h2>Differences in percentage points</h2>
<div id="compare-pp">{_compare_pp_html(regions0)}</div>
<section id="compare-national" hidden>
<h2>How does my region compare with Uzbekistan?</h2>
<div id="compare-national-body">{_compare_national_html(regions0[0])}</div>
</section>
<noscript><style>#compare-national{{display:block}}</style></noscript>
<h2>2021 estimate and 2026 census side by side</h2>
<div id="compare-2126">{_compare_2126_html(regions0)}</div>
<p><button type="button" id="compare-download">Download comparison (CSV)</button></p>
<h2>Urban share and sex ratio: national context</h2>
<p>Tables 2.3 and 2.4 of the 2026 census final results publish sex
and urban/rural composition by ethnic group nationally only. No
regional split is published, so no regional urban or sex values are
shown or compared here; the 2021 estimate file has no urban/rural
or sex split at all.</p>
<div id="compare-sexurban">{su_tbl}</div>
{cite_block('Compare regions')}
<script type="application/json" id="compare-data">{map_data_json(COMPARE_UI)}</script>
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
        "ui_play": "▶ Play",
        "ui_pause": "⏸ Pause",
        "ui_reduced_motion": "Play is disabled because reduced "
                             "motion is preferred; use Previous/"
                             "Next or the timeline.",
        "ui_compare_caption": "Comparing two published "
                              "observations",
        "ui_observation": "Observation",
        "ui_difference": "Arithmetic difference (selected "
                         "minus comparison)",
        "ui_pp": "percentage points",
        "ui_no_difference": "No difference is shown: at least "
                            "one observation is missing, "
                            "incompatible or insufficient, so "
                            "subtracting would invent a change.",
        "ui_difference_direct": "Both observations are direct, "
                                "but territory and classification "
                                "context still travels with the "
                                "difference.",
        "ui_difference_partial": "At least one observation is "
                                 "partial — territory, definition "
                                 "or measurement differs — so "
                                 "this arithmetic difference is "
                                 "not a measured rate of change.",
        "ui_selected_value": "Selected group at the selected "
                             "observation",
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



def _compare_observations_html(gid, year_a, year_b):
    """Server-rendered default for the explorer compare panel
    (assets/js/explorer.js re-renders the same structure).
    Difference shown only where both observations carry values
    and neither is incompatible/insufficient; always labelled
    arithmetic, never a measured change where a break exists."""
    meta = {m["year"]: m for m in _explorer_year_meta()}
    rows = []
    vals = {}
    for year in (year_a, year_b):
        status, orig, count, share_pct = \
            comparability_status(gid, year)
        vals[year] = (status, count, share_pct)
        rows.append([
            esc(meta[year]["label"]),
            f'<span lang="ru">{esc(orig)}</span>' if orig else NSP,
            fmt(count) if count is not None else NSP,
            share(share_pct) if share_pct is not None else NSP,
            fmt(meta[year]["denominator"])
            if meta[year]["denominator"] else NSP,
            esc(status)])
    sa, ca, pa = vals[year_a]
    sb, cb, pb = vals[year_b]
    if (ca is None or cb is None
            or "incompatible" in (sa, sb)
            or "insufficient" in (sa, sb)):
        diff = ("<p><span>No difference is shown: at least one "
                "observation is missing, incompatible or "
                "insufficient, so subtracting would invent a "
                "change.</span></p>")
    else:
        note = ("Both observations are direct, but territory "
                "and classification context still travels with "
                "the difference."
                if sa == sb == "direct" else
                "At least one observation is partial — "
                "territory, definition or measurement differs "
                "— so this arithmetic difference is not a "
                "measured rate of change.")
        diff = ('<p><span>Arithmetic difference (selected '
                'minus comparison)</span>: <strong>'
                + signed(pa - pb) + '</strong> '
                '<span>percentage points</span> · <strong>'
                + f"{ca - cb:+,}" + '</strong> '
                '<span>persons</span>. <span>' + note
                + "</span></p>")
    tbl = table(
        "Comparing two published observations",
        ["Observation", "Original published label",
         "Count (persons)", LOCALE["share_pct"],
         LOCALE["denominator"], "Comparability"],
        rows, numeric_cols=(2, 3, 4))
    return ('<p><span>Selected group</span>: <strong>'
            + esc(LABEL[gid]) + "</strong></p>" + tbl + diff)


def history_storytelling():
    """Neutral, evidence-only reading sections for the History
    explorer (3.0 P4): what the published record shows, what
    breaks it, and what it does not show. Every number is
    generated from the published tables; no causal claim."""
    def sh(gid, year):
        if year == 2026:
            return NSC["national"][gid]["share_pct"]
        row = hist_series_value(gid, year)
        return row["share_pct"] if row else None
    ks = [c["categories"] for c in HIST_CENSUSES]
    return f"""
<h2>Reading a century of published observations</h2>
<h3>What the published record shows</h3>
<ul class="tight">
<li><span>Uzbek share of the published total</span>:
1926 <strong>{share(sh("eth_uzbek", 1926))}%</strong>
<span>(territory including the Tajik ASSR and excluding
Karakalpakstan)</span>; 1989
<strong>{share(sh("eth_uzbek", 1989))}%</strong>; 2026
<strong>{share(sh("eth_uzbek", 2026))}%</strong>.
<span>The three denominators are three different territories and
classifications; the shares are observations, not points on one
line.</span></li>
<li><span>Russian share of the published total</span>:
1959 <strong>{share(sh("eth_russian", 1959))}%</strong>
<span>(the highest published census share in this series)</span>;
2026 <strong>{share(sh("eth_russian", 2026))}%</strong>.</li>
<li><span>Published categories (k), 1926–1989 censuses</span>:
<strong>{min(ks)}–{max(ks)}</strong>.
<span>Against 22 categories in the 2021 estimate and eight in the
2026 census, diversity indices computed on different k are not
comparable.</span></li>
</ul>
<h3>Where the record breaks</h3>
<ul class="tight">
<li><span>Territory:</span> <span>1926 includes the Tajik ASSR and
excludes Karakalpakstan; later censuses use their own Uzbek SSR
boundaries; 2021 and 2026 use the modern republic. Historical
counts are never drawn on modern boundaries.</span></li>
<li><span>Classification:</span> <span>category lists, labels and
aggregates change between censuses — for example the 1959 Tatar
and Jewish aggregates. Original labels are preserved and the
comparability status travels with every value.</span></li>
<li><span>Measurement:</span> <span>2021 is an administrative
estimate, not a census, and 2026 names only seven groups plus the
residual. A group inside the residual is not separately
published, never zero.</span></li>
</ul>
<h3>What it does not show</h3>
<p><span>There are no values between observations and nothing is
interpolated; playing the timeline steps from one published
observation to the next. There is no modern district series, no
mahalla-level ethnicity, and mother tongue is a separate
dimension that is never relabelled as ethnicity. The 1897 census
is a documented gap above, not a data point.</span></p>
<h3>Category, territory and population change</h3>
<p>Two kinds of statement follow, kept apart: what the published
observations show, and explanations documented in the verified
literature held by this project. The second kind is thinner than
the first, and is stated as such. Full references are in
<a href="../about/#history-references">About</a>.</p>
<h4>Observations in the published record</h4>
<ul class="tight">
<li>Category lists and labels change between censuses: period
labels in 1926 («Казаки», «Эсты», «Белоруссы»), the 1959 Tatar
and Jewish aggregates, and consolidation by 1939, for example
Fergana and Samarkand Turks counted within Uzbeks in the project
literature review's account. A group can therefore grow or
shrink in the tables because the classification moved, not only
because people did.</li>
<li>Territory moves as well. The project boundary register logs
the 1924 national-state delimitation, the 1929 withdrawal of
the Tajik ASSR and Khodjent Okrug from the Uzbek SSR, the 1936
transfer of the Karakalpak ASSR into the Uzbek SSR, and the
1938 oblast division behind the 1939 district table. Some
register dates are identified-not-verified and the decree texts
are still to be archived, so the register is a research log,
not a legal history.</li>
<li>Between the 1989 and 2026 censuses there is no census
observation at all: the 2021 figure in between is an
administrative estimate. Any statement about change across
those 37 years rests on estimates or on the two endpoints,
with territory and classification breaks inside the
difference.</li>
</ul>
<h4>Explanations documented in the verified literature</h4>
<ul class="tight">
<li>Classification itself is part of the history. Abramson
(2001) treats Soviet classification as a legacy that post-Soviet
census-making inherited, and Ferrando (2008) examines census
treatment of minorities in Central Asia; both are methodological
warnings that categories and counts are not neutral, not
measurements of any one group's change.</li>
<li>State-building and delimitation are documented as shaping
the counted composition from the start: Vareikis and Zelensky
(1924) is the contemporary delimitation literature, Tursunov
(1957) the mid-Soviet historiography of the Uzbek SSR's
formation, and Saipova (2025) studies national-state
construction and its effect on the republic's national
composition, using the 1926 census. This project holds their
bibliographic records and the literature review's synthesis,
not audited full texts, so no figure is taken from them
here.</li>
<li>For the post-1989 decades, Fedorko (2020) compares the 1989
census with current-accounting data at 1 January 2019 for the
ten largest groups and hypothesises assimilation behind the
falling Samarkand share of all Tajiks in that series. That is
an estimate-based hypothesis in one study, recorded here as
such; the underlying district tables are closed, and the 2026
census has since shown a census-versus-accounting break, so it
is not presented as a measured census change.</li>
<li>Migration and deportation are where the verified evidence
held here is thinnest, and this page says so rather than
filling the gap. Bedrina and Tukhtarova (2016) study migration
flows from Uzbekistan to Russia and embed a 1926–2017
nationality-profile series, but this project holds no verified
migration-flow series by ethnic group. On deportation, the
only documented item held is the 1937 deportation of Koreans
to Central Asia, noted in the 1939 district disclosure review
because the 1939 Korean cells record a recently displaced
population; no verified literature held here quantifies
deportations' effect on the republic's composition, so no such
figure or narrative is given.</li>
</ul>
<p>Where this page gives no explanation, that is a statement
about the verified evidence held, not about the past: absence
of a documented explanation here is not evidence that nothing
happened.</p>
"""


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
    compare_options = ('<option value="">— none —</option>'
                       + "".join(
        f'<option value="{y}"{" selected" if y == 1989 else ""}>'
        f'{esc(meta[y]["label"])}</option>'
        for y in EXPLORER_YEARS))
    kind_short = {"gap": "documented gap", "census": "census",
                  "estimate": "estimate, not a census",
                  "administrative estimate":
                      "estimate, not a census"}
    timeline = "".join(
        f'<li><button type="button" class="timeline-stop" '
        f'data-year="{y}"'
        f'{" aria-current=\"true\"" if y == 2026 else ""}>'
        f'<span class="marker">'
        f'{"□" if "estimate" in meta[y]["kind"] else "○" if meta[y]["kind"] == "gap" else "●"}</span> '
        f'<span class="year">{y}</span> '
        f'<span class="kind">{esc(kind_short[meta[y]["kind"]])}</span>'
        f'</button></li>' for y in EXPLORER_YEARS)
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
<button type="button" id="explorer-play" aria-pressed="false">▶ Play</button>
<label for="explorer-group">Ethnic group</label>
<select id="explorer-group">{group_options}</select>
<fieldset class="mode-fieldset"><legend>Show</legend>
<label for="explorer-measure-share"><input type="radio" id="explorer-measure-share" name="explorer-measure" value="share" checked> Share (%)</label>
<label for="explorer-measure-count"><input type="radio" id="explorer-measure-count" name="explorer-measure" value="count"> Count (persons)</label>
</fieldset>
<label for="explorer-compare-year">Compare with observation</label>
<select id="explorer-compare-year">{compare_options}</select>
<label for="explorer-comparable"><input type="checkbox" id="explorer-comparable"> Comparable only (direct)</label>
<label for="explorer-search">Search original labels</label>
<input id="explorer-search" type="search" placeholder="Type an original label" autocomplete="off">
<p id="explorer-status" role="status" aria-live="polite"></p>
</div>
<ol class="history-timeline" id="explorer-timeline" aria-label="Timeline of published observations">{timeline}</ol>
<p class="map-note"><span>○ documented gap · ● census · □ estimate,
not a census. The timeline stops only at published observations;
playing it steps between them and interpolates nothing.</span></p>
<div id="explorer-readout">
<h3>{esc(meta[2026]["label"])}</h3>
<p>Reference date: {esc(meta[2026]["reference_date"])}. Territory:
{esc(meta[2026]["territory"])}. Denominator:
{fmt(meta[2026]["denominator"])} persons.</p>
{default_tbl}
{source_line("nsc2026")}
</div>
<h2>Compare observations</h2>
<div id="explorer-compare">{_compare_observations_html("eth_uzbek", 2026, 1989)}</div>
{csv_link("charts/explorer-harmonised.csv", 1)}
{history_storytelling()}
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
<p class="source"><span>Censuses 1926–1989 · Historical boundaries</span>; <span>2021 Administrative Estimate (not a census)</span>; <span>2026 Census (final) · 15 Jan 2026</span> · <span>Denominators per observation in the explorer above</span> · <a href="__ABOUT_SOURCES__">About</a></p>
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
        headers = ["District or city", "Source spelling (1939)",
                   "Type", "Total"] + [g["label_en"]
                                        for g in o["groups"]]
        rows, attrs = [], []
        for u in o["units"]:
            mark = " ‡" if u["name_display_uncertain"] else ""
            cells = [esc(u["name_display_en"]) + mark,
                     esc(u["name_source_ru"]),
                     "City" if u["level"] == "city" else "District",
                     fmt(u["total"])]
            for c in u["cells"]:
                flag = "†" if c["flag_small_count"] else ""
                cells.append(f"{fmt(c['count'])}{flag} "
                             f"({share(c['share_pct'])}%)")
            rows.append(cells)
            aliases = " ".join(filter(None, [
                u["name_display_en"], u["name_display_uz"],
                u["name_display_ru"], u["name_display_kaa"],
                u["name_source_ru"], u["name_translit"],
                u.get("name_centre_source_ru") or "",
                u.get("name_former_source_ru") or "",
                o["label_ru"], o["label_en"]]))
            attrs.append(f'data-search="{esc(aliases)}"')
        subtotal = [f"<strong>{esc(o['label_en'])} total</strong>",
                    "", "", f"<strong>{fmt(o['total'])}</strong>"] + [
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
            numeric_cols=tuple(range(3, len(headers))),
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
altered. The first name column is a clean display name; the
second column gives the source spelling exactly as published in
1939. 1939 districts do not correspond to modern districts.</div>
<h2>1939 oblasts</h2>
{summary}
<p class="source"><span>1939 Census · Historical boundaries</span> · <span>Denominator</span>: <span>{fmt(DIST['denominator'])}</span> · <a href="__ABOUT_SOURCES__">About</a></p>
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
<li>Names: the source packs type and notes into the label
(“г.” for a city, “(рц в г. …)” for a district centre, “(б.…)”
for a former name). The display name strips those into the Type
column and the data fields; district adjectives lose the
“-ский” ending, and the stem is transliterated (дж → j, never
dzh; Uzbek in the latest orthography, ş/ç, with q/ğ/ö only in
attested modern forms such as Kattaqörğon and Jizzax). Where
the adjective stem is not the place name itself, the display
name is flagged ‡ ({sum(1 for o in DIST['oblasts'] for u in o['units'] if u['name_display_uncertain'])}
units) instead of being silently corrected into a guessed
modern equivalent. No display name asserts that a 1939 district
equals a modern district. The rules are documented in
METHODOLOGY.md in the repository and in
scripts/district_names_1939.py.</li>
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
district/city (clean display names in English, Uzbek and Russian
plus the 1939 source spelling), group, count, share, denominator,
small-count flag, source, attribution and licence status;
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
               "Simpson diversity (= F)", "Shannon H",
               "Effective number of groups", "HHI",
               "CR1 (%)", "CR3 (%)", "CR5 (%)"]
    th = "".join(
        f'<th scope="col"{" class=num" if i else ""}>'
        f'<button type="button" class="sort-btn" '
        f'data-sort-table="rank-table-{key}" data-sort-col="{i}" '
        f'aria-label="Sort by {esc(h)}">{esc(h)}</button></th>'
        for i, h in enumerate(headers))
    body = []
    for r, idx in rows_data:
        cells = [f"{idx[0]:.3f}", f"{idx[0]:.3f}",
                 f"{idx[1]:.3f}", f"{idx[2]:.2f}",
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
    # Analysis tab workspace (EthnoAtlas 3.0 P7), replacing the
    # long single page. Eight panels are server-rendered in full:
    # with JavaScript, analysis.js shows one panel at a time and
    # keeps the tab in the URL hash (#diversity, #similarity, ...;
    # legacy #matrix and #urban-rural map to their tabs); without
    # JavaScript every panel stays visible and the tab links are
    # ordinary in-page anchors. Each panel opens with a plain-
    # language main finding computed from the published
    # aggregates; method and formula sit in expandable notes;
    # citations live once in About, with one compact source label
    # per visual. Every index is computed per dataset separately
    # (k differs; 2021 and 2026 diversity are never compared
    # directly; 2026 is a truncation lower bound). Simpson
    # diversity 1 - sum(s_i^2) is fractionalization F itself, an
    # identity, never an independent indicator.
    nat26 = _region_indices(NSC)
    nat21 = _region_indices(EGOV)
    # validation constants, asserted at build time
    assert f"{nat26[0]:.6f}" == "0.198868", nat26
    assert f"{nat26[1]:.6f}" == "0.525154", nat26
    assert f"{nat26[2]:.6f}" == "1.690719", nat26
    assert f"{nat26[3]:.6f}" == "0.801132", nat26
    nat_rows = []
    for ds, idx in ((NSC, nat26), (EGOV, nat21)):
        nat_rows.append([esc(ds["kind_label"]), str(idx[7]),
                         f"{idx[0]:.3f}", f"{idx[0]:.3f}",
                         f"{idx[1]:.3f}", f"{idx[2]:.2f}",
                         f"{idx[3]:.3f}", share(100 * idx[4]),
                         share(100 * idx[5]), share(100 * idx[6]),
                         fmt(ds["denominator"])])
    nat_tbl = table(
        "National diversity and composition concentration, each "
        "dataset on its as-published categories — the two rows are "
        "not comparable with each other",
        ["Dataset", "Published categories (k)",
         "Fractionalization F", "Simpson diversity (= F)",
         "Shannon H", "Effective number of groups", "HHI",
         "CR1 (%)", "CR3 (%)", "CR5 (%)", LOCALE["denominator"]],
        nat_rows, numeric_cols=(1, 2, 3, 4, 5, 6, 7, 8, 9, 10))
    # generated main-finding values
    f_by_region = {r: _region_indices(NSC, r)[0] for r in REGIONS}
    most_div = max(f_by_region, key=f_by_region.get)
    least_div = min(f_by_region, key=f_by_region.get)
    lq_val, lq_gid, lq_region = max(
        ((_lq(NSC, gid, r), gid, r) for gid in NAMED_2026
         for r in REGIONS))
    pairs26 = _pair_rows(NSC)
    sim_most = max(pairs26)
    sim_least = min(pairs26)
    urb = NSC["urban_rural_national"]
    sex = NSC["sex_national"]
    urb_named = {g: 100 * urb[g]["urban"] / urb[g]["total"]
                 for g in NAMED_2026}
    urb_max = max(urb_named, key=urb_named.get)
    urb_min = min(urb_named, key=urb_named.get)
    sex_named = {g: 100 * sex[g]["women"] / sex[g]["men"]
                 for g in NAMED_2026}
    sex_max = max(sex_named, key=sex_named.get)
    sex_min = min(sex_named, key=sex_named.get)
    pp = _pp_rows()
    pp_max = max(pp, key=lambda t: t[3])
    pp_min = min(pp, key=lambda t: t[3])
    nat_comp = sorted(NSC["national"].items(),
                      key=lambda kv: -kv[1]["share_pct"])
    second_gid, second_v = nat_comp[1]

    def finding(html):
        return f'<p class="main-finding">{html}</p>'

    def panel(tab_id, label, inner):
        return (f'<section class="analysis-panel" id="{tab_id}" '
                f'role="tabpanel" aria-labelledby="tab-{tab_id}" '
                f'data-panel="{tab_id}">'
                f'<h2>{esc(label)}</h2>{inner}</section>')

    # ---- Diversity: ranking chart/table per dataset, 2026 first
    def ranking_section(key, heading=None):
        ds = DS[key]
        rows = sorted(((r, _region_indices(ds, r)) for r in REGIONS),
                      key=lambda x: -x[1][0])
        chart = bar_chart(
            [(SHORT[r], idx[0], f"{idx[0]:.3f}")
             for r, idx in rows],
            f"Ranked bar chart of fractionalization F by territorial "
            f"unit, {ds['kind_label']}. Exact values are in the data "
            f"table below.", max_value=1, sequential=True)
        options = "".join(
            f'<option value="{v}"{" selected" if v == "f" else ""}>'
            f'{esc(t)}</option>' for v, t in (
                ("f", "Fractionalization F"),
                ("simpson", "Simpson diversity (= F)"),
                ("h", "Shannon H"),
                ("eff", "Effective number of groups"),
                ("hhi", "HHI"), ("cr1", "CR1 (%)"),
                ("cr3", "CR3 (%)"), ("cr5", "CR5 (%)")))
        head = f"<h3>{esc(heading)}</h3>" if heading else ""
        return f"""{head}
<div class="filter"><label for="rank-indicator-{key}">Ranking indicator</label>
<select id="rank-indicator-{key}" data-rank-indicator="{key}">{options}</select></div>
<noscript><style>.filter{{display:none}}</style><p class="map-note">Ranking controls need JavaScript; the chart and table below are ranked by fractionalization F and every value is shown.</p></noscript>
<figure class="chart"><figcaption>Regional ranking, {esc(ds['kind_label'])}</figcaption>
<div id="rank-chart-{key}">{chart}</div>
{source_line(key, regional=True)}</figure>
{_ranking_table(key, ds)}
{csv_link(f"charts/analysis-diversity-{key}.csv", 1)}"""

    diversity_method = method_note(
        "Regions near the top of the F ranking have their population spread across more of the published categories; CR1 is the largest published group's share of the region, so a high CR1 and a low F describe the same concentration from opposite sides. HHI is the sum of squared shares: it rises towards 1 as one category dominates.",
        "F = 1 − Σs_i²; H = −Σs_i ln s_i; effective number = exp(H); HHI = Σs_i² = 1 − F; CRn = sum of the n largest shares s_i, where s_i is a published category's share of the region (or of the country).",
        "All values describe the as-published category list only. The 2026 list (seven named groups + other, k = 8) folds every unnamed group into the residual, so 2026 diversity is a truncation lower bound and must never be compared directly with 2021 (k = 22) or with historical values. Indices measure composition only — not harmony, conflict or integration.")

    # ---- Composition matrices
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
    comp_rows = [[f'<a href="../communities/{SLUG[gid]}/">'
                  f'{esc(LABEL[gid])}</a>', fmt(v["count"]),
                  share(v["share_pct"])]
                 for gid, v in nat_comp]
    comp_tbl = table(
        "National ethnic composition, 2026 census (final results): "
        "seven named groups + other, as published",
        [LOCALE["group"], "Count (persons)", LOCALE["share_pct"]],
        comp_rows, numeric_cols=(1, 2))

    # ---- Concentration: strongest LQs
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

    # ---- Similarity matrix, pairs, region vs national
    comp26 = {r: _shares(NSC, r) for r in REGIONS}
    sim_head = "".join(
        f'<th scope="col" class="num">{esc(SHORT[r])}</th>'
        for r in REGIONS)
    sim_rows = []
    for a in REGIONS:
        cells = "".join(
            _heat_cell(_similarity(comp26[a], comp26[b]),
                       [0.6, 0.8, 0.9, 0.97], HEAT_SEQ,
                       f"{_similarity(comp26[a], comp26[b]):.3f}")
            for b in REGIONS)
        sim_rows.append(
            f'<tr><th scope="row"><a href="../regions/{slug(a)}/">'
            f'{esc(a)}</a></th>{cells}</tr>')
    sim_caption = ("Regional composition similarity, 2026 census "
                   "(final results): 1 = identical shares across "
                   "the eight published categories")
    sim_matrix = (
        f'<div class="table-scroll" tabindex="0" role="region" '
        f'aria-label="Scrollable table: {esc(sim_caption)}">'
        f'<table class="matrix"><caption>{esc(sim_caption)}'
        f'</caption><thead><tr><th scope="col">Territorial unit'
        f'</th>{sim_head}</tr></thead><tbody>{"".join(sim_rows)}'
        f'</tbody></table></div>')

    def pair_rows_html(pairs):
        rows = []
        for label, chosen in (("Most similar", pairs[:5]),
                              ("Least similar", pairs[-5:])):
            for sim, jsd, a, b in chosen:
                rows.append([
                    esc(label),
                    f'<a href="../regions/{slug(a)}/">{esc(a)}</a>'
                    f' — <a href="../regions/{slug(b)}/">'
                    f'{esc(b)}</a>',
                    f"{sim:.3f}", f"{jsd:.3f}"])
        return rows
    pairs_tbl = table(
        "Most and least similar pairs of territorial units, 2026 "
        "census (final results), with Jensen–Shannon divergence",
        ["Most / least similar", "Pair of territorial units",
         "Composition similarity", "Jensen–Shannon divergence"],
        pair_rows_html(sorted(pairs26, reverse=True)),
        numeric_cols=(2, 3))
    nat_shares = _shares(NSC)
    vs_nat = sorted(
        ((_jsd(comp26[r], nat_shares),
          _similarity(comp26[r], nat_shares), r) for r in REGIONS),
        reverse=True)
    vs_nat_tbl = table(
        "Each territorial unit against the national composition, "
        "2026 census (final results), ranked by Jensen–Shannon "
        "divergence",
        ["Territorial unit", "Composition similarity",
         "Jensen–Shannon divergence",
         "Largest group share minus national share (pp)"],
        [[f'<a href="../regions/{slug(r)}/">{esc(r)}</a>',
          f"{sim:.3f}", f"{jsd:.3f}",
          signed(100 * (max(comp26[r].values()) - max(nat_shares.values())))]
         for jsd, sim, r in vs_nat],
        numeric_cols=(1, 2, 3))
    pairs21 = sorted(_pair_rows(EGOV), reverse=True)
    pairs21_tbl = table(
        "Most and least similar pairs of territorial units, 2021 "
        "administrative estimate (not a census), with "
        "Jensen–Shannon divergence",
        ["Most / least similar", "Pair of territorial units",
         "Composition similarity", "Jensen–Shannon divergence"],
        pair_rows_html(pairs21), numeric_cols=(2, 3))

    # ---- Urbanisation and gender tables (split, one cut each)
    urb_order = sorted(urb, key=lambda g: -urb[g]["urban"]
                       / urb[g]["total"])
    urb_tbl = table(
        "Urban and rural counts and urban share by ethnic group, "
        "2026 census (final results, table 2.4), national",
        [LOCALE["group"], "Urban (persons)", "Rural (persons)",
         "Urban share of group (%)"],
        [[f'<a href="../communities/{SLUG[g]}/">{esc(LABEL[g])}</a>',
          fmt(urb[g]["urban"]), fmt(urb[g]["rural"]),
          share(100 * urb[g]["urban"] / urb[g]["total"])]
         for g in urb_order], numeric_cols=(1, 2, 3))
    sex_order = sorted(sex, key=lambda g: -sex[g]["women"]
                       / sex[g]["men"])
    sex_tbl = table(
        "Men, women and women per 100 men by ethnic group, 2026 "
        "census (final results, table 2.3), national",
        [LOCALE["group"], "Men", "Women", "Women per 100 men",
         "Women share of group (%)"],
        [[f'<a href="../communities/{SLUG[g]}/">{esc(LABEL[g])}</a>',
          fmt(sex[g]["men"]), fmt(sex[g]["women"]),
          f"{100 * sex[g]['women'] / sex[g]['men']:.1f}",
          share(100 * sex[g]["women"] / sex[g]["total"])]
         for g in sex_order], numeric_cols=(1, 2, 3, 4))

    # ---- Historical indices and percentage-point changes
    hist_rows = historical_indices()
    hist_tbl = table(
        "Diversity at each published national observation, on the "
        "as-published category list (k stated): values in different "
        "rows are not comparable, and the 2026 value is a "
        "truncation lower bound",
        ["Dataset", "Published categories (k)",
         "Fractionalization F", "Simpson diversity (= F)",
         "Shannon H", "Effective number of groups", "HHI",
         LOCALE["denominator"]],
        [[esc(label), str(k), f"{idx[0]:.3f}", f"{idx[0]:.3f}",
          f"{idx[1]:.3f}", f"{idx[2]:.2f}", f"{idx[3]:.3f}",
          fmt(denom)]
         for label, year, kind, k, denom, idx in hist_rows],
        numeric_cols=(1, 2, 3, 4, 5, 6, 7))
    pp_tbl = table(
        "National share change in percentage points (pp), 1989 "
        "census to 2026 census, groups named in both censuses",
        [LOCALE["group"], "1989 census (%)", "2026 census (%)",
         "Change (pp)"],
        [[f'<a href="../communities/{SLUG[gid]}/">'
          f'{esc(LABEL[gid])}</a>', share(s89), share(s26),
          signed(change)] for gid, s89, s26, change in pp],
        numeric_cols=(1, 2, 3))

    guide_rows = [
        ("Fractionalization F and Simpson diversity",
         "The chance that two people drawn at random belong to "
         "different published categories. Simpson diversity is "
         "the same number, not a second indicator.",
         "#diversity", "Diversity"),
        ("Shannon H and effective number of groups",
         "Diversity that gives more weight to smaller categories; "
         "the effective number is the count of equally sized "
         "groups with the same diversity.",
         "#diversity", "Diversity"),
        ("HHI and CR1 / CR3 / CR5",
         "How far one, three or five published categories "
         "dominate a composition.",
         "#concentration", "Concentration"),
        ("Location quotient (LQ) and dissimilarity D",
         "Where a group is concentrated relative to the country, "
         "and how differently it is spread across the 14 units.",
         "#concentration", "Concentration"),
        ("Composition similarity and Jensen–Shannon divergence",
         "How alike two regional compositions are, from two "
         "sides: similarity near 1, divergence near 0.",
         "#similarity", "Similarity"),
        ("Percentage-point (pp) change",
         "The arithmetic difference between two shares, used "
         "only between censuses naming the same group.",
         "#historical", "Historical"),
    ]
    guide_tbl = table(
        "Indicators used in this workspace and where each is shown",
        ["Indicator", "Plain meaning", "Tab"],
        [[esc(name), esc(meaning),
          f'<a href="{href}">{esc(tab)}</a>']
         for name, meaning, href, tab in guide_rows])

    overview = f"""
{finding(f"<span>In the 2026 census the national composition is dominated by one group, so diversity on the eight published categories is low:</span> <strong>F = {nat26[0]:.3f}</strong> <span>and the effective number of groups is</span> <strong>{nat26[2]:.2f}</strong>. <span>Regional diversity differs far more than the national figure suggests — see the Diversity tab.</span>")}
{nat_tbl}
<p>Validation (2026 census, eight published categories, unrounded
counts): F = <span>{nat26[0]:.6f}</span>, H =
<span>{nat26[1]:.6f}</span>, effective number =
<span>{nat26[2]:.6f}</span>, HHI = <span>{nat26[3]:.6f}</span>.</p>
{source_line("nsc2026")}
{source_line("egov2021")}
{csv_link("charts/analysis-diversity-nsc2026.csv", 1)}
<h3>What each indicator means</h3>
{guide_tbl}
{method_note(
    "Every indicator describes the published categories only, including “Other ethnic groups” as one aggregated category exactly as published; the residual is never treated as a community. Denominators are stated with each visual: the national or regional population for shares and diversity, the group's own total for concentration, urban and sex cuts.",
    "Shares s_i are category counts divided by the stated denominator. F = Simpson diversity = 1 − Σs_i²; HHI = Σs_i² = 1 − F; H = −Σs_i ln s_i; effective number = exp(H).",
    "The 2026 census publishes seven named groups + other (k = 8), so its diversity values are a truncation lower bound; the 2021 estimate publishes 21 named groups + other (k = 22). The two datasets are shown separately and their diversity values must never be compared directly. Indices measure composition only — not harmony, conflict or integration.")}"""

    diversity = f"""
{finding(f"<span>{esc(most_div)}</span> <span>is the most diverse territorial unit in 2026 and</span> <span>{esc(least_div)}</span> <span>the least, on the eight published categories:</span> <strong>F = {f_by_region[most_div]:.3f}</strong> <span>against</span> <strong>F = {f_by_region[least_div]:.3f}</strong>.")}
<p><strong>Simpson diversity is fractionalization.</strong>
<span>Simpson diversity (1 − Σs_i²) is identical to F by
definition, so the Simpson column repeats F exactly; it is shown
only so readers who know the Simpson name can find it, and it
must never be counted as independent evidence.</span></p>
{ranking_section("nsc2026")}
{diversity_choropleth()}
{method_note(
    "Darker regions are more diverse on the eight published 2026 categories. The map and the ranking table above show the same values; the interactive atlas map adds the other indicators and classifications.",
    "F = 1 − Σs_i² per territorial unit, fixed breaks at 0.10, 0.20, 0.30 and 0.45.",
    "2026 diversity is a truncation lower bound (k = 8): groups inside the residual do not raise F here. Boundaries are candidate research boundaries, not official administrative boundaries, and shading encodes the value only — no colour belongs to any group.")}
<details><summary>Regional diversity, 2021 administrative estimate (not a census)</summary>
{ranking_section("egov2021")}
</details>
{diversity_method}"""

    concentration = f"""
{finding(f"<span>{esc(LABEL[lq_gid])}</span> — <span>{esc(lq_region)}</span>: <span>the strongest relative concentration of any named group in 2026, with a regional share</span> <strong>{lq_val:.2f}</strong> <span>times the national share.</span>")}
<figure class="chart"><figcaption>Location quotient by territorial
unit and published group, 2026 census (final results)</figcaption>{lq26}
{source_line("nsc2026", regional=True)}</figure>
{method_note(
    "A location quotient of 1 means the group's share in the region equals its national share; 2 means twice the national share, 0.5 means half. Read across a row for a region's profile, down a column for a group's geography.",
    "LQ = regional share / national share for the same group and dataset. Shading is centred near 1 with breaks at 0.5, 0.8, 1.25 and 2.",
    "A high LQ for a small group can rest on a small count; the composition matrix gives the shares themselves. LQ alone is not a measure of segregation.")}
{csv_link("charts/analysis-location-quotients-2026.csv", 1)}
<details><summary>Location quotient matrix, 2021 administrative estimate (not a census)</summary>
<figure class="chart"><figcaption>Location quotient by territorial
unit and published group, 2021 administrative estimate (not a
census)</figcaption>{lq21}
{source_line("egov2021", regional=True)}</figure>
{csv_link("charts/analysis-location-quotients-2021.csv", 1)}</details>
{lq_tbl}
{source_line("nsc2026", regional=True)}
<h3>Concentration and dissimilarity by group</h3>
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
{csv_link("charts/analysis-concentration-curves-2026.csv", 1)}"""

    composition = f"""
<span id="matrix"></span>
{finding(f"<span>{esc(LABEL[nat_comp[0][0]])}</span>: <strong>{share(nat_comp[0][1]['share_pct'])}%</strong> <span>of the counted population in 2026; the next largest named group is</span> <span>{esc(LABEL[second_gid])}</span> <strong>({share(second_v['share_pct'])}%)</strong>. <span>Every regional row below sums to 100 across the eight published categories.</span>")}
{comp_tbl}
{source_line("nsc2026")}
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
{csv_link("charts/analysis-heatmap-share-egov2021.csv", 1)}</details>"""

    similarity = f"""
{finding(f"<span>{esc(sim_most[2])}</span> <span>and</span> <span>{esc(sim_most[3])}</span> <span>have the most similar ethnic composition of any pair of territorial units in 2026</span> <strong>({sim_most[0]:.3f})</strong>; <span>{esc(sim_least[2])}</span> <span>and</span> <span>{esc(sim_least[3])}</span> <span>are the least similar</span> <strong>({sim_least[0]:.3f})</strong>.")}
<figure class="chart"><figcaption>Regional composition similarity,
2026 census (final results)</figcaption>{sim_matrix}
{source_line("nsc2026", regional=True)}</figure>
{pairs_tbl}
{vs_nat_tbl}
{source_line("nsc2026", regional=True)}
{method_note(
    "Similarity 1 means two units have identical shares across the published categories; 0.98 means their shares differ by only about two percentage points in total. Jensen–Shannon divergence reads the same comparison from the other side: 0 means identical, and larger means more different. The two measures usually agree on which pairs are closest, but they weight small categories differently, so their rankings need not match exactly.",
    "Similarity = 1 − ½Σ|p_i − q_i| over the published categories, where p_i and q_i are the two units' shares. Jensen–Shannon divergence = ½KL(p‖m) + ½KL(q‖m) with m = (p + q)/2, in nats, so it lies between 0 and ln 2 ≈ 0.693. The last column of the national table is the unit's largest published share minus the national largest share, in percentage points (pp).",
    "Both measures use the as-published category list, residual included as one category, with each unit's own population as denominator. On the 2026 list (k = 8) groups inside the residual cannot make two units look different, so similarity is an upper bound and divergence a lower bound. Similar composition says nothing about contact, harmony or shared identity.")}
{csv_link("charts/analysis-similarity-2026.csv", 1)}
{csv_link("charts/analysis-similarity-national-2026.csv", 1)}
<details><summary>Most and least similar pairs, 2021 administrative estimate (not a census)</summary>
{pairs21_tbl}
{source_line("egov2021", regional=True)}
<p><span>Computed on the 22 published 2021 categories and shown
separately: these values must not be compared directly with the
2026 values above.</span></p>
</details>"""

    urbanisation = f"""
<span id="urban-rural"></span>
{finding(f"<span>Among the named groups in 2026, the most urban are</span> <span>{esc(LABEL[urb_max])}</span> <strong>({share(urb_named[urb_max])}%)</strong> <span>and the least urban</span> <span>{esc(LABEL[urb_min])}</span> <strong>({share(urb_named[urb_min])}%)</strong>. <span>These are national figures only.</span>")}
<figure class="chart"><figcaption>Urban and rural share of each
group named in the 2026 census (final results), national</figcaption>
{stacked_urban_chart()}
{source_line("nsc2026")}</figure>
{urb_tbl}
{method_note(
    "Each bar is one group's counted members split by urban and rural residence. Groups are ordered by urban share; the bar length is always 100 percent, so it compares residence patterns, not group sizes.",
    "Urban share = 100 × urban count / group total (NSC table 2.4, national).",
    "Table 2.4 publishes a national cut only: no regional urban split exists in the sources used, so urbanisation is not mapped by region. Groups named only in 2021 have no separately published 2026 urban figures — never zero. “Other ethnic groups” is an aggregated residual, not a community.")}
{csv_link("charts/analysis-sex-urban-2026.csv", 1)}"""

    gender = f"""
{finding(f"<span>Among the named groups in 2026:</span> <span>{esc(LABEL[sex_max])}</span> — <strong>{sex_named[sex_max]:.1f}</strong> <span>women per 100 men;</span> <span>{esc(LABEL[sex_min])}</span> — <strong>{sex_named[sex_min]:.1f}</strong>. <span>These are national figures only.</span>")}
<figure class="chart"><figcaption>Women per 100 men, groups named in
the 2026 census (final results), national</figcaption>
{sex_ratio_chart()}
{source_line("nsc2026")}</figure>
{sex_tbl}
{method_note(
    "100 means equal numbers of women and men. Values above 100 mean more women than men were counted in the group; below 100, more men.",
    "Sex ratio = 100 × women / men (NSC table 2.3, national). Women share = 100 × women / group total.",
    "A national ratio mixes age structure, mortality and migration; it is not by itself evidence about any one of them. Table 2.3 publishes a national cut only, so no regional split is shown. Groups named only in 2021 have no separately published 2026 sex figures — never zero. “Other ethnic groups” is an aggregated residual, not a community.")}
{csv_link("charts/analysis-sex-urban-2026.csv", 1)}"""

    historical = f"""
{finding(f"<span>Between the 1989 and 2026 censuses, the largest national share rise among groups named in both was</span> <span>{esc(LABEL[pp_max[0]])}</span> <strong>({pp_max[3]:+.1f}</strong> <span>percentage points); the largest fall was</span> <span>{esc(LABEL[pp_min[0]])}</span> <strong>({pp_min[3]:+.1f}</strong> <span>percentage points). Territory and classification breaks sit inside those differences.</span>")}
<figure class="chart"><figcaption>Fractionalization F and Shannon H
at each census 1926–2026, with the 2021 administrative estimate as
a separate marker; published category count k under each
point</figcaption>
{historical_indices_chart()}
<p class="source"><span>Censuses 1926–1989 · Historical boundaries</span>; <span>2021 Administrative Estimate (not a census)</span>; <span>2026 Census (final) · 15 Jan 2026</span> · <span>Denominators and k per observation in the table below</span> · <a href="__ABOUT_SOURCES__">About</a></p></figure>
{hist_tbl}
{method_note(
    "Each point is one published observation on its own category list and territory. The 2026 point sits low partly because only eight categories are published: it is a truncation lower bound, not evidence that diversity fell. The 2021 square is an administrative estimate and is never joined to the census points.",
    "F = Simpson diversity = 1 − Σs_i² and H = −Σs_i ln s_i over the full published category list of each observation, including the residual as published.",
    "F and H depend mechanically on k and on how the residual is defined, and territories differ (1926 includes the Tajik ASSR and excludes Karakalpakstan). Never compare 2021 with 2026 diversity directly, and do not read the dashed guide lines as values between censuses: nothing is interpolated.")}
{csv_link("charts/analysis-historical-indices.csv", 1)}
<h3>Share change in percentage points, 1989–2026</h3>
{pp_tbl}
{method_note(
    "A percentage point (pp) is the arithmetic difference between two percentages: a share moving from 8.0% to 10.0% rises by 2.0 pp, not by 2.0 percent. Only groups named in both the 1989 and 2026 censuses are shown.",
    "Change (pp) = 2026 national share (%) − 1989 national share (%), each share on its own census denominator.",
    "The two censuses differ in territory, classification and coverage, so a pp change mixes demographic change with those breaks and is never a pure measure of population movement. No pp change is shown between the 2021 estimate and the 2026 census: an administrative estimate and a census are not comparable as change.")}
{csv_link("charts/analysis-pp-change-1989-2026.csv", 1)}
<p>Group-by-group historical observations, with comparability
status for every value, are in the
<a href="../explorer/">Historical explorer</a>.</p>"""

    tabs = [("overview", "Overview", overview),
            ("diversity", "Diversity", diversity),
            ("concentration", "Concentration", concentration),
            ("composition", "Composition", composition),
            ("similarity", "Similarity", similarity),
            ("urbanisation", "Urbanisation", urbanisation),
            ("gender", "Gender", gender),
            ("historical", "Historical", historical)]
    tab_links = "".join(
        f'<a role="tab" id="tab-{tid}" href="#{tid}" '
        f'data-tab="{tid}" aria-controls="{tid}" '
        f'aria-selected="{"true" if tid == "overview" else "false"}"'
        f'{" tabindex=\"0\"" if tid == "overview" else " tabindex=\"-1\""}>'
        f'{esc(label)}</a>' for tid, label, _ in tabs)
    data = {"regions": REGIONS,
            "region_labels": {r: SHORT[r] for r in REGIONS},
            "labels": {"f": "Fractionalization F",
                       "simpson": "Simpson diversity (= F)",
                       "h": "Shannon H",
                       "eff": "Effective number of groups",
                       "hhi": "HHI", "cr1": "CR1 (%)",
                       "cr3": "CR3 (%)", "cr5": "CR5 (%)"},
            "tabs": [tid for tid, _, _ in tabs],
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
    data["sex_urban_2026"] = {
        g: {"men": sex[g]["men"], "women": sex[g]["women"],
            "urban": urb[g]["urban"], "rural": urb[g]["rural"],
            "total": sex[g]["total"]} for g in sex}
    data["pp_1989_2026"] = {
        gid: {"share_1989": s89, "share_2026": s26}
        for gid, s89, s26, _change in pp}
    body = f"""
<h1>Analysis</h1>
<p class="lede">Diversity, concentration, composition, similarity,
urbanisation, gender and history — one tab at a time, computed
only from the published aggregates on this site.</p>
{status_chips()}
<nav class="analysis-tabs" role="tablist" aria-label="Analysis sections">{tab_links}</nav>
<noscript><p class="map-note">Tabs need JavaScript to show one section at a time; without it every section below is shown in full and the tab links jump to them.</p></noscript>
{''.join(panel(tid, label, inner) for tid, label, inner in tabs)}
<script type="application/json" id="analysis-data">{json.dumps(data, separators=(",", ":"), ensure_ascii=False)}</script>
{cite_block('Analysis')}"""
    return write("analysis/index.html",
                 page(1, "analysis/", "Analysis",
                      "Tab workspace: diversity (fractionalization, "
                      "Simpson, Shannon, effective number), "
                      "concentration, composition, regional "
                      "similarity and Jensen-Shannon divergence, "
                      "urbanisation, gender and historical "
                      "percentage-point change, with formulas and "
                      "classification warnings.",
                      body, extra_js="analysis.js"))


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
        ["Source registry (provenance, version, licence)",
         links(("CSV", "downloads/source_registry.csv")),
         "CC BY 4.0 (project documentation)."],
        ["Download manifest with SHA-256 checksums",
         links(("CSV", "downloads/manifest.csv")),
         "CC BY 4.0 (project documentation)."],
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
        ["28 December 2026", "0.7.0",
         "EthnoAtlas 3.0 Milestone 4: citations collected in "
         "About, dark mode, language dropdown with remembered "
         "language, typo-tolerant search, source registry and "
         "SHA-256 download manifest. Data unchanged."],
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


def source_registry():
    """Machine-readable source registry (3.0 P12): one row per
    published dataset with version, provenance, licence,
    denominator, reference date and validation status. Attribution
    travels with the row, as in every other export."""
    rows = [
        ["nsc2026", "0.7.0", "census_final",
         NSC["source"], NSC["source_url"], NSC["licence"],
         NSC["licence_url"], NSC["denominator"],
         NSC["reference_date"],
         "website/scripts/extract_published.py (sandboxed parse "
         "of NSC final tables 2.1/2.3/2.4/2.10)",
         "exact row/column sums against published totals; "
         "preliminary volume identical in 120/120 ethnic cells, "
         "final supersedes it",
         "verified 26 December 2026"],
        ["egov2021", "0.7.0", "administrative_estimate",
         EGOV["source"], EGOV["source_url"], EGOV["licence"],
         EGOV["licence_url"], EGOV["denominator"],
         EGOV["reference_date"],
         "website/scripts/extract_published.py (sandboxed parse "
         "of data.egov.uz dataset 2-001-1779)",
         "exact sums against published totals; estimate, not a "
         "census; reference date inferred",
         "verified 26 December 2026"],
        ["historical_national", "0.7.0", "historical_census_tables",
         "Demoscope Weekly historical census archive, Uzbek SSR "
         "national tables 1926-1989 (derived)",
         "https://www.demoscope.ru/weekly/ssp/",
         "open licence (editor's confirmation, 28 December "
         "2026); not CC BY, attribution and source links required",
         "https://www.demoscope.ru/",
         "per census (see About)", "each census date",
         "website/scripts/extract_historical.py from the "
         "validated processed dataset",
         "category sums reconcile exactly with each published "
         "denominator; original labels preserved",
         "verified 28 December 2026"],
        ["districts_1939", "0.7.0", "historical_census_table",
         "Demoscope Weekly 1939 district/city workbook "
         "ussr_nac_39_ra.xls (derived, disclosure-reviewed); "
         "original RGAE fond 1562, opis 336",
         "https://www.demoscope.ru/weekly/ssp/ussr_nac_39_ra.xls",
         "open licence (editor's confirmation, 28 December "
         "2026); not CC BY, attribution and source link required",
         "https://www.demoscope.ru/",
         DIST["denominator"], DIST["reference_date"],
         "website/scripts/extract_districts1939.py after "
         "disclosure review (leaf units only, subunits held)",
         "leaf-unit sums reconciled; counts of 1-4 flagged, "
         "never altered; table only, no map",
         "verified 28 December 2026"],
        ["region_boundaries", "0.7.0", "candidate_geometry",
         "OpenStreetMap admin boundaries + HDX COD-AB + "
         "pdlpad/SOATO, aggregated to 14 territorial units",
         "https://www.openstreetmap.org/",
         "ODbL 1.0 derivative database; HDX COD-AB CC BY-IGO; "
         "pdlpad/SOATO CC BY 4.0; Natural Earth public domain",
         "https://opendatacommons.org/licenses/odbl/",
         "", "contemporary 14 territorial units",
         "website/scripts/extract_boundaries.py (vendored, "
         "simplified about 0.015 degrees)",
         "candidate research boundaries, not official; "
         "districts dissolved to regions before simplification, "
         "shared boundary arcs simplified once, no internal "
         "district edges retained",
         "verified 26 December 2026"],
    ]
    path = ROOT / "downloads" / "source_registry.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        fh.write("# EthnoAtlas UZ source registry (CC BY 4.0, "
                 "project documentation). One row per published "
                 "dataset: version, provenance, licence, "
                 "denominator, validation. Full references in "
                 "About.\n")
        w = csv.writer(fh)
        w.writerow(["dataset", "dataset_version", "dataset_kind",
                    "source", "source_url", "licence",
                    "licence_url", "denominator",
                    "reference_date", "provenance", "validation",
                    "revision_status"])
        w.writerows(rows)
    return "downloads/source_registry.csv"


def download_manifest():
    """SHA-256 manifest of every download file (3.0 P12), so a
    reader can verify a downloaded file byte for byte. The
    manifest does not list itself. Generated last in main(),
    after all downloads and chart CSVs exist."""
    dl = ROOT / "downloads"
    files = sorted(f for f in dl.rglob("*")
                   if f.is_file() and f.name != "manifest.csv")
    path = dl / "manifest.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        fh.write("# EthnoAtlas UZ download manifest (CC BY 4.0, "
                 "project documentation). Verify: sha256sum "
                 "<file> and compare with the sha256 column. "
                 "Attribution and licence terms are in each "
                 "file and in source_registry.csv.\n")
        w = csv.writer(fh)
        w.writerow(["file", "bytes", "sha256"])
        for f in files:
            data = f.read_bytes()
            w.writerow([f.relative_to(dl).as_posix(), len(data),
                        hashlib.sha256(data).hexdigest()])
    return "downloads/manifest.csv"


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
        def _signed_area(ring):
            return sum(ring[i][0] * ring[i + 1][1]
                       - ring[i + 1][0] * ring[i][1]
                       for i in range(len(ring) - 1)) / 2

        def _contains(ring, pt):
            inside = False
            for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
                if (y1 > pt[1]) != (y2 > pt[1]):
                    if pt[0] < (x2 - x1) * (pt[1] - y1) / (y2 - y1) + x1:
                        inside = not inside
            return inside

        features = []
        for code, region in sorted(bounds["regions"].items()):
            # Dissolved rings: outer rings clockwise in lon/lat
            # (negative signed area), holes counter-clockwise.
            # Group each hole into the outer ring containing it
            # (e.g. Tashkent city inside Tashkent Region) so the
            # GeoJSON is a valid MultiPolygon, not a hole drawn
            # as a separate filled polygon.
            outers, holes = [], []
            for ring in region["rings"]:
                pts = [list(pt) for pt in ring]
                if pts and pts[0] != pts[-1]:
                    pts.append(pts[0])
                if len(pts) < 4:
                    continue
                (outers if _signed_area(pts) < 0 else holes).append(pts)
            polys = [[outer] for outer in outers]
            for hole in holes:
                for poly in polys:
                    if _contains(poly[0], hole[0]):
                        poly.append(hole)
                        break
                else:
                    polys.append([hole])
            features.append({
                "type": "Feature",
                "properties": {
                    "soato_prefix": code,
                    "name_en": region["name_en"],
                    "boundary_status": "candidate research "
                    "boundaries, not official administrative "
                    "boundaries",
                    "geometry_note": "dissolved candidate region "
                    "rings: districts dissolved to the territorial "
                    "unit before simplification, shared boundary "
                    "arcs simplified once (about 0.015 degrees) so "
                    "borders shared with neighbouring regions are "
                    "identical in both; internal district edges "
                    "are not retained. Candidate geometry — not "
                    "for cadastral area analysis",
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
    written.append(source_registry())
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
GeoJSON export carries the same dissolved, topology-preserving
candidate region geometry, with ODbL attribution in every
feature; internal district edges are not retained, and the
candidate geometry is not for cadastral area analysis. No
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
<h2 id="cite">Citation generator</h2>
<p><a href="../about/#cite">Citation generator</a></p>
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
<li>Displayed shares and percentages are rounded to one decimal
place (percentage-point differences likewise); a nonzero share
below 0.05% is shown as &lt;0.1%, and 0.0% means a true zero.
Counts are unchanged and downloadable data keep full
precision.</li>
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
<h2 id="integrity">Data integrity and verification</h2>
<ul class="tight">
<li>Dataset version 0.7.0: the version changes only when published
figures change; site-only changes keep the dataset version.</li>
<li>Every dataset is listed in the source registry with its
provenance, licence, denominator and validation status:
<a href="../downloads/source_registry.csv">source_registry.csv</a>.</li>
<li>Download files are listed with SHA-256 checksums in
<a href="../downloads/manifest.csv">manifest.csv</a>; verify a
download by comparing its checksum with the manifest.</li>
<li>Duplicate rows and duplicate dataset keys in the downloads
fail the site checker; revisions are recorded in the revision
register above and no figure is changed silently.</li>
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
                      "aggregates.", body, ))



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
    return ('<h3 id="sources">Sources and licences</h3>'
            '<p>Full references for every dataset and geometry used '
            'on this site are collected here, once. Data pages '
            'show only the dataset label, denominator and '
            'reference date needed to read each figure.</p>'
            '<ul class="tight">' + "".join(items) + '</ul>'
            f'<p>{esc(EGOV["reference_note"])}</p>'
            f'<p>{esc(NSC["reference_note"])}</p>')


def licensing_section():
    return ('<p>Original site text and compilations are CC BY 4.0 '
            '(attribute EthnoAtlas UZ / Sobir Shukurov); code is '
            'MIT. The carve-outs above keep their own terms. '
            'Download files carry source, licence and attribution '
            'on every row.</p>')


def citation_section():
    return (f'<h3>{esc(LOCALE["how_to_cite"])}</h3>'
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
            + citation_formats()
            + citation_generator().replace(
                '<h2 id="cite">', '<h3 id="cite">').replace(
                '</h2>', '</h3>', 1))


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
<details class="about-section" id="project" open><summary><h2>Project and objectives</h2></summary>
<p>The objective is to make a century of published ethnic-composition statistics readable, comparable where comparison is defensible, and explicit where it is not.</p>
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
</details>
<details class="about-section" id="researcher"><summary><h2>Researcher and independence</h2></summary>
<p>Principal researcher: Sobir Shukurov, <a href="https://orcid.org/0000-0002-2561-3589">ORCID 0000-0002-2561-3589</a>.</p>
<p>The atlas is a personal academic initiative; no institution endorses or directs it.</p>
</details>
<details class="about-section" id="archive"><summary><h2>Sources and archive</h2></summary>
{sources_section()}
<h3 id="demoscope-reference">Historical census tables: source
reference and licence status</h3>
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
</details>
<details class="about-section" id="history-references"><summary><h2>Literature cited in History</h2></summary>
<p>Short labels on the History page refer to these works, held
in the project literature catalogue
(<code>literature/literature_master.csv</code> and
<code>literature/verified_references.bib</code> in the
repository). Bibliographic verification is recorded there;
where a full text has not been obtained and audited, the
History page says so and takes no figure from the work.</p>
<ul class="tight">
<li>Vareikis, I. and Zelensky, I. (1924). Национально-государственное размежевание Средней Азии. Sredneaziatskoe gosudarstvennoe izdatelstvo, Tashkent.</li>
<li>Tursunov, Kh. T. (1957). Образование УзССР. Izdatelstvo AN UzSSR, Tashkent.</li>
<li>Abramson, David M. (2001). Identity counts: the Soviet legacy and the census in Uzbekistan. In Kertzer and Arel (eds), Census and Identity, Cambridge University Press. DOI 10.1017/cbo9780511606045.008.</li>
<li>Ferrando, Olivier (2008). Manipulating the Census: Ethnic Minorities in the Nationalizing States of Central Asia. Nationalities Papers 36(3), 489–520. DOI 10.1080/00905990802080737.</li>
<li>Bedrina, E. B. and Tukhtarova, E. Kh. (2016). Factors Monitoring of Migration Flows from Uzbekistan to Russia. Bulletin of Ural Federal University. Series Economics and Management 15(4), 589–611. DOI 10.15826/vestnik.2016.15.4.30.</li>
<li>Fedorko, V. N. (2020). Трансформация этнического состава населения и территориальной структуры основных национальностей Узбекистана в 1989–2019 годах. Izvestiya Geographical Society of Uzbekistan 58, 73–81.</li>
<li>Saipova, Kamola D. (2025). Национально-государственное строительство и его воздействие на формирование национального состава Узбекской ССР. Istoricheskaya etnologiya [Historical Ethnology] 10(1), 56–66. DOI 10.22378/he.2025-10-1.56-66.</li>
<li>Project research logs: literature review and boundary research register (<code>literature/literature_review.md</code>, <code>reports/boundary_research_register.md</code> and <code>data/metadata/boundary_change_log.csv</code> in the repository), including their verification statuses and stated gaps.</li>
</ul>
</details>
<details class="about-section" id="methodology"><summary><h2>Methodology</h2></summary>
<p>Census observations, administrative estimates, reconstructions and projections are always distinguished and never mixed into one series.</p>
<p><a href="../research/#methodology">Methodology in brief</a> · <a href="../research/#integrity">Data integrity and verification</a></p>
</details>
<details class="about-section" id="comparability"><summary><h2>Correspondence and comparability</h2></summary>
<h3 id="notes-on-use">Notes on use</h3>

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
<p><a href="../research/#correspondence">Classification correspondence</a></p>
<!--ethnicity-note-->
<h3 id="ethnicity-recording">How ethnicity was recorded</h3>
<p>Ethnicity (<em>millat</em>, <em>natsionalnost</em>) is a question separate from citizenship and mother tongue.</p>
<ul>
<li><strong>1926 census:</strong> the question asked for <em>narodnost</em> (people, ethnic origin). The instructions left the answer to the respondent and told enumerators not to change it; where a respondent could not answer, the mother's was preferred (<a href="https://www.demoscope.ru/weekly/2006/0267/arxiv04.php">instructions, in Russian</a>).</li>
<li><strong>1939–1989 censuses:</strong> nationality was recorded on the principle of self-identification (<a href="https://www.demoscope.ru/weekly/2008/0319/tema01.php">Demoscope Weekly overview, in Russian</a>).</li>
<li><strong>2021 administrative estimate:</strong> not a census. We found no statement of how ethnicity was assigned in this dataset.</li>
<li><strong>2026 census:</strong> nationality is based on self-identification (<a href="https://aholi.stat.uz/ru/66-poleznaya-informatsiya/386-voprosy-i-otvety-po-perepisi-naseleniya">National Statistics Committee, in Russian</a>). Under Article 23 of the <a href="https://lex.uz/ru/docs/4766085">Law on the Population Census</a>, forms are filled from respondents' words; adult household members answer for absent people and minors; if a person refuses to answer, the form is completed from records of local self-government or executive bodies.</li>
</ul>
<p>These are the recording rules. They do not show how every answer was taken in practice, and published figures group answers into official categories that changed over time.</p>
<!--/ethnicity-note-->
</details>
<details class="about-section" id="limitations"><summary><h2>Limitations</h2></summary>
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
</details>
<details class="about-section" id="ethics"><summary><h2>Ethics</h2></summary>
<ul class="tight">
<li>Never fabricate data or references; distinguish census
observations from estimates, reconstructions and projections;
preserve original classifications; state uncertainty.</li>
<li>Never interpolate missing ethnicity, infer individual ethnicity
from proxies, infer district counts from regional shares, or create
synthetic ethnic maps.</li>
<li>Only appropriately aggregated statistics, with disclosure
controls and neutral terminology.</li>
<li>Human approval precedes any final academic publication.</li>
</ul>
</details>
<details class="about-section" id="licensing"><summary><h2>Licensing</h2></summary>
{licensing_section()}
</details>
<details class="about-section" id="citation"><summary><h2>Citation</h2></summary>
{citation_section()}
</details>
<details class="about-section" id="revisions"><summary><h2>Revision history</h2></summary>
{revision_register()}
</details>
<details class="about-section" id="contact"><summary><h2>Contact and corrections</h2></summary>
<p>Principal researcher: Sobir Shukurov,
<a href="https://orcid.org/0000-0002-2561-3589">ORCID 0000-0002-2561-3589</a>.
Project repository:
<a href="https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ">github.com/Sobirbe/Ochiq-EthnoAtlas-UZ</a>.
Corrections that cite the original published table are welcome
through the repository.</p>
<p><a href="../research/#corrections">Corrections register</a></p>
</details>
{cite_block('About EthnoAtlas UZ')}"""
    return write("about/index.html",
                 page(1, "about/", "About",
                      "About EthnoAtlas UZ: independent research, "
                      "principal researcher Sobir Shukurov, scope, "
                      "ethics, licences and limitations.", body,
                      extra_js="research.js"))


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
        fh.write("# Names: district_or_city is the source label "
                 "verbatim; name_display_en/uz/ru are clean display "
                 "names (type prefix and centre/former-name notes "
                 "split into their own fields, district adjective "
                 "stem transliterated, attested modern forms only "
                 "where unambiguous); name_display_uncertain=true "
                 "flags a stem that is not the place name itself. "
                 "No display name asserts equivalence with a "
                 "modern district.\n")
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
                    "name_display_en", "name_display_uz",
                    "name_display_ru", "name_source_ru",
                    "name_centre_source_ru", "name_former_source_ru",
                    "name_display_basis", "name_display_uncertain",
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
                        u["name_translit"], u["name_display_en"],
                        u["name_display_uz"], u["name_display_ru"],
                        u["name_source_ru"],
                        u["name_centre_source_ru"] or "",
                        u["name_former_source_ru"] or "",
                        u["name_display_basis"],
                        str(u["name_display_uncertain"]).lower(),
                        u["level"],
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
source_registry.csv : one row per published dataset with version
    (0.7.0), provenance, licence, denominator and validation
    status. manifest.csv : every download file with byte size and
    SHA-256 checksum; verify a download with sha256sum and compare
    (docs/data_integrity.md in the repository).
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
                     round(nat[0], 6), round(nat[0], 6),
                     round(nat[1], 6),
                     round(nat[2], 6), round(nat[3], 6),
                     round(nat[4], 6), round(nat[5], 6),
                     round(nat[6], 6), ds["reference_date"]])
        for r in REGIONS:
            idx = _region_indices(ds, r)
            rows.append([key, r, idx[7], round(idx[0], 6),
                         round(idx[0], 6), round(idx[1], 6), round(idx[2], 6),
                         round(idx[3], 6), round(idx[4], 6),
                         round(idx[5], 6), round(idx[6], 6),
                         ds["reference_date"]])
        out.append(_write_csv(
            f"charts/analysis-diversity-{key}.csv",
            ATTR[key] + "# F=Simpson diversity=1-sum(s_i^2) (identity, "
            "not independent); H=-sum(s_i ln s_i); "
            "effective=exp(H); HHI=sum(s_i^2)=1-F; CRn=sum of n "
            "largest shares; k=published categories. 2026 k=8 "
            "is a truncation lower bound; never compare across k.\n",
            ["dataset", "geography", "categories_k",
             "fractionalization_F", "simpson_diversity_equals_F",
             "shannon_H",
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
                     round(idx[0], 6), round(idx[1], 6),
                     round(idx[2], 6),
                     round(idx[3], 6), denom])
    out.append(_write_csv(
        "charts/analysis-historical-indices.csv",
        ATTR["hist"] + ATTR["egov2021"] + ATTR["nsc2026"] +
        "# F/H/effective/HHI on as-published categories (k "
        "stated). Values across rows are not comparable; 2026 "
        "k=8 is a truncation lower bound; never compare 2021 "
        "with 2026 diversity directly. Nothing interpolated.\n",
        ["year", "kind", "dataset", "categories_k",
         "fractionalization_F", "simpson_diversity_equals_F",
         "shannon_H",
         "effective_number_groups", "hhi", "denominator"], rows))
    # analysis (3.0 P7): similarity pairs, region-vs-national
    # similarity/JSD, 1989-2026 percentage-point changes
    rows = [["nsc2026", a, b, round(sim, 6), round(jsd, 6),
             len(NSC["national"]), NSC["reference_date"]]
            for sim, jsd, a, b in sorted(_pair_rows(NSC),
                                         reverse=True)]
    out.append(_write_csv(
        "charts/analysis-similarity-2026.csv",
        ATTR["nsc2026"] + "# Similarity = 1 - 0.5*sum(|p_i-q_i|) "
        "and Jensen-Shannon divergence in nats (0..ln2) over the "
        "eight published categories, residual included as one "
        "category; each region's own population is its "
        "denominator. Similarity is an upper bound and JSD a "
        "lower bound under truncation (k=8).\n",
        ["dataset", "territorial_unit_a", "territorial_unit_b",
         "composition_similarity", "jensen_shannon_divergence",
         "categories_k", "reference_date"], rows))
    _nat = _shares(NSC)
    rows = []
    for r in REGIONS:
        _comp = _shares(NSC, r)
        rows.append(["nsc2026", r,
                     round(_similarity(_comp, _nat), 6),
                     round(_jsd(_comp, _nat), 6),
                     round(100 * (max(_comp.values())
                                  - max(_nat.values())), 6),
                     NSC["reference_date"]])
    out.append(_write_csv(
        "charts/analysis-similarity-national-2026.csv",
        ATTR["nsc2026"] + "# Region against national composition, "
        "eight published categories. Largest-share difference in "
        "percentage points (pp).\n",
        ["dataset", "territorial_unit", "composition_similarity",
         "jensen_shannon_divergence",
         "largest_share_minus_national_pp", "reference_date"],
        rows))
    out.append(_write_csv(
        "charts/analysis-pp-change-1989-2026.csv",
        ATTR["hist"] + ATTR["nsc2026"] +
        "# Change in percentage points (pp) = 2026 share - 1989 "
        "share, groups named in both censuses, each share on its "
        "own census denominator. Territory/classification breaks "
        "sit inside the difference. No 2021-2026 pp change: "
        "estimate and census are not comparable as change.\n",
        ["group_id", "group_label", "share_1989_pct",
         "share_2026_pct", "change_pp"],
        [[gid, LABEL[gid], round(s89, 6), round(s26, 6),
          round(change, 6)] for gid, s89, s26, change in _pp_rows()]))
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
    "Kashkadarya Region": ["Kashkadarya", "Qashqadaryo", "Qaşqadaryo", "Кашкадарья", "Қашқадарё"],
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
    # Indicators: plain-language titles (3.0); former M-codes stay
    # only as hidden search aliases, never as displayed labels.
    indicators = [
        ("Population share", "",
         ["M01", "share", "ulush", "uluş", "доля"]),
        ("Population count", "",
         ["M02", "count", "son", "численность",
          "proportional circles"]),
        ("Largest ethnic group", "", ["M03", "largest"]),
        ("Second-largest ethnic group", "",
         ["M04", "second largest"]),
        ("Ethnic diversity", "analysis/#diversity",
         ["M05", "fractionalization", "fractionalisation", "F",
          "fraksionallashuv", "fraksionallaşuv",
          "фракционализация"]),
        ("Diversity index — Shannon", "analysis/#diversity",
         ["M06", "Shannon", "H", "entropy", "Шеннон"]),
        ("Effective number of groups", "analysis/#diversity",
         ["M07", "effective number", "effektiv"]),
        ("Relative concentration", "analysis/#concentration",
         ["M08", "LQ", "location quotient", "joylashuv",
          "коэффициент локализации"]),
        ("Dissimilarity D", "analysis/#concentration",
         ["dissimilarity", "D", "nomutanosiblik",
          "индекс несходства"]),
        ("Concentration CR1 CR3 CR5", "analysis/#concentration",
         ["CR1", "CR3", "CR5", "concentration", "konsentratsiya"]),
        ("Simpson diversity (= F)", "analysis/#diversity",
         ["Simpson", "simpson", "Симпсон"]),
        ("Composition similarity", "analysis/#similarity",
         ["similarity", "o'xshashlik", "öxşaşlik", "сходство",
          "uqsaslıq"]),
        ("Jensen–Shannon divergence", "analysis/#similarity",
         ["Jensen", "Shannon divergence", "JSD", "Йенсен"]),
        ("Percentage-point change", "analysis/#historical",
         ["percentage points", "pp", "foiz punkti",
          "процентный пункт"]),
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
                "t": {"en": f"{u['name_display_en']} "
                            f"({o['label_en']}, 1939)",
                      "uz": f"{u['name_display_uz']} (1939)",
                      "uz-cyrl": uz_cyrl(
                          f"{u['name_display_uz']} (1939)"),
                      "ru": f"{u['name_display_ru']} "
                            f"({o['label_ru']}, 1939)",
                      "kaa": f"{u['name_display_kaa']} (1939)"},
                "a": sorted(set(filter(None, [
                    u["name_source_ru"], u["name_translit"],
                    u["name_display_en"], u["name_display_uz"],
                    u["name_display_ru"], u["name_display_kaa"],
                    u.get("name_centre_source_ru"),
                    u.get("name_former_source_ru"),
                    o["label_ru"], o["label_en"]])))})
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
    written.append(download_manifest())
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
    # Citation text is translated with the original dictionary keys first.
    for prefix in ("", *[lang + "/" for lang in build_i18n.LANGS]):
        about_page = ROOT / prefix / "about/index.html"
        about_page.write_text(publish_links(about_page.read_text(encoding="utf-8")),
                              encoding="utf-8")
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
        "</p></div></main></body></html>\n".replace("/Ochiq-EthnoAtlas-UZ/", SITE_PATH), encoding="utf-8")
    written += ["sitemap.xml", "robots.txt", "404.html"]
    print(f"Built {len(pages)} EN pages, {len(written)} files:")
    for rel in written:
        print(" ", rel)


if __name__ == "__main__":
    main()
