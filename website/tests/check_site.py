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
short dataset labelling on data views (dataset type, denominator,
reference date) with full source/licence/attribution references
collected once in About (#sources), linked from every page footer
(Sobir instruction 2026-12-26: no repeated citation blocks), and
no licence paragraphs on data pages, estimate-vs-census labelling, historical national
(1926-1989) values against the extracted historical data (and the
local processed dataset when present), Demoscope Weekly attribution
and open-licence wording (editor's confirmation 2026-12-28; no
superseded pending-permission wording), absence of held district data
and of superseded preliminary wording from all public files,
independence notice, locale stub discipline, and data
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
sys.path.insert(0, str(ROOT / "scripts"))
from site_config import SITE_URL
FAILURES, CHECKS = [], 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILURES.append(msg)


def share1(v):
    """Displayed percentage at one decimal (owner instruction
    2026-12-28): nonzero below 0.05 reads <0.1, 0.0 is true zero."""
    if v == 0:
        return "0.0"
    if 0 < v < 0.05:
        return "<0.1"
    return f"{v:.1f}"


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags, self.links, self.h1 = [], [], 0
        self.headings, self.ids = [], []
        self.heading_texts, self._heading = [], None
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
            self._heading = []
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
        if re.fullmatch(r"h[1-6]", tag) and self._heading is not None:
            self.heading_texts.append(
                " ".join(" ".join(self._heading).split()))
            self._heading = None

    def handle_data(self, data):
        self.text.append(data)
        if self._heading is not None:
            self._heading.append(data)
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
    pages = sorted(p for p in ROOT.rglob("*.html") if p.name != "404.html")
    data = json.loads((ROOT / "data" / "published_aggregates.json")
                      .read_text(encoding="utf-8"))
    check(data.get("schema_version") == 2, "data schema_version != 2")
    check(len(data["groups"]) == 22, "expected 22 published groups")
    check(len(data["regions"]) == 14, "expected 14 regions")
    expected_pages = 240  # 48 EN pages x 5 languages (EN root +
    # uz/ + uz-cyrl/ + ru/ + kaa/ mirrors; Cyrillic added
    # 2026-12-28 on the owner's instruction)
    check(len(pages) == expected_pages,
          f"expected {expected_pages} pages, found {len(pages)}")

    parsed_pages, titles = {}, {}
    LANG_NEEDLES = {
        "en": dict(lang='<html lang="en">',
                   indep=("Independent research project",
                          "does not imply institutional endorsement"),
                   labels=("Denominator",),
                   footer="Sources & licences — About",
                   cite="How to cite",
                   census="2026 census", final="final",
                   estimate="2021 administrative estimate",
                   sharealike="share-alike", notcensus="not a census", notes="Notes on use",
                   datasetnote="switching dataset is not a trend"),
        "uz": dict(lang='<html lang="uz-Latn">',
                   indep=("Mustaqil tadqiqot loyihasi",
                          "institutsional"),
                   labels=("Maxraj",),
                   footer="Manbalar va litsenziyalar — Loyiha haqida",
                   cite="Qanday iqtibos keltiriş",
                   census="2026-yilgi aholi röyxati", final="yakuniy",
                   estimate="maʼmuriy baho", sharealike="CC BY-SA 4.0",
                   notcensus="emas", notes="Foydalaniş böyiça izohlar",
                   datasetnote="maʼlumotlar töplamini almaştiriş tendensiya emas"),
        "uz-cyrl": dict(lang='<html lang="uz-Cyrl">',
                   indep=("Мустақил тадқиқот лойиҳаси",
                          "институционал"),
                   labels=("Махраж",),
                   footer="Манбалар ва лицензиялар — Лойиҳа ҳақида",
                   cite="Қандай иқтибос келтириш",
                   census="2026-йилги аҳоли рўйхати", final="якуний",
                   estimate="маъмурий баҳо", sharealike="CC BY-SA 4.0",
                   notcensus="эмас", notes="Фойдаланиш бўйича изоҳлар",
                   datasetnote="маълумотлар тўпламини алмаштириш тенденция эмас"),
        "ru": dict(lang='<html lang="ru">',
                   indep=("Независимый исследовательский проект",
                          "институциональной поддержки"),
                   labels=("Знаменатель",),
                   footer="Источники и лицензии — О проекте",
                   cite="Как цитировать",
                   census="переписи 2026", final="окончательн",
                   estimate="административная оценка", sharealike="CC BY-SA 4.0",
                   notcensus="не перепис", notes="Примечания по использованию",
                   datasetnote="переключение набора данных — не тенденция"),
        "kaa": dict(lang='<html lang="kaa">',
                    indep=("Ǵárezsiz izertlew joybarı",
                           "institucional"),
                    labels=("Bóliwshi",),
                   footer="Derekler hám licenziyalar — Joybar haqqında",
                   cite="Qalay silteme beriw kerek",
                    census="2026-jılǵı xalıq sanaw", final="juwmaqlawshı",
                    estimate="administrativ bahalaw", sharealike="CC BY-SA 4.0",
                    notcensus="emes", notes="Paydalanıw boyınsha eskertpeler",
                    datasetnote="maǵlıwmatlar toplamın almastırıw tendenciya emes"),
    }
    for path in pages:
        rel = path.relative_to(ROOT)
        lang = rel.parts[0] if rel.parts[0] in ("uz", "uz-cyrl",
                                                 "ru", "kaa") \
            else "en"
        N = LANG_NEEDLES[lang]
        raw = path.read_text(encoding="utf-8")
        page = Page()
        page.feed(raw)
        parsed_pages[path.resolve()] = page
        titles.setdefault((lang, page.title.strip()), []).append(str(rel))
        text = " ".join(" ".join(page.text).split())
        check(raw.lstrip().lower().startswith("<!doctype html>"),
              f"{rel}: missing doctype")
        check(N["lang"] in raw or N["lang"].replace(
                  '">', '" data-root-home="1">') in raw,
              f"{rel}: missing {N['lang']}")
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
        check(N["indep"][0] in text
              and ("Sobir Shukurov" in text
                   or "Собир Шукуров" in text)
              and N["indep"][1] in text,
              f"{rel}: independence notice missing/incomplete")
        # declutter guards (Sobir, 2026-12-26): no duplicated
        # headings, independence notice once (footer), no
        # obvious-filler headings/instructions
        check(len(page.heading_texts)
              == len(set(page.heading_texts)),
              f"{rel}: duplicated heading text "
              f"{page.heading_texts}")
        check(text.count(N["indep"][0]) == 1,
              f"{rel}: independence notice repeated "
              f"({text.count(N['indep'][0])}x)")
        for filler in ("Data table for the chart above",
                       "Ranked list (same figures as the map)",
                       "Start exploring", "All community profiles",
                       "All regional profiles",
                       "Choose a dataset and an ethnic group",
                       "Tap a region to open its profile"):
            check(filler not in text,
                  f"{rel}: decluttered filler back: {filler!r}")
        # Notes on use: once in About, never repeated on profiles
        # (Sobir, 2026-12-26)
        if rel.name == "index.html" and "about" in rel.parts:
            check('id="notes-on-use"' in raw and N["notes"] in text,
                  f"{rel}: Notes on use section missing in About")
        else:
            check(N["notes"] not in text,
                  f"{rel}: repeated Notes on use block back")
        # Dataset-note paragraph: homepage only, below the map
        # graph in small type (Sobir, 2026-12-26); not duplicated
        # in Research; About Notes on use is the full version
        if rel.as_posix() in ("index.html", "uz/index.html",
                              "uz-cyrl/index.html", "ru/index.html",
                              "kaa/index.html"):
            check(text.count(N["datasetnote"]) == 1,
                  f"{rel}: dataset note missing/repeated on homepage")
            check('<p class="dataset-note">' in raw,
                  f"{rel}: dataset note not in small-font styling")
            check(raw.index('class="territorial-map"')
                  < raw.index('<p class="dataset-note">'),
                  f"{rel}: dataset note not below the map graph")
        if rel.name == "index.html" and "research" in rel.parts:
            check(N["datasetnote"] not in text,
                  f"{rel}: dataset note duplicated in Research")
        check(not re.search(r"lorem ipsum|\bTODO\b|\bFIXME\b", raw),
              f"{rel}: placeholder text present")
        # language switcher: five languages, no "Til:"/"Language:"
        # label (owner instruction 2026-12-28)
        sw = re.search(r'<details class="lang-menu">(.*?)</details>',
                       raw, re.S)
        check(sw is not None
              and not re.search(r"(Til|Language|Язык):", sw.group(1))
              and all(name in sw.group(1) for name in
                      ("English", "Özbek", "Ўзбек", "Русский",
                       "Qaraqalpaqsha")),
              f"{rel}: switcher label/five languages wrong")
        check('data-theme-toggle' in raw
              and 'class="lang-menu"' in raw
              and 'ethno-theme' in raw,
              f"{rel}: theme toggle/language dropdown missing (M4)")
        if lang == "uz-cyrl":
            # no Latin-script Uzbek leakage: the new-orthography
            # letters must not appear in Cyrillic page text
            # (switcher names and protected brands excepted)
            body_text = re.sub(
                r'<details class="lang-menu">.*?</details>', "",
                raw, flags=re.S)
            # data-search carries multilingual search aliases
            # (all name forms) by design; not page text
            body_text = re.sub(r'data-search="[^"]*"', "",
                               body_text)
            check(not re.search(r"[ÖĞŞÇöğşç]", body_text),
                  f"{rel}: Latin Uzbek letters leaked into "
                  "Cyrillic page")
        for svg in page.svgs:
            if "territorial-map" in svg.get("class", ""):
                # interactive map: links inside must stay reachable,
                # so role=group (not img) and no focusable=false
                check(svg.get("role") == "group"
                      and bool(svg.get("aria-label", "").strip()),
                      f"{rel}: map svg without role=group/aria-label")
            elif svg.get("aria-hidden") == "true":
                # decorative svg (logo mark): hidden + unfocusable
                check(svg.get("focusable") == "false",
                      f"{rel}: decorative svg focusable")
            else:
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
        # short dataset labelling in place; full references once
        # in About (#sources), linked from every page footer.
        # No repeated citation/licence blocks on data pages.
        _parts = rel.parts[1:] if lang != "en" else rel.parts
        if (page.svgs or page.tables) and _parts[0] not in (
                "about", "research", "atlas"):
            for needle in N["labels"]:
                check(needle in text,
                      f"{rel}: data page lacks '{needle}' labelling")
        check(N["footer"] in text and "#sources" in raw,
              f"{rel}: footer Sources & licences link missing")
        parts = rel.parts[1:] if lang != "en" else rel.parts
        if parts[0] not in ("about", "research"):
            # one footer "How to cite" link (Phase 2.3) is allowed;
            # a repeated citation/licence block is not
            check("CC BY" not in text and text.count(N["cite"]) <= 1,
                  f"{rel}: repeated licence/citation block on "
                  "data page (references belong in About)")
        if N["census"] in text:
            check(N["final"] in text.lower(),
                  f"{rel}: 2026 census not labelled final results")
        if N["estimate"] in text:
            check(N["notcensus"] in text.lower(),
                  f"{rel}: 2021 estimate not labelled 'not a census'")
    for (lang, title), owners in titles.items():
        check(len(owners) == 1,
              f"duplicate <title> {lang} {title!r}: {owners}")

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
                  "trends/index.html", "districts-1939/index.html",
                  "languages/index.html", "compare/index.html",
                  "analysis/index.html", "explorer/index.html",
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
    check("No map is published yet" not in atlas,
          "atlas: stale no-map notice still present")
    # territorial map on home + atlas: 14 linked regions (+ Tashkent
    # city marker), controls, legend, boundary attribution, embedded
    # data matching the published aggregates, no historical figures
    for rel, prefix in (("index.html", ""),):
        raw = (ROOT / rel).read_text(encoding="utf-8")
        check('class="territorial-map"' in raw,
              f"{rel}: territorial map missing")
        for region in data["regions"]:
            slug = re.sub(r"[^a-z0-9]+", "-", region.lower()).strip("-")
            check(f'data-region="{region}"' in raw
                  and f'href="{prefix}regions/{slug}/"' in raw,
                  f"{rel}: map region link missing for {region}")
        check(raw.count('class="map-region') == 22,
              f"{rel}: expected 14 regions + Tashkent city marker "
              "+ 7 eastern-inset duplicates")
        check('class="territorial-map inset-map"' in raw
              and 'class="map-callout map-inset"' in raw,
              f"{rel}: eastern inset missing")
        for needle in ("2021 administrative estimate (not a census)",
                       "candidate research",
                       "not official administrative boundaries",
                       "Aral Sea water"):
            check(needle in raw, f"{rel}: map lacks {needle!r}")
        m = re.search(r'<script type="application/json"[^>]*>(.*?)</script>',
                      raw, re.S)
        check(m is not None, f"{rel}: embedded map data missing")
        if m:
            embedded = json.loads(m.group(1))
            check(embedded["regions"] == data["regions"],
                  f"{rel}: map regions differ from registry")
            for key, ds in data["datasets"].items():
                check(set(embedded["datasets"][key]["groups"])
                      == set(ds["national"]),
                      f"{rel}: map {key} group set mismatch")
                for gid, cells in embedded["datasets"][key]["groups"].items():
                    for region, (count, share_pct, denom) in cells.items():
                        src = ds["regional"][region]["groups"][gid]
                        check(count == src["count"]
                              and denom == ds["regional"][region]["denominator"]
                              and abs(share_pct - src["share_pct"]) < 1e-3,
                              f"{rel}: map value mismatch {key} {gid} {region}")
            check("eth_tatar" not in embedded["datasets"]["nsc2026"]["groups"],
                  f"{rel}: truncated group present in 2026 map data")
    # dissolved boundary geometry (external review 2026-12-28):
    # stray interior line fragments came from simplifying district
    # rings separately. Guard the class: every stored segment must
    # be region boundary (one side inside, one side outside the
    # region, by winding number at a 0.0001-degree offset from the
    # segment midpoint), no segment may repeat within a region,
    # borders shared by two regions must be identical segments in
    # both, and the rendered home-map outlines must draw each
    # ring segment exactly once (main map + inset duplicates).
    import math as _math
    from collections import Counter as _Counter
    _bounds = json.loads((ROOT / "data" / "region_boundaries.json")
                         .read_text(encoding="utf-8"))
    check(len(_bounds["regions"]) == 14,
          "boundaries: expected 14 territorial units")
    _seg_owners = {}
    _ring_segments = 0
    for _code, _reg in sorted(_bounds["regions"].items()):
        _rings = [[tuple(pt) for pt in ring] for ring in _reg["rings"]]
        _segs = [seg for ring in _rings
                 for seg in zip(ring, ring[1:])]
        _ring_segments += len(_segs)
        _dups = [s for s, n in
                 _Counter(tuple(sorted(s)) for s in _segs).items()
                 if n > 1]
        check(not _dups,
              f"boundaries {_code}: {len(_dups)} repeated segments "
              "(internal district edges retained?)")
        for _ring in _rings:
            check(len(_ring) >= 4 and _ring[0] == _ring[-1],
                  f"boundaries {_code}: ring not closed")
            check(all(a != b for a, b in zip(_ring, _ring[1:])),
                  f"boundaries {_code}: consecutive duplicate points")

        def _inside(pt, rings=_rings):
            wn = 0
            for ring in rings:
                for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
                    if y1 <= pt[1]:
                        if y2 > pt[1] and ((x2 - x1) * (pt[1] - y1)
                                           - (pt[0] - x1) * (y2 - y1)) > 0:
                            wn += 1
                    elif y2 <= pt[1] and ((x2 - x1) * (pt[1] - y1)
                                          - (pt[0] - x1) * (y2 - y1)) < 0:
                        wn -= 1
            return wn != 0

        _stray = []
        for _a, _b in _segs:
            _seg_owners.setdefault(tuple(sorted((_a, _b))),
                                   set()).add(_code)
            _mx, _my = (_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2
            _dx, _dy = _b[0] - _a[0], _b[1] - _a[1]
            _len = _math.hypot(_dx, _dy)
            if not _len:
                continue
            _nx, _ny = -_dy / _len * 1e-4, _dx / _len * 1e-4
            if _inside((_mx + _nx, _my + _ny)) == \
                    _inside((_mx - _nx, _my - _ny)):
                _stray.append((_a, _b))
        check(not _stray,
              f"boundaries {_code}: {len(_stray)} interior/exterior "
              f"stray segments, e.g. {_stray[:2]}")
    check(all(len(owners) <= 2 for owners in _seg_owners.values()),
          "boundaries: segment owned by more than two regions")
    _home = (ROOT / "index.html").read_text(encoding="utf-8")
    _outline_segs = 0
    for _d in re.findall(r'class="region-outline" d="([^"]+)"', _home):
        for _chain in _d.split("M"):
            if _chain:
                _outline_segs += _chain.count("L")
    # main map draws every ring segment once; the inset redraws
    # the seven eastern regions' segments once more
    _inset_codes = {"1708", "1724", "1727", "1726", "1714",
                    "1703", "1730"}
    _inset_segs = sum(len(ring) - 1 for code in _inset_codes
                      for ring in _bounds["regions"][code]["rings"])
    check(_outline_segs == _ring_segments + _inset_segs,
          f"home outlines: {_outline_segs} segments drawn, expected "
          f"{_ring_segments} ring + {_inset_segs} inset")
    # community mini-maps: present on all 22 profiles, 14 linked
    # regions + marker, embedded values match published aggregates,
    # truncated groups have NO 2026 dataset/shading in the mini-map
    for g in data["groups"]:
        gid = g["id"]
        rel = f"communities/{gid.replace('eth_', '')}/index.html"
        raw = (ROOT / rel).read_text(encoding="utf-8")
        check('class="map-block mini-map"' in raw
              and f"{g['label']} as a share of each region" in raw,
              f"{rel}: mini-map missing")
        check(raw.count('class="map-region') == 15,
              f"{rel}: mini-map expected 14 regions + marker")
        for region in data["regions"]:
            slug = re.sub(r"[^a-z0-9]+", "-", region.lower()).strip("-")
            check(f'data-region="{region}"' in raw
                  and f'href="../../regions/{slug}/"' in raw,
                  f"{rel}: mini-map region link missing {region}")
        for needle in ("Highest shares", "Aral Sea water",
                       "candidate research",
                       "not official administrative boundaries",
                       'src="../../assets/js/map.js"'):
            check(needle in raw, f"{rel}: mini-map lacks {needle!r}")
        m = re.search(r'id="mini-map-data">(.*?)</script>', raw, re.S)
        check(m is not None, f"{rel}: mini-map data missing")
        if m:
            embedded = json.loads(m.group(1))
            check(embedded["fixed_group"] == gid
                  and embedded["regions"] == data["regions"],
                  f"{rel}: mini-map fixed group/regions mismatch")
            if gid in data["datasets"]["nsc2026"]["national"]:
                check(set(embedded["datasets"])
                      == {"nsc2026", "egov2021"}
                      and embedded["default_dataset"] == "nsc2026"
                      and 'id="mini-map-dataset"' in raw,
                      f"{rel}: mini-map dataset toggle wrong")
            else:
                check(set(embedded["datasets"]) == {"egov2021"}
                      and embedded["default_dataset"] == "egov2021"
                      and 'id="mini-map-dataset"' not in raw
                      and "not separately published in the 2026" in raw
                      and "never zero" in raw
                      and "no 2026 shading" in raw,
                      f"{rel}: truncated group must show 2021 only, "
                      "no 2026 mini-map view")
            for key, eds in embedded["datasets"].items():
                ds = data["datasets"][key]
                check(set(eds["groups"]) == {gid},
                      f"{rel}: mini-map {key} must carry one group")
                for region, (count, share_pct, denom) in \
                        eds["groups"][gid].items():
                    src = ds["regional"][region]["groups"][gid]
                    check(count == src["count"]
                          and denom == ds["regional"][region]["denominator"]
                          and abs(share_pct - src["share_pct"]) < 1e-3,
                          f"{rel}: mini-map value mismatch "
                          f"{key} {region}")
    # census stepper on Trends: exact discrete stops, no
    # interpolation wording, estimate distinct, warnings travel
    trends_raw = (ROOT / "trends/index.html").read_text(encoding="utf-8")
    for needle in ('id="census-stepper"', 'id="stepper-range"',
                   'id="stepper-prev"', 'id="stepper-next"',
                   'id="stepper-play"', 'id="stepper-readout"',
                   "Step through the censuses",
                   "no values exist between censuses",
                   "nothing is interpolated",
                   "□ 2021", "not a census",
                   'src="../assets/js/trends.js"'):
        check(needle in trends_raw, f"trends stepper lacks {needle!r}")
    m = re.search(r'id="stepper-data">(.*?)</script>', trends_raw, re.S)
    check(m is not None, "trends: stepper data missing")
    if m:
        stepper = json.loads(m.group(1))
        check([st["year"] for st in stepper["stops"]]
              == [1926, 1939, 1959, 1970, 1979, 1989, 2021, 2026],
              "trends: stepper stops are not the exact published "
              "datasets")
        check([st["kind"] for st in stepper["stops"]]
              == ["census"] * 6 + ["estimate", "census"],
              "trends: 2021 stop must be the distinct estimate")
        check(stepper["order"] == [g["id"] for g in data["groups"]
                                   if g["in_nsc2026"]
                                   and g["id"] != "eth_other"],
              "trends: stepper group order mismatch")
        for st in stepper["stops"]:
            check(bool(st["territory"]) and bool(st["warning"])
                  and st["denominator"] > 0,
                  f"trends: stepper stop {st['year']} lacks "
                  "territory/warning/denominator")
            for gid, cell in st["groups"].items():
                if cell is not None:
                    check(abs(cell[1] - 100 * cell[0]
                              / st["denominator"]) < 1e-3,
                          f"trends: stepper share mismatch "
                          f"{st['year']} {gid}")
        stop1926 = stepper["stops"][0]
        check("Tajik ASSR" in stop1926["warning"]
              and "Казаки" in stop1926["warning"]
              and stop1926["denominator"] == 5272801,
              "trends: 1926 stepper warning/denominator wrong")
        stop2026 = stepper["stops"][-1]
        check("truncation" in stop2026["warning"]
              and "never a" in stop2026["warning"]
              and stop2026["denominator"] == 39047321,
              "trends: 2026 stepper warning/denominator wrong")
        stop2021 = stepper["stops"][6]
        check("not a census" in stop2021["label"]
              and stop2021["denominator"] == 34558891,
              "trends: 2021 stepper stop wrong")
    for year in (1926, 1939, 1959, 1970, 1979, 1989, 2021, 2026):
        check(f'data-year="{year}"' in trends_raw,
              f"trends: no chart/table marker for {year}")
    trends_js = (ROOT / "assets/js/trends.js").read_text(encoding="utf-8")
    for needle in ("prefers-reduced-motion", "aria-valuetext",
                   "is-selected", "hist-guide"):
        check(needle in trends_js, f"trends.js lacks {needle!r}")
    check("requestAnimationFrame" not in trends_js,
          "trends.js must step discretely, not animate between years")
    check("District data: 1939 published as a table" in atlas,
          "atlas: district coverage notice missing/stale")
    trends = " ".join((ROOT / "trends/index.html")
                      .read_text(encoding="utf-8").split())
    check("Historical national tables and the 1939 district/city "
          "table published; regional historical tables held" in atlas,
          "atlas: historical coverage notice missing/stale")
    check('id="atlas-map-block"' in atlas,
          "atlas: Phase 2.4 explore map missing")
    for needle in ("1926", "1939", "1959", "1970", "1979", "1989",
                   "5,272,801", "6,271,269", "8,105,704",
                   "11,959,582", "15,389,307", "19,810,077",
                   "Казаки", "historical_national.csv",
                   "37-year census gap", "Tajik ASSR"):
        check(needle in trends, f"trends: lacks {needle!r}")
    about = " ".join((ROOT / "about/index.html")
                     .read_text(encoding="utf-8").split())
    for needle in ("demoscope-reference",
                   "Demoscope Weekly historical census archive",
                   "ussr_nac_26.php?reg=6", "sng_nac_39.php?reg=8",
                   "sng_nac_59.php?reg=13", "sng_nac_70.php?reg=4",
                   "sng_nac_79.php?reg=4", "sng_nac_89.php?reg=4",
                   "RGAE", "fond 1562, opis 336",
                   "permission request",
                   "26 December 2026",
                   "28 December 2026",
                   "Kirill Vladimirovich Reshetnikov",
                   "open licence",
                   "republication is welcome",
                   "links to the source",
                   "No specific licence name was stated",
                   "open licence (editor's confirmation)",
                   "covered by the site-content CC BY 4.0 licence",
                   "not relicensed by this project",
                   "1939 district/city table",
                   "ussr_nac_39_ra.xls",
                   "published table-only after disclosure review",
                   "subunits held"):
        check(needle in about, f"about: reference lacks {needle!r}")
    for needle in ('id="sources"', "Sources and licences",
                   "National Statistics Committee of the Republic "
                   "of Uzbekistan", "www.stat.uz", "CC BY 4.0",
                   "39,047,321", "15 January 2026",
                   "data.egov.uz", "2-001-1779", "CC BY-SA 4.0",
                   "34,558,891", "Demoscope Weekly",
                   "OpenStreetMap", "ODbL", "HDX COD-AB",
                   "Natural Earth", "How to cite",
                   "Download files carry source, licence and "
                   "attribution on every row"):
        check(needle in about,
              f"about #sources: full reference lacks {needle!r}")
    check("reply is pending" not in about.lower()
          and "permission has not been granted" not in about.lower()
          and "not granted or claimed" not in about.lower(),
          "about: superseded pending-permission wording remains")
    # direct Demoscope source links present (national + 1939 workbook)
    for url in ("https://www.demoscope.ru/weekly/ssp/ussr_nac_26.php?reg=6",
                "https://www.demoscope.ru/weekly/ssp/sng_nac_39.php?reg=8",
                "https://www.demoscope.ru/weekly/ssp/sng_nac_59.php?reg=13",
                "https://www.demoscope.ru/weekly/ssp/sng_nac_70.php?reg=4",
                "https://www.demoscope.ru/weekly/ssp/sng_nac_79.php?reg=4",
                "https://www.demoscope.ru/weekly/ssp/sng_nac_89.php?reg=4",
                "https://www.demoscope.ru/weekly/ssp/ussr_nac_39_ra.xls"):
        check(f'href="{url}"' in (ROOT / "about/index.html")
              .read_text(encoding="utf-8"),
              f"about: Demoscope source link missing {url}")
    check("2021 Administrative Estimate (not a census)" in trends
          and "2026 Census (final) · 15 Jan 2026" in trends
          and "Historical boundaries" in trends,
          "trends: essential dataset labels missing (P8)")
    home = " ".join((ROOT / "index.html").read_text(encoding="utf-8")
                    .split())
    check("39,047,321" in home and "final results" in home,
          "home: 2026 census final headline missing")

    # superseded wording + held subunit data absent from every
    # public file (pages, data, downloads). Historical national
    # figures and the 1939 district/city leaf table are published
    # (disclosure review 2026-12-26); subunit labels are the
    # sentinels checked in the district section below.
    public_files = (pages
                    + [ROOT / "data" / "published_aggregates.json",
                       ROOT / "data" / "historical_national.json",
                       ROOT / "downloads" / "published_aggregates.csv",
                       ROOT / "downloads" / "historical_national.csv",
                       ROOT / "data" / "districts_1939.json",
                       ROOT / "downloads" / "districts_1939.csv",
                       ROOT / "downloads" / "README.txt"])
    forbidden = ["2026 census (preliminary", "preliminary results)",
                 "district/city table is held",
                 "held pending disclosure",
                 # superseded Demoscope status (open licence
                 # confirmed 2026-12-28)
                 "reply pending", "reply is pending",
                 "permission has not been granted",
                 "not granted or claimed",
                 "permission not granted",
                 "permission reply pending"]
    for path in public_files:
        raw = path.read_text(encoding="utf-8")
        for needle in forbidden:
            check(needle.lower() not in raw.lower(),
                  f"{path.relative_to(ROOT)}: held/superseded content "
                  f"{needle!r} present in public file")

    # locales (Phase 10 + 2026-12-28): EN/UZ-Latn/UZ-Cyrl/RU/KAA
    # published; string dictionaries complete and in sync
    locales = {}
    for name in ("en", "uz-Latn", "uz-Cyrl", "ru", "kaa"):
        locales[name] = json.loads(
            (ROOT / "locales" / f"{name}.json").read_text(encoding="utf-8"))
    en_keys = set(locales["en"]) - {"_meta"}
    for name, loc in locales.items():
        check(set(loc) - {"_meta"} == en_keys,
              f"locale {name}: key set differs from en")
    for name in ("uz-Latn", "uz-Cyrl", "ru", "kaa"):
        check(locales[name]["_meta"]["status"] == "published",
              f"locale {name}: not marked published")
        check(all(locales[name][k] for k in en_keys),
              f"locale {name}: empty published string")
    check(locales["uz-Cyrl"]["_meta"]["status"] == "published",
          "locale uz-Cyrl: Cyrillic version must be published "
          "(owner instruction 2026-12-28)")
    check(all(locales["en"][k] for k in en_keys),
          "locale en: empty source string")
    string_dicts = {}
    for lang in ("uz", "uz-cyrl", "ru", "kaa"):
        string_dicts[lang] = json.loads(
            (ROOT / "locales" / f"strings_{lang}.json")
            .read_text(encoding="utf-8"))
        check(len(string_dicts[lang]) > 1000,
              f"strings_{lang}: dictionary suspiciously small")
        check(all(v.strip() for v in string_dicts[lang].values()),
              f"strings_{lang}: empty translation")
    check(set(string_dicts["uz"]) == set(string_dicts["uz-cyrl"])
          == set(string_dicts["ru"]) == set(string_dicts["kaa"]),
          "string dictionaries: key sets differ across languages")
    # Cyrillic dictionary is the transliteration of the Latin one:
    # same keys, Cyrillic script in the values
    check(all(re.search(r"[Ѐ-ӿ]", v)
              for k, v in string_dicts["uz-cyrl"].items()
              if re.search(r"[Ѐ-ӿ]", string_dicts["ru"].get(k, ""))
              and len(v) > 30),
          "strings_uz-cyrl: long values must be Cyrillic")

    # i18n mirrors: counterparts, switcher, hreflang, identical
    # embedded values, no untranslated sentinel strings, Karakalpak
    # machine-assisted notice, no stale pending-language wording
    en_rels = [p.relative_to(ROOT).as_posix() for p in pages
               if p.relative_to(ROOT).parts[0]
               not in ("uz", "uz-cyrl", "ru", "kaa")]
    check(len(en_rels) == 48, f"expected 48 EN pages, {len(en_rels)}")
    SENTINELS = [                 "not separately published",
                 "Independent research project",
                 "Historical Ethnodemographic Atlas of Uzbekistan",
                 "Ethnic communities", "Trends and comparison",
                 "Research and data", "Skip to main content",
                 "not yet available", "translation unreviewed",
                 "Russians as a share of each region",
                 "open licence (editor's confirmation)",
                 "Aral Sea water", "Highest shares",
                 "Districts and cities, 1939 census",
                 "Other (partial distribution)",
                 "Search districts and cities"]
    def json_numbers(raw):
        nums = []
        for block in re.findall(
                r'<script type="application/json"[^>]*>(.*?)</script>',
                raw, re.S):
            def walk(o):
                if isinstance(o, (int, float)):
                    nums.append(o)
                elif isinstance(o, dict):
                    for v in o.values():
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
            walk(json.loads(block))
        return nums
    for rel in en_rels:
        en_raw = (ROOT / rel).read_text(encoding="utf-8")
        check('class="lang-menu"' in en_raw
              and 'hreflang="uz-Latn"' in en_raw
              and 'hreflang="uz-Cyrl"' in en_raw
              and 'hreflang="ru"' in en_raw
              and 'hreflang="kaa"' in en_raw
              and 'hreflang="x-default"' in en_raw,
              f"{rel}: EN switcher/hreflang incomplete")
        check("not yet available" not in en_raw,
              f"{rel}: stale pending-language wording")
        for lang in ("uz", "uz-cyrl", "ru", "kaa"):
            mrel = f"{lang}/{rel}"
            mpath = ROOT / mrel
            check(mpath.exists(), f"missing mirror {mrel}")
            if not mpath.exists():
                continue
            raw = mpath.read_text(encoding="utf-8")
            check('class="lang-menu"' in raw
                  and f'lang="{"uz-Latn" if lang == "uz" else "uz-Cyrl" if lang == "uz-cyrl" else lang}"' in raw
                  and 'aria-current="true"' in raw
                  and 'hreflang="en"' in raw
                  and 'hreflang="x-default"' in raw,
                  f"{mrel}: switcher/hreflang incomplete")
            check(json_numbers(raw) == json_numbers(en_raw),
                  f"{mrel}: embedded map/stepper values differ "
                  "from EN")
            raw_nocite = re.sub(
                r'<pre class="citation">.*?</pre>', "", raw, flags=re.S)
            for sentinel in SENTINELS:
                check(sentinel not in raw_nocite,
                      f"{mrel}: untranslated EN sentinel "
                      f"{sentinel!r}")
            check("held pending disclosure" not in raw.lower(),
                  f"{mrel}: held content present")
            if lang == "kaa":
                check("mashina járdeminde awdarılǵan" in raw
                      and "tekseriliwi kútilmekte" in raw,
                      f"{mrel}: Karakalpak machine-assisted / "
                      "pending-review notice missing")
    kaa_about = (ROOT / "kaa/about/index.html").read_text(
        encoding="utf-8")
    check("Awdarma haqqında" in kaa_about
          and "Inglis nusqası" in kaa_about,
          "kaa/about: translation-status notice missing")

    # CSS accessibility: focus, motion, forced colours, contrast
    css = (ROOT / "assets" / "css" / "site.css").read_text(encoding="utf-8")
    for needle in (":focus-visible", "prefers-reduced-motion",
                   "forced-colors", ".skip:focus",
                   ".chart-scroll:focus-visible",
                   ".table-scroll:focus-visible"):
        check(needle in css, f"site.css: missing {needle}")
    # Phase 2.2 design-system palette (DESIGN_SYSTEM.md): navy/teal
    # text colours pass AA; turquoise #159E9C and gold #B88942 are
    # decorative only and are checked as non-text below.
    light = {"text": "#172B4D", "muted": "#526581", "accent": "#006D77",
             "accent2": "#102A43", "focus": "#8A5A24",
             "blue": "#175E9E",
             "bg": "#F7F9FC", "surface": "#FFFFFF",
             "notice-bg": "#EAF2F5", "warn-bg": "#FDF3E3"}
    dark = {"text": "#E8EEF5", "muted": "#A9BCD2", "accent": "#5EC8C4",
            "accent2": "#7FD1CE", "focus": "#F0B429",
            "blue": "#8FC1EA",
            "bg": "#0D1B2A", "surface": "#12283D",
            "notice-bg": "#16324A", "warn-bg": "#2E2410"}
    for scheme_name, scheme in (("light", light), ("dark", dark)):
        for fg in ("text", "muted", "accent", "accent2", "blue"):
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
    check("figure.chart{background:#FFFFFF" in css.replace(" ", ""),
          "site.css: chart panel not fixed light")
    for token in ("--navy:#102A43", "--teal:#006D77",
                  "--turquoise:#159E9C", "--gold:#B88942",
                  "--gold-text:#8A5A24", "--border:#E2E8F0",
                  "tabular-nums", ".key-stats", ".timeline",
                  ".nav-toggle:checked~nav.main"):
        check(token in css, f"site.css: design token missing {token}")
    # decorative accents stay non-text: turquoise/gold only in
    # border/rule/marker declarations, never as a text colour
    for line in css.splitlines():
        if "#159E9C" in line or "var(--turquoise)" in line:
            check("color:" not in line.replace("border-color:", "")
                  .replace("accent-color:", ""),
                  f"site.css: turquoise used as text colour: {line}")
    for bar in ("#102A43", "#006D77", "#159E9C"):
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
    _plines = [ln for ln in (ROOT / "downloads" /
               "published_aggregates.csv").read_text(encoding="utf-8")
               .splitlines() if not ln.startswith("#")]
    rows = list(csv.DictReader(_plines))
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
                   "historical_national", "districts_1939",
                   "Demoscope Weekly",
                   "NOT CC BY", "Open licence (editor's confirmation,",
                   "28 December 2026",
                   "republication is welcome with source links",
                   "1939 district/city table is published table-only",
                   "subunits held"):
        check(needle in readme, f"downloads README lacks {needle!r}")

    # historical national data integrity: JSON vs CSV vs pages, and
    # vs the local processed dataset when it is present (it is
    # gitignored, so absence in a fresh clone is not a failure)
    hist = json.loads((ROOT / "data" / "historical_national.json")
                      .read_text(encoding="utf-8"))
    check(hist["dataset"] == "historical_national"
          and "Open licence (editor's confirmation, 28 December 2026)"
          in hist["licence_status"]
          and "not under the site's CC BY" in hist["licence_status"]
          and "republication is welcome with links"
          in hist["licence_status"],
          "historical JSON licence status wrong")
    expected_denoms = {1926: 5272801, 1939: 6271269, 1959: 8105704,
                       1970: 11959582, 1979: 15389307,
                       1989: 19810077}
    check([c["year"] for c in hist["censuses"]]
          == sorted(expected_denoms), "historical census years wrong")
    hist_rows_total = 0
    for census in hist["censuses"]:
        year = census["year"]
        check(census["denominator"] == expected_denoms[year],
              f"historical {year}: denominator mismatch")
        check(len(census["rows"]) == census["categories"],
              f"historical {year}: category count mismatch")
        total = sum(r["count"] for r in census["rows"])
        check(total == census["category_sum"],
              f"historical {year}: rows do not sum to category_sum")
        if year == 1926:
            check(total == 5267658
                  and total + 5143 == census["denominator"],
                  "1926: citizens + foreigners != denominator")
        else:
            check(total == census["denominator"],
                  f"historical {year}: rows do not sum to denominator")
        for r in census["rows"]:
            hist_rows_total += 1
            check(abs(r["share_pct"]
                      - 100 * r["count"] / census["denominator"])
                  < 1e-9, f"historical {year} {r['group_id']}: share")
            check(r["count"] >= 0 and r["original_label"],
                  f"historical {year} {r['group_id']}: count/label")
        f = 1 - sum((r["count"] / census["denominator"]) ** 2
                    for r in census["rows"])
        check(abs(f - census["fractionalization"]) < 1e-12,
              f"historical {year}: fractionalization mismatch")
    check(hist_rows_total == 733,
          f"historical rows {hist_rows_total}, expected 733")
    # headline values recomputed from the JSON
    def hist_val(year, label):
        census = next(c for c in hist["censuses"] if c["year"] == year)
        row = next(r for r in census["rows"]
                   if r["original_label"].lower() == label)
        return row
    check(hist_val(1926, "узбеки")["count"] == 3475340
          and abs(hist_val(1926, "узбеки")["share_pct"] - 65.91) < 0.01,
          "1926 Uzbek headline mismatch")
    check(hist_val(1926, "казаки")["count"] == 106980,
          "1926 «Казаки» category missing/changed")
    check(hist_val(1959, "русские")["count"] == 1090728
          and abs(hist_val(1959, "русские")["share_pct"] - 13.46) < 0.01,
          "1959 Russian peak mismatch")
    check(hist_val(1989, "узбеки")["count"] == 14142475,
          "1989 Uzbek headline mismatch")
    # historical CSV matches JSON, attribution on every row, no
    # district geography
    hlines = [ln for ln in (ROOT / "downloads"
                            / "historical_national.csv")
              .read_text(encoding="utf-8").splitlines()
              if not ln.startswith("#")]
    hrows = list(csv.DictReader(hlines))
    check(len(hrows) == hist_rows_total,
          f"historical CSV rows {len(hrows)} != {hist_rows_total}")
    json_keys = {(c["year"], r["group_id"], r["count"])
                 for c in hist["censuses"] for r in c["rows"]}
    for row in hrows:
        check((int(row["census_year"]), row["group_id"],
               int(row["count"])) in json_keys,
              f"historical CSV row not in JSON: {row}")
        check("Demoscope Weekly" in row["source"]
              and "demoscope.ru" in row["source_url"]
              and "not under the site's CC BY"
              in row["licence_status"]
              and "Open licence (editor's confirmation"
              in row["licence_status"]
              and row["geography"] == "Uzbek SSR (national table)",
              f"historical CSV attribution/geography wrong: {row}")
    header = (ROOT / "downloads" / "historical_national.csv") \
        .read_text(encoding="utf-8").splitlines()[:5]
    check(all(ln.startswith("#") for ln in header)
          and any("NOT under CC BY" in ln for ln in header)
          and any("Open licence (editor's" in ln for ln in header),
          "historical CSV attribution header missing")
    # community profiles carry the historical series
    for gid, label in (("uzbek", "Узбеки"), ("kazakh", "Казаки"),
                       ("tatar", "татары и татары крымские")):
        raw = (ROOT / f"communities/{gid}/index.html") \
            .read_text(encoding="utf-8")
        check("Historical censuses, 1926–1989 (national)" in raw
              and label in raw,
              f"community {gid}: historical series missing")
    lyuli = (ROOT / "communities/lyuli/index.html") \
        .read_text(encoding="utf-8")
    check("not equated with Lyuli" in lyuli,
          "lyuli: historical non-equation note missing")
    # optional: exact match against local processed dataset
    processed = ROOT.parent / "data" / "processed" \
        / "historical_ethnicity.csv"
    if processed.exists():
        prows = list(csv.DictReader(processed.open(encoding="utf-8")))
        for census in hist["censuses"]:
            sel = [r for r in prows
                   if int(r["census_year"]) == census["year"]]
            check(len(sel) == census["categories"],
                  f"processed {census['year']}: category count")
            pmap = {(r["group_id"], r["original_group_label"]):
                    int(r["population_count"]) for r in sel}
            for r in census["rows"]:
                check(pmap.get((r["group_id"], r["original_label"]))
                      == r["count"],
                      f"processed mismatch {census['year']} "
                      f"{r['group_id']}")


    # 1939 district/city data integrity: JSON sums, CSV match,
    # small-count flags, no subunits, page structure, coverage
    dist = json.loads((ROOT / "data" / "districts_1939.json")
                      .read_text(encoding="utf-8"))
    check(dist["dataset"] == "districts_1939"
          and dist["denominator"] == 6271269
          and dist["units_total"] == 141
          and dist["districts"] == 116 and dist["cities"] == 25,
          "districts_1939 metadata wrong")
    check("Open licence (editor's confirmation, 28 December 2026)"
          in dist["licence_status"]
          and "not under the site's CC BY" in dist["licence_status"]
          and "fond 1562, opis 336" in dist["original_source"],
          "districts_1939 licence/attribution status wrong")
    check(len(dist["oblasts"]) == 6, "districts_1939 oblast count")
    check(sum(o["total"] for o in dist["oblasts"]) == 6271269,
          "districts_1939 oblast totals != republic total")
    dist_cells = dist_small = dist_zero = 0
    unit_names = set()
    for o in dist["oblasts"]:
        check(sum(u["total"] for u in o["units"]) == o["total"],
              f"districts_1939 {o['label_en']}: units != oblast")
        check(sum(g["count"] for g in o["groups"]) == o["total"],
              f"districts_1939 {o['label_en']}: groups != oblast")
        for u in o["units"]:
            check(u["level"] in ("district", "city"),
                  f"districts_1939 subunit leaked: {u}")
            check((o["label_ru"], u["name_ru"]) not in unit_names,
                  f"districts_1939 duplicate unit {u['name_ru']}")
            unit_names.add((o["label_ru"], u["name_ru"]))
            check(len(u["cells"]) == len(o["groups"]),
                  f"districts_1939 {u['name_ru']}: cell count")
            check(sum(c["count"] for c in u["cells"]) == u["total"],
                  f"districts_1939 {u['name_ru']}: cells != total")
            for c in u["cells"]:
                dist_cells += 1
                dist_small += c["flag_small_count"]
                dist_zero += c["count"] == 0
                check(c["flag_small_count"] == (1 <= c["count"] <= 4),
                      f"districts_1939 flag wrong {u['name_ru']} "
                      f"{c['label_en']} {c['count']}")
                check(abs(c["share_pct"]
                          - 100 * c["count"] / u["total"]) < 1e-9,
                      f"districts_1939 share wrong {u['name_ru']}")
    check(dist_cells == 1385 and dist_small == 64
          and dist_zero == 22,
          f"districts_1939 cells {dist_cells} small {dist_small} "
          f"zero {dist_zero}, expected 1385/64/22")
    check(len(unit_names) == 141, "districts_1939 unit count")
    dlines = [ln for ln in (ROOT / "downloads"
                            / "districts_1939.csv")
              .read_text(encoding="utf-8").splitlines()
              if not ln.startswith("#")]
    drows = list(csv.DictReader(dlines))
    check(len(drows) == dist_cells,
          f"districts_1939 CSV rows {len(drows)} != {dist_cells}")
    json_cells = {(o["label_en"], u["name_ru"], c["label_en"],
                   c["count"]) for o in dist["oblasts"]
                  for u in o["units"] for c in u["cells"]}
    for row in drows:
        check((row["oblast_1939"], row["district_or_city"],
               row["group_label_en"], int(row["count"]))
              in json_cells,
              f"districts_1939 CSV row not in JSON: {row}")
        check("Demoscope Weekly" in row["source"]
              and "ussr_nac_39_ra.xls" in row["source_table"]
              and "fond 1562, opis 336"
              in row["original_source"]
              and "not under the site's CC BY"
              in row["licence_status"]
              and "Open licence (editor's confirmation"
              in row["licence_status"]
              and row["flag_small_count"]
              == str(1 <= int(row["count"]) <= 4).lower(),
              f"districts_1939 CSV attribution/flag wrong: {row}")
    dheader = (ROOT / "downloads" / "districts_1939.csv") \
        .read_text(encoding="utf-8").splitlines()[:5]
    check(all(ln.startswith("#") for ln in dheader)
          and any("NOT under CC BY" in ln for ln in dheader)
          and any("Open licence (editor's" in ln for ln in dheader),
          "districts_1939 CSV attribution header missing")
    draw = (ROOT / "districts-1939/index.html").read_text(
        encoding="utf-8")
    dtext = " ".join(draw.split())
    for needle in ("Districts and cities, 1939 census",
                   "141 whole districts and cities",
                   "116 districts and 25 cities",
                   "6,271,269", "table only",
                   "1939 boundary geometry is not yet verified",
                   "never drawn on modern boundaries",
                   "Other (partial distribution)",
                   "not zero", "flagged †",
                   "districts_1939.csv", "All oblasts",
                   'data-district-oblast', 'data-district-search',
                   'src="../assets/js/districts.js"'):
        check(needle in dtext or needle in draw,
              f"districts-1939 page lacks {needle!r}")
    check(draw.count('data-oblast-section=') == 6,
          "districts-1939: expected 6 oblast sections")
    check(draw.count('data-search=') == 141,
          "districts-1939: expected 141 searchable rows")
    check(draw.count("†") >= 64,
          "districts-1939: small-count daggers missing")
    # held subunit labels must not appear on the page or in data
    for sentinel in ("прочие села", "весь район", "весь город",
                     "(рц)"):
        check(sentinel not in draw
              and sentinel not in json.dumps(dist,
                                             ensure_ascii=False),
              f"districts-1939: subunit sentinel {sentinel!r} "
              "published")
    home_raw = (ROOT / "index.html").read_text(encoding="utf-8")
    check('href="districts-1939/"' in home_raw,
          "home: districts nav link missing")
    check("What is — and is not — on this site" not in home_raw
          and 'class="headline"' not in home_raw,
          "home: decluttered coverage/stats sections back")
    research_raw = (ROOT / "research/index.html").read_text(
        encoding="utf-8")
    check("districts_1939.csv" in research_raw,
          "research: districts download missing")
    check("<h2>Changelog</h2>" not in research_raw
          and "<h2>Data coverage</h2>" not in research_raw
          and "<h2>Sources and licences</h2>" not in research_raw,
          "research: decluttered duplicate sections back "
          "(coverage=Atlas, sources=About, changelog=repo)")

    # --- critical-review 2026-12-26 regression guards ---
    import shutil, subprocess
    for rel in ("sitemap.xml", "robots.txt", "404.html",
                "assets/favicon.svg"):
        check((ROOT / rel).exists(), f"missing {rel}")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8") \
        if (ROOT / "sitemap.xml").exists() else ""
    from xml.etree import ElementTree as ET
    locs = [node.text for node in ET.fromstring(sm).findall(
        "{*}url/{*}loc")]
    urls = {SITE_URL + p.relative_to(ROOT).as_posix().removesuffix("index.html")
            for p in pages}
    check(len(locs) == 240 and set(locs) == urls, "sitemap URLs missing or duplicated")
    check(f"Sitemap: {SITE_URL}sitemap.xml" in (ROOT / "robots.txt").read_text(),
          "robots.txt does not reference the active sitemap")
    languages = {"en": "", "uz-Latn": "uz/", "uz-Cyrl": "uz-cyrl/",
                 "ru": "ru/", "kaa": "kaa/", "x-default": ""}
    for path in pages:
        rel = path.relative_to(ROOT).as_posix().removesuffix("index.html")
        base = re.sub(r"^(?:uz|uz-cyrl|ru|kaa)/", "", rel)
        raw = path.read_text(encoding="utf-8")
        for field in ('rel="canonical" href', 'property="og:url" content'):
            check(re.findall(field + '="([^"]+)"', raw) == [SITE_URL + rel],
                  f"{rel}: wrong or duplicate {field}")
        links = re.findall(r'rel="alternate" hreflang="([^"]+)" href="([^"]+)"', raw)
        check(len(links) == len(languages) and dict(links) ==
              {k: SITE_URL + prefix + base for k, prefix in languages.items()},
              f"{rel}: wrong or duplicate language links")
        if base.startswith("regions/") and base != "regions/":
            check(0 < raw.find('class="comparison-note"') < raw.find("<table"),
                  f"{rel}: comparison warning should precede the first table")
    for rel in en_rels:
        raw = (ROOT / rel).read_text(encoding="utf-8")
        check("quantile choropleth" not in raw.lower(),
              f"{rel}: stale quantile-choropleth wording remains")
    trends_t = " ".join(trends_raw.split())
    for needle in ("What F means, in plain terms", "probability that two people",
                   "+13.0%", "No difference column is shown"):
        check(needle in trends_t, f"trends lacks {needle!r}")
    check("Difference in share (percentage points)" not in trends_t,
          "trends: pp difference column must be gone")
    est = (ROOT / "communities/estonian/index.html").read_text(encoding="utf-8")
    check("Эсты" in est and "216" in est,
          "estonian profile: 1926 «Эсты» 216 missing")
    jew = " ".join((ROOT / "communities/jewish/index.html")
                   .read_text(encoding="utf-8").split())
    check("Definition break" in jew and "94,344" in jew,
          "jewish profile: definition-break note missing")
    about_t = about
    for needle in ("site text and compilations are CC BY 4.0",
                   "code is MIT", "ODbL 1.0",
                   "No specific licence name was stated",
                   "Accessed 26 December 2026"):
        check(needle in about_t, f"about licence/ethics lacks {needle!r}")
    check("sobirbek@gmail.com" not in about_t,
          "about: personal email must not be exposed")
    check("legally accessible statistics," not in about_t,
          "about: unqualified legally-accessible claim remains")
    # C1: embedded JSON keys invariant in every language
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        raw = (ROOT / (prefix + "index.html")).read_text(encoding="utf-8")
        m = re.search(r'id="home-map-data">(.*?)</script>', raw, re.S)
        check(m is not None, f"{prefix}home: map JSON missing")
        if m:
            emb = json.loads(m.group(1))
            cells = list(emb["datasets"]["nsc2026"]["groups"].values())[0]
            check(emb["regions"] == data["regions"]
                  and set(cells) == set(data["regions"])
                  and set(emb.get("region_labels", {}))
                  == set(data["regions"]),
                  f"{prefix}home: map region keys not invariant")
            for region in data["regions"]:
                check(f'data-region="{region}"' in raw,
                      f"{prefix}home: data-region key changed {region}")

    # --- benchmarking top adds: search, comparator, compact
    # source line, per-chart CSV, map-first home, URL state ---
    for path in pages:
        rel = path.relative_to(ROOT)
        raw = path.read_text(encoding="utf-8")
        check('data-site-search' in raw
              and 'id="site-search-input"' in raw
              and 'assets/js/search.js' in raw,
              f"{rel}: site search missing")
        check("__ABOUT_SOURCES__" not in raw,
              f"{rel}: unresolved source-link placeholder")
    idx = json.loads((ROOT / "assets/search-index.json")
                     .read_text(encoding="utf-8"))["entries"]
    from collections import Counter
    types = Counter(e["type"] for e in idx)
    check(types["region"] == 14 and types["community"] == 22
          and types["district1939"] == 141
          and types["census"] == 8 and types["page"] >= 9,
          f"search index types wrong: {dict(types)}")
    check(all(set(e["t"]) == {"en", "uz", "uz-cyrl", "ru", "kaa"}
              and all(e["t"].values()) for e in idx),
          "search index: entry without 5-language titles")
    check(any(any("Тошкент" in a for a in (e["a"] or []))
              for e in idx),
          "search index: Uzbek Cyrillic alias missing")
    check(any("Toşkent" in (e["a"] or []) for e in idx),
          "search index: old/new Uzbek spelling alias missing")
    check(any(any("Ташкент" in a for a in (e["a"] or []))
              for e in idx),
          "search index: Russian alias missing")
    check((ROOT / "assets/search-index.json").stat().st_size < 200_000,
          "search index too large for lazy load")
    home_raw = (ROOT / "index.html").read_text(encoding="utf-8")
    check(home_raw.index('id="home-map-block"')
          < home_raw.index("<h2>Featured findings</h2>")
          < home_raw.index('class="key-stats"')
          < home_raw.index("<h2>Discover the atlas</h2>")
          < home_raw.index('<details class="home-history"'),
          "home: map, findings, stats, discovery and expandable history")
    check("Ethnic composition, 2026 census" not in home_raw
          and "<h2>Census timeline</h2>" not in home_raw,
          "home: duplicated composition/timeline sections back")
    check("Who lives where" not in home_raw
          and "Explore the map</h2>" not in home_raw,
          "home: removed lede / old map heading still present")
    # 3.0 hero: century title, explore-since-1926 subtitle, slogan
    # secondary, then the map; no duplicated hero actions/stats
    check(home_raw.index(
              "<h1>A Century of Ethnic Diversity in Uzbekistan</h1>")
          < home_raw.index("Explore how Uzbekistan's ethnic "
                           "composition has been counted and named "
                           "since 1926.")
          < home_raw.index("One homeland, many peoples")
          < home_raw.index(
              '<h2 id="home-map-h">Ethnic composition of '
              'Uzbekistan</h2>'),
          "home: hero order must be title, subtitle, slogan, map")
    for needle in ("39,047,321", "1926–2026",
                   'aria-label="Key figures"',
                   "<h2>Discover the atlas</h2>",
                   'href="regions/">Explore by region</a>',
                   'href="communities/">Meet the communities</a>',
                   'href="explorer/">Trace a century of censuses</a>',
                   "<h2>Featured findings</h2>",
                   "Most diverse region",
                   "Strongest concentration",
                   "Largest share change between censuses",
                   "Most similar regions"):
        check(needle in home_raw, f"home: 3.0 element missing {needle!r}")
    check(home_raw.count('class="card finding"') == 5,
          "home: featured findings must be exactly five cards")
    check(home_raw.count('class="discover-grid discover-pathways"') == 1
          and home_raw.split('discover-pathways')[1]
              .split("</div>")[0].count('class="card"') >= 1,
          "home: discover pathways missing")
    stats_block = home_raw.split('class="key-stats"')[1].split("</ul>")[0]
    check(stats_block.count("<li>") == 4,
          "home: key stats must be at most four")
    # findings recomputed independently from published aggregates
    import itertools as _it
    _nsc = data["datasets"]["nsc2026"]
    def _f(region):
        reg = _nsc["regional"][region]
        sh = [v["count"] / reg["denominator"]
              for v in reg["groups"].values()]
        return 1 - sum(x * x for x in sh)
    _fby = {r: _f(r) for r in data["regions"]}
    _most = max(_fby, key=_fby.get); _least = min(_fby, key=_fby.get)
    check(_most in home_raw and f"F = {_fby[_most]:.3f}" in home_raw
          and _least in home_raw
          and f"F = {_fby[_least]:.3f}" in home_raw,
          "home: diversity finding values mismatch")
    _named = [g["id"] for g in data["groups"]
              if g["in_nsc2026"] and g["id"] != "eth_other"]
    _lq = max((_nsc["regional"][r]["groups"][g]["share_pct"]
               / _nsc["national"][g]["share_pct"], g, r)
              for g in _named for r in data["regions"])
    check(f"<strong>{_lq[0]:.2f}</strong>" in home_raw
          and _lq[2] in home_raw,
          "home: concentration finding values mismatch")
    def _comp(r):
        reg = _nsc["regional"][r]
        return {g: reg["groups"][g]["count"] / reg["denominator"]
                for g in reg["groups"]}
    _sim = max((1 - 0.5 * sum(abs(_comp(a)[g] - _comp(b)[g])
                               for g in _comp(a)), a, b)
               for a, b in _it.combinations(data["regions"], 2))
    check(f"<strong>{_sim[0]:.3f}</strong>" in home_raw
          and _sim[1] in home_raw and _sim[2] in home_raw,
          "home: similarity finding values mismatch")
    # 3.0 eight-item nav, every legacy route still linked from the
    # header (dropdowns only for Regions/Languages and
    # Trends/1939), footer provenance links, logo mark
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        raw = (ROOT / (prefix + "index.html")).read_text(
            encoding="utf-8")
        header = raw.split("</header>")[0]
        for route in ("atlas/", "regions/", "languages/",
                      "communities/", "explorer/", "trends/",
                      "districts-1939/", "compare/", "analysis/",
                      "research/", "about/"):
            check(f'href="{route}"' in header,
                  f"{prefix}home: nav route {route} missing")
        check(header.count('class="has-sub"') == 2
              and 'id="nav-toggle"' in header
              and 'class="logo"' in header,
              f"{prefix}home: dropdowns/menu/logo missing")
        footer = raw.split("<footer")[1]
        for needle in ("research/#methodology", "about/#sources",
                       "research/#corrections",
                       "github.com/Sobirbe/Ochiq-EthnoAtlas-UZ",
                       "orcid.org/0000-0002-2561-3589"):
            check(needle in footer,
                  f"{prefix}home: footer link {needle} missing")
    _nav = home_raw.split('<nav class="main"')[1].split("</nav>")[0]
    _labels = ["Home", "Interactive Atlas", "Communities", "History",
               "Compare", "Analysis", "Research &amp; Data", "About"]
    _pos = [_nav.index(f">{label}") for label in _labels]
    check(_pos == sorted(_pos),
          "home: nav order must be the 3.0 eight items")
    atlas_raw = (ROOT / "atlas/index.html").read_text(encoding="utf-8")
    check("Data coverage" in atlas_raw
          and 'id="atlas-map-block"' in atlas_raw,
          "atlas: explore map + coverage/method missing")
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        raw = (ROOT / (prefix + "index.html")).read_text(encoding="utf-8")
        check('class="source"' in raw and "#sources" in raw,
              f"{prefix}home: compact source line missing")
        reg = (ROOT / (prefix + "regions/index.html")) \
            .read_text(encoding="utf-8")
        check("/compare/" in reg,
              f"{prefix}regions: comparison workspace link missing")
        prof = (ROOT / (prefix
                + "regions/tashkent-city/index.html")) \
            .read_text(encoding="utf-8")
        check("Difference 2026" in prof or "Farq 2026" in prof
              or "Разница 2026" in prof
              or "Ayırmashılıq 2026" in prof
              or "Фарқ 2026" in prof,
              f"{prefix}region profile: national comparator missing")
    import csv as _csv
    def read_chart(rel):
        lines = [l for l in (ROOT / "downloads" / rel)
                 .read_text(encoding="utf-8").splitlines()
                 if not l.startswith("#")]
        return list(_csv.DictReader(lines))
    for rel in ("charts/home-composition-2026.csv",
                "charts/map-regional.csv",
                "charts/trends-seven-groups.csv",
                "charts/languages-mother-tongue.csv"):
        check((ROOT / "downloads" / rel).exists(),
              f"per-chart CSV missing {rel}")
        head = (ROOT / "downloads" / rel).read_text(
            encoding="utf-8")[:600]
        check("EthnoAtlas UZ" in head and "Source:" in head,
              f"{rel}: attribution header missing")
    comp = read_chart("charts/home-composition-2026.csv")
    uzb = [r for r in comp if r["group_id"] == "eth_uzbek"][0]
    check(int(uzb["count"]) == data["datasets"]["nsc2026"]
          ["national"]["eth_uzbek"]["count"],
          "home CSV: Uzbek count mismatch")
    for region in data["regions"]:
        slug_r = re.sub(r"[^a-z0-9]+", "-", region.lower()).strip("-")
        rows = read_chart(f"charts/region-{slug_r}.csv")
        check(len(rows) == 44,
              f"region CSV {region}: {len(rows)} rows != 44")
    for g in data["groups"]:
        rows = read_chart(
            f"charts/community-{g['id'].replace('eth_', '')}.csv")
        check(len(rows) == 36,
              f"community CSV {g['id']}: {len(rows)} rows != 36")
    trends_rows = read_chart("charts/trends-seven-groups.csv")
    check(len(trends_rows) == 56,
          f"trends CSV rows {len(trends_rows)} != 56")
    map_js = (ROOT / "assets/js/map.js").read_text(encoding="utf-8")
    check("URLSearchParams" in map_js and "replaceState" in map_js,
          "map.js: shareable URL state missing")
    search_js = (ROOT / "assets/js/search.js").read_text(
        encoding="utf-8")
    check("ArrowDown" in search_js and "search-index.json" in search_js,
          "search.js: keyboard/lazy-load missing")

    # --- external-review do-now: metadata, adaptive classification,
    # denominator caption, analytics, chips, corrections, ORCID ---
    import math as _m
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        home = (ROOT / (prefix + "index.html")).read_text(encoding="utf-8")
        check('id="home-map-classification"' in home
              and 'value="adaptive" selected' in home
              and 'value="fixed"' in home,
              f"{prefix}home: adaptive/fixed classification missing")
        check("orcid.org/0000-0002-2561-3589" in home,
              f"{prefix}home: ORCID footer missing")
        ana = (ROOT / (prefix + "analysis/index.html")).read_text(
            encoding="utf-8")
        check('class="status-chips"' in ana and "analysis-diversity" in ana,
              f"{prefix}analysis: chips/CSV missing")
    check("Share of each region's population" in home_raw
          and "National total" in home_raw
          and "Denominator: 39,047,321" not in home_raw,
          "home: regional denominator caption not corrected")
    check("classification" in map_js and "adaptive" in map_js
          and "National total" in map_js
          and "Denominator: 39" not in map_js,
          "map.js: classification/denominator fix missing")
    for needle in ("Dataset metadata", "13 November 2026",
                   "stat.uz/census2026", "Corrections register",
                   "120/120",
                   "Open licence confirmed by the Demoscope Weekly editor",
                   "28 December 2026",
                   "Kirill Vladimirovich Reshetnikov"):
        check(needle in research_raw, f"research lacks {needle!r}")
    about_raw = (ROOT / "about/index.html").read_text(encoding="utf-8")
    for needle in ("Citation formats", "@misc{shukurov2026ethnoatlas",
                   "orcid.org/0000-0002-2561-3589", "APA:"):
        check(needle in about_raw, f"about lacks {needle!r}")
    ana_raw = (ROOT / "analysis/index.html").read_text(encoding="utf-8")
    for needle in ("Fractionalization", "Shannon", "location quotient",
                   "Women per 100 men", "truncation lower bound",
                   "never be compared directly"):
        check(needle.lower() in ana_raw.lower(),
              f"analysis lacks {needle!r}")
    # analytics values recomputed independently
    for key in ("nsc2026", "egov2021"):
        ds = data["datasets"][key]
        rows = read_chart(f"charts/analysis-diversity-{key}.csv")
        check(len(rows) == 15, f"diversity CSV {key}: {len(rows)} rows")
        for row in rows:
            geo = row["geography"]
            if geo == "Republic of Uzbekistan":
                shares = [v["count"] / ds["denominator"]
                          for v in ds["national"].values()]
            else:
                reg = ds["regional"][geo]
                shares = [v["count"] / reg["denominator"]
                          for v in reg["groups"].values()]
            f = 1 - sum(x * x for x in shares)
            h = -sum(x * _m.log(x) for x in shares if x > 0)
            check(abs(float(row["fractionalization_F"]) - f) < 1e-6
                  and abs(float(row["shannon_H"]) - h) < 1e-6
                  and abs(float(row["effective_number_groups"])
                          - _m.exp(h)) < 1e-6
                  and int(row["categories_k"]) == len(shares),
                  f"diversity {key} {geo}: values mismatch")
    lq = read_chart("charts/analysis-location-quotients-2026.csv")
    check(len(lq) == 8 * 14, f"LQ CSV rows {len(lq)} != 112")
    for row in lq:
        ns = data["datasets"]["nsc2026"]["national"][row["group_id"]]["share_pct"]
        cell = data["datasets"]["nsc2026"]["regional"][row["geography"]]["groups"][row["group_id"]]
        check(abs(float(row["location_quotient"])
                  - cell["share_pct"] / ns) < 1e-6,
              f"LQ mismatch {row['group_id']} {row['geography']}")
    su = read_chart("charts/analysis-sex-urban-2026.csv")
    check(len(su) == 8, f"sex/urban CSV rows {len(su)} != 8")
    for row in su:
        sx = data["datasets"]["nsc2026"]["sex_national"][row["group_id"]]
        ub = data["datasets"]["nsc2026"]["urban_rural_national"][row["group_id"]]
        check(int(row["men"]) == sx["men"]
              and int(row["women"]) == sx["women"]
              and int(row["urban"]) == ub["urban"]
              and abs(float(row["women_per_100_men"])
                      - 100 * sx["women"] / sx["men"]) < 1e-4,
              f"sex/urban mismatch {row['group_id']}")
    for rel in ("atlas/index.html", "trends/index.html",
                "research/index.html", "analysis/index.html"):
        raw = (ROOT / rel).read_text(encoding="utf-8")
        check('class="status-chips"' in raw
              and "1926 · historical boundaries" in raw
              and "2026 · census, final" in raw,
              f"{rel}: dataset status chips missing")

    # --- Phase 2 Milestone 2: advanced cartography (2.4), region
    # panel (2.5), comparison engine (2.6) ---
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        for page_rel, uid in (("index.html", "home-map"),
                              ("atlas/index.html", "atlas-map")):
            raw = (ROOT / (prefix + page_rel)).read_text(encoding="utf-8")
            for suffix in ("dataset", "measure", "group",
                           "classification", "advanced",
                           "region-search", "toggle-legend",
                           "toggle-labels", "toggle-values",
                           "download-csv", "download-svg",
                           "download-png", "zoom-in", "zoom-out",
                           "zoom-reset", "fullscreen", "panel",
                           "panel-title", "panel-body",
                           "panel-profile", "panel-compare",
                           "callout", "mode-note"):
                check(f'id="{uid}-{suffix}"' in raw,
                      f"{prefix}{page_rel}: map control {suffix} missing")
            for mode in ("share", "count", "largest", "second",
                         "fractionalisation", "shannon",
                         "effective", "lq"):
                check(f'value="{mode}"' in raw,
                      f"{prefix}{page_rel}: mode {mode} missing")
            for mode in ("urban", "sex", "historical", "change"):
                check(f'value="{mode}" disabled' in raw,
                      f"{prefix}{page_rel}: unsupported mode {mode} "
                      "not disabled with reason")
            for cls in ("adaptive", "fixed", "continuous",
                        "quantile", "equal"):
                check(f'value="{cls}"' in raw,
                      f"{prefix}{page_rel}: classification {cls} missing")
            # 14 main-map circles + 7 eastern-inset duplicates;
            # exact-value labels stay main-map only
            check(raw.count('class="prop-circle"')
                  + raw.count('class="prop-circle inset-circle"') == 21
                  and raw.count('class="map-value"') == 14,
                  f"{prefix}{page_rel}: circles/value labels != 21/14")
            # 3.0 cartography: no M-codes shown, classification in
            # expandable settings, panel visible with national
            # summary by default, close button hidden until a
            # region is selected
            check(not re.search(r"[—-]\s*M0[1-9]\b|\(M1[0-2]\)", raw),
                  f"{prefix}{page_rel}: M-code label still shown")
            _adv = raw.split(f'id="{uid}-advanced"')[1] \
                .split("</details>")[0]
            check(f'id="{uid}-classification"' in _adv
                  and f'id="{uid}-region-search"' in _adv,
                  f"{prefix}{page_rel}: classification not in "
                  "expandable map settings")
            _panel = raw.split(f'id="{uid}-panel"')[1] \
                .split("</aside>")[0]
            check(" hidden" not in raw.split(
                      f'class="region-panel" id="{uid}-panel"')[1]
                      .split(">")[0]
                  and 'id="' + uid + '-panel-close" hidden' in raw
                  and any(v in _panel for v in
                          ("39,047,321", "39 047 321",
                           "39\xa0047\xa0321")),
                  f"{prefix}{page_rel}: default national panel "
                  "not visible/populated")
        for _name in ("Population share", "Population count",
                      "Largest ethnic group",
                      "Second-largest ethnic group", "Ethnic diversity",
                      "Diversity index — Shannon",
                      "Effective number of groups",
                      "Relative concentration"):
            check(f">{_name}</option>" in home_raw,
                  f"home: plain indicator name missing {_name!r}")
        _map_js = (ROOT / "assets/js/map.js").read_text(encoding="utf-8")
        for _needle in ("ArrowLeft", "ArrowRight", "Escape",
                        "fillNational", "Population share",
                        "Relative concentration"):
            check(_needle in _map_js,
                  f"map.js: 3.0 keyboard/panel/plain-name missing {_needle}")
        check("M01" not in _map_js and "M09" not in _map_js,
              "map.js: M-code labels remain")
        comp = (ROOT / (prefix + "compare/index.html")).read_text(
            encoding="utf-8")
        for cid in ("compare-dataset", "compare-r1", "compare-r2",
                    "compare-r3", "compare-r4", "compare-summary",
                    "compare-chart", "compare-table",
                    "compare-indicators", "compare-sexurban",
                    "compare-download", "compare-data",
                    "compare-message"):
            check(f'id="{cid}"' in comp,
                  f"{prefix}compare: {cid} missing")
        check("compare.js" in comp,
              f"{prefix}compare: compare.js missing")
    m = re.search(r'id="home-map-data">(.*?)</script>', home_raw, re.S)
    check(m is not None, "home: map JSON missing for M2 checks")
    if m:
        embedded = json.loads(m.group(1))
        for key, ds in data["datasets"].items():
            check(embedded["datasets"][key]["national"] ==
                  {g: ds["national"][g]["count"]
                   for g in ds["national"]},
                  f"map JSON {key}: national counts mismatch")
            check(sum(embedded["datasets"][key]["national"].values())
                  == ds["denominator"],
                  f"map JSON {key}: national sum != denominator")
        su = embedded["datasets"]["nsc2026"]["sex_urban"]
        for gid, (men, women, urban, total) in su.items():
            src = data["datasets"]["nsc2026"]["sex_national"][gid]
            check(men + women == total == src["total"]
                  and urban == data["datasets"]["nsc2026"]
                  ["urban_rural_national"][gid]["urban"],
                  f"map JSON sex/urban mismatch {gid}")
        check("sex_urban" not in embedded["datasets"]["egov2021"],
              "map JSON: 2021 estimate must not carry sex/urban")
    comp_en = (ROOT / "compare/index.html").read_text(encoding="utf-8")
    for region in ("Republic of Karakalpakstan", "Tashkent city"):
        reg = data["datasets"]["nsc2026"]["regional"][region]
        shares = [v["count"] / reg["denominator"]
                  for v in reg["groups"].values()]
        f = 1 - sum(x * x for x in shares)
        h = -sum(x * _m.log(x) for x in shares if x > 0)
        check(f"{f:.3f}" in comp_en and f"{h:.3f}" in comp_en
              and f"{_m.exp(h):.2f}" in comp_en,
              f"compare: diversity values for {region} mismatch")
        top = max(reg["groups"].items(), key=lambda kv: kv[1]["count"])
        check(f"{share1(top[1]['share_pct'])}%" in comp_en,
              f"compare: largest share for {region} mismatch")
    check("national only" in comp_en and "never compared" in comp_en,
          "compare: national-only / incompatible explanation missing")
    for needle in ("prop-circle", "DIVERGING", "jenksBreaks",
                   "requestFullscreen", "download-csv",
                   "Other ethnic groups (aggregated)"):
        check(needle in map_js, f"map.js: {needle} missing")
    compare_js = (ROOT / "assets/js/compare.js").read_text(
        encoding="utf-8")
    for needle in ("compare-r", "selectedRegions", "sex_urban",
                   "URLSearchParams"):
        check(needle in compare_js, f"compare.js: {needle} missing")

    # --- Phase 2 Milestone 3: analytical dashboard (2.7),
    # community profiles (2.8), historical explorer (2.9) ---
    # mandatory validation constants, 2026 eight categories,
    # unrounded counts
    _counts26 = [v["count"] for v in nsc["national"].values()]
    _tot26 = sum(_counts26)
    _s26 = [c / _tot26 for c in _counts26]
    _f26 = 1 - sum(x * x for x in _s26)
    _h26 = -sum(x * _m.log(x) for x in _s26 if x > 0)
    check(f"{_f26:.6f}" == "0.198868"
          and f"{_h26:.6f}" == "0.525154"
          and f"{_m.exp(_h26):.6f}" == "1.690719"
          and f"{1 - _f26:.6f}" == "0.801132",
          "2026 validation constants F/H/effective/HHI mismatch: "
          f"{_f26:.6f} {_h26:.6f} {_m.exp(_h26):.6f} "
          f"{1 - _f26:.6f}")
    for _needle in ("0.198868", "0.525154", "1.690719", "0.801132",
                    'id="diversity"', 'id="concentration"',
                    'id="urban-rural"', 'id="matrix"',
                    'id="rank-indicator-nsc2026"',
                    'id="rank-indicator-egov2021"',
                    'id="rank-table-nsc2026"',
                    'id="analysis-data"', "analysis.js",
                    "Dissimilarity D",
                    "must not be read as residential segregation",
                    "truncation lower bound",
                    "never be compared directly",
                    "explorer/"):
        check(_needle in ana_raw,
              f"analysis M3 lacks {_needle!r}")
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        _ana = (ROOT / (prefix + "analysis/index.html")) \
            .read_text(encoding="utf-8")
        check('id="analysis-data"' in _ana
              and "analysis.js" in _ana
              and 'id="rank-chart-nsc2026"' in _ana,
              f"{prefix}analysis: M3 workspace missing")
        _exp = (ROOT / (prefix + "explorer/index.html")) \
            .read_text(encoding="utf-8")
        for _cid in ("explorer-mode-original",
                     "explorer-mode-harmonised",
                     "explorer-mode-geography", "explorer-year",
                     "explorer-group", "explorer-comparable",
                     "explorer-search", "explorer-prev",
                     "explorer-next", "explorer-readout",
                     "explorer-data"):
            check(f'id="{_cid}"' in _exp,
                  f"{prefix}explorer: {_cid} missing")
        check("explorer.js" in _exp,
              f"{prefix}explorer: explorer.js missing")
    check('value="geography" disabled' in
          (ROOT / "explorer/index.html").read_text(
              encoding="utf-8"),
          "explorer: harmonised geography must be disabled")
    # analytics CSVs recomputed independently
    def _indices_of(counts):
        total = sum(counts)
        shares = sorted((c / total for c in counts), reverse=True)
        hhi = sum(x * x for x in shares)
        h = -sum(x * _m.log(x) for x in shares if x > 0)
        return (1 - hhi, h, _m.exp(h), hhi, shares[0],
                sum(shares[:3]), sum(shares[:5]))
    for key in ("nsc2026", "egov2021"):
        ds = data["datasets"][key]
        for row in read_chart(f"charts/analysis-diversity-{key}.csv"):
            geo = row["geography"]
            counts = ([v["count"] for v in ds["national"].values()]
                      if geo == "Republic of Uzbekistan" else
                      [v["count"] for v in
                       ds["regional"][geo]["groups"].values()])
            idx = _indices_of(counts)
            check(abs(float(row["hhi"]) - idx[3]) < 1e-6
                  and abs(float(row["cr1"]) - idx[4]) < 1e-6
                  and abs(float(row["cr3"]) - idx[5]) < 1e-6
                  and abs(float(row["cr5"]) - idx[6]) < 1e-6
                  and abs(float(row["hhi"])
                          + float(row["fractionalization_F"])
                          - 1) < 2e-6,
                  f"diversity HHI/CR {key} {geo}: mismatch")
        conc = read_chart(f"charts/analysis-concentration-{key}.csv")
        check(len(conc) == len(ds["national"]),
              f"concentration CSV {key}: {len(conc)} rows")
        for row in conc:
            gid = row["group_id"]
            total = ds["national"][gid]["count"]
            counts = {r: ds["regional"][r]["groups"][gid]["count"]
                      for r in data["regions"]}
            ranked = sorted(counts.values(), reverse=True)
            rest = ds["denominator"] - total
            d = 0.5 * sum(
                abs(counts[r] / total
                    - (ds["regional"][r]["denominator"]
                       - counts[r]) / rest)
                for r in data["regions"])
            check(abs(float(row["cr1"]) - ranked[0] / total) < 1e-6
                  and abs(float(row["cr3"])
                          - sum(ranked[:3]) / total) < 1e-6
                  and abs(float(row["cr5"])
                          - sum(ranked[:5]) / total) < 1e-6
                  and abs(float(row["dissimilarity_D"]) - d) < 1e-6,
                  f"concentration {key} {gid}: CR/D mismatch")
        heat = read_chart(f"charts/analysis-heatmap-share-{key}.csv")
        check(len(heat) == 14 * len(ds["national"]),
              f"heatmap CSV {key}: {len(heat)} rows")
        for row in heat:
            cell = ds["regional"][row["geography"]]["groups"][
                row["group_id"]]
            check(int(row["count"]) == cell["count"]
                  and abs(float(row["share_pct"])
                          - cell["share_pct"]) < 1e-6,
                  f"heatmap {key} {row['group_id']} "
                  f"{row['geography']}: mismatch")
    lq21 = read_chart("charts/analysis-location-quotients-2021.csv")
    check(len(lq21) == 22 * 14, f"LQ 2021 CSV rows {len(lq21)}")
    for row in lq21:
        ns = egov["national"][row["group_id"]]["share_pct"]
        cell = egov["regional"][row["geography"]]["groups"][
            row["group_id"]]
        check(abs(float(row["location_quotient"])
                  - cell["share_pct"] / ns) < 1e-6,
              f"LQ 2021 mismatch {row['group_id']} "
              f"{row['geography']}")
    curves = read_chart(
        "charts/analysis-concentration-curves-2026.csv")
    check(len(curves) == 7 * 15,
          f"concentration curves CSV rows {len(curves)}")
    for gid in {r["group_id"] for r in curves}:
        rows_g = [r for r in curves if r["group_id"] == gid]
        check(abs(float(rows_g[-1]["cumulative_group_share"]) - 1)
              < 1e-6
              and abs(float(rows_g[-1]
                            ["cumulative_population_share"]) - 1)
              < 1e-6
              and all(float(a["cumulative_group_share"])
                      <= float(b["cumulative_group_share"]) + 1e-9
                      for a, b in zip(rows_g, rows_g[1:])),
              f"concentration curve {gid}: not cumulative to 1")
    hist_idx = read_chart("charts/analysis-historical-indices.csv")
    check(len(hist_idx) == 8,
          f"historical indices CSV rows {len(hist_idx)}")
    _hist_by_year = {c["year"]: c for c in hist["censuses"]}
    for row in hist_idx:
        year = int(row["year"])
        if year in _hist_by_year:
            idx = _indices_of([r["count"] for r in
                               _hist_by_year[year]["rows"]])
            check(int(row["categories_k"])
                  == _hist_by_year[year]["categories"]
                  and abs(float(row["fractionalization_F"])
                          - idx[0]) < 1e-6
                  and abs(float(row["shannon_H"]) - idx[1]) < 1e-6,
                  f"historical indices {year}: mismatch")
    # community profiles (2.8): summary, names, concentration,
    # references on all 22; latest figure honest per group
    for g in data["groups"]:
        gid = g["id"]
        raw = (ROOT / f"communities/{gid.replace('eth_', '')}"
               "/index.html").read_text(encoding="utf-8")
        for needle in ('aria-label="Profile summary"',
                       "<h2>Names and labels</h2>",
                       "Leading regions by count",
                       "Leading regions by share",
                       "<h2>References and downloads</h2>",
                       "Dissimilarity D compares",
                       f"community-{gid.replace('eth_', '')}.csv"):
            check(needle in raw,
                  f"profile {gid}: M3 section lacks {needle!r}")
        raw = " ".join(raw.split())
        if gid in nsc["national"]:
            check(f"{nsc['national'][gid]['count']:,}" in raw
                  and "Latest separately published population — "
                      "2026 census (final results)" in raw,
                  f"profile {gid}: latest 2026 figure missing")
        else:
            check(f"{egov['national'][gid]['count']:,}" in raw
                  and "Latest separately published population — "
                      "2021 administrative estimate (not a "
                      "census)" in raw
                  and "not separately published in the 2026 "
                      "census final tables by sex" in raw,
                  f"profile {gid}: latest must be 2021, never a "
                  "fabricated 2026 figure")
    korean = (ROOT / "communities/korean/index.html") \
        .read_text(encoding="utf-8")
    check("174,210" in korean and "never zero" in korean,
          "korean profile: 2021 figure / truncation note missing")
    other_p = (ROOT / "communities/other/index.html") \
        .read_text(encoding="utf-8")
    check("residual aggregate, not a community" in other_p
          and "not a language community" in other_p,
          "other profile: residual must never read as a community")
    # historical explorer (2.9): embedded observations + statuses
    exp_raw = (ROOT / "explorer/index.html").read_text(
        encoding="utf-8")
    for needle in ("1897 is a documented gap",
                   "mother tongue, not nationality",
                   "Harmonised geography",
                   "Boundary research register",
                   "reports/boundary_research_register.md",
                   "Comparable only (direct)",
                   "never filled, split, interpolated"):
        check(needle in exp_raw, f"explorer lacks {needle!r}")
    m = re.search(r'id="explorer-data">(.*?)</script>', exp_raw,
                  re.S)
    check(m is not None, "explorer: embedded data missing")
    if m:
        exp = json.loads(m.group(1))
        check([y["year"] for y in exp["years"]]
              == [1897, 1926, 1939, 1959, 1970, 1979, 1989,
                  2021, 2026],
              "explorer: year stops wrong")
        check(exp["years"][0]["denominator"] is None
              and exp["original"]["1897"] == [],
              "explorer: 1897 must be a gap with no values")
        harm = exp["harmonised"]
        check(harm["eth_kazakh"]["1926"][2] == "partial"
              and harm["eth_kazakh"]["1926"][3] == "Казаки",
              "explorer: 1926 Kazakh partial/«Казаки» wrong")
        check(harm["eth_tatar"]["1959"][2] == "partial"
              and harm["eth_jewish"]["1959"][2] == "partial",
              "explorer: 1959 aggregates must be partial")
        check(harm["eth_lyuli"]["1939"][2] == "incompatible"
              and harm["eth_lyuli"]["1939"][0] is None,
              "explorer: Lyuli historical must be incompatible")
        check(harm["eth_other"]["2026"][2] == "incompatible"
              and harm["eth_korean"]["2026"][2] == "insufficient"
              and harm["eth_korean"]["2026"][0] is None,
              "explorer: residual/truncated status wrong")
        check(harm["eth_uzbek"]["1989"][2] == "direct"
              and harm["eth_uzbek"]["2021"][2] == "partial"
              and harm["eth_uzbek"]["2026"][2] == "partial"
              and harm["eth_azerbaijani"]["1926"][2]
              == "insufficient",
              "explorer: direct/partial/insufficient rules wrong")
        for census in hist["censuses"]:
            check(len(exp["original"][str(census["year"])])
                  == census["categories"],
                  f"explorer: original {census['year']} rows")
        check(len(exp["original"]["2021"]) == 22
              and len(exp["original"]["2026"]) == 8,
              "explorer: original 2021/2026 row counts wrong")
    exp_csv = read_chart("charts/explorer-harmonised.csv")
    check(len(exp_csv) == 22 * 9,
          f"explorer CSV rows {len(exp_csv)} != 198")
    check(all(r["count"] == "" for r in exp_csv
              if r["year"] == "1897"),
          "explorer CSV: 1897 must carry no counts")
    register = ROOT.parent / "reports" / \
        "boundary_research_register.md"
    check(register.exists()
          and "No unverified geometry is published"
          in register.read_text(encoding="utf-8"),
          "boundary research register missing/incomplete")


    # --- Phase 2.10-2.12: i18n parity, search, research centre ---
    dicts = {}
    for lang in ("uz", "uz-cyrl", "ru", "kaa"):
        dicts[lang] = json.loads((ROOT / "locales" /
            f"strings_{lang}.json").read_text(encoding="utf-8"))
    check(len({len(d) for d in dicts.values()}) == 1,
          "i18n: dictionary sizes differ across languages")
    check(set(dicts["uz"]) == set(dicts["uz-cyrl"])
          == set(dicts["ru"]) == set(dicts["kaa"]),
          "i18n: dictionary keys differ across languages")
    # terminology consistency: one Uzbek term per concept
    check(not any("kvotsient" in v or "fraksiyalani" in v.lower()
                  for v in dicts["uz"].values()),
          "i18n: Uzbek terminology drift (kvotsient/fraksiyalaniş)")
    # stable ids: no translated URL parameter values anywhere
    site_js = (ROOT / "assets/js/site.js").read_text(encoding="utf-8")
    check("__ethnoLangHref" in site_js and "rank_nsc2026" in site_js,
          "site.js: language-switch state preservation missing")
    analysis_js = (ROOT / "assets/js/analysis.js").read_text(
        encoding="utf-8")
    check("rank_" in analysis_js and "URLSearchParams" in analysis_js,
          "analysis.js: URL state missing")
    idx = json.loads((ROOT / "assets/search-index.json")
                     .read_text(encoding="utf-8"))["entries"]
    from collections import Counter as _Counter
    types = _Counter(e["type"] for e in idx)
    check(types["indicator"] >= 11 and types["publication"] >= 30,
          f"search index indicator/publication types: {dict(types)}")
    korean = [e for e in idx if e["url"] == "communities/korean/"][0]
    check(any("корейцы" in a.lower() for a in korean["a"]),
          "search: historical published label alias missing (Koreans)")
    lyuli = [e for e in idx if e["url"] == "communities/lyuli/"][0]
    check(not any("цыгане" in a.lower() for a in lyuli["a"]),
          "search: non-equated label «цыгане» must not alias Lyuli")
    check("score" in search_js and "indicator" in search_js
          and "publication" in search_js,
          "search.js: ranking/grouped types missing")
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        res = (ROOT / (prefix + "research/index.html")).read_text(
            encoding="utf-8")
        for anchor in ('id="downloads"', 'id="correspondence"',
                       'id="boundaries"', 'id="publications"',
                       'id="revisions"', 'id="corrections"',
                       'id="cite"', 'id="url-parameters"',
                       'id="integrity"', "source_registry.csv",
                       "manifest.csv",
                       "region_boundaries.geojson",
                       "data_dictionary.csv",
                       "classification_correspondence.csv"):
            check(anchor in res,
                  f"{prefix}research: M4 element missing {anchor}")
        check("10.5281" not in res and "zenodo.org/record" not in res,
              f"{prefix}research: invented DOI/Zenodo deposit")
    geo = json.loads((ROOT / "downloads/region_boundaries.geojson")
                     .read_text(encoding="utf-8"))
    check(geo["type"] == "FeatureCollection"
          and len(geo["features"]) == 14
          and all("ODbL" in f["properties"]["licence"]
                  and "OpenStreetMap" in f["properties"]["attribution"]
                  for f in geo["features"]),
          "GeoJSON: 14 features with ODbL attribution required")
    check(all(f["geometry"]["type"] == "MultiPolygon"
              and f["geometry"]["coordinates"]
              for f in geo["features"]),
          "GeoJSON: empty geometry")
    # dissolved geometry: GeoJSON rings are exactly the stored
    # region rings, with holes grouped into their outer polygon
    # (Tashkent Region carries the Tashkent-city hole), and the
    # geometry note states the dissolve, not retained internals
    _bounds = json.loads((ROOT / "data" / "region_boundaries.json")
                         .read_text(encoding="utf-8"))
    _geo_rings = sum(len(poly) for f in geo["features"]
                     for poly in f["geometry"]["coordinates"])
    _src_rings = sum(len(r["rings"])
                     for r in _bounds["regions"].values())
    check(_geo_rings == _src_rings,
          f"GeoJSON: {_geo_rings} rings, boundaries file has "
          f"{_src_rings}")
    check(any(len(poly) > 1 for f in geo["features"]
              for poly in f["geometry"]["coordinates"]),
          "GeoJSON: no polygon carries a hole ring")
    check(all("dissolved" in f["properties"]["geometry_note"]
              and "undissolved" not in f["properties"]["geometry_note"]
              for f in geo["features"]),
          "GeoJSON: geometry_note must state dissolved rings")
    for rel in ("downloads/data_dictionary.csv",
                "downloads/classification_correspondence.csv"):
        check((ROOT / rel).exists() and
              (ROOT / rel).stat().st_size > 500,
              f"M4 export missing/small: {rel}")
    corr = (ROOT / "downloads/classification_correspondence.csv") \
        .read_text(encoding="utf-8")
    check("unresolved" in corr and "mapping_status" in corr,
          "correspondence CSV: unresolved must stay explicit")
    # No binary download links: XLSX (and any non-text target)
    # cannot be pushed through the UTF-8-only push route, so a
    # linked binary passes locally and breaks CI. Guard the class,
    # not just the instance: every internal href target must be a
    # UTF-8-decodable text file, and no .xlsx may be linked or
    # present under downloads/.
    check(not list((ROOT / "downloads").glob("*.xlsx")),
          "downloads/: .xlsx present — binary downloads are not "
          "pushable; CSV opens in spreadsheet software")
    for path in pages:
        rel = path.relative_to(ROOT)
        for href in parsed_pages[path.resolve()].links:
            target, _frag = resolve(path, href)
            if target is None or not target.exists() \
                    or target.is_dir():
                continue
            check(target.suffix.lower() != ".xlsx",
                  f"{rel}: XLSX download link {href!r}")
            try:
                target.read_text(encoding="utf-8")
                decodable = True
            except (UnicodeDecodeError, ValueError):
                decodable = False
            check(decodable,
                  f"{rel}: link target not UTF-8 text {href!r}")
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        res = (ROOT / (prefix + "research/index.html")).read_text(
            encoding="utf-8")
        check(".xlsx" not in res.lower(),
              f"{prefix}research: XLSX promised/linked")
    cff = ROOT.parent / "CITATION.cff"
    zen = ROOT.parent / ".zenodo.json"
    check(cff.exists() and "doi:" not in cff.read_text(encoding="utf-8"),
          "CITATION.cff missing or carries a DOI")
    check(zen.exists() and "no DOI" in zen.read_text(encoding="utf-8"),
          ".zenodo.json missing or DOI status unstated")
    css = (ROOT / "assets/css/site.css").read_text(encoding="utf-8")
    check("minmax(0,1fr)" in css and "@media print" in css
          and "prefers-reduced-motion" in css,
          "css: M4 overflow/print/reduced-motion rules missing")
    # Karakalpak pending-review label on every KAA page
    for page_path in pages:
        rel = page_path.relative_to(ROOT).as_posix()
        if rel.startswith("kaa/"):
            raw = page_path.read_text(encoding="utf-8")
            check("mashina" in raw and "tekseriliwi" in raw,
                  f"{rel}: Karakalpak pending-review label missing")


    # --- EthnoAtlas 3.0 P7: Analysis tab workspace ---
    _tabs = ("overview", "diversity", "concentration",
             "composition", "similarity", "urbanisation",
             "gender", "historical")
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        _ana = (ROOT / (prefix + "analysis/index.html")) \
            .read_text(encoding="utf-8")
        check('role="tablist"' in _ana
              and _ana.count('role="tab"') == 8
              and _ana.count('role="tabpanel"') == 8
              and _ana.count('class="main-finding"') == 8
              and _ana.count('class="method-note"') >= 8,
              f"{prefix}analysis: P7 tabs/findings/methods missing")
        for _tab in _tabs:
            check(f'data-tab="{_tab}"' in _ana
                  and f'data-panel="{_tab}"' in _ana
                  and f'id="tab-{_tab}"' in _ana
                  and f'href="#{_tab}"' in _ana,
                  f"{prefix}analysis: tab {_tab} missing")
        # no-JS fallback: panels server-rendered visible, never
        # pre-hidden; tab links are plain anchors
        check('data-panel="overview">' in _ana
              and ' hidden data-panel' not in _ana
              and 'data-panel="historical" hidden' not in _ana,
              f"{prefix}analysis: panels must render without JS")
        for _legacy in ('id="matrix"', 'id="urban-rural"',
                        'id="diversity"', 'id="concentration"'):
            check(_legacy in _ana,
                  f"{prefix}analysis: legacy anchor {_legacy} lost")
    for _needle in ("Simpson diversity is fractionalization",
                    "identical to F by",
                    "never be counted as independent evidence",
                    "Jensen–Shannon divergence",
                    "Most similar", "Least similar",
                    "percentage points (pp)",
                    "Never compare 2021 with 2026 diversity",
                    "0.198868", "0.525154", "1.690719", "0.801132",
                    "analysis-similarity-2026.csv",
                    "analysis-similarity-national-2026.csv",
                    "analysis-pp-change-1989-2026.csv"):
        check(_needle in ana_raw, f"analysis P7 lacks {_needle!r}")
    check("activateTab" in analysis_js
          and "hashchange" in analysis_js
          and "ArrowRight" in analysis_js
          and '"urban-rural": "urbanisation"' in analysis_js
          and 'matrix: "composition"' in analysis_js,
          "analysis.js: tab/hash/keyboard/legacy handling missing")
    check(".analysis-tabs" in css
          and ".analysis-panel[hidden]" in css
          and ".main-finding" in css,
          "css: P7 tab workspace rules missing")
    # similarity + JSD recomputed independently, all 91 pairs
    def _comp(ds, region):
        reg = ds["regional"][region]
        return {g: v["count"] / reg["denominator"]
                for g, v in reg["groups"].items()}
    def _sim(p, q):
        return 1 - 0.5 * sum(abs(p[g] - q[g]) for g in p)
    def _jsd(p, q):
        m = {g: (p[g] + q[g]) / 2 for g in p}
        return 0.5 * sum(
            (p[g] * _m.log(p[g] / m[g]) if p[g] > 0 else 0)
            + (q[g] * _m.log(q[g] / m[g]) if q[g] > 0 else 0)
            for g in p)
    _sim_rows = read_chart("charts/analysis-similarity-2026.csv")
    check(len(_sim_rows) == 91,
          f"similarity CSV rows {len(_sim_rows)} != 91")
    _pairs = []
    for row in _sim_rows:
        _p = _comp(nsc, row["territorial_unit_a"])
        _q = _comp(nsc, row["territorial_unit_b"])
        _pairs.append((_sim(_p, _q), row["territorial_unit_a"],
                       row["territorial_unit_b"]))
        check(abs(float(row["composition_similarity"])
                  - _sim(_p, _q)) < 1e-6
              and abs(float(row["jensen_shannon_divergence"])
                      - _jsd(_p, _q)) < 1e-6
              and int(row["categories_k"]) == 8,
              f"similarity mismatch {row['territorial_unit_a']} "
              f"{row['territorial_unit_b']}")
    _most = max(_pairs)
    _least = min(_pairs)
    check(f"{_most[0]:.3f}" in ana_raw
          and f"{_least[0]:.3f}" in ana_raw
          and _most[1] in ana_raw and _least[1] in ana_raw,
          "analysis: most/least similar pair values not on page")
    _nat_comp = {g: v["count"] / nsc["denominator"]
                 for g, v in nsc["national"].items()}
    for row in read_chart(
            "charts/analysis-similarity-national-2026.csv"):
        _p = _comp(nsc, row["territorial_unit"])
        check(abs(float(row["composition_similarity"])
                  - _sim(_p, _nat_comp)) < 1e-6
              and abs(float(row["jensen_shannon_divergence"])
                      - _jsd(_p, _nat_comp)) < 1e-6,
              f"similarity-vs-national mismatch "
              f"{row['territorial_unit']}")
    # pp change recomputed; Simpson column identical to F
    _c1989 = max(hist["censuses"], key=lambda c: c["year"])
    _s1989 = {r["group_id"]: r["share_pct"]
              for r in _c1989["rows"] if r.get("group_id")}
    _pp_rows = read_chart("charts/analysis-pp-change-1989-2026.csv")
    check(len(_pp_rows) == 7, f"pp CSV rows {len(_pp_rows)} != 7")
    for row in _pp_rows:
        gid = row["group_id"]
        check(abs(float(row["share_1989_pct"]) - _s1989[gid]) < 1e-6
              and abs(float(row["change_pp"])
                      - (nsc["national"][gid]["share_pct"]
                         - _s1989[gid])) < 1e-6,
              f"pp change mismatch {gid}")
    for _key in ("nsc2026", "egov2021"):
        for row in read_chart(
                f"charts/analysis-diversity-{_key}.csv"):
            check(row["simpson_diversity_equals_F"]
                  == row["fractionalization_F"],
                  f"Simpson must equal F exactly ({_key})")
    for row in read_chart("charts/analysis-historical-indices.csv"):
        check(row["simpson_diversity_equals_F"]
              == row["fractionalization_F"],
              "historical Simpson must equal F exactly")
    _ind_urls = {e["url"] for e in idx if e["type"] == "indicator"}
    check({"analysis/#diversity", "analysis/#concentration",
           "analysis/#similarity", "analysis/#historical"}
          <= _ind_urls,
          f"search: indicator tab deep links missing {_ind_urls}")


    # ---- 3.0 Milestone 3: P5 communities, P4 history, P6 compare
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        _dir = (ROOT / (prefix + "communities/index.html")) \
            .read_text(encoding="utf-8")
        for _cid in ("community-search", "community-sort",
                     "community-history",
                     "community-concentration",
                     "community-list", "community-status"):
            check(f'id="{_cid}"' in _dir,
                  f"{prefix}communities: {_cid} missing")
        check("communities.js" in _dir
              and _dir.count("data-community-card") == 22,
              f"{prefix}communities: directory cards/JS missing")
        _exp3 = (ROOT / (prefix + "explorer/index.html")) \
            .read_text(encoding="utf-8")
        for _cid in ("explorer-timeline", "explorer-play",
                     "explorer-measure-share",
                     "explorer-measure-count",
                     "explorer-compare-year", "explorer-compare"):
            check(f'id="{_cid}"' in _exp3,
                  f"{prefix}explorer M3: {_cid} missing")
        check(_exp3.count("timeline-stop") >= 9,
              f"{prefix}explorer M3: timeline stops missing")
        _comp3 = (ROOT / (prefix + "compare/index.html")) \
            .read_text(encoding="utf-8")
        for _cid in ("compare-national-btn", "compare-national",
                     "compare-national-body",
                     "compare-similarity", "compare-pp",
                     "compare-2126"):
            check(f'id="{_cid}"' in _comp3,
                  f"{prefix}compare M3: {_cid} missing")
    _dir_en = (ROOT / "communities/index.html") \
        .read_text(encoding="utf-8")
    check("koreys" in _dir_en and "корейцы" in _dir_en,
          "directory: documented aliases missing from search")
    _lyuli_card = [c for c in _dir_en.split("data-community-card")
                   if "Lyuli" in c[:400]]
    check(_lyuli_card and "цыгане" not in _lyuli_card[0][:900],
          "directory: «цыгане» must not be a Lyuli alias")
    for _val in ('value="population"', 'value="alpha"',
                 'value="series"', 'value="none"',
                 'value="2026"', 'value="2021"',
                 'value="high"', 'value="medium"',
                 'value="low"'):
        check(_val in _dir_en,
              f"directory: control option {_val} missing")
    # profiles: discrete markers, ranking bars, benchmarks, related
    for g in data["groups"]:
        gid = g["id"]
        raw = (ROOT / f"communities/{gid.replace('eth_', '')}"
               "/index.html").read_text(encoding="utf-8")
        check("Related communities" in raw
              and "Peak relative concentration" in raw
              and "Rank by population" in raw
              and "Ranking bars:" in raw,
              f"profile {gid}: M3 sections missing")
        if gid in ("eth_other", "eth_lyuli"):
            check("discrete markers only" not in raw,
                  f"profile {gid}: no marker series may be drawn")
        else:
            check("discrete markers only" in raw
                  and "never connected" in raw,
                  f"profile {gid}: discrete history markers missing")
        if gid in nsc["national"]:
            check("National benchmark: urban share" in raw
                  and "National benchmark: women per 100 men"
                  in raw,
                  f"profile {gid}: national benchmarks missing")
    # related criterion recomputed: Korean closest is Tatars
    def _dist(gid):
        _t = egov["national"][gid]["count"]
        return [egov["regional"][r]["groups"][gid]["count"] / _t
                for r in data["regions"]]
    _rel = sorted(
        ((1 - 0.5 * sum(abs(a - b) for a, b in
                        zip(_dist("eth_korean"), _dist(g["id"]))),
          g["label"]) for g in data["groups"]
         if g["id"] not in ("eth_korean", "eth_other")),
        reverse=True)
    _kor = (ROOT / "communities/korean/index.html") \
        .read_text(encoding="utf-8")
    check(_rel[0][1] == "Tatars"
          and f"{_rel[0][0]:.3f}" in _kor
          and "not a claim of linguistic"
          in " ".join(_kor.split()),
          "related: distribution criterion/value/disclaimer wrong")
    # history storytelling + compare-observations default
    _exp_en = (ROOT / "explorer/index.html") \
        .read_text(encoding="utf-8")
    for _needle in ("Reading a century of published observations",
                    "What the published record shows",
                    "Where the record breaks",
                    "What it does not show",
                    "Compare observations",
                    "documented gap",
                    "interpolates nothing",
                    "never drawn on modern boundaries"):
        check(_needle in _exp_en,
              f"explorer M3 lacks {_needle!r}")
    _u89 = [r for c in hist["censuses"] if c["year"] == 1989
            for r in c["rows"] if r.get("group_id") == "eth_uzbek"][0]
    _diff = nsc["national"]["eth_uzbek"]["share_pct"] \
        - _u89["share_pct"]
    check(f"{_diff:+.1f}" in _exp_en
          and "not a measured rate of change" in _exp_en,
          "explorer compare: 2026 vs 1989 arithmetic diff wrong")
    _exp_js = (ROOT / "assets/js/explorer.js") \
        .read_text(encoding="utf-8")
    check("requestAnimationFrame" not in _exp_js
          and "setInterval" in _exp_js
          and "prefers-reduced-motion" in _exp_js,
          "explorer.js: play must step discretely, reduced-motion safe")
    # compare: similarity / pp / national / 2021-2026 recomputed
    _comp_en = (ROOT / "compare/index.html") \
        .read_text(encoding="utf-8")
    _a, _b = data["regions"][0], data["regions"][13]
    _sim_ab = _sim(_comp(nsc, _a), _comp(nsc, _b))
    _sim_an = _sim(_comp(nsc, _a),
                   {g: v["count"] / nsc["denominator"]
                    for g, v in nsc["national"].items()})
    check(f"{_sim_ab:.3f}" in _comp_en
          and f"{_sim_an:.3f}" in _comp_en,
          "compare M3: similarity values missing/wrong")
    _pp = (nsc["regional"][_b]["groups"]["eth_uzbek"]["share_pct"]
           - nsc["regional"][_a]["groups"]["eth_uzbek"]
           ["share_pct"])
    check(f"{_pp:+.1f}" in _comp_en
          and "Differences in percentage points" in _comp_en,
          "compare M3: pp difference missing/wrong")
    check("How does my region compare with Uzbekistan?"
          in _comp_en
          and "Second-largest published group" in _comp_en
          and "not measured" in _comp_en
          and "demographic change" in _comp_en,
          "compare M3: national button/second/2126 warning missing")
    _d2126 = (nsc["regional"][_a]["groups"]["eth_karakalpak"]
              ["share_pct"]
              - egov["regional"][_a]["groups"]["eth_karakalpak"]
              ["share_pct"])
    check(f"{_d2126:+.1f}" in _comp_en,
          "compare M3: 2021-2026 arithmetic difference wrong")
    _reg = (ROOT / "regions/tashkent-city/index.html") \
        .read_text(encoding="utf-8")
    check("compare/?regions=tashkent-city" in _reg
          and "national=1" in _reg
          and "How does my region compare with Uzbekistan?"
          in _reg,
          "region profile: national-compare button missing")
    _comp_js = (ROOT / "assets/js/compare.js") \
        .read_text(encoding="utf-8")
    for _needle in ("renderSimilarity", "renderPp",
                    "renderNational", "render2126",
                    "nationalOpen", "arithmetic_difference_pp"):
        check(_needle in _comp_js,
              f"compare.js M3: {_needle} missing")
    _comm_js = (ROOT / "assets/js/communities.js") \
        .read_text(encoding="utf-8")
    for _needle in ("data-search", "data-population",
                    "data-history", "data-concentration"):
        check(_needle in _comm_js,
              f"communities.js: {_needle} missing")


    # --- 3.0 Milestone 4: P8 About accordion + essential labels,
    # P9 dark, P10 language dropdown/remember, P11 fuzzy search,
    # P12 registry/manifest/duplicates/downloads verification ---
    import hashlib as _hl
    for prefix in ("", "uz/", "uz-cyrl/", "ru/", "kaa/"):
        ab = (ROOT / (prefix + "about/index.html")).read_text(
            encoding="utf-8")
        for sec in ("project", "researcher", "archive",
                    "methodology", "comparability", "limitations",
                    "ethics", "licensing", "citation", "revisions",
                    "contact"):
            check(f'<details class="about-section" id="{sec}"' in ab,
                  f"{prefix}about: accordion section {sec} missing")
        for anchor in ('id="sources"', 'id="demoscope-reference"',
                       'id="notes-on-use"', 'id="cite"',
                       'id="cite-dataset"', 'id="cite-output"',
                       "research.js",
                       "orcid.org/0000-0002-2561-3589",
                       "ussr_nac_39_ra.xls"):
            check(anchor in ab,
                  f"{prefix}about: M4 element missing {anchor}")
    site_js = (ROOT / "assets/js/site.js").read_text(encoding="utf-8")
    for needle in ("ethno-theme", "ethno-lang", "data-root-home",
                   "rootRedirectTarget", "data-theme-toggle",
                   "lang-menu"):
        check(needle in site_js, f"site.js: {needle} missing (M4)")
    search_js = (ROOT / "assets/js/search.js").read_text(
        encoding="utf-8")
    for needle in ("editDistance", "termFuzzy", "fuzzyCap"):
        check(needle in search_js,
              f"search.js: {needle} missing (P11)")
    css_m4 = (ROOT / "assets/css/site.css").read_text(encoding="utf-8")
    for needle in ('[data-theme="dark"]', '[data-theme="light"]',
                   "--blue:#175E9E", "--blue:#8FC1EA",
                   ".lang-menu", ".about-section", ".theme-toggle"):
        check(needle in css_m4, f"site.css: {needle} missing (M4)")
    # M5 QA guards (2026-12-28): classification select in Map
    # settings keeps the 44px map-control target size, and the
    # language dropdown anchors to .header-tools (position:static
    # on .lang-menu) so it cannot clip off-screen at ~844px.
    check(".map-advanced-grid select" in css_m4,
          "site.css: classification select lost map-control "
          "styling/target size (M5)")
    check(".lang-menu{position:static" in css_m4,
          "site.css: lang-menu must stay position:static (M5)")
    check(".nav-toggle-label{position:absolute" not in css_m4,
          "site.css: mobile menu label must not be absolutely "
          "positioned over header controls (M5)")
    # essential labels only outside About/Research: no long
    # source paragraphs (Demoscope named only in About/Research/
    # downloads, licence blocks already guarded above)
    for path in pages:
        rel = path.relative_to(ROOT)
        parts = rel.parts[1:] if rel.parts[0] in (
            "uz", "uz-cyrl", "ru", "kaa") else rel.parts
        if parts[0] in ("about", "research"):
            continue
        raw = path.read_text(encoding="utf-8")
        check("Source: Demoscope" not in raw
              and "Source: NSC" not in raw
              and "Source: data.egov" not in raw,
              f"{rel}: long source label back (P8)")
    # source registry: 5 datasets, version + licence + provenance
    def read_dl(rel):
        lines = [ln for ln in (ROOT / "downloads" / rel)
                 .read_text(encoding="utf-8").splitlines()
                 if not ln.startswith("#")]
        return list(csv.DictReader(lines))
    registry = read_dl("source_registry.csv")
    check([r["dataset"] for r in registry] ==
          ["nsc2026", "egov2021", "historical_national",
           "districts_1939", "region_boundaries"],
          "source_registry: dataset rows wrong")
    for r in registry:
        check(r["dataset_version"] == "0.7.0" and r["licence"]
              and r["provenance"] and r["validation"]
              and r["source_url"].startswith("http"),
              f"source_registry: incomplete row {r['dataset']}")
    demo_row = [r for r in registry
                if r["dataset"] == "historical_national"][0]
    check("open licence" in demo_row["licence"]
          and "not CC BY" in demo_row["licence"],
          "source_registry: Demoscope licence wording wrong")
    # manifest: every download file listed, hashes verify
    manifest = read_dl("manifest.csv")
    listed = {r["file"]: r for r in manifest}
    actual = {f.relative_to(ROOT / "downloads").as_posix()
              for f in (ROOT / "downloads").rglob("*")
              if f.is_file() and f.name != "manifest.csv"}
    check(set(listed) == actual,
          "manifest: file list differs from downloads/")
    for rel, r in listed.items():
        data_bytes = (ROOT / "downloads" / rel).read_bytes()
        check(int(r["bytes"]) == len(data_bytes)
              and r["sha256"] == _hl.sha256(data_bytes).hexdigest(),
              f"manifest: checksum mismatch {rel}")
    # duplicate detection: keys in canonical downloads, full rows
    # in every chart CSV; attribution header in every export
    pub = read_dl("published_aggregates.csv")
    keys = [(r["dataset"], r["geography"], r["group_id"],
             r["measure"]) for r in pub]
    check(len(keys) == len(set(keys)),
          "published_aggregates: duplicate keys")
    hist_rows = read_dl("historical_national.csv")
    hcols = list(hist_rows[0].keys())
    hkey = [c for c in hcols if c in
            ("census_year", "year", "original_label", "group_id",
             "geography")]
    hkeys = [tuple(r[c] for c in hkey) for r in hist_rows]
    check(len(hkeys) == len(set(hkeys)),
          f"historical_national: duplicate keys {hkey}")
    dist_rows = read_dl("districts_1939.csv")
    dcols = list(dist_rows[0].keys())
    dkey = [c for c in dcols if c in
            ("oblast_1939", "district_or_city",
             "original_label")]
    dkeys = [tuple(r[c] for c in dkey) for r in dist_rows]
    check(len(dkeys) == len(set(dkeys)),
          f"districts_1939: duplicate keys {dkey}")
    for f in sorted((ROOT / "downloads").rglob("*.csv")):
        head = f.read_text(encoding="utf-8").splitlines()[:4]
        check(any("EthnoAtlas UZ" in ln for ln in head),
              f"{f.name}: attribution header missing")
        rows = [ln for ln in f.read_text(encoding="utf-8")
                .splitlines() if ln and not ln.startswith("#")]
        check(len(rows) == len(set(rows)),
              f"{f.name}: duplicate rows in download")

    # --- Display rules (owner instruction 2026-12-28): Uzbek
    # Latin latest orthography (Ö Ğ Ş Ç, no sh/ch digraphs outside
    # documented exceptions) and one-decimal displayed
    # percentages site-wide (floor <0.1% for nonzero <0.05%,
    # 0.0% true zero only; counts unchanged, CSV full precision,
    # methodology/validation formulas keep precision).
    import html as _html

    def _visible(raw):
        raw = re.sub(r"<script.*?</script>", "", raw, flags=re.S)
        raw = re.sub(r"<style.*?</style>", "", raw, flags=re.S)
        attrs = " ".join(re.findall(
            r'\b(?:aria-label|title|alt|placeholder)="([^"]*)"', raw))
        meta = " ".join(re.findall(
            r'<meta (?:name="description"|property="og:'
            r'(?:title|description)") content="([^"]*)"', raw))
        return (_html.unescape(re.sub(r"<[^>]+>", " ", raw)) + " "
                + _html.unescape(attrs) + " " + _html.unescape(meta))

    # Documented sh/ch exceptions: personal name as published,
    # brand/project name, acronyms, language endonym, foreign
    # product name, URL-parameter names, source label as
    # published. URLs, paths and file names are stripped first.
    UZ_EXCEPT = {"Shukurov", "Shukurovning", "Shukurovga",
                 "shukurov", "Ochiq", "OCHA", "SHA", "English",
                 "Qaraqalpaqsha", "Sheets", "share", "shannon",
                 "latish"}

    def _uz_digraphs(text):
        text = re.sub(r"https?://\S+", " ", text)
        text = re.sub(r"\b[\w./-]+\.(?:csv|json|md|py|html|txt)\b",
                      " ", text)
        text = re.sub(r"\b[\w-]+(?:/[\w./-]+)+\b", " ", text)
        return sorted({w for w in re.findall(
            r"[A-Za-zÖöĞğŞşÇç'ʻʼ]+", text)
            if re.search(r"(?i)sh|ch", w) and w not in UZ_EXCEPT})

    for path in pages:
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith("uz/"):
            bad = _uz_digraphs(_visible(
                path.read_text(encoding="utf-8")))
            check(not bad,
                  f"{rel}: sh/ch digraphs in Uzbek Latin {bad[:5]}")
    _uz_dict = json.loads((ROOT / "locales" / "strings_uz.json")
                          .read_text(encoding="utf-8"))
    for _k, _v in _uz_dict.items():
        bad = _uz_digraphs(_v)
        check(not bad,
              f"strings_uz value sh/ch digraphs {bad[:5]}: {_k[:60]!r}")
    _idx = json.loads((ROOT / "assets" / "search-index.json")
                      .read_text(encoding="utf-8"))
    for _e in _idx["entries"]:
        if _e["type"] in ("district1939", "publication"):
            continue    # transliterated/original titles as published
        bad = _uz_digraphs(_e["t"].get("uz", ""))
        check(not bad,
              f"search index uz title sh/ch {bad[:5]}: {_e['t']}")

    # One-decimal percentages: no 2+-decimal or integer % in
    # visible text of any language. Allowlist: the methodology
    # floor threshold itself (0.05% / 0,05%); validation formulas
    # carry no % values; downloads are not pages and keep full
    # precision (verified against the JSON elsewhere).
    PCT_ALLOW = {"0.05%", "0,05%"}
    for path in pages:
        rel = path.relative_to(ROOT).as_posix()
        raw = path.read_text(encoding="utf-8")
        # Class boundaries need more precision than reported observations.
        for legend in re.findall(r'<ul class="map-legend".*?</ul>', raw, re.S):
            labels = _visible(legend).replace(",", ".")
            check("<<" not in labels, f"{rel}: ambiguous map threshold")
            for low, high in re.findall(r"([0-9.]+)%–[<≤]([0-9.]+)%", labels):
                check(float(low) < float(high), f"{rel}: collapsed map interval")
        text = _visible(re.sub(r'<ul class="map-legend".*?</ul>', "", raw, flags=re.S))
        bad = sorted({m for m in re.findall(r"\d+[.,]\d{2,}%", text)
                      if m not in PCT_ALLOW})
        check(not bad, f"{rel}: % with 2+ decimals {bad[:5]}")
        integ = sorted({m.group(0) for m in
                        re.finditer(r"(?<![\d.,])\d+%", text)})
        check(not integ, f"{rel}: integer % displayed {integ[:5]}")
    # JS display code: share/pp/CR formatting at one decimal
    for _js in ("map.js", "compare.js", "trends.js", "explorer.js"):
        _src = (ROOT / "assets" / "js" / _js).read_text(
            encoding="utf-8")
        check("v.toFixed(2)" not in _src
              and "v.toFixed(3)" not in _src
              and "pp.toFixed(2)" not in _src,
              f"{_js}: share/pp formatting not one-decimal")
    _an_js = (ROOT / "assets" / "js" / "analysis.js").read_text(
        encoding="utf-8")
    check('num(v, 2) + "%"' not in _an_js,
          "analysis.js: CR percentage not one-decimal")
    # findings recomputed at one decimal
    _home = (ROOT / "index.html").read_text(encoding="utf-8")
    _nat = nsc["national"]
    check(f"{share1(_nat['eth_uzbek']['share_pct'])}%" in _home
          and f"{share1(_nat['eth_tajik']['share_pct'])}%" in _home,
          "home finding: national shares not one-decimal")
    _u89s = [r for c in hist["censuses"] if c["year"] == 1989
             for r in c["rows"] if r.get("group_id") == "eth_uzbek"][0]
    _pp26 = _nat["eth_uzbek"]["share_pct"] - _u89s["share_pct"]
    check(f"{share1(_u89s['share_pct'])}%" in _home
          and f"{_pp26:+.1f}" in _home,
          "home finding: pp change not one-decimal")
    _trends = (ROOT / "trends/index.html").read_text(encoding="utf-8")
    _u26 = [r for c in hist["censuses"] if c["year"] == 1926
            for r in c["rows"] if r.get("group_id") == "eth_uzbek"][0]
    _t26 = [r for c in hist["censuses"] if c["year"] == 1926
            for r in c["rows"] if r.get("group_id") == "eth_tajik"][0]
    check(f"{share1(_u26['share_pct'])}%" in _trends
          and f"{share1(_t26['share_pct'])}%" in _trends,
          "trends headlines: 1926 shares not one-decimal")
    # floor rule: nonzero tiny share reads <0.1%, true zero 0.0%
    _est = (ROOT / "communities/estonian/index.html").read_text(
        encoding="utf-8")
    _est = re.sub(r'<ul class="map-legend".*?</ul>', "", _est, flags=re.S)
    check("&lt;0.1%" in _est and "0.000" not in _visible(_est),
          "floor rule: tiny nonzero share must read <0.1%")
    _res = (ROOT / "research/index.html").read_text(encoding="utf-8")
    check("undissolved" not in _res
          and "dissolved, topology-preserving" in
          " ".join(_res.split()),
          "research: stale undissolved GeoJSON sentence")

    # --- Task C: home historical visual, mother-tongue finding,
    # 1939 clean names, og/twitter cards, History narrative ---
    for path in pages:
        raw = path.read_text(encoding="utf-8")
        check(f'property="og:image" content="{SITE_URL}assets/og-map.svg"' in raw
              and 'name="twitter:card" '
                  'content="summary_large_image"' in raw
              and 'name="twitter:image" '
                  f'content="{SITE_URL}assets/og-map.svg"' in raw
              and 'property="og:image:alt"' in raw
              and 'name="twitter:image:alt"' in raw,
              f"{path.relative_to(ROOT)}: og/twitter card incomplete")
    _svg = (ROOT / "assets/og-map.svg").read_text(encoding="utf-8")
    check(_svg.startswith("<svg") and 'viewBox="0 0 1200 630"' in _svg
          and _svg.count("<path") >= 14,
          "og-map.svg: not a valid 1200x630 SVG map")
    check(all("og-map.png" not in p.read_text(encoding="utf-8")
              for p in pages),
          "og-map.png still referenced (binary cannot deploy)")
    _hist_sec = home_raw.split('class="home-history"')[1] \
        .split('class="key-stats"')[0]
    _hist_t = " ".join(_hist_sec.split())
    check("National shares, 1926–2026" in _hist_t
          and "Markers only" in _hist_t
          and "including the Tajik ASSR, excluding Karakalpakstan"
              in _hist_t
          and "hollow marker" in _hist_t
          and "publication truncation" in _hist_t
          and 'href="downloads/charts/trends-seven-groups.csv"'
              in _hist_sec,
          "home history: heading/breaks/CSV missing")
    check(_hist_sec.count("hist-point-break") == 7
          and _hist_sec.count("hist-point-trunc") == 7
          and _hist_sec.count("hist-point-est") == 7
          and 'stroke="#006D77"' not in _hist_sec,
          "home history: discrete break markers/connectors wrong")
    for _gid in _named:
        check(share1(_nat[_gid]["share_pct"]) in _hist_sec,
              f"home history: 2026 share missing {_gid}")
    _tongue = _nsc["mother_tongue_own_national"]
    for _gid, _exact in (("eth_tajik", (752839, 1276941)),
                         ("eth_kyrgyz", (75426, 219091))):
        _v = _tongue[_gid]
        check((_v["mother_tongue_own_language"], _v["total"])
              == _exact,
              f"mother tongue table 2.10 counts changed {_gid}")
        check(f"<strong>{share1(100 * _exact[0] / _exact[1])}%</strong>"
              in home_raw,
              f"home mother-tongue finding value wrong {_gid}")
    check("Mother tongue and ethnic group" in home_raw
          and 'href="languages/">Mother tongue in Languages</a>'
              in home_raw,
          "home mother-tongue finding/link missing")
    for _prefix, _needle in (("uz/", "Milliy uluşlar"),
                             ("uz-cyrl/", "Миллий улушлар"),
                             ("ru/", "Доли по республике"),
                             ("kaa/", "Milliy úlesler")):
        _raw = (ROOT / (_prefix + "index.html")).read_text(
            encoding="utf-8")
        check(_needle in _raw
              and _raw.count("hist-point-break") == 7,
              f"{_prefix}home: historical visual not localised")
    _units = [u for o in dist["oblasts"] for u in o["units"]]
    check(all(u.get("name_source_ru") == u["name_ru"]
              and u.get("name_display_en")
              and u.get("name_display_uz")
              and u.get("name_display_ru")
              and "g." not in u["name_display_en"]
              and "dzh" not in u["name_display_en"].lower()
              and "rts" not in u["name_display_en"].lower()
              for u in _units),
          "districts_1939: clean display/source fields wrong")
    check(sum(u["name_display_uncertain"] for u in _units) == 17,
          "districts_1939: uncertain-name flag count != 17")
    _katta = [u for u in _units
              if u["name_source_ru"] == "г. Катта-Курган"][0]
    check(_katta["name_display_en"] == "Katta-Kurgan"
          and _katta["name_display_uz"] == "Kattaqörğon"
          and _katta["level"] == "city",
          "districts_1939: Katta-Kurgan display wrong")
    _jiz = [u for u in _units
            if u["name_source_ru"].startswith("Джизакский")][0]
    check(_jiz["name_display_en"] == "Jizzakh"
          and _jiz["name_display_uz"] == "Jizzax"
          and _jiz["name_centre_source_ru"] == "Джизаке",
          "districts_1939: Jizzakh district display/centre wrong")
    check("Source spelling (1939)" in draw
          and "Katta-Kurgan" in draw and "г. Катта-Курган" in draw
          and draw.count("‡") >= 17,
          "districts page: clean name + source column missing")
    check(all(row["name_source_ru"] == row["district_or_city"]
              and row["name_display_en"]
              for row in drows),
          "districts CSV: name fields missing/mismatched")
    _didx = [e for e in idx if e["type"] == "district1939"]
    _kidx = [e for e in _didx
             if "г. Катта-Курган" in e["a"]][0]
    check("Katta-Kurgan" in _kidx["a"]
          and "Kattaqörğon" in _kidx["a"]
          and _kidx["t"]["uz"].startswith("Kattaqörğon"),
          "search index: district both-name-forms aliases missing")
    _explorer = " ".join((ROOT / "explorer/index.html")
                          .read_text(encoding="utf-8").split())
    for _needle in ("Category, territory and population change",
                    "Observations in the published record",
                    "Explanations documented in the verified literature",
                    "Abramson (2001)", "Ferrando (2008)",
                    "Fedorko (2020)", "Bedrina and Tukhtarova (2016)",
                    "1937 deportation of Koreans",
                    "thinnest",
                    'href="../about/#history-references"'):
        check(_needle in _explorer,
              f"explorer History narrative lacks {_needle!r}")
    check('id="history-references"' in about_raw
          and "10.1017/cbo9780511606045.008" in about_raw
          and "10.1080/00905990802080737" in about_raw
          and "10.22378/he.2025-10-1.56-66" in about_raw,
          "about: History literature references missing")

    # JS execution smoke test (node) — catches the C1 class
    node = shutil.which("node")
    check(node is not None, "node required for JS smoke test")
    if node:
        r = subprocess.run([node, str(ROOT / "tests/js_smoke.mjs")],
                           capture_output=True, text=True, timeout=120)
        check(r.returncode == 0,
              f"js_smoke failed: {r.stdout} {r.stderr}")
        print(r.stdout.strip())

    print(f"{CHECKS} checks, {len(pages)} pages, "
          f"{len(FAILURES)} failures")
    for failure in FAILURES:
        print("FAIL:", failure)
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
