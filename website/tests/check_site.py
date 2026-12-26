#!/usr/bin/env python3
"""Automated checks for the EthnoAtlas UZ static site (stdlib only).

Checks: internal link/asset resolution, HTML sanity (doctype, lang,
title, exactly one h1, skip link, semantic landmarks), accessibility
basics (svg role=img + aria-label, img alt, table captions, th scope,
labelled inputs), source/denominator/reference-date labelling on pages
with charts or data tables, independence notice on every page, no
placeholder text, locale stub discipline (unreviewed stubs marked,
Karakalpak blank), and data integrity of the published aggregates
(2026 shares sum to ~100 nationally and per region; denominators
match the documented census totals; missing groups are absent, never
zero-filled).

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
        self.title, self._in_title = "", False
        self.svgs, self.imgs, self.tables = [], [], 0
        self.captions, self.th_without_scope = 0, 0
        self.inputs, self.labels_for = [], set()
        self.text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if tag == "title":
            self._in_title = True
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

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        self.text.append(data)
        if self._in_title:
            self.title += data


def resolve(page_path, href):
    parsed = urlparse(href)
    if parsed.scheme or href.startswith(("#", "mailto:")):
        return None  # external / fragment: not checked offline
    target = (page_path.parent / unquote(parsed.path)).resolve()
    if parsed.path.endswith("/") or parsed.path in ("", ".", "./"):
        target = target / "index.html"
    return target


def main():
    pages = sorted(ROOT.rglob("*.html"))
    check(len(pages) >= 30, f"expected >=30 pages, found {len(pages)}")
    for path in pages:
        rel = path.relative_to(ROOT)
        raw = path.read_text(encoding="utf-8")
        page = Page()
        page.feed(raw)
        text = " ".join(page.text)
        check(raw.lstrip().lower().startswith("<!doctype html>"),
              f"{rel}: missing doctype")
        check('<html lang="en">' in raw, f"{rel}: missing lang=en")
        check(bool(page.title.strip()), f"{rel}: empty <title>")
        check(page.h1 == 1, f"{rel}: {page.h1} h1 elements")
        for landmark in ("header", "nav", "main", "footer"):
            check(landmark in page.tags, f"{rel}: no <{landmark}>")
        check('class="skip"' in raw and 'href="#main"' in raw,
              f"{rel}: no skip link")
        check("Independent research project" in text
              and "Sobir Shukurov" in text
              and "does not imply institutional endorsement" in text,
              f"{rel}: independence notice missing/incomplete")
        check(not re.search(r"lorem ipsum|\bTODO\b|\bFIXME\b", raw),
              f"{rel}: placeholder text present")
        for svg in page.svgs:
            check(svg.get("role") == "img"
                  and bool(svg.get("aria-label", "").strip()),
                  f"{rel}: svg without role=img/aria-label")
        for img in page.imgs:
            check("alt" in img, f"{rel}: img without alt")
        check(page.captions == page.tables,
              f"{rel}: {page.tables} tables, {page.captions} captions")
        check(page.th_without_scope == 0,
              f"{rel}: th without scope")
        for inp in page.inputs:
            check(inp.get("id") in page.labels_for,
                  f"{rel}: input #{inp.get('id')} without label")
        if page.svgs or page.tables:
            for needle in ("Source", "Denominator", "Reference date"):
                check(needle.lower() in text.lower(),
                      f"{rel}: data page lacks '{needle}' labelling")
        for href in page.links:
            target = resolve(path, href)
            if target is not None:
                check(target.exists(),
                      f"{rel}: broken internal link {href!r}")

    # required routes
    for route in ("index.html", "atlas/index.html",
                  "communities/index.html", "regions/index.html",
                  "trends/index.html", "languages/index.html",
                  "research/index.html", "about/index.html"):
        check((ROOT / route).exists(), f"missing route {route}")
    atlas = (ROOT / "atlas/index.html").read_text(encoding="utf-8")
    check("No map is published yet" in " ".join(atlas.split()),
          "atlas: coverage notice missing")
    languages = (ROOT / "languages/index.html").read_text(encoding="utf-8")
    check("No language data are published here yet" in " ".join(languages.split()),
          "languages: coverage notice missing")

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

    # data integrity
    data = json.loads((ROOT / "data" / "published_aggregates.json")
                      .read_text(encoding="utf-8"))
    nat26 = data["national"]["2026"]
    check(abs(sum(nat26.values()) - 100) < 0.05,
          f"2026 national shares sum {sum(nat26.values()):.3f}")
    check(len(data["regional_2026"]) == 14, "expected 14 regions")
    for geo, vals in data["regional_2026"].items():
        check(len(vals) == 8 and abs(sum(vals.values()) - 100) < 0.05,
              f"{geo}: regional shares do not sum to ~100")
    for year, denom in (("1926", 5272801), ("1939", 6271269),
                        ("2026", 39047321)):
        check(data["sources"][year]["denominator"] == denom,
              f"{year}: denominator mismatch")
    # missing != zero: truncated groups absent from 2026, not 0.0
    for gid in ("eth_tatar", "eth_korean"):
        check(gid not in nat26, f"{gid} must be absent (not zero) in 2026")
    check(all(v > 0 for vals in data["national"].values()
              for v in vals.values()),
          "a published share is zero/negative — check zero-filling")

    # download bundle matches the JSON aggregates
    rows = list(csv.DictReader(
        (ROOT / "downloads" / "published_aggregates.csv")
        .open(encoding="utf-8")))
    expected = (sum(len(v) for v in data["national"].values()) + 1
                + sum(len(v) for v in data["regional_2026"].values()))
    check(len(rows) == expected,
          f"download rows {len(rows)}, expected {expected}")
    check(all(r["source"] and r["denominator"] and r["reference_date"]
              for r in rows),
          "download row without source/denominator/reference date")

    print(f"{CHECKS} checks, {len(pages)} pages, "
          f"{len(FAILURES)} failures")
    for failure in FAILURES:
        print("FAIL:", failure)
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
