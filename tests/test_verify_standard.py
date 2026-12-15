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

    def test_agents_must_keep_base_sha_and_unverifiable_state_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_text("short but unsafe", encoding="utf-8")
            errors = validate_repository(root, required=[])
            self.assertTrue(any("Base SHA" in item for item in errors))
            self.assertTrue(any("DOĞRULANAMADI" in item for item in errors))

    def test_status_requires_full_verified_main_sha(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "STATUS.md").write_text(
                "**verified_through_main_sha:** `abc`\nBu tarihli snapshot canlı durum değildir.\n",
                encoding="utf-8",
            )
            errors = validate_repository(root, required=[])
            self.assertTrue(any("verified_through_main_sha" in item for item in errors))

    def test_adr_legacy_status_and_protected_decisions_are_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            decisions = root / "decisions"
            decisions.mkdir()
            (decisions / "README.md").write_text(
                "taslak patron_onayli gecersiz_kilindi geriye dönük DOĞRULANAMADI",
                encoding="utf-8",
            )
            (decisions / "ADR-0002-bootstrap-exception-and-protected-paths.md").write_text(
                "- decisions/**\n", encoding="utf-8"
            )
            errors = validate_repository(root, required=[])
            self.assertFalse(any("ADR lifecycle" in item for item in errors))
            self.assertFalse(any("decisions/**" in item for item in errors))

    def test_platform_documents_share_base_sha_and_access_failure_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = (
                "platforms/chatgpt-projects/INSTRUCTIONS.md",
                "platforms/claude/INSTRUCTIONS.md",
                "platforms/google-ai-studio-build/SETUP.md",
                "platforms/google-ai-studio-build/PROMPTS.md",
            )
            for path in paths:
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("Base SHA DOĞRULANAMADI ORTAM KISITI", encoding="utf-8")
            errors = validate_repository(root, required=[])
            self.assertFalse(any("missing cross-platform safeguard" in item for item in errors))

    def test_project_starter_documents_privacy_and_secret_scanner_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            starter = root / "templates" / "PROJECT-STARTER.md"
            starter.parent.mkdir(parents=True)
            starter.write_text(
                "## Veri sınırları\nGitleaks kişisel veri için tam koruma sağlamaz.",
                encoding="utf-8",
            )
            errors = validate_repository(root, required=[])
            self.assertFalse(any("privacy safeguard" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
