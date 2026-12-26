"""Tranche 9: 1959/1970/1979/1989 republic tables (registry/crosswalk in
repo; observation CSVs are local/gitignored, so those checks skip when
absent, e.g. in CI)."""
import csv, unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META = ROOT / "data" / "metadata"
INTERIM = ROOT / "data" / "interim"


def rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


class TestSovietTables(unittest.TestCase):
    def test_registry_counts(self):
        counts = Counter(r["classification_version"]
                         for r in rows(META / "ethnicity_registry.csv"))
        # 1959: 88 group rows + 39 subcomponents - 1 (евреи aggregate and
        # 'из них евреи' share one registry row)
        self.assertEqual(counts["census1959"], 126)
        self.assertEqual(counts["census1970"], 123)
        self.assertEqual(counts["census1979"], 125)
        self.assertEqual(counts["census1989"], 130)  # full list, incl. 1 zero

    def test_crosswalk_sequential_coverage(self):
        cw = rows(META / "ethnicity_crosswalk.csv")
        pairs = Counter((r["from_classification"], r["to_classification"])
                        for r in cw)
        for pair, n in [(("census1939", "census1959"), 94),
                        (("census1959", "census1970"), 126),
                        (("census1970", "census1979"), 123),
                        (("census1979", "census1989"), 125),
                        (("census1939", "census1989"), 94),
                        (("census1989", "census2026_published7"), 130)]:
            self.assertEqual(pairs[pair], n, pair)
        # no stale ten-group 1989 note survives
        self.assertFalse(any("Full 1989 list not acquired" in r["notes"]
                             for r in cw))

    def test_observation_exact_sums_if_present(self):
        expected = {1959: (88, 8105704), 1970: (123, 11959582),
                    1979: (125, 15389307), 1989: (130, 19810077)}
        for year, (n, total) in expected.items():
            path = INTERIM / f"observations_{year}_uzssr.csv"
            if not path.exists():
                self.skipTest(f"{path.name} local only")
            obs = rows(path)
            self.assertEqual(len(obs), n, year)
            self.assertEqual(sum(int(r["population_count"]) for r in obs),
                             total, year)
            self.assertTrue(all(int(r["denominator"]) == total for r in obs))


if __name__ == "__main__":
    unittest.main()
