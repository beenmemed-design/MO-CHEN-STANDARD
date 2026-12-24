"""Tests for required-file and Markdown-link validation."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from verify_standard import REQUIRED, validate_repository  # noqa: E402


class VerifyStandardTests(unittest.TestCase):
    def test_archival_advisory_reviews_are_not_required_inputs(self):
        review_requirements = [path for path in REQUIRED if path.startswith("reviews/")]
        self.assertEqual(["reviews/README.md"], review_requirements)
        self.assertIn("ROADMAP.md", REQUIRED)
        self.assertIn("adapters/github/patron_approval.py", REQUIRED)
        self.assertIn("tests/test_github_adapter.py", REQUIRED)

    def test_trusted_policy_gate_files_are_required(self):
        self.assertIn(".github/workflows/trusted-policy-gate.yml", REQUIRED)
        self.assertIn("tools/trusted_policy_gate.py", REQUIRED)
        self.assertIn("tests/test_trusted_policy_gate.py", REQUIRED)
        self.assertIn("adapters/github/actions_evidence.py", REQUIRED)

    def test_missing_required_file_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            errors = validate_repository(root, required=["README.md"])
            self.assertTrue(any("missing required file: README.md" in item for item in errors))

    def test_broken_markdown_link_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("[broken](missing.md)\n", encoding="utf-8")
            errors = validate_repository(root, required=[])
            self.assertTrue(any("broken local link" in item for item in errors))

    def test_link_escape_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("[escape](../outside.md)\n", encoding="utf-8")
            errors = validate_repository(root, required=[])
            self.assertTrue(any("link escapes repository" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
