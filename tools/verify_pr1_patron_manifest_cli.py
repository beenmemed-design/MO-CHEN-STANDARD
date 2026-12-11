#!/usr/bin/env python3
"""One-time PR #1 live GitHub API + CLI smoke test for the approved bootstrap manifest.

The generated report is deliberately synthetic and KALDI. It validates only the
external-manifest trust plumbing; it is never a formal AUDIT report or acceptance.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_RELATIVE_PATH = "contracts/audit-scope-manifests/pr-1-bootstrap.json"
APPROVAL_REFERENCE = (
    "https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/1"
    "#issuecomment-7596864947"
)


def load_pull_request_event() -> tuple[str, int, str, str]:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    repository = os.environ.get("GITHUB_REPOSITORY")
    run_id = os.environ.get("GITHUB_RUN_ID")
    if not event_path or not repository or not run_id:
        raise SystemExit("Required GitHub Actions event context is unavailable.")

    event: dict[str, Any] = json.loads(Path(event_path).read_text(encoding="utf-8"))
    pull = event.get("pull_request") or {}
    base = pull.get("base") or {}
    head = pull.get("head") or {}
    number = event.get("number")
    base_sha = base.get("sha")
    head_sha = head.get("sha")

    if not isinstance(number, int) or number != 1:
        raise SystemExit("This bootstrap smoke test is restricted to PR #1.")
    if not isinstance(base_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", base_sha):
        raise SystemExit("The PR event has no valid Base SHA.")
    if not isinstance(head_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", head_sha):
        raise SystemExit("The PR event has no valid HEAD SHA.")
    return repository, number, base_sha, head_sha


def build_synthetic_report(
    manifest: dict[str, Any],
    manifest_sha256: str,
    repository: str,
    pull_number: int,
    base_sha: str,
    head_sha: str,
    run_id: str,
) -> dict[str, Any]:
    if (
        manifest.get("repository") != repository
        or manifest.get("pullRequest") != pull_number
        or manifest.get("baseSha") != base_sha
        or manifest.get("scope") != "pr"
    ):
        raise SystemExit("PR event provenance does not match the approved bootstrap manifest.")

    smoke_note = (
        "Synthetic CLI smoke-test payload only; not a substantive or formal AUDIT."
    )
    checks = [
        {
            "id": check_id,
            "status": "fail" if index == 0 else "pass",
            "evidence": [smoke_note],
        }
        for index, check_id in enumerate(manifest["requiredCheckIds"])
    ]
    return {
        "schemaVersion": 1,
        "auditId": f"CLI-SMOKE-PR1-{run_id}",
        "repository": repository,
        "scope": "pr",
        "pullRequest": pull_number,
        "targetSha": head_sha,
        "commits": {
            "baseSha": base_sha,
            "headSha": head_sha,
            "testedSha": head_sha,
            "event": "pull_request",
            "runUrl": f"https://github.com/{repository}/actions/runs/{run_id}",
        },
        "auditor": {
            "agent": "CI integration smoke test",
            "sessionId": f"workflow-run-{run_id}",
        },
        "independence": {
            "auditorContributedToChange": True,
            "sameSessionAsDev": True,
            "independent": False,
        },
        "decision": "KALDI",
        "requiresPatronDecision": False,
        "checks": checks,
        "findings": [],
        "evidence": [smoke_note],
        "limitations": [smoke_note],
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "scopeManifest": {
            "sha256": manifest_sha256,
            "source": "patron_approved_external",
            "approvalReference": APPROVAL_REFERENCE,
        },
    }


def main() -> int:
    if not os.environ.get("GITHUB_TOKEN"):
        raise SystemExit("A read-only GITHUB_TOKEN is required for the live API smoke test.")

    repository, pull_number, base_sha, head_sha = load_pull_request_event()
    manifest_path = ROOT / MANIFEST_RELATIVE_PATH
    raw_manifest = manifest_path.read_bytes()
    manifest_sha256 = hashlib.sha256(raw_manifest).hexdigest()
    manifest = json.loads(raw_manifest.decode("utf-8"))
    report = build_synthetic_report(
        manifest,
        manifest_sha256,
        repository,
        pull_number,
        base_sha,
        head_sha,
        os.environ["GITHUB_RUN_ID"],
    )

    with tempfile.TemporaryDirectory(prefix="mo-chen-pr1-cli-smoke-") as temp_dir:
        temp_root = Path(temp_dir)
        external_manifest = temp_root / "approved-manifest.json"
        report_path = temp_root / "audit-report-cli-smoke.json"
        external_manifest.write_bytes(raw_manifest)
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        command = [
            sys.executable,
            str(ROOT / "tools" / "validate_contracts.py"),
            "--file",
            str(report_path),
            "--trusted-audit-scope-source",
            "patron_approved_external",
            "--trusted-audit-scope-manifest",
            str(external_manifest),
            "--trusted-audit-scope-manifest-sha256",
            manifest_sha256,
            "--trusted-audit-scope-approval-reference",
            APPROVAL_REFERENCE,
        ]
        print(
            "Running actual validator CLI against a synthetic KALDI report and "
            "the real GitHub PATRON comment/API. No audit acceptance is asserted."
        )
        completed = subprocess.run(command, cwd=ROOT, check=False)
        if completed.returncode != 0:
            raise SystemExit(completed.returncode)

    print(
        "LIVE PATRON MANIFEST CLI SMOKE TEST PASSED: GitHub repository, OWNER comment, "
        "PR/Base SHA, approved path, exact manifest digest and report scope were verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
