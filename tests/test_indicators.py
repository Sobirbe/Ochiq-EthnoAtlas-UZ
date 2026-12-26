import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipelines"))
from ethnoatlas.indicators import (fractionalization, herfindahl, shannon,
    effective_number_simpson, location_quotient, pp_change, shares)

class TestIndicators(unittest.TestCase):
    def test_shares_sum(self):
        self.assertAlmostEqual(sum(shares([1, 3])), 1.0)
    def test_fractionalization_bounds(self):
        self.assertEqual(fractionalization([10]), 0.0)
        self.assertAlmostEqual(fractionalization([5, 5]), 0.5)
    def test_herfindahl_complement(self):
        self.assertAlmostEqual(fractionalization([2, 3, 5]) + herfindahl([2, 3, 5]), 1.0)
    def test_shannon_single(self):
        self.assertEqual(shannon([7]), 0.0)
    def test_effective_simpson_equal(self):
        self.assertAlmostEqual(effective_number_simpson([5, 5, 5, 5]), 4.0)
    def test_location_quotient(self):
        self.assertAlmostEqual(location_quotient(50, 100, 100, 1000), 5.0)
        self.assertIsNone(location_quotient(1, 0, 1, 10))
    def test_pp_change(self):
        self.assertAlmostEqual(pp_change(0.30, 0.25), 5.0)

if __name__ == "__main__":
    unittest.main()
