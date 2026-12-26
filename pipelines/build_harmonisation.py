"""Tranche 7 harmonisation builder.

Builds, from registry/inventory labels only (no counts are published):
- data/metadata/ethnicity_crosswalk.csv  (1926/1939 -> 2026 published list,
  plus 1926 -> 1939 label continuity / aggregates / unresolved)
- data/metadata/geography_crosswalk.csv  (historical -> modern geography)
- data/metadata/historical_geography_registry_1939.csv (357 workbook rows,
  labels/structure only, no population totals)

Rules: exact label continuity is provisional (contents may differ);
categories not named in the 2026 published-7 table map only to its residual
Other, which is publication truncation, not group continuity; residual,
unknown and documented-consolidation categories stay explicitly unresolved.
Nothing is mapped on name similarity alone beyond the documented spelling
variants below.
"""
import csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META = ROOT / "data" / "metadata"
INTERIM = ROOT / "data" / "interim"

NAMED2026 = {"eth_uzbek", "eth_tajik", "eth_karakalpak", "eth_kazakh",
             "eth_russian", "eth_kyrgyz", "eth_turkmen"}
# 1926 label Казаки = Kazakhs in Central Asian usage of the period; the
# count in the Uzbek SSR table matches Khudayarov 2026's Kazakh figure
# exactly, and no separate казахи row exists in the 1926 table.
SPECIAL_MODERN = {
    "eth1926_kazaki": ("eth_kazakh", "resolved_historical_label",
                       "1926 label Казаки denotes Kazakhs here (period Central Asian usage); "
                       "no separate казахи row in the 1926 Uzbek SSR table; count matches "
                       "Khudayarov 2026 Kazakh figure exactly. Not Cossacks."),
    "eth_qurama": ("", "unresolved_consolidation",
                   "Separate 1926 category, absent from 1939 list; consolidation into larger "
                   "categories documented generally (Khudayarov 2026; Ferrando 2008) but "
                   "destination category not documented. Do not assign to Uzbeks/Kazakhs."),
    "eth_kipchak": ("", "unresolved_consolidation",
                    "Separate 1926 category, absent from 1939 list; Khudayarov 2026 documents "
                    "disappearance as separate category, destination not documented."),
    "eth1926_tyurki_ferganskie_i_samarkandskie": ("", "unresolved_consolidation",
                    "Fergana/Samarkand Turks separate in 1926, absent 1939; census inventory "
                    "notes merger into Uzbeks but primary coding rule not yet verified."),
    "eth1926_tyurki": ("", "unresolved",
                       "Тюрки (Turks proper) 1926 vs турки 1939 vs modern residual: scope "
                       "unverified (Azerbaijanis were тюрки in some 1926 usage)."),
    "eth1939_turki": ("", "unresolved",
                      "1939 турки scope unverified; not assumed Ottoman Turks or Meskhetian Turks."),
    "eth1926_tyurki_osmanskie": ("", "unresolved",
                                 "Ottoman Turks separate in 1926; 1939 destination unverified."),
    "eth1926_kashgartsy": ("", "unresolved",
                           "Kashgartsy separate in 1926; relation to 1939 уйгуры unverified."),
    "eth1926_taranchi": ("", "unresolved",
                         "Taranchi separate in 1926; relation to 1939 уйгуры unverified."),
    "eth1926_yagnobtsy": ("", "unresolved_consolidation",
                          "Yaghnobis separate in 1926, absent 1939 (Khudayarov 2026); "
                          "destination (Tajiks?) not documented in acquired sources."),
    "eth1926_sart_kalmyki": ("", "unresolved_consolidation",
                             "Sart-Kalmyks separate in 1926, absent 1939 (Khudayarov 2026); "
                             "destination not documented."),
    "eth1926_bukhartsy": ("", "unresolved",
                          "Bukhartsy label scope unverified; do not assign."),
}
RESIDUAL_LABELS = {"прочие народности", "прочие", "другие",
                   "не указавшие национальность", "прочие народы дагестана",
                   "прочие народы севера"}
# Documented spelling/name variants 1926 -> 1939 (same category, renamed).
VARIANTS_26_39 = {
    "белоруссы": "белорусы", "мордва": "мордовцы", "лезги": "лезгины",
    "карачаи": "карачаевцы", "балкары": "балкарцы", "чечены": "чеченцы",
    "эсты": "эстонцы", "ойраты": "ойроты", "удехе": "уде",
    "айсоры": "ассирийцы", "ирани": "иранцы", "казаки": "казахи",
    "уйгуры": "уйгуры",
}
# 1926 subcategories plausibly inside a 1939 aggregate: candidate only.
AGGREGATE_CANDIDATES = {
    "евреи крымские": "евреи", "евреи горские": "евреи",
    "евреи грузинские": "евреи", "евреи средне-азиатские": "евреи",
    "финны ленинградские": "финны",
    "чехи и словаки": "чехи",  # split in 1939 (чехи + словаки): not 1:1
}
SRC26 = "Demoscope ussr_nac_26 reg=6 table labels (retrieved 2026-12-26)"
SRC39 = "Demoscope sng_nac_39 reg=8 table labels (retrieved 2026-12-26)"
SRC2026 = "NSC 2026 preliminary p.62 published-7 table"


def rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def norm(label):
    return re.sub(r"^[а-я]\)\s*", "", label.strip().lower())


def build_crosswalk():
    reg = rows(META / "ethnicity_registry.csv")
    cats = {}
    for year in (1926, 1939):
        seen = {}
        for r in reg:
            if r["classification_version"] == f"census{year}":
                # Qurama/Kipchak 1939 registry rows were a secondary-literature
                # assumption; the acquired 1939 table does not list them.
                if year == 1939 and r["group_id"] in ("eth_qurama", "eth_kipchak"):
                    continue
                seen[r["group_id"]] = r
        cats[year] = seen
    out = []
    # preserve pre-tranche-7 rows that are not superseded below
    superseded = {("eth_qurama", "census1926", "census1939"),
                  ("eth_kipchak", "census1926", "census1939"),
                  ("eth_uzbek", "census1926", "census1939")}
    for r in rows(META / "ethnicity_crosswalk.csv"):
        if (r["group_id"], r["from_classification"], r["to_classification"]) in superseded:
            continue
        if r["from_classification"] in ("census1926", "census1939"):
            continue  # regenerated below (idempotent reruns)
        target = r.get("target_group_id") or (
            "eth_other" if "residual" in r["relation"] or "Other" in r["relation"]
            else r["group_id"])
        out.append({**r, "target_group_id": target,
                    "mapping_status": r.get("mapping_status") or "provisional",
                    "evidence_level": r.get("evidence_level") or "label_continuity"})
    for year in (1926, 1939):
        for gid, r in sorted(cats[year].items()):
            label = norm(r["original_label"])
            if gid in SPECIAL_MODERN and (year == 1926 or gid == "eth1939_turki"):
                target, status, note = SPECIAL_MODERN[gid]
                relation = "historical label / consolidation, see notes"
                evidence = "documented_secondary" if target else "unresolved"
            elif label in RESIDUAL_LABELS:
                target, status = "", "unresolved_residual"
                relation = "residual/unknown category"
                note = ("Residual contents depend on the named list; never compare "
                        "with 2026 Other as a group.")
                evidence = "unresolved"
            elif gid in NAMED2026:
                target, status = gid, "resolved_label_continuity_provisional"
                relation = "same published label"
                note = ("Label continuity only; category contents and coding rules "
                        "may differ across censuses; territory differs (see geography crosswalk).")
                evidence = "label_continuity"
            else:
                target, status = "eth_other", "resolved_to_published_residual_only"
                relation = "not named in 2026 published-7 table"
                note = ("Would fall inside residual Other in the published 2026 table if "
                        "coded; full 2026 group list unpublished as of 2026-12-26. "
                        "Publication truncation, not disappearance or group continuity.")
                evidence = "published_table_structure"
            out.append({
                "group_id": gid, "from_classification": f"census{year}",
                "to_classification": "census2026_published7", "relation": relation,
                "notes": note,
                "source_reference": f"{SRC26 if year==1926 else SRC39}; {SRC2026}",
                "target_group_id": target, "mapping_status": status,
                "evidence_level": evidence})
    # 1926 -> 1939
    by_label39 = {norm(r["original_label"]): gid for gid, r in cats[1939].items()}
    for gid, r in sorted(cats[1926].items()):
        label = norm(r["original_label"])
        if gid in ("eth_qurama", "eth_kipchak"):
            target, status = "", "unresolved_consolidation"
            relation = "absent from 1939 list"
            note = SPECIAL_MODERN[gid][2]
        elif label in VARIANTS_26_39 and VARIANTS_26_39[label] in by_label39:
            target = by_label39[VARIANTS_26_39[label]]
            status, relation = "resolved_name_variant", "renamed category"
            note = "Documented spelling/name variant; contents may still differ."
        elif label in by_label39:
            target = by_label39[label]
            status, relation = "resolved_label_continuity_provisional", "same published label"
            note = ("Label continuity only; 1939 consolidation changed contents of "
                    "titular categories (Ferrando 2008; Khudayarov 2026).")
        elif label in AGGREGATE_CANDIDATES:
            target = by_label39.get(AGGREGATE_CANDIDATES[label], "")
            status, relation = "candidate_aggregate_unverified", "subcategory -> aggregate candidate"
            note = ("Candidate only: 1926 subcategory plausibly inside the 1939 aggregate, "
                    "coding rule not verified; do not sum without verification.")
        elif label in RESIDUAL_LABELS:
            target, status, relation = "", "unresolved_residual", "residual category"
            note = "Residual contents differ between lists; not comparable."
        else:
            target, status, relation = "", "unresolved_absent_1939", "absent from 1939 list"
            note = ("No same-label or documented-variant category in the acquired 1939 "
                    "Uzbek SSR list; may be merged, residual, renamed or zero. Unresolved.")
        out.append({
            "group_id": gid, "from_classification": "census1926",
            "to_classification": "census1939", "relation": relation, "notes": note,
            "source_reference": f"{SRC26}; {SRC39}; Khudayarov 2026; Ferrando 2008",
            "target_group_id": target, "mapping_status": status,
            "evidence_level": "label_continuity" if target and "candidate" not in status
                              else ("candidate" if target else "unresolved")})
    named1989 = {r["group_id"] for r in reg if r["classification_version"] == "census1989"}
    for gid, r in sorted(cats[1939].items()):
        if gid in named1989:
            target, status = gid, "resolved_label_continuity_provisional"
            relation, note = "same published label", "Among ten groups in Fedorko 2020 1989 table; contents may differ."
        else:
            target, status = "", "unresolved_absent_1989_table"
            relation, note = "not among ten named 1989 groups acquired", "Full 1989 list not acquired; may be named, residual or renamed. Unresolved, not zero."
        out.append({"group_id": gid, "from_classification": "census1939",
                    "to_classification": "census1989", "relation": relation, "notes": note,
                    "source_reference": f"{SRC39}; Fedorko 2020 vol.58 Table 1/2 (1989 column)",
                    "target_group_id": target, "mapping_status": status,
                    "evidence_level": "label_continuity" if target else "unresolved"})
    fields = ["group_id", "from_classification", "to_classification", "relation",
              "notes", "source_reference", "target_group_id", "mapping_status",
              "evidence_level"]
    with open(META / "ethnicity_crosswalk.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader()
        w.writerows({k: r.get(k, "") for k in fields} for r in out)
    return out


OBLASTS = [
    ("uzssr1939_oblast_01", "Бухарская", "Bukhara Oblast",
     "uzb_buxoro;uzb_qashqadaryo;uzb_surxondaryo;uzb_navoiy"),
    ("uzssr1939_oblast_03", "Самаркандская", "Samarkand Oblast",
     "uzb_samarqand;uzb_jizzax;uzb_navoiy"),
    ("uzssr1939_oblast_04", "Ташкентская", "Tashkent Oblast",
     "uzb_toshkent;uzb_toshkent_sh;uzb_sirdaryo;uzb_jizzax"),
    ("uzssr1939_oblast_05", "Ферганская", "Fergana Oblast",
     "uzb_fargona;uzb_andijon;uzb_namangan"),
    ("uzssr1939_oblast_06", "Хорезмская", "Khorezm Oblast", "uzb_xorazm"),
    ("uzssr1939_oblast_02", "Каракалпакская АССР", "Karakalpak ASSR", "uzb_qr"),
]


def build_geography():
    inv = rows(INTERIM / "inventory_1939_workbook_uzssr.csv")
    oblast_id = {ru: gid for gid, ru, _, _ in OBLASTS}
    out, counters = [], {}
    leaf_ids = {}
    for i, r in enumerate(inv):
        ob = r["oblast"].strip(); district = r["district"].strip(); ter = r["ter"].strip()
        base = oblast_id[ob]
        if ter == "":
            gid, level, parent, row_type = base, (
                "autonomous_republic" if "АССР" in ob else "region"), "uzb_ssr_1939", "oblast_total"
        elif ter in ("весь город", "весь район"):
            counters[base] = counters.get(base, 0) + 1
            gid = f"{base}_u{counters[base]:03d}"
            level = "city" if ter == "весь город" else "district"
            parent, row_type = base, "leaf_unit"
            leaf_ids[(ob, district)] = gid
        else:
            counters[base] = counters.get(base, 0) + 1
            gid = f"{base}_u{counters[base]:03d}"
            level, row_type = "subunit", "subunit"
            parent = leaf_ids.get((ob, district), base)
        out.append({
            "geographic_id": gid, "geographic_level": level, "parent_id": parent,
            "oblast_label_ru": ob, "district_label_ru": district,
            "territory_label_ru": ter, "ter_code": r["ter_code"].strip(),
            "row_type": row_type, "boundary_version": "uzbek_ssr_1939",
            "modern_mapping_status": "unresolved",
            "candidate_modern_region_ids": dict((g, c) for g, _, _, c in OBLASTS)[base],
            "source_reference": "Demoscope 1939 district workbook labels (ussr_nac_39_ra.xls, retrieved 2026-12-26); labels/structure only, no totals published",
            "verification_status": "verified label as published; modern equivalence not assessed"})
    fields = list(out[0].keys())
    with open(META / "historical_geography_registry_1939.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(out)

    geo = [
        ("uzb_ssr_1926", "uzb", "unresolved_territory_differs",
         "1926 Uzbek SSR incl. Tajik ASSR, excl. Karakalpakstan: not modern Uzbekistan; "
         "no republic-total comparison without territorial reconstruction."),
        ("uzb_ssr_1939", "uzb", "provisional_territory_approximately_modern",
         "1939 Uzbek SSR incl. Karakalpak ASSR; approximately modern territory, "
         "boundary differences to verify before series splicing."),
    ]
    for gid, ru, en, cand in OBLASTS:
        if gid == "uzssr1939_oblast_02":
            geo.append((gid, "uzb_qr", "resolved_label_continuity_provisional",
                        "Karakalpak ASSR -> Republic of Karakalpakstan label/institutional "
                        "continuity; boundary equivalence not verified."))
        elif gid == "uzssr1939_oblast_06":
            geo.append((gid, cand, "candidate_unverified",
                        "Single candidate modern region by label; 1939 Khorezm boundaries "
                        "differed (incl. areas later transferred); not an equivalence."))
        else:
            geo.append((gid, "", "unresolved_many_to_many",
                        f"1939 {en} spans several modern regions (candidates: {cand}); "
                        "district-level boundary work required, no oblast equivalence."))
    with open(META / "geography_crosswalk.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["from_geographic_id", "to_geographic_id", "mapping_status",
                    "notes", "source_reference"])
        for a, b, s, n in geo:
            w.writerow([a, b, s, n, "boundary_change_log.csv; 1939 workbook oblast labels; geography_registry.csv"])
    return out


if __name__ == "__main__":
    cw = build_crosswalk(); geo = build_geography()
    from collections import Counter
    print("crosswalk", len(cw), Counter((r["from_classification"], r["mapping_status"]) for r in cw))
    print("geography1939", len(geo), Counter(r["row_type"] for r in geo))
