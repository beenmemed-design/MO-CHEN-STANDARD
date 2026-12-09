#!/usr/bin/env python3
"""Fail closed unless required steps and the machine-produced CI evidence agree."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

from ci_policy import (
    commit_parents,
    load_base_skip_policy,
    validate_skipped_tests,
    validate_tested_revision,
)

ROOT = Path(__file__).resolve().parents[1]
SUMMARY_PATH = ROOT / "artifacts" / "test-summary.json"
REQUIRED_STEPS = (
    "checkout", "python_setup", "install_tools", "secret_scan", "python_lint",
    "standard_structure", "contract_fixtures", "python_compile", "unit_tests",
    "dependency_audit", "create_summary", "validate_summary", "upload_summary",
)


def validate_ci_evidence(
    summary: dict[str, Any],
    event_name: str,
    payload: dict[str, Any],
    github_sha: str,
    actual_parents: list[str],
    skip_policy: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    canonical = {
        "pull_request": "change_request", "push": "branch_update",
        "merge_group": "merge_queue", "workflow_dispatch": "manual",
    }
    if summary.get("run", {}).get("event") != canonical.get(event_name, "other"):
        errors.append("test-summary event does not match the actual GitHub event")

    commits = summary.get("commits", {})
    if commits.get("testedSha") != github_sha:
        errors.append("test-summary testedSha does not match the workflow GITHUB_SHA")
    if commits.get("testedCommitParents") != actual_parents:
        errors.append("test-summary testedCommitParents do not match the actual Git commit object")

    if event_name == "pull_request":
        pull_request = payload.get("pull_request") or {}
        base_sha = (pull_request.get("base") or {}).get("sha")
        head_sha = (pull_request.get("head") or {}).get("sha")
        if not base_sha or not head_sha:
            errors.append("pull_request event payload is missing Base or HEAD SHA")
        else:
            if commits.get("baseSha") != base_sha:
                errors.append("test-summary baseSha does not match the pull_request Base SHA")
            if commits.get("headSha") != head_sha:
                errors.append("test-summary headSha does not match the pull_request HEAD SHA")
            errors.extend(validate_tested_revision(base_sha, head_sha, github_sha, actual_parents))

    if summary.get("outcome") != "success":
        errors.append("test-summary outcome is not success")
    tests = summary.get("tests", {})
    skipped_details = tests.get("skippedDetails", [])
    if tests.get("skipped") != len(skipped_details):
        errors.append("tests.skipped does not equal the skippedDetails count")
    errors.extend(validate_skipped_tests(skipped_details, skip_policy))
    if tests.get("passed", 0) < 1:
        errors.append("successful CI requires at least one passed test")
    for field in ("failed", "flaky", "interrupted", "didNotRun", "expectedFailures"):
        if tests.get(field) != 0:
            errors.append(f"successful CI requires tests.{field} == 0")

    checks = summary.get("checks", [])
    required_checks = [check for check in checks if check.get("required") is True]
    if not required_checks:
        errors.append("test-summary requires at least one required check")
    for check in required_checks:
        if check.get("status") != "success":
            errors.append(f"required check {check.get('id', '<unknown>')} did not succeed")
    return errors


def main() -> int:
    failures = [
        f"{step}: {os.environ.get(f'STEP_{step.upper()}', 'unknown')}"
        for step in REQUIRED_STEPS
        if os.environ.get(f"STEP_{step.upper()}", "unknown") != "success"
    ]
    try:
        summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
        event_path = os.environ.get("GITHUB_EVENT_PATH")
        if not event_path:
            raise ValueError("GITHUB_EVENT_PATH is missing")
        payload = json.loads(Path(event_path).read_text(encoding="utf-8"))
        github_sha = os.environ.get("GITHUB_SHA", "")
        actual_parents = commit_parents(github_sha, ROOT)
        event_name = os.environ.get("GITHUB_EVENT_NAME", "other")
        if event_name == "pull_request":
            base_sha = ((payload.get("pull_request") or {}).get("base") or {}).get("sha")
        elif event_name == "merge_group":
            base_sha = payload.get("base_sha")
        else:
            base_sha = actual_parents[0] if actual_parents else None
        policy = load_base_skip_policy(base_sha, ROOT)
        failures.extend(validate_ci_evidence(
            summary, event_name, payload, github_sha, actual_parents, policy
        ))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        failures.append(f"CI evidence could not be independently verified: {exc}")

    if failures:
        print("QUALITY GATE FAILED:")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("QUALITY GATE PASSED: required steps, revision provenance and Base-SHA skip policy verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
