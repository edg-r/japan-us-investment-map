import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_data import build, evidence


class RevisionAllocations(unittest.TestCase):
    def test_counted_revision_chains(self):
        _, _, records, _, _ = build()
        by_id = {r["id"]: r for r in records}
        expected = {
            "al-mazda-toyota-huntsville-2311": {2018: 1600, 2020: 711},
            "ca-astellas-innovation-center-2024": {},
            "nc-toyota-liberty-13900": {2021: 1290, 2022: 2510, 2023: 10100},
            "nc-fujifilm-holly-springs-3200": {2021: 2000, 2024: 1200},
            "pa-hitachi-energy-switchgear-2025": {},
            "md-meijiyasuda-lgamerica-closing-2026": {2025: 2300, 2026: 300},
        }
        for rid, buckets in expected.items():
            self.assertEqual(by_id[rid]["_year_allocations"], buckets, rid)
        for owner in records:
            if not owner["counted_in_total"]:
                continue
            self.assertAlmostEqual(sum(owner["_year_allocations"].values()) + owner["unallocated_usd_m"], owner["value_usd_m"])
            version = owner
            while version.get("supersedes"):
                version = by_id[version["supersedes"]]
                self.assertFalse(version["counted_in_total"], version["id"])
                if version.get("value_usd_m") is not None:
                    ev = evidence(version)
                    if owner["unallocated_usd_m"] == owner["value_usd_m"] and not owner["_year_allocations"]:
                        self.assertFalse(ev[1], version["id"])
                    elif version["id"] in {"ca-astellas-innovation-center-2022", "pa-hitachi-energy-switchgear-2024"}:
                        self.assertLess(len(ev[0]["value"]), 2)
                        self.assertEqual(owner["unallocated_usd_m"], owner["value_usd_m"])
