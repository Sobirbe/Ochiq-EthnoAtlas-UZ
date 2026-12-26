"""Tranche 10: egov 2021 estimate + NSC 2026 final (registry/crosswalk in
repo; observation CSVs are local/gitignored, so those checks skip when
absent, e.g. in CI)."""
import csv, unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META = ROOT / "data" / "metadata"
INTERIM = ROOT / "data" / "interim"
PROCESSED = ROOT / "data" / "processed" / "historical_ethnicity.csv"


def rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


class TestEgov2021Nsc2026Final(unittest.TestCase):
    def test_registry_counts(self):
        counts = Counter(r["classification_version"]
                         for r in rows(META / "ethnicity_registry.csv"))
        self.assertEqual(counts["estimate2021_egov"], 22)  # 21 named + other
        self.assertEqual(counts["census2026_final_published7"], 8)
        labels = {r["original_label"] for r in
                  rows(META / "ethnicity_registry.csv")
                  if r["classification_version"] == "estimate2021_egov"}
        self.assertIn("lo‘li", labels)
        self.assertIn("boshqa millatlar", labels)

    def test_crosswalk_additions(self):
        cw = rows(META / "ethnicity_crosswalk.csv")
        pairs = Counter((r["from_classification"], r["to_classification"])
                        for r in cw)
        self.assertEqual(pairs[("estimate2021_egov",
                                "census2026_final_published7")], 22)
        self.assertEqual(pairs[("census1989", "estimate2021_egov")], 130)
        self.assertEqual(pairs[("census2026_published7",
                                "census2026_final_published7")], 8)
        by = {(r["group_id"], r["from_classification"]): r for r in cw}
        # named in 2021, inside 2026 residual: truncation, not disappearance
        for gid in ("eth_tatar", "eth_korean", "eth_ukrainian"):
            r = by[(gid, "estimate2021_egov")]
            self.assertEqual(r["target_group_id"], "eth_other")
            self.assertEqual(r["mapping_status"],
                             "resolved_to_published_residual_only")
        # egov residual unresolved (contents differ from 2026 other)
        self.assertTrue(by[("eth_other", "estimate2021_egov")]
                        ["mapping_status"].startswith("unresolved"))
        # tsygane -> lo'li is candidate only, never resolved
        r = by[("eth1989_tsygane", "census1989")]
        # (1989 also maps to 2026 preliminary; find the egov row)
        r = next(r for r in cw if r["group_id"] == "eth1989_tsygane"
                 and r["to_classification"] == "estimate2021_egov")
        self.assertEqual(r["mapping_status"], "candidate_unverified")

    def test_observation_sums_if_present(self):
        egov = INTERIM / "observations_2021_egov.csv"
        final = INTERIM / "observations_2026_final.csv"
        if not egov.exists() or not final.exists():
            self.skipTest("interim observations local only")
        e = rows(egov)
        self.assertEqual(len(e), 330)
        self.assertTrue(all(r["observation_type"]
                            == "administrative_estimate" for r in e))
        nat = [r for r in e if r["geographic_id"] == "uzb"]
        self.assertEqual(sum(int(r["population_count"]) for r in nat),
                         34558891)
        # reported zeros preserved, never dropped
        zeros = {(r["geographic_id"], r["group_id"]) for r in e
                 if int(r["population_count"]) == 0}
        self.assertIn(("uzb_qr", "eth_lyuli"), zeros)
        f = rows(final)
        self.assertEqual(len(f), 1575)
        self.assertEqual(Counter(r["table_id"] for r in f),
                         {"2.1": 120, "2.3": 240, "2.4": 240, "2.10": 975})
        nat21 = [r for r in f if r["table_id"] == "2.1"
                 and r["geographic_id"] == "uzb"]
        self.assertEqual(sum(int(r["population_count"]) for r in nat21),
                         39047321)

    def test_processed_supersession_if_present(self):
        if not PROCESSED.exists():
            self.skipTest("processed dataset local only")
        obs = rows(PROCESSED)
        self.assertEqual(len(obs), 2638)  # 853 - 120 prelim + 330 + 1575
        self.assertFalse(any(r["source_id"] == "nsc2026_preliminary"
                             for r in obs))
        self.assertEqual(
            Counter(r["classification_version"] for r in obs)
            ["estimate2021_egov"], 330)


if __name__ == "__main__":
    unittest.main()
