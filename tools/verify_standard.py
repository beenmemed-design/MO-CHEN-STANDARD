#!/usr/bin/env python3
"""Check required MO CHEN files and local Markdown links."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md", "AGENTS.md", "PROJECT-MEMORY.md", "VERSION", "STATUS.md", "CHANGELOG.md",
    "architecture/INTELLIGENCE-AND-TRUST-CONTROL-PLANES.md",
    "decisions/ADR-0003-GITHUB-AS-CANONICAL-PROJECT-MEMORY.md",
    "templates/SESSION-HANDOFF.md",
    "core/ANAYASA.md", "core/PLANCI.md", "core/DEV.md", "core/AUDITOR.md",
    "core/RELEASE-OPERATIONS.md", "contracts/test-summary.schema.json",
    "contracts/audit-report.schema.json", "contracts/intelligence/README.md",
    "contracts/intelligence/task-envelope.schema.json", "contracts/intelligence/agent-assignment.schema.json",
    "contracts/intelligence/agent-message.schema.json",
    "contracts/intelligence/task-event.schema.json", "contracts/intelligence/agent-result.schema.json",
    "contracts/intelligence/memory-snapshot.schema.json", "contracts/intelligence/memory-change-proposal.schema.json",
    "contracts/examples/valid/task-envelope.valid.json", "contracts/examples/invalid/task-envelope.invalid.json",
    "contracts/examples/valid/agent-assignment.valid.json", "contracts/examples/invalid/agent-assignment.invalid.json",
    "contracts/examples/valid/agent-message.valid.json", "contracts/examples/invalid/agent-message.invalid.json",
    "contracts/examples/valid/task-event.valid.json", "contracts/examples/invalid/task-event.invalid.json",
    "contracts/examples/valid/agent-result.valid.json", "contracts/examples/invalid/agent-result.invalid.json",
    "contracts/examples/valid/memory-snapshot.valid.json", "contracts/examples/invalid/memory-snapshot.invalid.json",
    "contracts/examples/valid/memory-change-proposal.valid.json", "contracts/examples/invalid/memory-change-proposal.invalid.json",
    "contracts/requirements.in", "contracts/requirements.txt",
    "tools/validate_contracts.py", "tools/verify_standard.py", "tools/run_unit_tests.py",
    "tools/create_test_summary.py", "tools/enforce_ci_gate.py", "tools/ci_policy.py",
    "tests/__init__.py", "tests/test_contracts.py", "tests/test_ci_policy.py", "tests/test_ci_gate.py",
    "tests/test_create_test_summary.py", "tests/test_run_unit_tests.py",
    "tests/test_verify_standard.py", "tests/test_project_memory.py", ".github/workflows/quality-gate.yml",
    ".github/CODEOWNERS", ".github/dependabot.yml", ".github/pull_request_template.md",
    "adapters/github/README.md", "adapters/stacks/node/README.md",
    "adapters/stacks/python/README.md", "platforms/google-ai-studio-build/SETUP.md",
    "platforms/google-ai-studio-build/PROMPTS.md", "platforms/chatgpt-projects/INSTRUCTIONS.md",
    "platforms/claude/INSTRUCTIONS.md", "templates/PROJECT-STARTER.md", "templates/PLAN.md",
    "verification/PILOT-PLAN.md", "verification/SMOKE-TESTS.md",
    "verification/SKIP-POLICY.json", "decisions/ADR-0001-MVP.md",
    "decisions/ADR-0002-bootstrap-exception-and-protected-paths.md",
    "reviews/README.md",
    "pyproject.toml",
]

FENCE_PATTERN = re.compile(r"(?ms)^[ \t]{0,3}(`{3,}|~{3,})[^\n]*\n.*?^[ \t]{0,3}\1[ \t]*$")
LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def validate_repository(root: Path, required: list[str] | None = None) -> list[str]:
    required = required if required is not None else REQUIRED
    errors = [
        f"missing required file: {path}"
        for path in required
        if not (root / path).is_file()
    ]
    agents = root / "AGENTS.md"
    if agents.is_file() and len(agents.read_text(encoding="utf-8").splitlines()) > 60:
        errors.append("AGENTS.md must remain a short entry index (maximum 60 lines)")

    for document in sorted(root.rglob("*.md")):
        if ".git" in document.parts:
            continue
        try:
            source = document.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(f"{document.relative_to(root)}: cannot read UTF-8 Markdown: {exc}")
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
                resolved.relative_to(root.resolve())
            except ValueError:
                errors.append(f"{document.relative_to(root)}: link escapes repository: {raw_target}")
                continue
            if not resolved.exists():
                errors.append(f"{document.relative_to(root)}: broken local link: {raw_target}")
    return errors


def main() -> int:
    errors = validate_repository(ROOT)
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
