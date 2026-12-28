#!/usr/bin/env python3
"""Clean display names for the 1939 district/city table.

The source workbook labels units in Russian, with the unit type
and administrative notes packed into the label itself:
``г. Катта-Курган`` (city), ``Джизакский (рц в г. Джизаке)``
(district, centre in the city of Dzhizak), ``Бешкентский
(б.Октябрьский)`` (district, formerly Oktyabrskiy). Rendering
those strings as the only name makes the table unreadable in
English and Uzbek and hides the type in an abbreviation.

Rules (documented on the districts page and in METHODOLOGY.md):

1. The original label is preserved verbatim in ``name_source_ru``
   (and in the existing ``name_ru`` field) and shown as the
   second name column; nothing is overwritten.
2. ``г.`` prefix -> type ``city`` (already in ``level``); the
   remainder is the place stem. A trailing parenthetical is
   split out: ``(рц в г. X)`` -> ``name_centre_source_ru``
   (prepositional form exactly as published), ``(б.Y)`` ->
   ``name_former_source_ru``.
3. District labels are Russian adjectives. The display stem is
   the adjective minus ``-ский`` (``Гиждуванский`` ->
   ``Гиждуван``), and every language displays that place stem
   with the type in its own column (``Гиждуван`` + ``District``),
   so a city and its same-stem district share one display name
   and are told apart by type and source spelling. Russian
   display is the stem itself, except the four truncated or
   inserted stems in ``RU_NOUN`` (``Бухар`` -> ``Бухара``). Where the adjective
   stem is not the place name itself (inserted ``-ин-`` as in
   ``Каршинский``/``Хивинский``/``Ак-Дарьинский``, or a
   truncated stem as in ``Бухарский``), the unit is flagged
   ``name_display_uncertain`` unless rule 4 applies. The stem
   is still shown -- flagged, never silently "corrected" into
   a guessed modern equivalent, and no 1939 district is
   asserted to equal a modern district.
4. A short exception list (``ATTESTED``) gives the standard
   modern English/Uzbek form where the stem identity is
   unambiguous and the form is already attested on this site
   (region names, dictionaries) or is the uncontested modern
   city name (Kattaqörğon, Qarşi, Şahrisabz, Termiz, Qöqon).
   Uzbek uses the latest Latin orthography (Ö Ğ Ş Ç: ö = o',
   ğ = g', ş = sh, ç = ch), so Kattaqo'rg'on is written
   Kattaqörğon, as elsewhere on the site. Exceptions apply to
   the city and to the same-stem district alike; they rename
   the label only and assert no boundary equivalence.
5. Otherwise English is a clean transliteration of the stem
   (дж -> j, ж -> zh, х -> kh, ш -> sh, ч -> ch, ю -> yu,
   я -> ya, ы -> y, ц -> ts; soft/hard signs dropped), and
   Uzbek the same stem in latest orthography (дж/ж -> j,
   х -> x, ш -> ş, ч -> ç, ы -> i, ц -> ts). No q/ğ/ö is
   introduced by transliteration: those letters appear only
   in attested exceptions, because Russian к/г/о do not say
   whether the Uzbek name has q/ğ/ö.
6. Karakalpak display reuses the clean English form, except
   the four forms already attested in this site's Karakalpak
   dictionary (``KAA_ATTESTED``): the Karakalpak mirror is
   machine-assisted and pending native-speaker review, and
   Karakalpak place-name forms are never invented here.

Run as a script to (re)write the display fields into
website/data/districts_1939.json in place (idempotent; counts
and source labels untouched). scripts/extract_districts1939.py
imports the same rules so a re-extraction reproduces them.
"""
import json
import re
from pathlib import Path

# stem_ru -> (display_en, display_uz). Rule 4 exceptions only.
ATTESTED = {
    "Бухара": ("Bukhara", "Buxoro"),
    "Бухар": ("Bukhara", "Buxoro"),
    "Карши": ("Karshi", "Qarşi"),
    "Каршин": ("Karshi", "Qarşi"),
    "Шахрисябз": ("Shakhrisabz", "Şahrisabz"),
    "Термез": ("Termez", "Termiz"),
    "Самарканд": ("Samarkand", "Samarqand"),
    "Джизак": ("Jizzakh", "Jizzax"),
    "Катта-Курган": ("Katta-Kurgan", "Kattaqörğon"),
    "Ташкент": ("Tashkent", "Toşkent"),
    "Фергана": ("Fergana", "Farğona"),
    "Ферган": ("Fergana", "Farğona"),
    "Андижан": ("Andijan", "Andijon"),
    "Коканд": ("Kokand", "Qöqon"),
    "Наманган": ("Namangan", "Namangan"),
    "Чуст": ("Chust", "Çust"),
    "Ургенч": ("Urgench", "Urganç"),
    "Хива": ("Khiva", "Xiva"),
    "Хивин": ("Khiva", "Xiva"),
    "Нукус": ("Nukus", "Nukus"),
}

# Russian noun form where the adjective stem is not the noun.
RU_NOUN = {"Бухар": "Бухара", "Каршин": "Карши",
           "Хивин": "Хива", "Ферган": "Фергана"}
# Karakalpak forms already attested in locales/strings_kaa.json.
KAA_ATTESTED = {"Бухара": "Buxara", "Бухар": "Buxara",
                "Самарканд": "Samarqand", "Джизак": "Jizzax",
                "Фергана": "Ferǵana", "Ферган": "Ferǵana"}

_EN = {"а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e",
       "ё": "e", "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k",
       "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
       "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts",
       "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "", "ы": "y",
       "ь": "", "э": "e", "ю": "yu", "я": "ya"}
_UZ = dict(_EN, ж="j", х="x", ч="ç", ш="ş", щ="ş", ы="i")


def _translit(stem, table):
    out, i = [], 0
    low = stem.lower()
    while i < len(low):
        if low[i:i + 2] == "дж":          # дж -> j, never dzh
            out.append("j")
            i += 2
        elif low[i:i + 2] == "кх":        # Декхан -> Dekhan
            out.append("kh" if table is _EN else "x")
            i += 2
        else:
            out.append(table.get(low[i], low[i]))
            i += 1
    text = "".join(out)
    # Capitalise each hyphenated part: katta-kurgan -> Katta-Kurgan
    return "-".join(p[:1].upper() + p[1:] for p in text.split("-"))


def parse(name_ru, level):
    """Split a source label into (stem_ru, centre, former)."""
    label = re.sub(r"\s+", " ", name_ru).strip()
    centre = former = None
    m = re.search(r"\(([^()]*)\)\s*$", label)
    if m:
        note = m.group(1).strip()
        label = label[:m.start()].strip()
        if note.startswith("рц в г."):
            centre = note[len("рц в г."):].strip()
        elif note.startswith("б."):
            former = note[len("б."):].strip()
        else:                              # unknown note: keep it
            former = note                  # visible, never dropped
    if label.startswith("г."):
        label = label[2:].strip()
    stem = label
    if level == "district" and stem.endswith("ский"):
        stem = stem[:-len("ский")]
    return stem, centre, former


def display_fields(name_ru, level):
    stem, centre, former = parse(name_ru, level)
    if stem in ATTESTED:
        en, uz = ATTESTED[stem]
        basis, uncertain = "attested modern form", False
    else:
        en, uz = _translit(stem, _EN), _translit(stem, _UZ)
        basis = "source-stem transliteration"
        # Adjective stems with inserted -ин-/-ын- or a truncated
        # final vowel are not the place name itself (rule 3).
        uncertain = level == "district" and bool(
            re.search(r"(ин|ын)$", stem)) and stem not in (
            "Калинин", "Ленин", "Сталин")  # surnames, stem is exact
    return {
        "name_source_ru": name_ru,
        "name_display_en": en,
        "name_display_uz": uz,
        "name_display_ru": RU_NOUN.get(stem, stem),
        "name_display_kaa": KAA_ATTESTED.get(stem, en),
        "name_centre_source_ru": centre,
        "name_former_source_ru": former,
        "name_display_basis": basis,
        "name_display_uncertain": uncertain,
    }


def enrich(doc):
    for oblast in doc["oblasts"]:
        for unit in oblast["units"]:
            unit.update(display_fields(unit["name_ru"],
                                       unit["level"]))
    return doc


if __name__ == "__main__":
    path = (Path(__file__).resolve().parent.parent
            / "data" / "districts_1939.json")
    doc = enrich(json.loads(path.read_text(encoding="utf-8")))
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1)
                    + "\n", encoding="utf-8")
    units = [u for o in doc["oblasts"] for u in o["units"]]
    print(f"districts_1939.json: display fields for {len(units)} "
          f"units, {sum(u['name_display_uncertain'] for u in units)}"
          " flagged uncertain, "
          f"{sum(u['name_display_basis'] != 'source-stem transliteration' for u in units)}"
          " attested-form exceptions")
