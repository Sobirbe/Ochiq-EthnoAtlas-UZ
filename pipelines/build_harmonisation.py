"""Harmonisation builder (tranches 7-9).

Builds, from registry/inventory labels only (no counts are published):
- data/metadata/ethnicity_crosswalk.csv  (1926-1989 -> 2026 published list,
  sequential census pairs 1926->1939->1959->1970->1979->1989, 1939->1989)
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
                   "прочие народы севера", "прочие национальности",
                   "национальность не указана",
                   "лица других национальностей и не указавшие национальности",
                   "лица других национальностей",
                   "лица, не указавшие национальности"}
# Candidate renames between Soviet lists (tranche 9): plausible from the
# lists themselves but coding rules unverified, so candidate status only.
VARIANTS_SEQ = {
    (1939, 1959): {"авары": "аварцы", "ассирийцы": "айсоры", "лаки": "лакцы",
                   "мордовцы": "мордва", "удэ": "удэгейцы", "ойроты": "алтайцы"},
    (1959, 1970): {"айсоры": "ассирийцы", "иранцы": "персы",
                   "индийцы": "народы индии и пакистана"},
    (1939, 1989): {"авары": "аварцы", "лаки": "лакцы", "мордовцы": "мордва",
                   "удэ": "удэгейцы", "иранцы": "персы"},
}
# 1959 aggregates whose subcomponents are named separately in 1970.
AGGREGATE_SPLITS = {"коми и коми-пермяки", "народности дагестана",
                    "народности севера", "татары и татары крымские"}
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
SRC = {1926: SRC26, 1939: SRC39,
       1959: "Demoscope sng_nac_59 reg=13 table labels (retrieved 2026-12-26)",
       1970: "Demoscope sng_nac_70 reg=4 table labels (retrieved 2026-12-26)",
       1979: "Demoscope sng_nac_79 reg=4 table labels (retrieved 2026-12-26)",
       1989: "Demoscope sng_nac_89 reg=4 full category list (retrieved 2026-12-26)"}
SRC2026 = "NSC 2026 preliminary p.62 published-7 table"
SRCEGOV = "data.egov.uz dataset 2-001-1779 labels (retrieved 2026-12-26)"
SRC2026F = "NSC 2026 final tables 2.1/2.3/2.4/2.10 published-7 labels"
# 1989 Russian label -> egov 2021 group_id: ethnonym translation only,
# category contents/coding in the administrative estimate undocumented.
TRANSLATIONS_89_EGOV = {
    "белорусы": "eth_belarusian", "грузины": "eth_georgian",
    "азербайджанцы": "eth_azerbaijani", "литовцы": "eth_lithuanian",
    "молдаване": "eth_moldovan", "латыши": "eth_latvian",
    "армяне": "eth_armenian", "эстонцы": "eth_estonian",
    "евреи": "eth_jewish", "немцы": "eth_german",
}


def rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def norm(label):
    label = re.sub(r"^из них\s+", "", label.strip().lower())
    return re.sub(r"^[а-я]\)\s*", "", label)


def build_crosswalk():
    reg = rows(META / "ethnicity_registry.csv")
    cats = {}
    for year in (1926, 1939, 1959, 1970, 1979, 1989):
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
        if r["from_classification"] in ("census1926", "census1939", "census1959",
                                        "census1970", "census1979", "census1989",
                                        "estimate2021_egov",
                                        "census2026_published7"):
            continue  # regenerated below (idempotent reruns)
        target = r.get("target_group_id") or (
            "eth_other" if "residual" in r["relation"] or "Other" in r["relation"]
            else r["group_id"])
        out.append({**r, "target_group_id": target,
                    "mapping_status": r.get("mapping_status") or "provisional",
                    "evidence_level": r.get("evidence_level") or "label_continuity"})
    for year in (1926, 1939, 1959, 1970, 1979, 1989):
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
                "source_reference": f"{SRC[year]}; {SRC2026}",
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
    # Sequential Soviet pairs + 1939 -> 1989 direct (full lists acquired
    # tranche 9; supersedes the ten-group Fedorko-only 1939->1989 rows).
    for y_from, y_to in [(1939, 1959), (1959, 1970), (1970, 1979),
                         (1979, 1989), (1939, 1989)]:
        by_label = {norm(r["original_label"]): gid
                    for gid, r in cats[y_to].items()}
        variants = VARIANTS_SEQ.get((y_from, y_to), {})
        for gid, r in sorted(cats[y_from].items()):
            label = norm(r["original_label"])
            if label in RESIDUAL_LABELS:
                target, status, relation = "", "unresolved_residual", "residual category"
                note = "Residual contents differ between lists; not comparable."
            elif y_from == 1959 and label in AGGREGATE_SPLITS:
                target, status = "", "unresolved_aggregate_split"
                relation = "aggregate split into named categories"
                note = ("1959 aggregate with 'из них' subcomponents; subcomponents "
                        "are named separately in 1970. No 1:1 target; use "
                        "subcomponent rows for continuity, not the aggregate.")
            elif label in by_label:
                target = by_label[label]
                status, relation = ("resolved_label_continuity_provisional",
                                    "same published label")
                note = ("Label continuity only; category contents/coding rules "
                        "may differ (e.g. 1959 'евреи' aggregate incl. Mountain/"
                        "Georgian/Central Asian Jews and Krymchaks vs narrower "
                        "later 'Евреи' with those groups named separately).")
            elif label in variants and variants[label] in by_label:
                target = by_label[variants[label]]
                status, relation = ("candidate_name_variant_unverified",
                                    "candidate renamed category")
                note = ("Candidate rename inferred from the two lists only; "
                        "coding rule unverified. Do not splice without verification.")
            else:
                target, status = "", f"unresolved_absent_{y_to}"
                relation = f"absent from {y_to} list"
                note = (f"No same-label or candidate-variant category in the "
                        f"acquired {y_to} Uzbek SSR list; may be merged, residual, "
                        "renamed or zero. Unresolved, not zero.")
            out.append({
                "group_id": gid, "from_classification": f"census{y_from}",
                "to_classification": f"census{y_to}", "relation": relation,
                "notes": note,
                "source_reference": f"{SRC[y_from]}; {SRC[y_to]}",
                "target_group_id": target, "mapping_status": status,
                "evidence_level": "label_continuity" if status.startswith("resolved")
                                  else ("candidate" if target else "unresolved")})

    # Tranche 10: 1989 -> egov 2021 estimate, egov -> 2026 final,
    # 2026 preliminary -> final supersession. Same label across an
    # administrative estimate and a census is NOT the same measurement.
    egov_cats = {r["group_id"]: r for r in reg
                 if r["classification_version"] == "estimate2021_egov"}
    for gid, r in sorted(cats[1989].items()):
        label = norm(r["original_label"])
        if label in RESIDUAL_LABELS:
            target, status, relation = "", "unresolved_residual", "residual category"
            note = "Residual contents differ between lists; not comparable."
            evidence = "unresolved"
        elif gid in egov_cats:
            target, status = gid, "resolved_label_continuity_provisional"
            relation = "same group_id in both classifications"
            note = ("Label continuity only: 1989 census self-identification "
                    "vs 2021 administrative estimate (methodology "
                    "undocumented) are different measurements.")
            evidence = "label_continuity"
        elif label in TRANSLATIONS_89_EGOV:
            target = TRANSLATIONS_89_EGOV[label]
            status = "resolved_label_translation_provisional"
            relation = "Russian census label -> Uzbek estimate label"
            note = ("Ethnonym translation (e.g. белорусы = belorus); "
                    "category contents in the 2021 estimate undocumented.")
            evidence = "label_translation"
        elif label == "цыгане":
            target, status = "eth_lyuli", "candidate_unverified"
            relation = "candidate: цыгане -> lo'li"
            note = ("Relation between the Soviet census category and the "
                    "egov lo'li category is not documented in acquired "
                    "sources; do not splice without verification.")
            evidence = "candidate"
        else:
            target, status = "eth_other", "resolved_to_published_residual_only"
            relation = "not named in egov 2021 estimate"
            note = ("Would fall inside boshqa millatlar (other "
                    "nationalities) in the published 2021 estimate if "
                    "coded. Publication truncation, not disappearance.")
            evidence = "published_table_structure"
        out.append({
            "group_id": gid, "from_classification": "census1989",
            "to_classification": "estimate2021_egov", "relation": relation,
            "notes": note, "source_reference": f"{SRC[1989]}; {SRCEGOV}",
            "target_group_id": target, "mapping_status": status,
            "evidence_level": evidence})
    for gid, r in sorted(egov_cats.items()):
        if gid == "eth_other":
            target, status = "", "unresolved_residual"
            relation = "residual category"
            note = ("2021 residual excludes the 21 named groups; 2026 "
                    "residual includes 14 of them. Contents differ; never "
                    "compare as a group.")
            evidence = "unresolved"
        elif gid in NAMED2026:
            target, status = gid, "resolved_label_continuity_provisional"
            relation = "same published group, estimate -> census"
            note = ("Same label, different measurement: 2021 "
                    "administrative estimate (1 Jan 2021 inferred) vs "
                    "2026 census self-identification (15 Jan 2026). "
                    "Differences mix measurement and demographic change.")
            evidence = "label_continuity"
        else:
            target, status = "eth_other", "resolved_to_published_residual_only"
            relation = "named in 2021 estimate, inside 2026 residual (other)"
            note = ("Named in the 2021 estimate but not in the published "
                    "2026 final 7+other tables; would fall inside other "
                    "if coded. Publication truncation, not disappearance "
                    "or zero.")
            evidence = "published_table_structure"
        out.append({
            "group_id": gid, "from_classification": "estimate2021_egov",
            "to_classification": "census2026_final_published7",
            "relation": relation, "notes": note,
            "source_reference": f"{SRCEGOV}; {SRC2026F}",
            "target_group_id": target, "mapping_status": status,
            "evidence_level": evidence})
    prelim_cats = {r["group_id"]: r for r in reg
                   if r["classification_version"] == "census2026_published7"}
    for gid in sorted(prelim_cats):
        out.append({
            "group_id": gid, "from_classification": "census2026_published7",
            "to_classification": "census2026_final_published7",
            "relation": "final results supersede preliminary",
            "notes": ("Same published 7 named groups + other structure; "
                      "processed dataset carries final only (preliminary "
                      "retained locally, reconciled in "
                      "reports/tranche10_ingestion.md)."
                      + (" Residual contents defined by the same named "
                         "list." if gid == "eth_other" else "")),
            "source_reference": f"{SRC2026}; {SRC2026F}",
            "target_group_id": gid, "mapping_status": "resolved_supersession",
            "evidence_level": "published_table_structure"})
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
    ] + [(f"uzb_ssr_{y}", "uzb", "provisional_territory_approximately_modern",
          f"{y} Uzbek SSR; approximately modern territory, boundary "
          "differences to verify before series splicing.")
         for y in (1959, 1970, 1979, 1989)]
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
