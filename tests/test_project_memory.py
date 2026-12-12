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

    def test_all_platform_adapters_load_the_same_memory(self):
        adapters = (
            "platforms/chatgpt-projects/INSTRUCTIONS.md",
            "platforms/claude/INSTRUCTIONS.md",
            "platforms/google-ai-studio-build/SETUP.md",
            "platforms/google-ai-studio-build/PROMPTS.md",
        )
        for relative_path in adapters:
            with self.subTest(path=relative_path):
                source = (ROOT / relative_path).read_text(encoding="utf-8")
                self.assertIn("PROJECT-MEMORY.md", source)

    def test_architecture_preserves_two_plane_separation(self):
        source = (
            ROOT / "architecture/INTELLIGENCE-AND-TRUST-CONTROL-PLANES.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Intelligence Plane", source)
        self.assertIn("Trust & Control Plane", source)
        self.assertIn("kendi önerisine yetki veremez", source)


if __name__ == "__main__":
    unittest.main()