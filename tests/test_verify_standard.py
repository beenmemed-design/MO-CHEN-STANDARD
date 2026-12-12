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
    def test_pr_specific_historical_review_is_not_required(self):
        self.assertNotIn("reviews/google-ai-studio-pr1-review-2026-12-08.md", REQUIRED)
        self.assertIn("reviews/README.md", REQUIRED)

    def test_project_memory_files_are_required(self):
        self.assertIn("PROJECT-MEMORY.md", REQUIRED)
        self.assertIn("architecture/INTELLIGENCE-AND-TRUST-CONTROL-PLANES.md", REQUIRED)
        self.assertIn("tests/test_project_memory.py", REQUIRED)
        self.assertIn("contracts/intelligence/task-envelope.schema.json", REQUIRED)
        self.assertIn("contracts/intelligence/agent-assignment.schema.json", REQUIRED)
        self.assertIn("contracts/intelligence/task-event.schema.json", REQUIRED)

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
