"""Tests for required-file and Markdown-link validation."""
from __future__ import annotations

import re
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

    def test_pip_audit_toolchain_source_and_lock_are_exact_and_hash_complete(self):
        source_path = ROOT / "contracts" / "pip-audit-toolchain.in"
        lock_path = ROOT / "contracts" / "pip-audit-toolchain.txt"
        source = [
            line.strip()
            for line in source_path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        lock_lines = lock_path.read_text(encoding="utf-8").splitlines()
        lock_entries = {}
        index = 0
        while index < len(lock_lines):
            line = lock_lines[index]
            if not line.strip() or line.lstrip().startswith("#"):
                index += 1
                continue
            requirement = re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+!-]+) \\\\", line)
            self.assertIsNotNone(requirement, f"not an exact pinned requirement: {line!r}")
            self.assertLess(index + 1, len(lock_lines), "requirement missing its hash line")
            hash_match = re.fullmatch(r"\\s+--hash=sha256:([0-9a-f]{64})", lock_lines[index + 1])
            self.assertIsNotNone(hash_match, f"missing/invalid SHA-256 hash after {line!r}")
            name, version = requirement.groups()
            canonical_name = name.casefold().replace("_", "-")
            self.assertNotIn(canonical_name, lock_entries)
            lock_entries[canonical_name] = version
            index += 2

        source_entries = {}
        for line in source:
            match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+!-]+)", line)
            self.assertIsNotNone(match, f"source requirement is not exactly pinned: {line!r}")
            name, version = match.groups()
            source_entries[name.casefold().replace("_", "-")] = version

        self.assertEqual(source_entries, lock_entries)
        self.assertIn("pip-audit", lock_entries)
        self.assertIn("pip", lock_entries)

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
