#!/usr/bin/env python3
"""Automated checks for the EthnoAtlas UZ static site (stdlib only).

Checks: internal link/asset resolution (including fragment targets),
HTML sanity (doctype, lang, unique titles, exactly one h1, heading
order with no skipped levels, duplicate ids, landmarks, skip link to
a focusable main), accessibility basics (svg role=img + aria-label +
focusable=false, img alt, table captions, th scope, labelled inputs,
keyboard-focusable scroll regions, visible-focus/reduced-motion/
forced-colors CSS, WCAG AA contrast of the declared text colour
pairs in both schemes, chart bars >=3:1 on the chart panel),
attribution/licence/source-link labelling on every data view
(CC BY 4.0 + www.stat.uz for the 2026 census final results;
CC BY-SA 4.0 + data.egov.uz + share-alike for the 2021 administrative
estimate), estimate-vs-census labelling, absence of held historical
(1926-1989) figures and of superseded preliminary wording from all
public files, independence notice, locale stub discipline, and data
integrity of the published aggregates (exact count sums, shares,
missing groups absent rather than zero-filled, download bundle
matches the JSON and carries licence columns on every row).

Run:  python3 website/tests/check_site.py   (exit 1 on any failure)
"""
import csv
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
FAILURES, CHECKS = [], 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILURES.append(msg)


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags, self.links, self.h1 = [], [], 0
        self.headings, self.ids = [], []
        self.title, self._in_title = "", False
        self.svgs, self.imgs, self.tables = [], [], 0
        self.captions, self.th_without_scope = 0, 0
        self.inputs, self.labels_for = [], set()
        self.scroll_regions = []
        self.main_attrs = {}
        self.text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "title":
            self._in_title = True
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
            if tag == "h1":
                self.h1 += 1
        if tag in ("a", "link") and a.get("href"):
            self.links.append(a["href"])
        if tag in ("script", "img") and a.get("src"):
            self.links.append(a["src"])
        if tag == "svg":
            self.svgs.append(a)
        if tag == "img":
            self.imgs.append(a)
        if tag == "table":
            self.tables += 1
        if tag == "caption":
            self.captions += 1
        if tag == "th" and "scope" not in a:
            self.th_without_scope += 1
        if tag == "input":
            self.inputs.append(a)
        if tag == "label" and a.get("for"):
            self.labels_for.add(a["for"])
        if "table-scroll" in a.get("class", "") or \
                "chart-scroll" in a.get("class", ""):
            self.scroll_regions.append(a)
        if tag == "main":
            self.main_attrs = a

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        self.text.append(data)
        if self._in_title:
            self.title += data


def resolve(page_path, href):
    parsed = urlparse(href)
    if parsed.scheme or href.startswith("mailto:"):
        return None, parsed.fragment
    if not parsed.path:
        return page_path, parsed.fragment
    target = (page_path.parent / unquote(parsed.path)).resolve()
    if parsed.path.endswith("/") or parsed.path in (".", "./"):
        target = target / "index.html"
    return target, parsed.fragment


def luminance(hex_colour):
    rgb = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
           for c in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def main():
    pages = sorted(ROOT.rglob("*.html"))
    data = json.loads((ROOT / "data" / "published_aggregates.json")
                      .read_text(encoding="utf-8"))
    check(data.get("schema_version") == 2, "data schema_version != 2")
    check(len(data["groups"]) == 22, "expected 22 published groups")
    check(len(data["regions"]) == 14, "expected 14 regions")
    expected_pages = 44  # home, atlas, comm. index+22, reg. index+14,
    # trends, languages, research, about
    check(len(pages) == expected_pages,
          f"expected {expected_pages} pages, found {len(pages)}")

    parsed_pages, titles = {}, {}
    for path in pages:
        rel = path.relative_to(ROOT)
        raw = path.read_text(encoding="utf-8")
        page = Page()
        page.feed(raw)
        parsed_pages[path.resolve()] = page
        titles.setdefault(page.title.strip(), []).append(str(rel))
        text = " ".join(" ".join(page.text).split())
        check(raw.lstrip().lower().startswith("<!doctype html>"),
              f"{rel}: missing doctype")
        check('<html lang="en">' in raw, f"{rel}: missing lang=en")
        check(bool(page.title.strip()), f"{rel}: empty <title>")
        check(page.h1 == 1, f"{rel}: {page.h1} h1 elements")
        # heading order: first heading is h1, never skip a level down
        check(page.headings and page.headings[0] == 1,
              f"{rel}: first heading is not h1")
        for prev, cur in zip(page.headings, page.headings[1:]):
            check(cur <= prev + 1,
                  f"{rel}: heading level skips h{prev} -> h{cur}")
        check(len(page.ids) == len(set(page.ids)),
              f"{rel}: duplicate id attributes {page.ids}")
        for landmark in ("header", "nav", "main", "footer"):
            check(landmark in page.tags, f"{rel}: no <{landmark}>")
        check('class="skip"' in raw and 'href="#main"' in raw,
              f"{rel}: no skip link")
        check(page.main_attrs.get("id") == "main"
              and page.main_attrs.get("tabindex") == "-1",
              f"{rel}: skip-link target main#main tabindex=-1 missing")
        check("Independent research project" in text
              and "Sobir Shukurov" in text
              and "does not imply institutional endorsement" in text,
              f"{rel}: independence notice missing/incomplete")
        check(not re.search(r"lorem ipsum|\bTODO\b|\bFIXME\b", raw),
              f"{rel}: placeholder text present")
        for svg in page.svgs:
            check(svg.get("role") == "img"
                  and bool(svg.get("aria-label", "").strip())
                  and svg.get("focusable") == "false",
                  f"{rel}: svg without role=img/aria-label/focusable")
        for img in page.imgs:
            check("alt" in img, f"{rel}: img without alt")
        check(page.captions == page.tables,
              f"{rel}: {page.tables} tables, {page.captions} captions")
        check(page.th_without_scope == 0,
              f"{rel}: th without scope")
        for inp in page.inputs:
            check(inp.get("id") in page.labels_for,
                  f"{rel}: input #{inp.get('id')} without label")
        for region in page.scroll_regions:
            check(region.get("tabindex") == "0"
                  and region.get("role") == "region"
                  and bool(region.get("aria-label", "").strip()),
                  f"{rel}: scroll region not keyboard-focusable/labelled")
        # attribution + licence + source link on every data view
        if page.svgs or page.tables:
            for needle in ("Source", "Denominator", "Reference date",
                           "Licence"):
                check(needle in text,
                      f"{rel}: data page lacks '{needle}' labelling")
        if "2026 census" in text:
            check("CC BY 4.0" in text
                  and "https://www.stat.uz/" in raw
                  and "www.stat.uz" in text,
                  f"{rel}: 2026 census view lacks CC BY 4.0 / "
                  "www.stat.uz attribution")
            check("final" in text.lower(),
                  f"{rel}: 2026 census not labelled final results")
        if "2021 administrative estimate" in text:
            check("CC BY-SA 4.0" in text
                  and "https://data.egov.uz/" in raw
                  and "data.egov.uz" in text
                  and "share-alike" in text.lower(),
                  f"{rel}: 2021 estimate view lacks CC BY-SA 4.0 / "
                  "data.egov.uz / share-alike notice")
            check("not a census" in text.lower(),
                  f"{rel}: 2021 estimate not labelled 'not a census'")
    for title, owners in titles.items():
        check(len(owners) == 1, f"duplicate <title> {title!r}: {owners}")

    # internal links + fragment targets
    for path in pages:
        rel = path.relative_to(ROOT)
        for href in parsed_pages[path.resolve()].links:
            target, fragment = resolve(path, href)
            if target is None:
                continue
            check(target.exists(),
                  f"{rel}: broken internal link {href!r}")
            if fragment and target.exists() \
                    and target.suffix == ".html":
                target_page = parsed_pages.get(target.resolve())
                if target_page is None:
                    target_page = Page()
                    target_page.feed(target.read_text(encoding="utf-8"))
                    parsed_pages[target.resolve()] = target_page
                check(fragment in target_page.ids,
                      f"{rel}: link {href!r} fragment not on target")

    # required routes + coverage notices
    for route in ("index.html", "atlas/index.html",
                  "communities/index.html", "regions/index.html",
                  "trends/index.html", "languages/index.html",
                  "research/index.html", "about/index.html"):
        check((ROOT / route).exists(), f"missing route {route}")
    for g in data["groups"]:
        route = f"communities/{g['id'].replace('eth_', '')}/index.html"
        check((ROOT / route).exists(), f"missing community {route}")
    for region in data["regions"]:
        slug = re.sub(r"[^a-z0-9]+", "-", region.lower()).strip("-")
        check((ROOT / f"regions/{slug}/index.html").exists(),
              f"missing region profile {region}")
    atlas = " ".join((ROOT / "atlas/index.html")
                     .read_text(encoding="utf-8").split())
    check("No map is published yet" in atlas,
          "atlas: no-map coverage notice missing")
    check("District data pending release and review" in atlas,
          "atlas: district coverage notice missing")
    trends = " ".join((ROOT / "trends/index.html")
                      .read_text(encoding="utf-8").split())
    check("Historical series held pending source permission" in trends,
          "trends: historical coverage notice missing")
    check("2021 administrative estimate" in trends
          and "2026 census (final" in trends,
          "trends: estimate/census labels missing")
    home = " ".join((ROOT / "index.html").read_text(encoding="utf-8")
                    .split())
    check("39,047,321" in home and "final results" in home,
          "home: 2026 census final headline missing")

    # held historical figures + superseded wording absent from every
    # public file (pages, data, downloads). Denominators of the held
    # 1926/1939 tables and the old published-label line are the
    # sentinels; years alone may appear in coverage notices.
    public_files = (pages
                    + [ROOT / "data" / "published_aggregates.json",
                       ROOT / "downloads" / "published_aggregates.csv",
                       ROOT / "downloads" / "README.txt"])
    forbidden = ["5,272,801", "5272801", "6,271,269", "6271269",
                 "Казаки", "kazaki", "preliminary"]
    for path in public_files:
        raw = path.read_text(encoding="utf-8")
        for needle in forbidden:
            check(needle.lower() not in raw.lower(),
                  f"{path.relative_to(ROOT)}: held/superseded content "
                  f"{needle!r} present in public file")

    # locales: stubs marked unreviewed, Karakalpak blank, same key set
    locales = {}
    for name in ("en", "uz-Latn", "uz-Cyrl", "ru", "kaa"):
        locales[name] = json.loads(
            (ROOT / "locales" / f"{name}.json").read_text(encoding="utf-8"))
    en_keys = set(locales["en"]) - {"_meta"}
    for name, loc in locales.items():
        check(set(loc) - {"_meta"} == en_keys,
              f"locale {name}: key set differs from en")
    for name in ("uz-Latn", "uz-Cyrl", "ru"):
        check(locales[name]["_meta"]["status"] == "unreviewed_stub",
              f"locale {name}: not marked unreviewed_stub")
    check(all(v == "" for k, v in locales["kaa"].items() if k != "_meta"),
          "locale kaa: Karakalpak strings must stay blank until verified")
    check(all(locales["en"][k] for k in en_keys),
          "locale en: empty source string")

    # CSS accessibility: focus, motion, forced colours, contrast
    css = (ROOT / "assets" / "css" / "site.css").read_text(encoding="utf-8")
    for needle in (":focus-visible", "prefers-reduced-motion",
                   "forced-colors", ".skip:focus",
                   ".chart-scroll:focus-visible",
                   ".table-scroll:focus-visible"):
        check(needle in css, f"site.css: missing {needle}")
    light = {"text": "#1a2027", "muted": "#46536a", "accent": "#08306b",
             "accent2": "#2171b5", "focus": "#b45309",
             "bg": "#fbfaf7", "surface": "#ffffff",
             "notice-bg": "#eef4fb", "warn-bg": "#fdf3e3"}
    dark = {"text": "#eef2f7", "muted": "#b8c4d4", "accent": "#9ecae1",
            "accent2": "#6baed6", "focus": "#fbbf24",
            "bg": "#10151d", "surface": "#171f2b",
            "notice-bg": "#16283f", "warn-bg": "#2b2113"}
    for scheme_name, scheme in (("light", light), ("dark", dark)):
        for fg in ("text", "muted", "accent", "accent2"):
            for bg in ("bg", "surface", "notice-bg", "warn-bg"):
                ratio = contrast(scheme[fg], scheme[bg])
                check(ratio >= 4.5,
                      f"contrast {scheme_name} {fg} on {bg}: "
                      f"{ratio:.2f} < 4.5 (WCAG AA text)")
        for bg in ("bg", "surface"):
            ratio = contrast(scheme["focus"], scheme[bg])
            check(ratio >= 3.0,
                  f"contrast {scheme_name} focus on {bg}: "
                  f"{ratio:.2f} < 3.0 (non-text)")
        # declared CSS variables still match the audited palette
        for var, value in scheme.items():
            check(value in css,
                  f"site.css: audited {scheme_name} --{var} {value} "
                  "not found (palette changed; re-audit)")
    # chart panel is fixed light; bars and chart text on it
    check("figure.chart{background:#ffffff" in css.replace(" ", ""),
          "site.css: chart panel not fixed light")
    for bar in ("#08306b", "#08519c", "#2171b5", "#4292c6"):
        check(contrast(bar, "#ffffff") >= 3.0,
              f"chart bar {bar} on white below 3:1")

    # data integrity: exact sums, shares, missing != zero
    egov, nsc = data["datasets"]["egov2021"], data["datasets"]["nsc2026"]
    check(egov["kind"] == "administrative estimate"
          and egov["licence"] == "CC BY-SA 4.0"
          and egov["source_url"] == "https://data.egov.uz/",
          "egov2021 metadata (kind/licence/source) wrong")
    check(nsc["kind"] == "census" and nsc["licence"] == "CC BY 4.0"
          and nsc["source_url"] == "https://www.stat.uz/",
          "nsc2026 metadata (kind/licence/source) wrong")
    check(egov["denominator"] == 34558891, "egov2021 total mismatch")
    check(nsc["denominator"] == 39047321, "nsc2026 total mismatch")
    for name, ds, n_groups in (("egov2021", egov, 22),
                               ("nsc2026", nsc, 8)):
        check(len(ds["national"]) == n_groups,
              f"{name}: {len(ds['national'])} national groups")
        check(sum(v["count"] for v in ds["national"].values())
              == ds["denominator"], f"{name}: national counts != total")
        check(abs(sum(v["share_pct"] for v in ds["national"].values())
                  - 100) < 1e-6, f"{name}: national shares != 100")
        check(set(ds["regional"]) == set(data["regions"]),
              f"{name}: regional set mismatch")
        for region, reg in ds["regional"].items():
            check(len(reg["groups"]) == n_groups,
                  f"{name} {region}: group count")
            check(sum(v["count"] for v in reg["groups"].values())
                  == reg["denominator"],
                  f"{name} {region}: counts != denominator")
        for gid, v in ds["national"].items():
            regional_sum = sum(ds["regional"][r]["groups"][gid]["count"]
                               for r in data["regions"])
            check(regional_sum == v["count"],
                  f"{name} {gid}: regions do not sum to national")
            check(abs(v["share_pct"]
                      - 100 * v["count"] / ds["denominator"]) < 1e-9,
                  f"{name} {gid}: share inconsistent with count")
    # groups named in 2021 but truncated in 2026 are absent, never 0
    for gid in ("eth_tatar", "eth_korean", "eth_ukrainian"):
        check(gid in egov["national"] and gid not in nsc["national"],
              f"{gid} must be present in 2021, absent (not zero) in 2026")
    for gid, v in nsc["sex_national"].items():
        check(v["men"] + v["women"] == v["total"]
              == nsc["national"][gid]["count"],
              f"nsc2026 sex table mismatch for {gid}")
    for gid, v in nsc["urban_rural_national"].items():
        check(v["urban"] + v["rural"] == v["total"]
              == nsc["national"][gid]["count"],
              f"nsc2026 urban/rural mismatch for {gid}")
    check("eth_other" not in nsc["mother_tongue_own_national"],
          "mother-tongue own-language must exclude the residual")
    for gid, v in nsc["mother_tongue_own_national"].items():
        check(0 <= v["mother_tongue_own_language"] <= v["total"]
              == nsc["national"][gid]["count"],
              f"nsc2026 mother tongue mismatch for {gid}")

    # download bundle matches the JSON, licence on every row
    rows = list(csv.DictReader(
        (ROOT / "downloads" / "published_aggregates.csv")
        .open(encoding="utf-8")))
    expected = (22 + 22 * 14) + (8 + 8 * 14) + 8 * 2 + 8 * 2 + 7
    check(len(rows) == expected,
          f"download rows {len(rows)}, expected {expected}")
    for row in rows:
        check(all(row[k] for k in ("dataset", "dataset_kind",
                                   "geography", "group_id", "measure",
                                   "count", "denominator",
                                   "reference_date", "source",
                                   "source_url", "licence",
                                   "licence_url", "licence_note")),
              f"download row missing attribution/licence: {row}")
        if row["dataset"] == "egov2021":
            check(row["licence"] == "CC BY-SA 4.0"
                  and row["source_url"] == "https://data.egov.uz/"
                  and "share-alike" in row["licence_note"].lower()
                  and row["dataset_kind"] == "administrative estimate",
                  f"egov download row licence/kind wrong: {row}")
        else:
            check(row["licence"] == "CC BY 4.0"
                  and row["source_url"] == "https://www.stat.uz/"
                  and row["dataset_kind"] == "census",
                  f"nsc download row licence/kind wrong: {row}")
    readme = (ROOT / "downloads" / "README.txt").read_text(encoding="utf-8")
    for needle in ("CC BY 4.0", "www.stat.uz", "CC BY-SA 4.0",
                   "data.egov.uz", "SHARE-ALIKE", "not a census",
                   "held pending source permission"):
        check(needle in readme, f"downloads README lacks {needle!r}")

    print(f"{CHECKS} checks, {len(pages)} pages, "
          f"{len(FAILURES)} failures")
    for failure in FAILURES:
        print("FAIL:", failure)
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
