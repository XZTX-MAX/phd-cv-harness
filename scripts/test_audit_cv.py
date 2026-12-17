"""Exercise the local comparison CLI with fictional CV excerpts."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("audit_cv.py")


class CVChecks(unittest.TestCase):
    def check_cv(self, original, revised, *options, pairs=None, expect=1):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / "before.txt").write_text(original, encoding="utf-8-sig")
            (root / "after.md").write_text(revised, encoding="utf-8")
            args = [sys.executable, str(SCRIPT), "before.txt", "after.md", *options]
            if pairs is not None:
                (root / "edits.json").write_text(json.dumps(pairs), encoding="utf-8")
                args.extend(["--pairs", "edits.json"])
            result = subprocess.run(args, cwd=root, capture_output=True, encoding="utf-8", timeout=15)
            self.assertEqual(result.returncode, expect, result.stderr or result.stdout)
            report = json.loads(result.stderr if expect == 2 else result.stdout)
            if expect == 2:
                self.assertEqual(report["status"], "error")
            return report

    def test_concise_rewrite_and_equivalent_numeric_format(self):
        report = self.check_cv(
            "I was responsible for analyzing 1,200 samples at 50 Hz.",
            "Analyzed 1200 samples at 50Hz.", "--require", "Analyzed", expect=0,
        )
        self.assertEqual(report["issues"], [])

    def test_publication_and_contribution_inflation(self):
        report = self.check_cv("Assisted with offline replay. Under review.",
                               "Led real-time deployment. Published.")
        self.assertTrue({"publication", "validation", "role"} <= {i["kind"] for i in report["issues"]})

    def test_chinese_scope_and_status(self):
        report = self.check_cv("协助团队完成离线回放，论文在审。", "独立完成实车部署，论文已发表。")
        self.assertTrue({"publication", "validation", "role"} <= {i["kind"] for i in report["issues"]})

    def test_altered_units_and_counts(self):
        report = self.check_cv("Tested at 10 kW with 5% drift.", "Tested at 10 W with 5% drift and 5% loss.")
        change = next(i for i in report["issues"] if i["kind"] == "quantity")
        self.assertEqual(change["removed"], {"10kW": 1})
        self.assertEqual(change["added"], {"10W": 1, "5%": 1})

    def test_wrong_project_with_same_document_totals(self):
        pairs = [{"id": "A", "before": "A used 4 trials.", "after": "A used 9 trials."},
                 {"id": "B", "before": "B used 9 trials.", "after": "B used 4 trials."}]
        report = self.check_cv("A used 4 trials.\nB used 9 trials.",
                               "A used 9 trials.\nB used 4 trials.", pairs=pairs)
        self.assertEqual(report["pairs_compared"], 2)
        self.assertEqual({i["location"] for i in report["issues"]}, {"A", "B"})

    def test_same_value_different_direction(self):
        report = self.check_cv("Error increased by 5%.", "Error decreased by 5%.")
        self.assertEqual([issue["kind"] for issue in report["issues"]], ["direction"])

    def test_units_adjacent_to_chinese_characters(self):
        report = self.check_cv("使用5kW台架。", "使用5W台架。")
        self.assertEqual(report["issues"][0]["added"], {"5W": 1})

    def test_unmatched_or_duplicate_excerpts(self):
        for before in ("Invented.", "Repeated."):
            self.check_cv("Repeated. Repeated.", "Edited.", expect=2,
                          pairs=[{"id": "A", "before": before, "after": "Edited."}])

    def test_known_constraints_and_incomplete_draft(self):
        report = self.check_cv("Training", "Training TBD", "--max-pages", "2", "--require", "Education")
        self.assertEqual({i["kind"] for i in report["issues"]},
                         {"missing_text", "draft_marker", "page_count_unknown"})

    def test_changed_contacts_and_expected_date(self):
        report = self.check_cv("candidate@example.invalid Expected July 2027", "updated@example.invalid May 2027")
        self.assertTrue({"identifier", "month", "qualification"} <= {i["kind"] for i in report["issues"]})

    def test_empty_document(self):
        self.check_cv("Original", " \n ", expect=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
