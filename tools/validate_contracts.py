#!/usr/bin/env python3
"""Validate MO CHEN JSON contracts, semantic invariants and generated evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
import urllib.request

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contracts"
AUDIT_SCOPE_SCHEMA = CONTRACTS / "audit-scope-manifest.schema.json"
SCHEMAS = {
    "test-summary": CONTRACTS / "test-summary.schema.json",
    "audit-report": CONTRACTS / "audit-report.schema.json",
    "task-envelope": CONTRACTS / "intelligence" / "task-envelope.schema.json",
    "agent-assignment": CONTRACTS / "intelligence" / "agent-assignment.schema.json",
    "agent-message": CONTRACTS / "intelligence" / "agent-message.schema.json",
    "task-event": CONTRACTS / "intelligence" / "task-event.schema.json",
    "agent-result": CONTRACTS / "intelligence" / "agent-result.schema.json",
    "memory-snapshot": CONTRACTS / "intelligence" / "memory-snapshot.schema.json",
    "memory-change-proposal": CONTRACTS / "intelligence" / "memory-change-proposal.schema.json",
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




def scope_manifest_context_from_bytes(raw: bytes, *, source: str, approval_reference: str | None = None, expected_sha256: str | None = None, trusted_base_sha: str | None = None) -> dict[str, Any]:
    actual_sha256 = hashlib.sha256(raw).hexdigest()
    if expected_sha256 is not None and actual_sha256 != expected_sha256:
        raise ValueError("trusted audit scope manifest SHA-256 does not match the externally approved digest")
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"trusted audit scope manifest is not valid UTF-8 JSON: {exc}") from exc
    schema = load(AUDIT_SCOPE_SCHEMA)
    Draft202012Validator.check_schema(schema)
    manifest_errors = [e.message for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(manifest)]
    if manifest_errors:
        raise ValueError("trusted audit scope manifest is invalid: " + "; ".join(manifest_errors))
    if source not in {"base_sha", "patron_approved_external"}:
        raise ValueError("unsupported trusted audit scope source")
    if source == "patron_approved_external" and not (isinstance(approval_reference, str) and approval_reference.strip()):
        raise ValueError("external scope manifest requires a separate PATRON approval reference")
    if source == "base_sha" and approval_reference not in (None, ""):
        raise ValueError("Base-SHA manifest must not carry an external approval reference")
    return {"manifest":manifest,"sha256":actual_sha256,"source":source,"approvalReference":approval_reference or None,"trustedBaseSha":trusted_base_sha}


def load_fixture_scope_context(scope: str) -> dict[str, Any]:
    fixture_paths = {
        "pr": CONTRACTS / "fixtures" / "audit-scope-manifest.pr.fixture.json",
        "release": CONTRACTS / "fixtures" / "audit-scope-manifest.release.fixture.json",
    }
    path = fixture_paths.get(scope)
    if path is None:
        raise ValueError(f"no audit scope fixture manifest for {scope!r}")
    return scope_manifest_context_from_bytes(path.read_bytes(), source="base_sha")


def fetch_github_json(url: str) -> dict[str, Any]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "mo-chen-standard-audit-validator",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot verify PATRON approval through GitHub API: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("GitHub approval endpoint returned a non-object JSON response")
    return payload


def is_canonical_approved_manifest_path(value: str | None) -> bool:
    if not isinstance(value, str) or "fixture" in value.casefold():
        return False
    return re.fullmatch(
        r"contracts/audit-scope-manifests/[a-z0-9]+(?:-[a-z0-9]+)*\.json",
        value,
        flags=re.ASCII,
    ) is not None


def approval_bullet(body: str, label: str) -> str | None:
    match = re.search(rf"(?m)^- {re.escape(label)}: \x60([^\x60]+)\x60\s*$", body)
    return match.group(1) if match else None


def verify_github_patron_approval(
    approval_reference: str,
    manifest: dict[str, Any],
    expected_sha256: str,
) -> dict[str, Any]:
    try:
        parsed = urlsplit(approval_reference)
        if (
            parsed.scheme.lower() != "https"
            or parsed.hostname != "github.com"
            or parsed.username is not None
            or parsed.password is not None
            or parsed.port is not None
            or parsed.query
        ):
            raise ValueError("approval reference must be a canonical HTTPS github.com PR comment URL")
    except ValueError as exc:
        raise ValueError(f"invalid PATRON approval reference: {exc}") from exc

    path_match = re.fullmatch(r"/([^/]+)/([^/]+)/pull/([1-9][0-9]*)", parsed.path)
    comment_match = re.fullmatch(r"issuecomment-([1-9][0-9]*)", parsed.fragment)
    if not path_match or not comment_match:
        raise ValueError("approval reference must identify one GitHub pull-request issue comment")
    owner, repository_name, pull_number_text = path_match.groups()
    pull_number = int(pull_number_text)
    comment_id = int(comment_match.group(1))
    repository = f"{owner}/{repository_name}"

    if repository != manifest.get("repository"):
        raise ValueError("PATRON approval URL repository does not match the trusted manifest")
    if manifest.get("pullRequest") is not None and manifest["pullRequest"] != pull_number:
        raise ValueError("PATRON approval URL pull request does not match the trusted manifest")

    api_root = f"https://api.github.com/repos/{owner}/{repository_name}"
    repo_data = fetch_github_json(api_root)
    if repo_data.get("full_name", "").lower() != repository.lower():
        raise ValueError("GitHub repository identity does not match the approval reference")
    repo_owner = repo_data.get("owner") or {}
    if repo_owner.get("login", "").lower() != owner.lower():
        raise ValueError("GitHub repository owner identity does not match the approval reference")

    comment = fetch_github_json(f"{api_root}/issues/comments/{comment_id}")
    if comment.get("id") != comment_id or comment.get("html_url") != approval_reference:
        raise ValueError("GitHub comment identity does not match the exact approval reference")
    expected_issue_url = f"{api_root}/issues/{pull_number}"
    if comment.get("issue_url") != expected_issue_url:
        raise ValueError("PATRON approval comment is not attached to the referenced pull request")
    user = comment.get("user") or {}
    if comment.get("author_association") != "OWNER":
        raise ValueError("PATRON approval comment author is not associated as repository OWNER")
    if repo_owner.get("type") == "User" and user.get("login", "").lower() != owner.lower():
        raise ValueError("PATRON approval comment was not authored by the repository owner")

    body = comment.get("body")
    if not isinstance(body, str) or "**Karar:** ONAYLANDI" not in body:
        raise ValueError("GitHub comment does not contain an explicit PATRON ONAYLANDI decision")
    approved_path = approval_bullet(body, "Manifest")
    approved_digest = approval_bullet(body, "SHA-256")
    approved_repository = approval_bullet(body, "Repository")
    approved_pull_request = re.search(r"(?m)^- Pull Request: #([1-9][0-9]*)\s*$", body)
    approved_base_sha = approval_bullet(body, "Base SHA")

    if not is_canonical_approved_manifest_path(approved_path):
        raise ValueError(
            "PATRON approval must name one canonical repository-relative .json manifest path "
            "under contracts/audit-scope-manifests/"
        )
    if approved_digest != expected_sha256:
        raise ValueError("PATRON GitHub comment does not approve the supplied manifest SHA-256")
    if approved_repository != repository:
        raise ValueError("PATRON GitHub comment repository does not match the manifest")
    if not approved_pull_request or int(approved_pull_request.group(1)) != pull_number:
        raise ValueError("PATRON GitHub comment pull request does not match the approval URL")
    if manifest.get("baseSha") is not None and approved_base_sha != manifest["baseSha"]:
        raise ValueError("PATRON GitHub comment Base SHA does not match the trusted manifest")

    pull = fetch_github_json(f"{api_root}/pulls/{pull_number}")
    base = pull.get("base") or {}
    base_repo = base.get("repo") or {}
    if pull.get("number") != pull_number or base_repo.get("full_name", "").lower() != repository.lower():
        raise ValueError("referenced GitHub pull request identity is invalid")
    if manifest.get("baseSha") is not None and base.get("sha") != manifest["baseSha"]:
        raise ValueError("referenced GitHub pull request Base SHA does not match the trusted manifest")

    return {
        "reference": approval_reference,
        "commentId": comment_id,
        "author": user.get("login"),
        "authorAssociation": comment.get("author_association"),
        "manifestPath": approved_path,
        "manifestSha256": approved_digest,
    }


def trusted_scope_context_from_args(args: argparse.Namespace, report: dict[str, Any]) -> dict[str, Any] | None:
    supplied = any(
        value is not None
        for value in (
            args.trusted_audit_scope_source,
            args.trusted_audit_scope_manifest,
            args.trusted_audit_scope_manifest_sha256,
            args.trusted_audit_scope_approval_reference,
            args.trusted_audit_base_sha,
        )
    )
    if not supplied:
        return None
    source = args.trusted_audit_scope_source
    location = args.trusted_audit_scope_manifest
    if not source or not location:
        raise ValueError(
            "audit report validation requires --trusted-audit-scope-source and "
            "--trusted-audit-scope-manifest"
        )

    if source == "base_sha":
        base = args.trusted_audit_base_sha
        if not base or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", base):
            raise ValueError("Base-SHA mode requires an independently verified --trusted-audit-base-sha")
        if (report.get("commits") or {}).get("baseSha") != base:
            raise ValueError("trusted Base SHA does not match report commits.baseSha")
        path = Path(location)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("Base-SHA manifest path must be repository-relative and contain no '..'")
        try:
            result = subprocess.run(
                ["git", "show", f"{base}:{location}"],
                cwd=ROOT,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
        except (OSError, subprocess.CalledProcessError) as exc:
            raise ValueError(f"cannot load manifest from Base SHA {base}: {exc}") from exc
        if args.trusted_audit_scope_manifest_sha256 or args.trusted_audit_scope_approval_reference:
            raise ValueError("Base-SHA mode does not accept external digest/approval arguments")
        return scope_manifest_context_from_bytes(
            result.stdout,
            source="base_sha",
            trusted_base_sha=base,
        )

    if source == "patron_approved_external":
        expected = args.trusted_audit_scope_manifest_sha256
        approval = args.trusted_audit_scope_approval_reference
        if not expected or not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise ValueError("external mode requires a separately approved manifest SHA-256")
        if not approval or not approval.strip():
            raise ValueError("external mode requires --trusted-audit-scope-approval-reference")
        if args.trusted_audit_base_sha:
            raise ValueError("external mode must not use --trusted-audit-base-sha")

        try:
            external_path = Path(location).expanduser().resolve(strict=True)
        except OSError as exc:
            raise ValueError(f"cannot resolve external manifest file: {exc}") from exc
        repository_root = ROOT.resolve()
        if external_path == repository_root or repository_root in external_path.parents:
            raise ValueError(
                "external manifest must be a separate file outside the repository checkout; "
                "repository and fixture paths are not independent trust sources"
            )
        if not external_path.is_file():
            raise ValueError("external audit scope manifest path must be a regular file")
        try:
            raw = external_path.read_bytes()
        except OSError as exc:
            raise ValueError(f"cannot read external manifest: {exc}") from exc

        context = scope_manifest_context_from_bytes(
            raw,
            source=source,
            approval_reference=approval,
            expected_sha256=expected,
        )
        manifest = context["manifest"]
        if "fixture" in manifest["manifestId"].casefold():
            raise ValueError("fixture manifests cannot be used as PATRON-approved external manifests")
        approval_evidence = verify_github_patron_approval(approval, manifest, expected)
        context["approvalVerified"] = True
        context["approvalEvidence"] = approval_evidence
        return context

    raise ValueError("unsupported audit scope trust source")


def audit_scope_errors(
    data: dict[str, Any],
    trusted_scope_context: dict[str, Any] | None,
) -> list[str]:
    if trusted_scope_context is None:
        return [
            "audit report cannot be validated without an independently supplied trusted scope manifest"
        ]

    errors: list[str] = []
    if (
        trusted_scope_context.get("source") == "patron_approved_external"
        and trusted_scope_context.get("approvalVerified") is not True
    ):
        errors.append("external manifest trust context lacks verified GitHub PATRON approval")
    report_reference = data["scopeManifest"]
    if report_reference["sha256"] != trusted_scope_context["sha256"]:
        errors.append(
            "scopeManifest.sha256 does not match the independently trusted manifest bytes"
        )
    if report_reference["source"] != trusted_scope_context["source"]:
        errors.append(
            "scopeManifest.source does not match the independently established trust source"
        )
    if report_reference["approvalReference"] != trusted_scope_context["approvalReference"]:
        errors.append(
            "scopeManifest.approvalReference does not match the separate trust context"
        )

    manifest = trusted_scope_context["manifest"]
    if manifest["repository"] != data["repository"]:
        errors.append("manifest repository does not match audit report")
    if manifest["scope"] != data["scope"]:
        errors.append("manifest scope does not match audit report")
    if manifest["pullRequest"] != data.get("pullRequest"):
        errors.append("manifest pullRequest does not match audit report")

    commits = data.get("commits") or {}
    if manifest["baseSha"] != commits.get("baseSha"):
        errors.append("manifest Base SHA does not match audit report")
    trusted_base = trusted_scope_context.get("trustedBaseSha")
    if trusted_base and commits.get("baseSha") != trusted_base:
        errors.append("report Base SHA does not match independent trust anchor")

    expected_ids = set(manifest["requiredCheckIds"])
    actual_ids = {check["id"] for check in data["checks"]}
    missing_ids = sorted(expected_ids - actual_ids)
    extra_ids = sorted(actual_ids - expected_ids)
    if missing_ids:
        errors.append(
            "audit report omits mandatory check IDs from trusted manifest: "
            + ", ".join(missing_ids)
        )
    if extra_ids:
        errors.append(
            "audit report contains check IDs outside trusted manifest: "
            + ", ".join(extra_ids)
        )

    return errors


def semantic_errors(kind: str, data: dict[str, Any], trusted_scope_context: dict[str, Any] | None = None) -> list[str]:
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
        errors.extend(audit_scope_errors(data, trusted_scope_context))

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
            if any(check["status"] != "pass" for check in checks):
                errors.append("GEÇTİ requires every mandatory check to pass")
            if any(check["status"] == "not_applicable" for check in checks):
                errors.append("GEÇTİ cannot contain not_applicable checks; exclude them from the audit scope")
            if not data["evidence"]:
                errors.append("GEÇTİ requires non-empty top-level evidence")
            if any(finding["blocksMerge"] for finding in findings):
                errors.append("GEÇTİ is forbidden while a merge-blocking finding exists")

        elif data["decision"] == "KALDI":
            failed_check = any(check["status"] == "fail" for check in checks)
            blocker = any(finding["blocksMerge"] for finding in findings)
            if not (failed_check or blocker):
                errors.append("KALDI requires a failed check or merge-blocking finding")

    elif kind == "task-envelope":
        if data["taskId"] in data["dependencies"]:
            errors.append("task dependencies must not contain the task itself")
        criterion_ids = [item["criterionId"] for item in data["acceptanceCriteria"]]
        if len(criterion_ids) != len(set(criterion_ids)):
            errors.append("acceptance criterion IDs must be unique")
        if data.get("parentTaskId") == data["taskId"]:
            errors.append("parentTaskId must not equal taskId")

    elif kind == "agent-assignment":
        if parse_datetime(data["expiresAt"], "expiresAt") <= parse_datetime(data["assignedAt"], "assignedAt"):
            errors.append("assignment expiresAt must be later than assignedAt")
        if data["role"] == "AUDITOR" and (not data["readOnly"] or data["writeScope"]):
            errors.append("AUDITOR assignment must be read-only with an empty writeScope")

    elif kind == "agent-message":
        expires = data.get("expiresAt")
        if expires is not None and parse_datetime(expires, "expiresAt") < parse_datetime(data["sentAt"], "sentAt"):
            errors.append("expiresAt must be later than or equal to sentAt")
        if data["sender"]["role"] == "AUDITOR" and data["messageType"] in {"tool.requested", "artifact.proposed"}:
            errors.append("AUDITOR messages cannot request tool execution or propose modifications")

    elif kind == "task-event":
        transitions = {
            "task.created": {(None, "PROPOSED")},
            "context.loading_started": {("PROPOSED", "CONTEXTUALIZING")},
            "context.loaded": {("CONTEXTUALIZING", "PLANNING")},
            "clarification.requested": {("CONTEXTUALIZING", "CLARIFICATION_REQUIRED"), ("PLANNING", "CLARIFICATION_REQUIRED")},
            "clarification.resolved": {("CLARIFICATION_REQUIRED", "PLANNING")},
            "plan.proposed": {("PLANNING", "PLAN_READY")},
            "approval.requested": {("PLAN_READY", "AWAITING_APPROVAL")},
            "approval.granted": {("AWAITING_APPROVAL", "READY")},
            "approval.denied": {("AWAITING_APPROVAL", "REJECTED")},
            "task.queued": {("READY", "QUEUED"), ("BLOCKED", "QUEUED")},
            "agent.assigned": {("QUEUED", "ASSIGNED")},
            "agent.started": {("ASSIGNED", "EXECUTING")},
            "task.blocked": {(state, "BLOCKED") for state in ("CONTEXTUALIZING","PLANNING","QUEUED","ASSIGNED","EXECUTING","VERIFYING","AUDIT_PENDING","AUDITING")},
            "task.resumed": {("BLOCKED", "QUEUED")},
            "agent.output_submitted": {("EXECUTING", "OUTPUT_READY")},
            "verification.started": {("OUTPUT_READY", "VERIFYING")},
            "verification.passed": {("VERIFYING", "AUDIT_PENDING")},
            "verification.failed": {("VERIFYING", "QUEUED"), ("VERIFYING", "FAILED")},
            "audit.requested": {("AUDIT_PENDING", "AUDITING")},
            "audit.started": {("AUDIT_PENDING", "AUDITING")},
            "audit.completed": {("AUDITING", "PATRON_REVIEW")},
            "rework.requested": {("PATRON_REVIEW", "QUEUED")},
            "patron.accepted": {("PATRON_REVIEW", "ACCEPTED")},
            "patron.rejected": {("PATRON_REVIEW", "REJECTED")},
            "task.cancelled": {(state, "CANCELLED") for state in ("PROPOSED","CONTEXTUALIZING","CLARIFICATION_REQUIRED","PLANNING","PLAN_READY","AWAITING_APPROVAL","READY","QUEUED","ASSIGNED","EXECUTING","BLOCKED","OUTPUT_READY","VERIFYING","AUDIT_PENDING","AUDITING","PATRON_REVIEW")},
            "task.failed": {(state, "FAILED") for state in ("CONTEXTUALIZING","PLANNING","READY","QUEUED","ASSIGNED","EXECUTING","BLOCKED","OUTPUT_READY","VERIFYING","AUDIT_PENDING","AUDITING")},
            "task.completed": {("ACCEPTED", "COMPLETED")},
        }
        allowed = transitions.get(data["eventType"], set())
        if (data["fromState"], data["toState"]) not in allowed:
            errors.append(
                f"illegal task state transition for {data['eventType']}: "
                f"{data['fromState']} -> {data['toState']}"
            )
        if data["aggregateVersion"] == 1 and data["eventType"] != "task.created":
            errors.append("the first task event must be task.created")
        if data["aggregateVersion"] > 1 and data["eventType"] == "task.created":
            errors.append("task.created must be the first aggregate event")

    elif kind == "agent-result":
        artifact_ids = [item["artifactId"] for item in data["artifacts"]]
        evidence_ids = [item["evidenceId"] for item in data["evidenceRefs"]]
        claim_ids = [item["claimId"] for item in data["claims"]]
        if len(artifact_ids) != len(set(artifact_ids)):
            errors.append("agent result artifact IDs must be unique")
        if len(evidence_ids) != len(set(evidence_ids)):
            errors.append("agent result evidence IDs must be unique")
        if len(claim_ids) != len(set(claim_ids)):
            errors.append("agent result claim IDs must be unique")
        if data["outcome"] == "completed" and data["blockers"]:
            errors.append("completed agent result must not contain unresolved blockers")

    elif kind == "memory-snapshot":
        file_paths = [item["path"] for item in data["files"]]
        if len(file_paths) != len(set(file_paths)):
            errors.append("memory snapshot file paths must be unique")
        if data["completeness"] == "complete" and data["missingRequiredPaths"]:
            errors.append("complete memory snapshot must not have missing required paths")
        if data["completeness"] == "unavailable" and data["files"]:
            errors.append("unavailable memory snapshot must not claim readable files")
        trust_for_source = {
            "accepted_main": "canonical",
            "candidate_pr": "candidate",
            "active_issue": "untrusted",
            "untrusted_external": "untrusted",
            "derived_cache": "derived",
        }
        for item in data["files"]:
            if item["sourceClass"] == "accepted_main" and item.get("sourceCommitSha") != data["source"].get("commitSha"):
                errors.append(f"accepted_main file {item['path']} must resolve from the snapshot commit SHA")
            if item["trustClass"] != trust_for_source[item["sourceClass"]]:
                errors.append(f"memory source {item['path']} has trustClass inconsistent with sourceClass")

    elif kind == "memory-change-proposal":
        paths = [item["path"] for item in data["changes"]]
        if len(paths) != len(set(paths)):
            errors.append("memory change proposal paths must be unique")
        for item in data["changes"]:
            if item["operation"] == "delete" and item["blobSha"] is not None:
                errors.append("deleted memory path must not claim a new blobSha")
            if item["operation"] in {"add", "modify"} and item["blobSha"] is None:
                errors.append("added/modified memory path requires proposed blobSha")

    else:
        errors.append(f"unknown contract kind: {kind}")

    return errors


def validate_path(path: Path, expected_valid: bool = True, trusted_scope_context: dict[str, Any] | None = None) -> None:
    kind = kind_from_path(path)
    schema = load(SCHEMAS[kind])
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    instance = load(path)
    errors = [error.message for error in validator.iter_errors(instance)]
    if not errors:
        try:
            errors.extend(semantic_errors(kind, instance, trusted_scope_context))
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
    parser.add_argument("--file", action="append", default=[], help="Also validate a generated report.")
    parser.add_argument("--trusted-audit-scope-source", choices=("base_sha", "patron_approved_external"))
    parser.add_argument("--trusted-audit-scope-manifest", help="Repository-relative Base-SHA path or absolute external file outside the checkout.")
    parser.add_argument("--trusted-audit-base-sha", help="Independently verified Base SHA for base_sha mode.")
    parser.add_argument("--trusted-audit-scope-manifest-sha256", help="Separately approved external manifest digest.")
    parser.add_argument("--trusted-audit-scope-approval-reference", help="Exact HTTPS GitHub PR comment URL; author, repository, PR, Base SHA, path and digest are verified through the GitHub API.")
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
            instance=load(path)
            context=load_fixture_scope_context(instance["scope"]) if kind_from_path(path)=="audit-report" else None
            validate_path(path,expected_valid=True,trusted_scope_context=context)
        for path in invalid_files:
            instance=load(path)
            context=load_fixture_scope_context(instance["scope"]) if kind_from_path(path)=="audit-report" else None
            validate_path(path,expected_valid=False,trusted_scope_context=context)
        for raw_path in args.file:
            report_path=Path(raw_path).resolve()
            kind=kind_from_path(report_path)
            instance=load(report_path)
            context=trusted_scope_context_from_args(args,instance) if kind=="audit-report" else None
            validate_path(report_path,expected_valid=True,trusted_scope_context=context)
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
