"""Exercise the creation workflow on synthetic evidence in isolated directories."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from audit_cv import read_cv


class BuildTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.destination = self.root / "output"
        self.script = Path(__file__).with_name("build_cv.py").resolve()
        notes = "Alex Chen, alex@example.invalid\nMSc in History, expected 2027."
        research = "Coded 18 interviews. Manuscript under review."
        (self.root / "notes.txt").write_text(notes, encoding="utf-8")
        (self.root / "work.md").write_text(research, encoding="utf-8")
        self.entry = {"title": "Archive project", "detail": research, "refs": ["paper"]}
        self.data = {
            "evidence": {
                "bio": {"file": "notes.txt", "quote": notes.splitlines()[0]},
                "degree": {"file": "notes.txt", "quote": notes.splitlines()[1]},
                "paper": {"file": "work.md", "quote": research},
            },
            "header": {"name": "Alex Chen", "contacts": ["alex@example.invalid"], "refs": ["bio"]},
            "sections": [
                {"title": "Education", "entries": [
                    {"title": "MSc in History", "date": "Expected 2027", "refs": ["degree"]}
                ]},
                {"title": "Research", "entries": [self.entry]},
            ],
        }

    def generate(self, mode="md", expect=0):
        profile = self.root / "profile.json"
        profile.write_text(json.dumps(self.data), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-B", self.script, profile, self.destination, "--format", mode],
            cwd=self.root.parent, capture_output=True, encoding="utf-8", timeout=15,
        )
        self.assertEqual(result.returncode, expect, result.stdout + result.stderr)
        return json.loads(result.stderr if expect == 2 else result.stdout)

    def test_composes_from_two_sources_without_prior_cv(self):
        self.assertEqual(self.generate()["entries"], 2)
        cv = (self.destination / "CV.md").read_text(encoding="utf-8")
        self.assertIn("Expected 2027", cv)
        self.assertIn("Coded 18 interviews.", cv)
        self.assertNotIn("notes.txt", cv)
        self.assertEqual([file.name for file in self.destination.iterdir()], ["CV.md"])

    def test_missing_quote_or_invalid_ref_stops_before_output(self):
        self.entry["refs"] = ["absent"]
        self.generate(expect=2)
        self.entry["refs"] = ["paper"]
        self.data["evidence"]["paper"]["quote"] = "Published in 2026."
        self.generate(expect=2)
        self.assertFalse(self.destination.exists())

    def test_wrong_study_metric_and_status_get_flagged(self):
        self.entry["detail"] = "Coded 27 interviews. Published."
        report = self.generate(expect=1)
        self.assertEqual({issue["kind"] for issue in report["issues"]}, {"publication", "quantity"})
        self.assertEqual({issue["location"] for issue in report["issues"]}, {"section 2, entry 1"})

    def test_incomplete_identity_is_a_draft(self):
        self.data["header"] = {}
        report = self.generate(expect=1)
        self.assertIn({"kind": "incomplete_header"}, report["issues"])
        self.assertNotIn("Alex Chen", (self.destination / "CV.md").read_text(encoding="utf-8"))

    def test_source_text_cannot_insert_tex_commands(self):
        self.entry["title"] = r"R&D: 100% of data_file #1 \input{other}"
        self.generate("tex", expect=1)
        source = (self.destination / "CV.tex").read_text(encoding="utf-8")
        self.assertIn(r"R\&D: 100\% of data\_file \#1", source)
        self.assertNotIn(r"\input{other}", source)

    def test_existing_directory_preserved(self):
        self.generate()
        existing = (self.destination / "CV.md").read_bytes()
        self.entry["title"] = "Second run"
        self.generate(expect=2)
        self.assertEqual((self.destination / "CV.md").read_bytes(), existing)

    def test_incomplete_pdf_extraction_with_success_exit_code(self):
        partial = subprocess.CompletedProcess([], 0, b"Only English", b"Syntax Error: Missing language pack")
        valid = subprocess.CompletedProcess([], 0, "English 中文\f第二页\f".encode(), b"")
        with patch("audit_cv.shutil.which", side_effect=lambda tool: tool), \
                patch("audit_cv.subprocess.run", side_effect=[partial, valid]):
            self.assertEqual(read_cv(self.root / "sample.pdf"), ("English 中文 第二页", 2))


if __name__ == "__main__":
    unittest.main(verbosity=2)
