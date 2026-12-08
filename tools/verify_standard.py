#!/usr/bin/env python3
"""Check required MO CHEN files and local Markdown links."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md",
    "AGENTS.md",
    "VERSION",
    "STATUS.md",
    "CHANGELOG.md",
    "core/ANAYASA.md",
    "core/PLANCI.md",
    "core/DEV.md",
    "core/AUDITOR.md",
    "core/RELEASE-OPERATIONS.md",
    "contracts/test-summary.schema.json",
    "contracts/audit-report.schema.json",
    "contracts/requirements.txt",
    "tools/validate_contracts.py",
    "tools/verify_standard.py",
    "tools/run_unit_tests.py",
    "tools/create_test_summary.py",
    "tools/enforce_ci_gate.py",
    "tests/test_contracts.py",
    ".github/workflows/quality-gate.yml",
    ".github/CODEOWNERS",
    ".github/dependabot.yml",
    ".github/pull_request_template.md",
    "adapters/github/README.md",
    "adapters/stacks/node/README.md",
    "adapters/stacks/python/README.md",
    "platforms/google-ai-studio-build/SETUP.md",
    "platforms/google-ai-studio-build/PROMPTS.md",
    "platforms/chatgpt-projects/INSTRUCTIONS.md",
    "platforms/claude/INSTRUCTIONS.md",
    "templates/PROJECT-STARTER.md",
    "templates/PLAN.md",
    "verification/PILOT-PLAN.md",
    "verification/SMOKE-TESTS.md",
    "decisions/ADR-0001-MVP.md",
    "reviews/README.md",
    "reviews/google-ai-studio-pr1-review-2026-12-08.md",
    "pyproject.toml",
]

FENCE_PATTERN = re.compile(
    r"(?ms)^[ \t]{0,3}(`{3,}|~{3,})[^\n]*\n.*?^[ \t]{0,3}\1[ \t]*$"
)
LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def main() -> int:
    errors = [f"missing required file: {path}" for path in REQUIRED if not (ROOT / path).is_file()]

    agents = ROOT / "AGENTS.md"
    if agents.is_file() and len(agents.read_text(encoding="utf-8").splitlines()) > 60:
        errors.append("AGENTS.md must remain a short entry index (maximum 60 lines)")

    for document in sorted(ROOT.rglob("*.md")):
        if ".git" in document.parts:
            continue
        try:
            source = document.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(f"{document.relative_to(ROOT)}: cannot read UTF-8 Markdown: {exc}")
            continue

        source = FENCE_PATTERN.sub("", source)
        for raw_target in LINK_PATTERN.findall(source):
            target = raw_target.strip().split()[0].strip("<>")
            if target.startswith(("https://", "http://", "mailto:", "#")):
                continue
            target = target.split("#", 1)[0].split("?", 1)[0]
            if not target:
                continue

            resolved = (document.parent / target).resolve()
            try:
                resolved.relative_to(ROOT.resolve())
            except ValueError:
                errors.append(f"{document.relative_to(ROOT)}: link escapes repository: {raw_target}")
                continue
            if not resolved.exists():
                errors.append(f"{document.relative_to(ROOT)}: broken local link: {raw_target}")

    if errors:
        print("STANDARD STRUCTURE VALIDATION: FAILED", file=sys.stderr)
        print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
        return 1

    print(
        f"STANDARD STRUCTURE VALIDATION: PASSED — {len(REQUIRED)} required files; "
        "local Markdown links resolved."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
