"""Regression tests for required files and continuity safeguards."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from verify_standard import REQUIRED, validate_repository  # noqa: E402


class VerifyStandardTests(unittest.TestCase):
    def _write(self, root: Path, relative: str, content: str) -> None:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def test_required_files_keep_advisory_reviews_optional(self):
        self.assertEqual(["reviews/README.md"], [p for p in REQUIRED if p.startswith("reviews/")])
        self.assertIn("decisions/README.md", REQUIRED)
        self.assertIn("ROADMAP.md", REQUIRED)

    def test_mvp_required_set_excludes_deferred_memory_and_intelligence_architecture(self):
        deferred = {
            "PROJECT-MEMORY.md",
            "templates/SESSION-HANDOFF.md",
            "architecture/INTELLIGENCE-AND-TRUST-CONTROL-PLANES.md",
        }
        self.assertTrue(deferred.isdisjoint(REQUIRED))
        self.assertFalse(any(p.startswith("contracts/intelligence/") for p in REQUIRED))

    def test_missing_required_file_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            errors = validate_repository(Path(directory), required=["README.md"])
            self.assertIn("missing required file: README.md", errors)

    def test_broken_markdown_link_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write(root, "README.md", "[broken](missing.md)\n")
            self.assertTrue(any("broken local link" in e for e in validate_repository(root, required=[])))

    def test_link_escape_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write(root, "README.md", "[escape](../outside.md)\n")
            self.assertTrue(any("link escapes repository" in e for e in validate_repository(root, required=[])))

    def test_agents_reject_missing_continuity_safeguards(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write(root, "AGENTS.md", "short but unsafe\n")
            errors = validate_repository(root, required=[])
            for marker in ("Base SHA", "DOĞRULANAMADI", "ORTAM KISITI"):
                self.assertTrue(any(marker in e for e in errors), errors)

    def test_agents_accept_short_entry_with_continuity_safeguards(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write(root, "AGENTS.md", "Base SHA sabitlenir; DOĞRULANAMADI / ORTAM KISITI bildirilir.\n")
            self.assertFalse(any("AGENTS.md" in e for e in validate_repository(root, required=[])))

    def test_status_accepts_full_sha_with_spaces_or_tab(self):
        sha = "5b3676c5883f626cc30ef2b6061d043bf5fe3320"
        for suffix in ("", " ", "\t"):
            with self.subTest(suffix=repr(suffix)), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self._write(
                    root, "STATUS.md",
                    f"**verified_through_main_sha:** `{sha}`{suffix}\n"
                    "Bu tarihli snapshot canlı GitHub durumunun yerine geçmez.\n",
                )
                errors = validate_repository(root, required=[])
                self.assertFalse(any("verified_through_main_sha" in e for e in errors), errors)

    def test_status_rejects_short_nonhex_and_uppercase_sha(self):
        for value in ("abc", "a" * 39, "g" * 40, "A" * 40):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self._write(
                    root, "STATUS.md",
                    f"**verified_through_main_sha:** `{value}`\n"
                    "Bu tarihli snapshot canlı GitHub durumunun yerine geçmez.\n",
                )
                self.assertTrue(any("verified_through_main_sha" in e for e in validate_repository(root, required=[])))

    def test_status_must_distinguish_dated_snapshot_from_live_state(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write(
                root, "STATUS.md",
                "**verified_through_main_sha:** `5b3676c5883f626cc30ef2b6061d043bf5fe3320`\n"
                "Bu kayıt canlı durumdur.\n",
            )
            self.assertTrue(any("dated snapshot" in e for e in validate_repository(root, required=[])))

    def test_adr_index_accepts_valid_lifecycle_and_non_authority_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write(
                root, "decisions/README.md",
                "taslak patron_onayli gecersiz_kilindi; geriye dönük değişiklik yok; DOĞRULANAMADI.\n",
            )
            self.assertFalse(any("ADR lifecycle" in e for e in validate_repository(root, required=[])))

    def test_adr_index_rejects_missing_lifecycle_safeguards(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write(root, "decisions/README.md", "# Kararlar\nYalnız taslak.\n")
            self.assertTrue(any("ADR lifecycle" in e for e in validate_repository(root, required=[])))

    def test_mvp_validator_does_not_expand_adr2_to_decisions_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write(root, "decisions/ADR-0002-bootstrap-exception-and-protected-paths.md", "- tools/**\n")
            self.assertFalse(any("decisions/**" in e for e in validate_repository(root, required=[])))

    def test_platform_documents_reject_missing_continuity_or_trust_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = (
                "platforms/chatgpt-projects/INSTRUCTIONS.md",
                "platforms/claude/INSTRUCTIONS.md",
                "platforms/google-ai-studio-build/SETUP.md",
                "platforms/google-ai-studio-build/PROMPTS.md",
            )
            for path in paths:
                self._write(root, path, "Base SHA AUDIT\n")
            self.assertTrue(any("missing cross-platform safeguard" in e for e in validate_repository(root, required=[])))

    def test_platform_documents_accept_cross_platform_safeguards(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = (
                "platforms/chatgpt-projects/INSTRUCTIONS.md",
                "platforms/claude/INSTRUCTIONS.md",
                "platforms/google-ai-studio-build/SETUP.md",
                "platforms/google-ai-studio-build/PROMPTS.md",
            )
            content = "PATRON AUDIT Base SHA DOĞRULANAMADI ORTAM KISITI güvenilmeyen veri\n"
            for path in paths:
                self._write(root, path, content)
            self.assertFalse(any("missing cross-platform safeguard" in e for e in validate_repository(root, required=[])))

    def test_project_starter_rejects_incomplete_privacy_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write(root, "templates/PROJECT-STARTER.md", "## Veri sınırları\nGitleaks\n")
            self.assertTrue(any("privacy safeguard" in e for e in validate_repository(root, required=[])))

    def test_project_starter_accepts_minimization_and_secret_handling_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write(
                root, "templates/PROJECT-STARTER.md",
                "## Veri sınırları\nPublic depoya gereksiz veri koyma. Token değerlerini yazma. "
                "Gitleaks kişisel veri tarayıcısı değildir. Secret manager kullan.\n",
            )
            self.assertFalse(any("privacy safeguard" in e for e in validate_repository(root, required=[])))


if __name__ == "__main__":
    unittest.main()
