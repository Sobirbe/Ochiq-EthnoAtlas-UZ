#!/usr/bin/env python3
"""Derive the Uzbek (Cyrillic) string dictionary from the Uzbek
(Latin, latest orthography Ö Ğ Ş Ç) dictionary.

Owner instruction 2026-12-28: publish an Uzbek Cyrillic mirror
(/uz-cyrl/, hreflang uz-Cyrl) alongside the Latin one. The
Cyrillic text is a transliteration of the reviewed Latin text —
same wording, Cyrillic script — produced by the rules below plus
a manual exception list, never by re-translation, so the two
Uzbek versions cannot drift in content.

Rules (Uzbek Latin -> Cyrillic):
  ö->ў ğ->ғ ş->ш ç->ч, tutuq ʼ->ъ, x->х, h->ҳ, j->ж, q->қ
  ya->я yo->ё yu->ю ye->е (yangi->янги, ayol->аёл, yuk->юк,
  yer->ер); word-initial / post-vocalic e->э (etnik->этник,
  eʼlon->эълон), elsewhere e->е (respublika->республика)
  sh/ch digraphs survive only in documented exceptions
  (Shukurov, Ochiq Tuman, SHA/OCHA, source labels as
  published) and still transliterate sh->ш, ch->ч; ts->ц
  (litsenziya->лицензия); loanword -siya->-ция except versiya
  (tendensiya->тенденция, versiya->версия, Rossiya->Россия)

Protected verbatim: URLs, e-mail addresses, file names, brand /
publication / format names (EthnoAtlas UZ, Demoscope Weekly,
GitHub, Zenodo, CC BY, CSV, BibTeX, ...), documented URL
parameter names, the BibTeX block, and source labels exactly as
published (e.g. the 2021 estimate's Latin group labels), which
the atlas preserves character-for-character in every language.

Manual exceptions (EXCEPTIONS) cover proper names and loanwords
the rules would get wrong (Shukurov->Шукуров, noyabr->ноябрь,
obyekt->объект, ierarxiya->иерархия, Shannon->Шеннон, ...).

Regenerate after any strings_uz.json change:
  python3 website/scripts/make_uz_cyrl.py
check_site.py enforces identical key sets across dictionaries.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # website/

# Whole values kept verbatim (identifiers, code, source labels
# as published, language names in the switcher).
KEEP_VALUES = {
    ", HHI =", ".filter{display:none}",
    ".map-controls{display:none}",
    ".stepper-controls{display:none}",
    "APA", "APA:", "BibTeX", "CC BY 4.0", "CC BY-IGO",
    "CC BY-SA 4.0", "CR1 (%)", "CR3 (%)", "CR5 (%)", "CSV",
    "English", "EthnoAtlas UZ", "GeoJSON", "GitHub", "HHI",
    "JSON", "ODbL 1.0", "Qaraqalpaqsha", "RIS",
    "adaptive · fixed · continuous · quantile · equal",
    "classification", "comparable", "continuous", "count",
    "dataset", "group", "legend / labels / values", "mode",
    "other", "region / regions", "second",
    "f · h · eff · hhi · cr1 · cr3 · cr5", "ln s",
    "nsc2026 · egov2021", "rank_nsc2026 / rank_egov2021",
    # 2021 administrative-estimate source labels, as published
    "arman", "belorus", "eston", "gruzin", "koreys", "litvalik",
    "moldavan", "nemis", "ozarbayjon", "qoraqalpoq", "qozoq",
    "rus", "tatar", "tojik", "turkman", "ukrain",
}

# Tokens kept verbatim inside running text (brands, publications,
# formats, acronyms that stay Latin in Cyrillic Uzbek text).
KEEP_TOKENS = [
    "EthnoAtlas", "Demoscope", "Weekly", "GitHub", "Zenodo",
    "Natural", "Earth", "OpenStreetMap", "openstreetmap",
    "Creative", "Commons", "DuckDB", "Parquet", "JavaScript",
    "Python", "Excel", "LibreOffice", "Calc", "Google", "Sheets",
    "BibTeX", "GeoJSON", "egov", "pdlpad", "stat.uz",
    "data.egov.uz", "demoscope.ru", "sobirbe.github.io",
    "github.com", "CC", "BY", "BY-SA", "BY-IGO", "ODbL", "HDX",
    "OCHA", "COD-AB", "SOATO", "RGAE", "ORCID", "APA", "RIS",
    "CSV", "JSON", "SVG", "PNG", "PDF", "HTML", "CSS", "URL",
    "DOI", "MIT", "NSC", "HHI", "LQ", "CR1", "CR3", "CR5", "UZ",
    "English", "Qaraqalpaqsha", "other", "dataset",
    "classification", "mode", "group", "region", "regions",
    "legend", "labels", "values", "adaptive", "fixed",
    "continuous", "quantile", "equal", "comparable", "count",
    "second", "nsc2026", "egov2021",
]

# Manual word exceptions (lowercase key; capitalisation of the
# source word is re-applied). Proper names and loanwords only.
EXCEPTIONS = {
    "shukurov": "шукуров",
    "shannon": "шеннон",
    "jenks": "дженкс",
    "jensen": "йенсен",
    "noyabr": "ноябрь",
    "obyekt": "объект",
    "ierarxiya": "иерархия",
    "iyerarxiya": "иерархия",
    "versiya": "версия",
    "versiyalar": "версиялар",
    "versiyalarni": "версияларни",
    "mayor": "майор",
    "rayon": "район",
    "goskomstat": "госкомстат",
    "mirziyoyev": "мирзиёев",
}

# Regex-protected spans: URLs, e-mails, file names, paths, the
# BibTeX block, ORCID iDs, version/parameter tokens with digits.
PROTECT_RE = re.compile(
    r"@misc\{.*?\}\s*\}"
    r"|https?://\S+|www\.\S+"
    r"|[\w.+-]+@[\w-]+\.[\w.]+"
    r"|\b[\w./-]+\.(?:csv|json|md|py|html|txt|xls|xml|php)\b"
    r"|\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b"
    r"|\b[a-z]+(?:_[a-z0-9]+)+\b"
    r"|\b[a-z]+\d{4}\b")

SINGLE = {
    "a": "а", "b": "б", "d": "д", "f": "ф", "g": "г", "h": "ҳ",
    "i": "и", "j": "ж", "k": "к", "l": "л", "m": "м", "n": "н",
    "o": "о", "p": "п", "q": "қ", "r": "р", "s": "с", "t": "т",
    "u": "у", "v": "в", "x": "х", "y": "й", "z": "з",
    "ö": "ў", "ğ": "ғ", "ş": "ш", "ç": "ч", "ʼ": "ъ", "‘": "ъ",
}
VOWELS = set("aeiouö")


def _case(src, out):
    if src.isupper() and len(src) > 1:
        return out.upper()
    if src[:1].isupper():
        return out[:1].upper() + out[1:]
    return out


def translit_word(word):
    low = word.lower()
    if low in EXCEPTIONS:
        return _case(word, EXCEPTIONS[low])
    for stem, cyr in (("obyekt", "объект"), ("shannon", "шеннон"),
                      ("jenks", "дженкс"), ("jensen", "йенсен"),
                      ("shukurov", "шукуров")):
        if low.startswith(stem) and len(low) > len(stem):
            rest = translit_word(low[len(stem):])
            return _case(word, cyr + rest)
    # loanword -siya -> -ция (not after s: Rossiya -> Россия)
    low = re.sub(r"(?<![st])siya", "цiya", low)
    out, i = [], 0
    while i < len(low):
        two = low[i:i + 2]
        if two in ("sh", "ch", "ts"):
            out.append({"sh": "ш", "ch": "ч", "ts": "ц"}[two])
            i += 2
        elif two in ("ya", "yo", "yu", "ye"):
            out.append({"ya": "я", "yo": "ё", "yu": "ю",
                        "ye": "е"}[two])
            i += 2
        elif low[i] == "e":
            prev = low[i - 1] if i else ""
            out.append("э" if not prev or prev in VOWELS else "е")
            i += 1
        elif low[i] in SINGLE:
            out.append(SINGLE[low[i]])
            i += 1
        else:                       # digits, punctuation, Cyrillic
            out.append(low[i])
            i += 1
    return _case(word, "".join(out))


def translit(text):
    if text in KEEP_VALUES or text.startswith("@misc"):
        return text
    stash = []

    def keep(m):
        stash.append(m.group(0))
        return f"\x00{len(stash) - 1}\x00"

    text = PROTECT_RE.sub(keep, text)
    for tok in sorted(KEEP_TOKENS, key=len, reverse=True):
        text = re.sub(rf"(?<![\w-]){re.escape(tok)}(?![\w-])",
                      keep, text)
    text = re.sub(r"[A-Za-zÖĞŞÇöğşçʼ‘]+",
                  lambda m: translit_word(m.group(0)), text)
    return re.sub(r"\x00(\d+)\x00",
                  lambda m: stash[int(m.group(1))], text)


def main():
    src = json.loads((ROOT / "locales" / "strings_uz.json")
                     .read_text(encoding="utf-8"))
    out = {k: translit(v) for k, v in src.items()}
    dest = ROOT / "locales" / "strings_uz-cyrl.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1,
                               sort_keys=True) + "\n",
                    encoding="utf-8")
    print(f"uz-cyrl: {len(out)} strings -> {dest.name}")


if __name__ == "__main__":
    main()
