"""Regression tests for the canonical project-memory bootstrap."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_MEMORY_FILES = (
    "PROJECT-MEMORY.md",
    "architecture/INTELLIGENCE-AND-TRUST-CONTROL-PLANES.md",
    "decisions/ADR-0003-GITHUB-AS-CANONICAL-PROJECT-MEMORY.md",
    "templates/SESSION-HANDOFF.md",
)

PLATFORM_ADAPTERS = (
    "platforms/chatgpt-projects/INSTRUCTIONS.md",
    "platforms/claude/INSTRUCTIONS.md",
    "platforms/google-ai-studio-build/SETUP.md",
    "platforms/google-ai-studio-build/PROMPTS.md",
)

BOOTSTRAP_MARKERS = (
    "PROJECT-MEMORY.md",
    "main HEAD SHA",
    "Base SHA",
    "PR HEAD SHA",
    "Tested SHA",
    "DOĞRULANAMADI",
    "templates/SESSION-HANDOFF.md",
)


class ProjectMemoryTests(unittest.TestCase):
    def test_canonical_memory_documents_exist(self):
        for relative_path in REQUIRED_MEMORY_FILES:
            with self.subTest(path=relative_path):
                self.assertTrue((ROOT / relative_path).is_file(), relative_path)

    def test_agent_entrypoint_requires_memory_bootstrap(self):
        source = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("PROJECT-MEMORY.md", source)
        self.assertIn("Zorunlu oturum başlangıcı", source)
        self.assertIn("Base SHA", source)
        self.assertIn("Sızıntıda dur ve PATRON'a güvenli bildirim yap", source)

    def test_all_platform_adapters_share_the_same_bootstrap(self):
        for relative_path in PLATFORM_ADAPTERS:
            with self.subTest(path=relative_path):
                source = (ROOT / relative_path).read_text(encoding="utf-8")
                for marker in BOOTSTRAP_MARKERS:
                    self.assertIn(marker, source, f"{relative_path} lacks {marker}")

    def test_architecture_preserves_two_plane_separation(self):
        source = (
            ROOT / "architecture/INTELLIGENCE-AND-TRUST-CONTROL-PLANES.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Intelligence Plane", source)
        self.assertIn("Trust & Control Plane", source)
        self.assertIn("Intelligence kendi kendini yetkilendiremez", source)

    def test_readme_indexes_canonical_memory_and_architecture(self):
        source = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("PROJECT-MEMORY.md", source)
        self.assertIn("architecture/", source)
        self.assertIn("templates/SESSION-HANDOFF.md", source)

    def test_handoff_captures_revision_and_evidence_provenance(self):
        source = (ROOT / "templates/SESSION-HANDOFF.md").read_text(encoding="utf-8")
        for marker in (
            "main HEAD SHA",
            "Base SHA",
            "PR HEAD SHA",
            "CI Tested SHA",
            "Artifact ID / SHA-256",
            "Bağımsız AUDIT sonucu",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, source)


if __name__ == "__main__":
    unittest.main()
