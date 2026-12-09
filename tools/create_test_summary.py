#!/usr/bin/env python3
"""Create the actual GitHub Actions test-summary from observed step outcomes."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ci_policy import commit_parents

ROOT = Path(__file__).resolve().parents[1]
UNIT_RESULTS = ROOT / "artifacts" / "unit-test-results.json"
OUTPUT = ROOT / "artifacts" / "test-summary.json"

CHECK_IDS = (
    "runtime-setup",
    "install-validation-tools",
    "secret-scan",
    "python-lint",
    "standard-structure",
    "contract-fixtures",
    "python-compile",
    "unit-tests",
    "dependency-audit",
)


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def step_status(name: str, environ: dict[str, str] | None = None) -> str:
    environ = environ or os.environ
    value = environ.get(f"CHECK_{name.upper().replace('-', '_')}", "unknown")
    return value if value in {"success", "failure", "cancelled", "skipped"} else "unknown"


def load_event(environ: dict[str, str] | None = None) -> dict[str, Any]:
    environ = environ or os.environ
    path = environ.get("GITHUB_EVENT_PATH")
    if not path:
        return {}
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"ERROR: could not read GitHub event payload: {exc}", file=sys.stderr)
        return {}


def load_tests(path: Path = UNIT_RESULTS) -> dict[str, Any]:
    empty: dict[str, Any] = {
        "discovered": 0, "passed": 0, "failed": 0, "flaky": 0, "skipped": 0,
        "skippedDetails": [], "interrupted": 0, "didNotRun": 0,
        "retryAttempts": 0, "expectedFailures": 0,
    }
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        for key in empty:
            if key == "skippedDetails":
                value = data.get(key, [])
                if not isinstance(value, list):
                    raise ValueError("skippedDetails must be an array")
                empty[key] = value
            else:
                empty[key] = int(data[key])
        return empty
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        return empty


def build_summary(
    event_name: str,
    payload: dict[str, Any],
    tests: dict[str, Any],
    environ: dict[str, str],
    tested_parents: list[str],
    completed_at: str | None = None,
) -> dict[str, Any]:
    canonical_events = {
        "pull_request": "change_request",
        "push": "branch_update",
        "merge_group": "merge_queue",
        "workflow_dispatch": "manual",
    }
    pull_request = payload.get("pull_request") or {}
    merge_group = payload if event_name == "merge_group" else {}
    base = pull_request.get("base") or {}
    head = pull_request.get("head") or {}
    base_sha = base.get("sha") if event_name == "pull_request" else merge_group.get("base_sha")
    head_sha = head.get("sha") if event_name == "pull_request" else merge_group.get("head_sha")
    checks = [
        {"id": check_id, "required": True, "status": step_status(check_id, environ)}
        for check_id in CHECK_IDS
    ]
    all_required_pass = all(check["status"] == "success" for check in checks if check["required"])
    has_failure = (
        tests["failed"] > 0 or tests["flaky"] > 0 or tests["interrupted"] > 0
        or tests["didNotRun"] > 0 or tests["expectedFailures"] > 0
        or any(check["required"] and check["status"] in {"failure", "cancelled"}
               for check in checks)
    )
    if tests["passed"] > 0 and not has_failure and all_required_pass:
        outcome = "success"
    elif has_failure:
        outcome = "failure"
    else:
        outcome = "unknown"

    return {
        "schemaVersion": 1,
        "run": {
            "repository": environ.get("GITHUB_REPOSITORY", "unknown/repository"),
            "workflow": environ.get("GITHUB_WORKFLOW", "unknown-workflow"),
            "runId": environ.get("GITHUB_RUN_ID", "local"),
            "event": canonical_events.get(event_name, "local" if event_name == "local" else "other"),
            "attempt": int(environ.get("GITHUB_RUN_ATTEMPT", "1")),
            "startedAt": environ.get("CI_STARTED_AT", now_utc()),
            "completedAt": completed_at or now_utc(),
        },
        "commits": {
            "baseSha": base_sha,
            "headSha": head_sha,
            "testedSha": environ.get("GITHUB_SHA"),
            "testedCommitParents": tested_parents,
        },
        "tests": tests,
        "checks": checks,
        "outcome": outcome,
        "artifacts": [],
    }


def main() -> int:
    event_name = os.environ.get("GITHUB_EVENT_NAME", "other")
    payload = load_event()
    tests = load_tests()
    tested_sha = os.environ.get("GITHUB_SHA", "")
    try:
        parents = commit_parents(tested_sha, ROOT)
        summary = build_summary(event_name, payload, tests, dict(os.environ), parents)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        print(f"ERROR: cannot produce trusted tested-commit provenance: {exc}", file=sys.stderr)
        return 1

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Created {OUTPUT.relative_to(ROOT)} with outcome={summary['outcome']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
