#!/usr/bin/env python3
"""Fail closed unless required steps and the machine-produced CI evidence agree."""
from __future__ import annotations

import json
import os
import subprocess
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
UNIT_RESULTS_PATH = ROOT / "artifacts" / "unit-test-results.json"

REQUIRED_STEPS = (
    "checkout", "python_setup", "python_compatibility", "install_tools",
    "secret_scan", "python_lint",
    "standard_structure", "contract_fixtures", "python_compile", "unit_tests",
    "dependency_audit", "create_summary", "validate_summary", "upload_summary",
)

SUMMARY_CHECK_STEPS = {
    "runtime-setup": "PYTHON_SETUP",
    "python-compatibility": "PYTHON_COMPATIBILITY",
    "install-validation-tools": "INSTALL_TOOLS",
    "secret-scan": "SECRET_SCAN",
    "python-lint": "PYTHON_LINT",
    "standard-structure": "STANDARD_STRUCTURE",
    "contract-fixtures": "CONTRACT_FIXTURES",
    "python-compile": "PYTHON_COMPILE",
    "unit-tests": "UNIT_TESTS",
    "dependency-audit": "DEPENDENCY_AUDIT",
}

TEST_COUNT_FIELDS = (
    "discovered", "passed", "failed", "flaky", "skipped", "interrupted",
    "didNotRun", "retryAttempts", "expectedFailures",
)


def validate_ci_evidence(
    summary: dict[str, Any],
    event_name: str,
    payload: dict[str, Any],
    github_sha: str,
    actual_parents: list[str],
    skip_policy: dict[str, Any],
    step_outcomes: dict[str, str],
    actual_test_results: dict[str, Any],
    expected_run_metadata: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    canonical = {
        "pull_request": "change_request", "push": "branch_update",
        "merge_group": "merge_queue", "workflow_dispatch": "manual",
    }
    expected_event = canonical.get(event_name)
    if expected_event is None:
        errors.append(f"unsupported GitHub event for quality-gate evidence: {event_name}")
    elif summary.get("run", {}).get("event") != expected_event:
        errors.append("test-summary event does not match the actual GitHub event")

    run = summary.get("run", {})
    for field, expected in expected_run_metadata.items():
        if run.get(field) != expected:
            errors.append(f"test-summary run.{field} does not match the actual workflow environment")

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
    elif event_name == "push":
        base_sha = payload.get("before")
        head_sha = payload.get("after")
        if not base_sha or not head_sha:
            errors.append("push event payload is missing before/after revision")
        else:
            if commits.get("baseSha") != base_sha:
                errors.append("test-summary baseSha does not match the push before SHA")
            if commits.get("headSha") != head_sha:
                errors.append("test-summary headSha does not match the push after SHA")
            if github_sha != head_sha:
                errors.append("push GITHUB_SHA must equal the push after SHA")
    elif event_name == "merge_group":
        merge_group = payload.get("merge_group") or {}
        base_sha = merge_group.get("base_sha")
        head_sha = merge_group.get("head_sha")
        if not base_sha or not head_sha:
            errors.append("merge_group event payload is missing base_sha/head_sha")
        else:
            if commits.get("baseSha") != base_sha:
                errors.append("test-summary baseSha does not match the merge_group Base SHA")
            if commits.get("headSha") != head_sha:
                errors.append("test-summary headSha does not match the merge_group HEAD SHA")
            errors.extend(validate_tested_revision(base_sha, head_sha, github_sha, actual_parents))
    elif event_name == "workflow_dispatch":
        if commits.get("baseSha") is not None or commits.get("headSha") is not None:
            errors.append("workflow_dispatch summary must not invent PR Base/HEAD revisions")

    if summary.get("outcome") != "success":
        errors.append("test-summary outcome is not success")

    tests = summary.get("tests", {})
    actual_results = actual_test_results
    for field in TEST_COUNT_FIELDS:
        if tests.get(field) != actual_results.get(field):
            errors.append(f"test-summary tests.{field} does not match unit-test-results.json")
    if tests.get("skippedDetails") != actual_results.get("skippedDetails"):
        errors.append("test-summary skippedDetails does not match unit-test-results.json")
    skipped_details = tests.get("skippedDetails", [])
    if not isinstance(skipped_details, list) or tests.get("skipped") != len(skipped_details):
        errors.append("tests.skipped does not equal the skippedDetails count")
    else:
        errors.extend(validate_skipped_tests(skipped_details, skip_policy))
    if tests.get("passed", 0) < 1:
        errors.append("successful CI requires at least one passed test")
    for field in ("failed", "flaky", "interrupted", "didNotRun", "expectedFailures"):
        if tests.get(field) != 0:
            errors.append(f"successful CI requires tests.{field} == 0")

    checks = summary.get("checks", [])
    if not isinstance(checks, list):
        errors.append("test-summary checks must be an array")
        checks = []
    check_ids = [check.get("id") for check in checks if isinstance(check, dict)]
    if len(check_ids) != len(set(check_ids)):
        errors.append("test-summary check IDs must be unique")
    if set(check_ids) != set(SUMMARY_CHECK_STEPS):
        errors.append("test-summary must contain the exact required check ID set")
    for check in checks:
        if not isinstance(check, dict):
            errors.append("each summary check must be an object")
            continue
        check_id = check.get("id")
        if check_id not in SUMMARY_CHECK_STEPS:
            errors.append(f"unexpected summary check ID: {check_id}")
            continue
        if check.get("required") is not True:
            errors.append(f"summary check {check_id} must be required")
        env_key = SUMMARY_CHECK_STEPS[check_id]
        expected_status = step_outcomes.get(env_key, "unknown")
        if check.get("status") != expected_status:
            errors.append(
                f"summary check {check_id} status does not match STEP_{env_key}"
            )
    for check_id, env_key in SUMMARY_CHECK_STEPS.items():
        if step_outcomes.get(env_key, "unknown") != "success":
            errors.append(f"required check {check_id} did not succeed in the actual workflow step")
    return errors


def main() -> int:
    failures = [
        f"{step}: {os.environ.get(f'STEP_{step.upper()}', 'unknown')}"
        for step in REQUIRED_STEPS
        if os.environ.get(f"STEP_{step.upper()}", "unknown") != "success"
    ]
    try:
        summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
        actual_test_results = json.loads(UNIT_RESULTS_PATH.read_text(encoding="utf-8"))
        event_path = os.environ.get("GITHUB_EVENT_PATH")
        if not event_path:
            raise ValueError("GITHUB_EVENT_PATH is missing")
        payload = json.loads(Path(event_path).read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or not isinstance(actual_test_results, dict):
            raise ValueError("GitHub event and unit-test evidence must be JSON objects")
        github_sha = os.environ.get("GITHUB_SHA", "")
        actual_parents = commit_parents(github_sha, ROOT)
        event_name = os.environ.get("GITHUB_EVENT_NAME", "other")
        if event_name == "pull_request":
            base_sha = ((payload.get("pull_request") or {}).get("base") or {}).get("sha")
        elif event_name == "merge_group":
            base_sha = ((payload.get("merge_group") or {}).get("base_sha"))
        elif event_name == "push":
            base_sha = payload.get("before")
        else:
            base_sha = None
        policy = load_base_skip_policy(base_sha, ROOT)
        step_outcomes = {
            key: os.environ.get(f"STEP_{key}", "unknown")
            for key in SUMMARY_CHECK_STEPS.values()
        }
        expected_run_metadata = {
            "repository": os.environ.get("GITHUB_REPOSITORY", "unknown/repository"),
            "workflow": os.environ.get("GITHUB_WORKFLOW", "unknown-workflow"),
            "runId": os.environ.get("GITHUB_RUN_ID", "local"),
            "attempt": int(os.environ.get("GITHUB_RUN_ATTEMPT", "1")),
        }
        failures.extend(validate_ci_evidence(
            summary, event_name, payload, github_sha, actual_parents, policy,
            step_outcomes, actual_test_results, expected_run_metadata,
        ))
    except (
        OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError,
        subprocess.SubprocessError, TypeError, KeyError,
    ) as exc:
        failures.append(f"CI evidence could not be independently verified: {exc}")

    if failures:
        print("QUALITY GATE FAILED:")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(
        "QUALITY GATE PASSED: workflow steps, summary metadata, test counts, "
        "revision provenance and Base-SHA skip policy verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
