"""Unit tests. ALL fixtures are SYNTHETIC, invented for testing only.
They are not real population data and must never leave tests/."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipelines"))
from ethnoatlas import Observation, Registries, validate_observations, totals_check

REG = Registries(Path(__file__).resolve().parents[1] / "data" / "metadata")

def synthetic(**kw):
    base = dict(observation_id="synthetic_1", source_id="SYNTHETIC_SOURCE",
                table_id="SYNTHETIC_TABLE", reference_date="2026-01-15",
                census_year=2026, geographic_id="uzb", geographic_level="country",
                boundary_version="contemporary (2026)", demographic_dimension="ethnicity",
                classification_version="census2026_published7", group_id="eth_uzbek",
                original_group_label="SYNTHETIC label", population_count=800,
                denominator=1000, population_share=80.0,
                verification_status="verified", disclosure_status="public",
                source_page="synthetic p.1")
    base.update(kw); return Observation(**base)

def codes(obs, **kw):
    return {i.code for i in validate_observations(obs, REG, **kw)}

class TestValidate(unittest.TestCase):
    def test_valid_synthetic_passes(self):
        self.assertEqual(validate_observations([synthetic()], REG), [])
    def test_genuine_zero_is_reported(self):
        o = synthetic(population_count=0, population_share=0.0)
        self.assertEqual(codes([o]), set())
    def test_duplicate_detected(self):
        self.assertIn("duplicate", codes([synthetic(), synthetic(observation_id="synthetic_2")]))
    def test_invalid_geo_and_group(self):
        self.assertIn("invalid_geographic_id", codes([synthetic(geographic_id="nowhere")]))
        self.assertIn("invalid_group_id", codes([synthetic(group_id="eth_invented")]))
    def test_group_not_in_classification(self):
        # eth_tatar documented 1989/2019, not in 2026 published-7
        self.assertIn("group_not_in_classification", codes([synthetic(group_id="eth_tatar")]))
    def test_negative_and_share(self):
        self.assertIn("negative_count", codes([synthetic(population_count=-1, population_share=None)]))
        self.assertIn("share_inconsistent", codes([synthetic(population_share=50.0)]))
        self.assertIn("count_exceeds_denominator", codes([synthetic(population_count=1001, population_share=None)]))
    def test_missing_source_ref(self):
        self.assertIn("missing_source_ref", codes([synthetic(source_id="")]))
    def test_boundary_version_unknown(self):
        self.assertIn("boundary_version_unknown", codes([synthetic(boundary_version="made_up_1900")]))
    def test_missing_suppressed_na_carry_no_values(self):
        for status in ("missing", "suppressed", "not_applicable"):
            o = synthetic(value_status=status, disclosure_status="suppressed" if status=="suppressed" else "internal_only")
            self.assertIn("nonreported_with_value", codes([o]), status)
            o2 = synthetic(value_status=status, population_count=None, population_share=None,
                           disclosure_status="suppressed" if status=="suppressed" else "internal_only")
            self.assertNotIn("nonreported_with_value", codes([o2]), status)
    def test_small_count_flagged_not_suppressed(self):
        o = synthetic(population_count=3, denominator=1000, population_share=0.3)
        self.assertIn("small_count_unflagged", codes([o]))
    def test_totals_mismatch_reported(self):
        total = synthetic(observation_id="synthetic_total", group_id="eth_total",
                          population_count=1000, population_share=100.0)
        # eth_total not in registry -> validation error expected, totals check separate
        issues = totals_check([synthetic(), total])
        self.assertEqual([i.code for i in issues], ["totals_mismatch"])

if __name__ == "__main__":
    unittest.main()
