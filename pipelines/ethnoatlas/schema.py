"""Observation schema (spec §7.2). Stdlib only; duckdb/parquet export deferred
until those packages are available — CSV is the interchange format for now."""
from dataclasses import dataclass, fields
from enum import Enum

class ValueStatus(str, Enum):
    REPORTED = "reported"            # includes genuine zero (count == 0)
    MISSING = "missing"              # source exists, value not obtained/readable
    SUPPRESSED = "suppressed"        # withheld under disclosure control
    NOT_APPLICABLE = "not_applicable"  # category did not exist in that census

OBSERVATION_TYPES = {"census", "administrative_estimate", "reconstruction", "projection"}
DIMENSIONS = {"ethnicity", "mother_tongue", "language_proficiency", "citizenship",
              "country_of_birth", "migration_status"}
VERIFICATION = {"verified", "identified_not_verified", "unverified"}
COMPARABILITY = {"comparable", "comparable_with_caution", "non_comparable", "unknown"}
DISCLOSURE = {"public", "flag_small_count", "suppressed", "internal_only"}
SEX = {"total", "male", "female"}
URBAN_RURAL = {"total", "urban", "rural"}

@dataclass
class Observation:
    observation_id: str
    source_id: str
    table_id: str
    reference_date: str          # ISO date or year, as published
    census_year: int
    geographic_id: str
    geographic_level: str
    boundary_version: str
    demographic_dimension: str
    classification_version: str
    group_id: str
    original_group_label: str
    sex: str = "total"
    age_group: str = "total"
    urban_rural: str = "total"
    # Cross-tabulated mother tongue within an ethnic group (NSC 2026 final
    # table 2.10): group_id stays the ethnic group, this preserves the
    # published mother-tongue column label. Empty otherwise.
    mother_tongue_label: str = ""
    population_count: int | None = None
    denominator: int | None = None
    population_share: float | None = None   # percent 0-100, as published or computed
    value_status: str = ValueStatus.REPORTED.value
    observation_type: str = "census"
    verification_status: str = "unverified"
    comparability_status: str = "unknown"
    disclosure_status: str = "internal_only"
    source_page: str = ""
    source_table: str = ""
    notes: str = ""

    def natural_key(self):
        return (self.source_id, self.table_id, self.reference_date, self.geographic_id,
                self.boundary_version, self.demographic_dimension,
                self.classification_version, self.group_id, self.sex,
                self.age_group, self.urban_rural, self.mother_tongue_label)

FIELD_NAMES = [f.name for f in fields(Observation)]
