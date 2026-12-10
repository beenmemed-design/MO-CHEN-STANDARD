#!/usr/bin/env python3
"""Validate MO CHEN JSON contracts, semantic invariants and generated evidence."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contracts"
SCHEMAS = {
    "test-summary": CONTRACTS / "test-summary.schema.json",
    "audit-report": CONTRACTS / "audit-report.schema.json",
}


def load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read valid UTF-8 JSON at {path}: {exc}") from exc


def kind_from_path(path: Path) -> str:
    kind = next((name for name in SCHEMAS if path.name.startswith(name)), None)
    if kind is None:
        raise ValueError(
            f"Cannot infer contract type from {path.name!r}; filename must start with "
            f"{', '.join(SCHEMAS)}"
        )
    return kind


def parse_datetime(value: str, field: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be an ISO-8601 date-time") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a UTC offset")
    return parsed


def valid_https_url(value: str) -> bool:
    if not isinstance(value, str) or not value or any(ch.isspace() for ch in value):
        return False
    try:
        parsed = urlsplit(value)
        if (
            parsed.scheme.lower() != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
        ):
            return False
        port = parsed.port  # Access validates malformed and out-of-range ports.
        return port is None or 1 <= port <= 65535
    except ValueError:
        return False


def unique_check_ids(checks: list[dict[str, Any]]) -> list[str]:
    ids = [check["id"] for check in checks]
    return ["check IDs must be unique"] if len(ids) != len(set(ids)) else []


def semantic_errors(kind: str, data: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    if kind == "test-summary":
        tests = data["tests"]
        checks = data["checks"]
        categories = sum(
            tests[key] for key in ("passed", "failed", "flaky", "skipped", "interrupted")
        )
        if tests["discovered"] != categories:
            errors.append(
                "tests.discovered must equal the sum of unique outcome categories "
                "(passed + failed + flaky + skipped + interrupted)"
            )
        if tests["didNotRun"] > tests["interrupted"]:
            errors.append("tests.didNotRun is a subset of tests.interrupted")
        if tests["expectedFailures"] > tests["failed"]:
            errors.append("tests.expectedFailures is a subset of tests.failed")
        skipped_details = tests.get("skippedDetails", [])
        if not isinstance(skipped_details, list) or len(skipped_details) != tests["skipped"]:
            errors.append("tests.skipped must equal the number of skippedDetails")
        else:
            skipped_ids = [
                item.get("id") for item in skipped_details
                if isinstance(item, dict) and isinstance(item.get("id"), str)
            ]
            if len(skipped_ids) != len(set(skipped_ids)):
                errors.append("skipped test IDs must be unique")
            for item in skipped_details:
                if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"].strip() or not isinstance(item.get("reason"), str) or not item["reason"].strip():
                    errors.append("each skipped test requires a non-empty id and reason")
        errors.extend(unique_check_ids(checks))
        for check in checks:
            if check.get("url") is not None and not valid_https_url(check["url"]):
                errors.append(
                    f"check {check['id']} url, when supplied, must be an absolute HTTPS URL"
                )
        if not any(check["required"] for check in checks):
            errors.append("at least one check must be marked required")

        started = parse_datetime(data["run"]["startedAt"], "run.startedAt")
        completed = parse_datetime(data["run"]["completedAt"], "run.completedAt")
        if started > completed:
            errors.append("run.startedAt must be earlier than or equal to run.completedAt")

        if data["run"]["event"] == "change_request":
            commits = data["commits"]
            base_sha = commits.get("baseSha")
            head_sha = commits.get("headSha")
            tested_sha = commits.get("testedSha")
            parents = commits.get("testedCommitParents", [])
            if not base_sha or not head_sha:
                errors.append("pull_request summaries require baseSha and headSha")
            elif tested_sha != head_sha and not (
                len(parents) == 2 and len(set(parents)) == 2
                and set(parents) == {base_sha, head_sha}
            ):
                errors.append(
                    "pull_request testedSha must equal headSha or be a two-parent merge "
                    "candidate containing the exact Base and HEAD"
                )

        if data["outcome"] == "success":
            if tests["passed"] < 1:
                errors.append("success requires at least one passed test; zero tests/all skipped is not success")
            for key in ("failed", "flaky", "interrupted", "didNotRun", "expectedFailures"):
                if tests[key] != 0:
                    errors.append(f"success requires tests.{key} == 0")
            for check in checks:
                if check["required"] and check["status"] != "success":
                    errors.append(f"required check {check['id']} is {check['status']}, not success")

        elif data["outcome"] == "failure":
            failed_test = any(
                tests[key] > 0 for key in ("failed", "flaky", "interrupted", "expectedFailures")
            )
            failed_check = any(
                check["required"] and check["status"] in {"failure", "cancelled"}
                for check in checks
            )
            if not (failed_test or failed_check):
                errors.append(
                    "failure outcome requires a failed test or a failed/cancelled required check"
                )

    elif kind == "audit-report":
        independence = data["independence"]
        checks = data["checks"]
        findings = data["findings"]
        actually_independent = (
            not independence["auditorContributedToChange"]
            and not independence["sameSessionAsDev"]
        )
        errors.extend(unique_check_ids(checks))

        if independence["independent"] != actually_independent:
            errors.append(
                "independence.independent must match the contribution/session facts"
            )

        # Every audit scope is tied to an immutable source revision. PR audits
        # additionally require the trusted base revision; snapshot/install/release
        # may use null baseSha but must identify both target and tested revisions.
        commits = data.get("commits") or {}
        if not commits:
            errors.append(f"{data['scope']} audit requires commit provenance")
        else:
            if not commits.get("headSha") or not commits.get("testedSha"):
                errors.append(f"{data['scope']} audit requires headSha and testedSha")
            if data["scope"] == "pr":
                if not data.get("pullRequest"):
                    errors.append("PR audit requires pullRequest")
                base_sha = commits.get("baseSha")
                head_sha = commits.get("headSha")
                tested_sha = commits.get("testedSha")
                parents = commits.get("testedCommitParents", [])
                if not base_sha:
                    errors.append("PR audit requires Base SHA")
                if head_sha and data["targetSha"] != head_sha:
                    errors.append("PR audit targetSha must equal the exact audited HEAD SHA")
                if base_sha and head_sha and tested_sha and tested_sha != head_sha:
                    if not (
                        len(parents) == 2 and len(set(parents)) == 2
                        and set(parents) == {base_sha, head_sha}
                    ):
                        errors.append(
                            "PR testedSha must equal HEAD or be a two-parent merge candidate "
                            "containing the exact Base and HEAD"
                        )
            elif commits.get("headSha") and commits.get("testedSha"):
                if data["targetSha"] not in {commits["headSha"], commits["testedSha"]}:
                    errors.append("targetSha must match the target or tested revision")
            if commits.get("runUrl") is not None and not valid_https_url(commits["runUrl"]):
                errors.append("commits.runUrl, when supplied, must be an absolute HTTPS URL")

        created_at = parse_datetime(data["createdAt"], "createdAt")
        if created_at.utcoffset() is None:
            errors.append("createdAt must include a UTC offset")

        for check in checks:
            if check["status"] == "pass" and not check["evidence"]:
                errors.append(f"passing check {check['id']} requires non-empty evidence")
            if check.get("required", True) is False and not check.get("reason", "").strip():
                errors.append(
                    f"non-required check {check['id']} requires a reason explaining "
                    "why it is outside the mandatory audit criteria"
                )

        for finding in findings:
            start = finding.get("lineStart")
            end = finding.get("lineEnd")
            if (start is None) != (end is None):
                errors.append(f"finding {finding['id']} must provide lineStart and lineEnd together")
            elif start is not None and end < start:
                errors.append(f"finding {finding['id']} has lineEnd earlier than lineStart")
            if finding["severity"] == "critical" and not finding["blocksMerge"]:
                errors.append(f"critical finding {finding['id']} must set blocksMerge=true")

        requires_patron = data["requiresPatronDecision"]
        patron_reason = data.get("patronDecisionReason", "").strip()
        if requires_patron and not patron_reason:
            errors.append("requiresPatronDecision=true requires patronDecisionReason")

        if data["decision"] == "GEÇTİ":
            if not actually_independent:
                errors.append("GEÇTİ is forbidden for a non-independent auditor")
            if requires_patron:
                errors.append("GEÇTİ is forbidden while a PATRON decision is pending")
            if not any(check["status"] == "pass" for check in checks):
                errors.append("GEÇTİ requires at least one pass check")
            if any(
                check.get("required", True) and check["status"] != "pass"
                for check in checks
            ):
                errors.append("GEÇTİ requires every required check to pass")
            if any(check["status"] == "not_applicable" for check in checks):
                errors.append("GEÇTİ cannot contain not_applicable checks; exclude them from the audit scope")
            if not data["evidence"]:
                errors.append("GEÇTİ requires non-empty top-level evidence")
            if any(finding["blocksMerge"] for finding in findings):
                errors.append("GEÇTİ is forbidden while a merge-blocking finding exists")

        elif data["decision"] == "KALDI":
            failed_check = any(
                check.get("required", True) and check["status"] == "fail"
                for check in checks
            )
            blocker = any(finding["blocksMerge"] for finding in findings)
            if not (failed_check or blocker):
                errors.append("KALDI requires a failed check or merge-blocking finding")

    else:
        errors.append(f"unknown contract kind: {kind}")

    return errors


def validate_path(path: Path, expected_valid: bool = True) -> None:
    kind = kind_from_path(path)
    schema = load(SCHEMAS[kind])
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    instance = load(path)
    errors = [error.message for error in validator.iter_errors(instance)]
    if not errors:
        try:
            errors.extend(semantic_errors(kind, instance))
        except (ValueError, KeyError, TypeError) as exc:
            errors.append(str(exc))
    is_valid = not errors
    if is_valid != expected_valid:
        expectation = "valid" if expected_valid else "invalid"
        actual = "valid" if is_valid else "invalid"
        raise ValueError(
            f"{path}: expected {expectation}, got {actual}: {'; '.join(errors)}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--file",
        action="append",
        default=[],
        help="Also validate a generated report; filename must start with test-summary or audit-report.",
    )
    args = parser.parse_args()

    examples = CONTRACTS / "examples"
    valid_files = sorted((examples / "valid").glob("*.json"))
    invalid_files = sorted((examples / "invalid").glob("*.json"))
    if not valid_files or not invalid_files:
        print(
            "ERROR: both contracts/examples/valid and contracts/examples/invalid need fixtures",
            file=sys.stderr,
        )
        return 2

    try:
        for path in valid_files:
            validate_path(path, expected_valid=True)
        for path in invalid_files:
            validate_path(path, expected_valid=False)
        for raw_path in args.file:
            validate_path(Path(raw_path).resolve(), expected_valid=True)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"CONTRACT VALIDATION FAILED: {exc}", file=sys.stderr)
        return 1

    print(
        f"CONTRACT VALIDATION PASSED: {len(valid_files)} valid and "
        f"{len(invalid_files)} invalid fixtures; {len(args.file)} generated report(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
