"""Validators (spec §7.3). Each returns Issue objects; nothing is auto-corrected."""
from dataclasses import dataclass
from .schema import (ValueStatus, OBSERVATION_TYPES, DIMENSIONS, VERIFICATION,
                     COMPARABILITY, DISCLOSURE, SEX, URBAN_RURAL)

@dataclass
class Issue:
    severity: str   # error | warning
    code: str
    observation_id: str
    message: str

SMALL_COUNT_FLAG = 5  # flag (never suppress/alter) very small published counts

def validate_observations(obs, registries, share_tolerance_pp=0.15,
                          extra_boundary_versions=()):
    issues, seen = [], {}
    allowed_boundaries = registries.boundary_versions | set(extra_boundary_versions)
    for o in obs:
        def err(code, msg): issues.append(Issue("error", code, o.observation_id, msg))
        def warn(code, msg): issues.append(Issue("warning", code, o.observation_id, msg))

        # duplicates
        k = o.natural_key()
        if k in seen:
            err("duplicate", f"natural key duplicates {seen[k]}")
        seen[k] = o.observation_id

        # source reference completeness
        if not o.source_id or not o.table_id:
            err("missing_source_ref", "source_id/table_id required")
        if not o.source_page and not o.source_table:
            warn("missing_source_locator", "no source page or table locator")

        # enums
        for name, allowed in [("observation_type", OBSERVATION_TYPES),
                              ("demographic_dimension", DIMENSIONS),
                              ("verification_status", VERIFICATION),
                              ("comparability_status", COMPARABILITY),
                              ("disclosure_status", DISCLOSURE),
                              ("sex", SEX), ("urban_rural", URBAN_RURAL)]:
            if getattr(o, name) not in allowed:
                err("invalid_enum", f"{name}={getattr(o, name)!r} not in {sorted(allowed)}")
        if o.value_status not in {v.value for v in ValueStatus}:
            err("invalid_enum", f"value_status={o.value_status!r}")

        # geography registry join + level + boundary compatibility
        geo = registries.geographies.get(o.geographic_id)
        if geo is None:
            err("invalid_geographic_id", f"{o.geographic_id} not in geography registry")
        elif geo["geographic_level"] != o.geographic_level:
            err("geographic_level_mismatch",
                f"registry level {geo['geographic_level']} != {o.geographic_level}")
        if o.boundary_version not in allowed_boundaries:
            err("boundary_version_unknown",
                f"{o.boundary_version!r} not a registered boundary version; "
                "historical versions must be registered, not assumed")
        elif geo is not None and o.boundary_version != geo["boundary_version"]:
            warn("boundary_version_differs_from_registry",
                 "observation boundary vintage differs from registry row; "
                 "verify this is a documented historical unit")

        # group registry join (only ethnicity dimension joins ethnicity registry)
        if o.demographic_dimension == "ethnicity":
            if o.group_id not in registries.group_ids:
                err("invalid_group_id", f"{o.group_id} not in ethnicity registry")
            elif (o.group_id, o.classification_version) not in registries.group_classifications:
                err("group_not_in_classification",
                    f"{o.group_id} not documented under {o.classification_version}; "
                    "register the category from the source before use")
        if not o.original_group_label:
            err("missing_original_label", "original published label must be preserved")

        # value-status semantics: missing/suppressed/n-a carry no numbers;
        # genuine zero is REPORTED with count 0
        if o.value_status != ValueStatus.REPORTED.value:
            if o.population_count is not None or o.population_share is not None:
                err("nonreported_with_value",
                    f"{o.value_status} observation must not carry count/share")
        else:
            if o.population_count is None:
                err("reported_without_count", "reported observation needs a count (0 if zero)")
            elif o.population_count < 0:
                err("negative_count", f"count {o.population_count}")
            elif 0 < o.population_count < SMALL_COUNT_FLAG and o.disclosure_status == "public":
                warn("small_count_unflagged",
                     f"published count {o.population_count} < {SMALL_COUNT_FLAG}: "
                     "set disclosure_status=flag_small_count (do not suppress)")

        # denominator / share consistency
        if o.denominator is not None and o.denominator <= 0:
            err("invalid_denominator", f"denominator {o.denominator}")
        if (o.population_count is not None and o.denominator is not None
                and o.population_count > o.denominator):
            err("count_exceeds_denominator",
                f"{o.population_count} > denominator {o.denominator}")
        if o.population_share is not None:
            if not 0 <= o.population_share <= 100:
                err("share_out_of_range", f"share {o.population_share}")
            elif o.population_count is not None and o.denominator:
                computed = 100 * o.population_count / o.denominator
                if abs(computed - o.population_share) > share_tolerance_pp:
                    err("share_inconsistent",
                        f"published {o.population_share}% vs computed {computed:.2f}% "
                        f"(tolerance {share_tolerance_pp}pp for published rounding)")

        # disclosure coherence
        if o.value_status == ValueStatus.SUPPRESSED.value and o.disclosure_status != "suppressed":
            err("disclosure_mismatch", "suppressed value needs disclosure_status=suppressed")
        if o.disclosure_status == "suppressed" and o.value_status == ValueStatus.REPORTED.value:
            err("disclosure_mismatch", "reported value cannot be disclosure-suppressed")
    return issues

def totals_check(obs, group_total_id="eth_total"):
    """Sum of group counts vs published total within same cell, where a total
    observation exists. Returns issues; discrepancies are reported, never forced."""
    issues, cells = [], {}
    for o in obs:
        if o.value_status != ValueStatus.REPORTED.value or o.population_count is None:
            continue
        key = (o.source_id, o.table_id, o.reference_date, o.geographic_id,
               o.demographic_dimension, o.classification_version, o.sex,
               o.age_group, o.urban_rural, o.mother_tongue_label)
        cells.setdefault(key, []).append(o)
    for key, rows in cells.items():
        totals = [r for r in rows if r.group_id == group_total_id]
        parts = [r for r in rows if r.group_id != group_total_id]
        if totals and parts:
            s, t = sum(r.population_count for r in parts), totals[0].population_count
            if s != t:
                issues.append(Issue("warning", "totals_mismatch", totals[0].observation_id,
                                    f"sum of groups {s} != published total {t} in cell {key}; "
                                    "investigate (residual/unknown categories may explain)"))
    return issues
