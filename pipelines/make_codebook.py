"""Generate data/metadata/codebook.xlsx from schema + registries (openpyxl)."""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ethnoatlas.schema import FIELD_NAMES
from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]
DEFS = {
 "observation_id":"Stable unique ID for this observation row.",
 "source_id":"Source identifier; joins source_access_log / DATA_SOURCES.",
 "table_id":"Table within source.","reference_date":"Date the count refers to, as published.",
 "census_year":"Census/estimate year.","geographic_id":"Joins geography_registry.csv.",
 "geographic_level":"country/autonomous_republic/region/city/district.",
 "boundary_version":"Boundary vintage of the unit; historical versions registered separately.",
 "demographic_dimension":"ethnicity/mother_tongue/language_proficiency/citizenship/country_of_birth/migration_status — never interchangeable.",
 "classification_version":"e.g. census2026_published7; joins ethnicity_registry.",
 "group_id":"Stable group ID; joins ethnicity_registry (ethnicity dimension).",
 "original_group_label":"Label exactly as published, preserved verbatim.",
 "sex":"total/male/female.","age_group":"total or published age band, verbatim.",
 "urban_rural":"total/urban/rural.",
 "mother_tongue_label":"Published mother-tongue column for ethnicity x mother-tongue cross-tabs (NSC 2026 final 2.10); group_id stays the ethnic group.",
 "population_count":"Count; empty unless value_status=reported. 0 is a genuine zero.",
 "denominator":"Base for share, stated explicitly; empty if not published/defined.",
 "population_share":"Percent 0-100 as published, or computed only where denominator defined.",
 "value_status":"reported/missing/suppressed/not_applicable — distinct, never conflated.",
 "observation_type":"census/administrative_estimate/reconstruction/projection.",
 "verification_status":"verified/identified_not_verified/unverified.",
 "comparability_status":"comparable/comparable_with_caution/non_comparable/unknown.",
 "disclosure_status":"public/flag_small_count/suppressed/internal_only.",
 "source_page":"Page in source publication.","source_table":"Published table number/title.",
 "notes":"Free-text caveats; uncertainty stated here and in comparability_status.",
}
wb = Workbook(); ws = wb.active; ws.title = "observation_schema"
ws.append(["field", "definition"])
for f in FIELD_NAMES: ws.append([f, DEFS.get(f, "")])
for name in ["ethnicity_registry", "geography_registry"]:
    rows = list(csv.reader(open(ROOT / f"data/metadata/{name}.csv", encoding="utf-8")))
    ws = wb.create_sheet(name)
    for r in rows: ws.append(r)
out = ROOT / "data/metadata/codebook.xlsx"; wb.save(out); print(out)
