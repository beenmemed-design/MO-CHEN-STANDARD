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


def step_status(name: str) -> str:
    value = os.environ.get(f"CHECK_{name.upper().replace('-', '_')}", "unknown")
    return value if value in {"success", "failure", "cancelled", "skipped"} else "unknown"


def load_event() -> dict[str, Any]:
    path = os.environ.get("GITHUB_EVENT_PATH")
    if not path:
        return {}
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"WARNING: could not read GitHub event payload: {exc}", file=sys.stderr)
        return {}


def load_tests() -> dict[str, int]:
    empty = {
        "discovered": 0,
        "passed": 0,
        "failed": 0,
        "flaky": 0,
        "skipped": 0,
        "interrupted": 0,
        "didNotRun": 0,
        "retryAttempts": 0,
        "expectedFailures": 0,
    }
    try:
        data = json.loads(UNIT_RESULTS.read_text(encoding="utf-8"))
        return {key: int(data[key]) for key in empty}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        return empty


def main() -> int:
    event_name = os.environ.get("GITHUB_EVENT_NAME", "other")
    canonical_events = {
        "pull_request": "change_request",
        "push": "branch_update",
        "merge_group": "merge_queue",
        "workflow_dispatch": "manual",
    }
    payload = load_event()
    pull_request = payload.get("pull_request") or {}
    base = pull_request.get("base") or {}
    head = pull_request.get("head") or {}

    checks = [
        {"id": check_id, "required": True, "status": step_status(check_id)}
        for check_id in CHECK_IDS
    ]
    tests = load_tests()
    all_required_pass = all(
        check["status"] == "success" for check in checks if check["required"]
    )
    has_failure = (
        tests["failed"] > 0
        or tests["flaky"] > 0
        or tests["interrupted"] > 0
        or tests["expectedFailures"] > 0
        or any(
            check["required"] and check["status"] in {"failure", "cancelled"}
            for check in checks
        )
    )
    if (
        tests["passed"] > 0
        and tests["failed"] == 0
        and tests["flaky"] == 0
        and tests["interrupted"] == 0
        and tests["didNotRun"] == 0
        and tests["expectedFailures"] == 0
        and all_required_pass
    ):
        outcome = "success"
    elif has_failure:
        outcome = "failure"
    else:
        outcome = "unknown"

    summary = {
        "schemaVersion": 1,
        "run": {
            "repository": os.environ.get("GITHUB_REPOSITORY", "unknown/repository"),
            "workflow": os.environ.get("GITHUB_WORKFLOW", "unknown-workflow"),
            "runId": os.environ.get("GITHUB_RUN_ID", "local"),
            "event": canonical_events.get(event_name, "local" if event_name == "local" else "other"),
            "attempt": int(os.environ.get("GITHUB_RUN_ATTEMPT", "1")),
            "startedAt": os.environ.get("CI_STARTED_AT", now_utc()),
            "completedAt": now_utc(),
        },
        "commits": {
            "baseSha": base.get("sha"),
            "headSha": head.get("sha"),
            "testedSha": os.environ.get("GITHUB_SHA", "0" * 40),
        },
        "tests": tests,
        "checks": checks,
        "outcome": outcome,
        "artifacts": [],
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Created {OUTPUT.relative_to(ROOT)} with outcome={outcome}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
