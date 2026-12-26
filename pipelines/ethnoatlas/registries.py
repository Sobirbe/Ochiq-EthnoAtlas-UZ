"""Load registry CSVs from data/metadata/ for validation joins."""
import csv
from pathlib import Path

def _rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))

class Registries:
    def __init__(self, metadata_dir):
        d = Path(metadata_dir)
        self.geographies = {r["geographic_id"]: r for r in _rows(d / "geography_registry.csv")}
        eth = _rows(d / "ethnicity_registry.csv")
        # (group_id, classification_version) pairs actually documented
        self.group_classifications = {(r["group_id"], r["classification_version"]) for r in eth}
        self.group_ids = {r["group_id"] for r in eth}
        self.classification_versions = {r["classification_version"] for r in eth}
        self.boundary_versions = {r["boundary_version"] for r in self.geographies.values()}
