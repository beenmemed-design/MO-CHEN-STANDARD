#!/usr/bin/env python3
"""Fail the GitHub job when any mandatory evidence-producing step did not succeed."""
from __future__ import annotations

import os

REQUIRED_STEPS = (
    "checkout",
    "python_setup",
    "install_tools",
    "secret_scan",
    "python_lint",
    "standard_structure",
    "contract_fixtures",
    "python_compile",
    "unit_tests",
    "dependency_audit",
    "create_summary",
    "validate_summary",
    "upload_summary",
)


def main() -> int:
    failures = []
    for step in REQUIRED_STEPS:
        value = os.environ.get(f"STEP_{step.upper()}", "unknown")
        if value != "success":
            failures.append(f"{step}: {value}")

    if failures:
        print("QUALITY GATE FAILED:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("QUALITY GATE PASSED: every required step succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
