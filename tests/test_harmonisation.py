"""Tranche 8 harmonisation/disclosure registry tests (metadata only)."""
import csv, unittest
from collections import Counter
from pathlib import Path

META = Path(__file__).resolve().parents[1] / "data" / "metadata"

def rows(name):
    with open(META / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))

class TestHarmonisation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cross = rows("ethnicity_crosswalk.csv")
        cls.reg = rows("ethnicity_registry.csv")
        cls.hist = rows("historical_geography_registry_1939.csv")
        cls.geo_cross = rows("geography_crosswalk.csv")
        cls.disc = rows("disclosure_review_1939_district.csv")

    def test_every_1926_1939_category_mapped_to_2026(self):
        for year, expected in ((1926, 173), (1939, 94)):
            cats = {r["group_id"] for r in self.reg
                    if r["classification_version"] == f"census{year}"}
            mapped = {r["group_id"] for r in self.cross
                      if r["from_classification"] == f"census{year}"
                      and r["to_classification"] == "census2026_published7"}
            self.assertEqual(len(cats), expected, year)
            self.assertEqual(cats, mapped, year)

    def test_unresolved_has_no_target_and_vice_versa(self):
        for r in self.cross:
            if r["mapping_status"].startswith("unresolved"):
                self.assertEqual(r["target_group_id"], "", r)
            elif r["mapping_status"].startswith(("resolved", "candidate")):
                self.assertNotEqual(r["target_group_id"], "", r)

    def test_kazaki_is_kazakhs_qurama_unresolved(self):
        by = {(r["group_id"], r["to_classification"]): r for r in self.cross
              if r["from_classification"] == "census1926"}
        self.assertEqual(by[("eth1926_kazaki", "census2026_published7")]["target_group_id"],
                         "eth_kazakh")
        for gid in ("eth_qurama", "eth_kipchak"):
            self.assertTrue(by[(gid, "census1939")]["mapping_status"].startswith("unresolved"))
            self.assertTrue(by[(gid, "census2026_published7")]["mapping_status"].startswith("unresolved"))

    def test_no_qurama_kipchak_in_1939_registry(self):
        self.assertFalse([r for r in self.reg
                          if r["classification_version"] == "census1939"
                          and r["group_id"] in ("eth_qurama", "eth_kipchak")])

    def test_historical_geography_structure(self):
        self.assertEqual(len(self.hist), 357)
        self.assertEqual(Counter(r["row_type"] for r in self.hist),
                         {"oblast_total": 6, "leaf_unit": 141, "subunit": 210})
        ids = [r["geographic_id"] for r in self.hist]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(r["modern_mapping_status"] == "unresolved" for r in self.hist))
        self.assertFalse(any("total" in k and k != "row_type" for k in self.hist[0]))

    def test_geography_crosswalk_unresolved_explicit(self):
        statuses = {r["from_geographic_id"]: r["mapping_status"] for r in self.geo_cross}
        self.assertEqual(statuses["uzb_ssr_1926"], "unresolved_territory_differs")
        self.assertEqual(sum(s.startswith("unresolved") for s in statuses.values()), 5)

    def test_disclosure_decisions_present(self):
        ids = {r["check_id"] for r in self.disc}
        self.assertTrue({"selected_columns", "overlap_extra_detail", "blank_semantics",
                         "small_cells_leaf", "redistribution"} <= ids)

if __name__ == "__main__":
    unittest.main()
