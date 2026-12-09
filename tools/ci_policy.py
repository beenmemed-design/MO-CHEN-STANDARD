#!/usr/bin/env python3
"""Trusted Base-SHA policy and Git revision checks for CI evidence."""
from __future__ import annotations

import json
import re
import subprocess
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from typing import Any

POLICY_PATH = "verification/SKIP-POLICY.json"
EMPTY_POLICY: dict[str, Any] = {"schemaVersion": 1, "allowedSkips": []}
_SHA_PATTERN = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")


def commit_parents(sha: str, repo_root: Path) -> list[str]:
    """Read parent object IDs from Git itself, never from a supplied JSON claim."""
    if not isinstance(sha, str) or not _SHA_PATTERN.fullmatch(sha):
        raise ValueError("tested SHA must be a full 40- or 64-character Git object ID")
    result = subprocess.run(
        ["git", "rev-list", "--parents", "-n", "1", sha],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    )
    fields = result.stdout.strip().split()
    if not fields or fields[0] != sha:
        raise ValueError("Git did not return the requested tested commit")
    return fields[1:]


def validate_tested_revision(
    base_sha: str, head_sha: str, tested_sha: str, parents: list[str]
) -> list[str]:
    """Accept exact HEAD tests or a two-parent merge candidate of Base and HEAD."""
    if not all(isinstance(value, str) and _SHA_PATTERN.fullmatch(value)
               for value in (base_sha, head_sha, tested_sha)):
        return ["PR revision evidence requires full Base, HEAD and Tested SHA values"]
    if tested_sha == head_sha:
        return []
    if len(parents) == 2 and len(set(parents)) == 2 and set(parents) == {base_sha, head_sha}:
        return []
    return [
        "tested SHA is neither the PR HEAD nor a two-parent merge candidate of the exact Base and HEAD"
    ]


def load_base_skip_policy(base_sha: str | None, repo_root: Path) -> dict[str, Any]:
    """Load skip permissions from the trusted Base commit, not the PR working tree."""
    if not base_sha:
        return dict(EMPTY_POLICY)
    if not isinstance(base_sha, str) or not _SHA_PATTERN.fullmatch(base_sha):
        raise ValueError("trusted Base SHA must be a full 40- or 64-character Git object ID")
    commit_check = subprocess.run(
        ["git", "cat-file", "-e", f"{base_sha}^{{commit}}"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    if commit_check.returncode != 0:
        raise ValueError(f"trusted Base commit {base_sha} is unavailable locally")
    path_check = subprocess.run(
        ["git", "cat-file", "-e", f"{base_sha}:{POLICY_PATH}"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    if path_check.returncode != 0:
        return dict(EMPTY_POLICY)
    result = subprocess.run(
        ["git", "show", f"{base_sha}:{POLICY_PATH}"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=True,
    )
    try:
        policy = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("Base-SHA skip policy is not valid JSON") from exc
    if not isinstance(policy, dict) or policy.get("schemaVersion") != 1:
        raise ValueError("Base-SHA skip policy has an unsupported schemaVersion")
    if not isinstance(policy.get("allowedSkips"), list):
        raise ValueError("Base-SHA skip policy allowedSkips must be an array")
    return policy


def validate_skipped_tests(
    skipped_details: list[dict[str, Any]],
    policy: dict[str, Any],
    today: date | None = None,
) -> list[str]:
    """Require every skipped test to match a non-expired, Base-approved policy entry."""
    errors: list[str] = []
    today = today or date.today()
    if not isinstance(policy, dict) or policy.get("schemaVersion") != 1:
        return ["skip policy is missing or has an unsupported schemaVersion"]
    entries = policy.get("allowedSkips")
    if not isinstance(entries, list):
        return ["skip policy allowedSkips must be an array"]

    allowed: dict[str, dict[str, str]] = {}
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"skip policy entry {index} must be an object")
            continue
        required = ("testId", "reason", "approvalRef", "approvedBy", "expiresAt")
        if any(not isinstance(entry.get(key), str) or not entry[key].strip() for key in required):
            errors.append(f"skip policy entry {index} requires testId, reason, approvalRef, approvedBy and expiresAt")
            continue
        test_id = entry["testId"]
        if test_id in allowed:
            errors.append(f"duplicate skip policy testId: {test_id}")
            continue
        parsed_url = urlsplit(entry["approvalRef"])
        if parsed_url.scheme != "https" or not parsed_url.hostname:
            errors.append(f"skip policy entry {test_id} approvalRef must be HTTPS")
        try:
            expires = date.fromisoformat(entry["expiresAt"])
        except ValueError:
            errors.append(f"skip policy entry {test_id} expiresAt must be YYYY-MM-DD")
            continue
        if expires < today:
            errors.append(f"skip policy entry {test_id} expired on {expires.isoformat()}")
        allowed[test_id] = entry

    seen: set[str] = set()
    for detail in skipped_details:
        if not isinstance(detail, dict):
            errors.append("each skipped test detail must be an object")
            continue
        test_id = detail.get("id")
        reason = detail.get("reason")
        if not isinstance(test_id, str) or not test_id.strip():
            errors.append("skipped test detail requires a non-empty test id")
            continue
        if test_id in seen:
            errors.append(f"duplicate skipped test detail: {test_id}")
            continue
        seen.add(test_id)
        if not isinstance(reason, str) or not reason.strip():
            errors.append(f"skipped test {test_id} requires a reason")
            continue
        entry = allowed.get(test_id)
        if entry is None:
            errors.append(f"skipped test {test_id} is not approved in the trusted Base-SHA policy")
        elif entry["reason"] != reason:
            errors.append(f"skipped test {test_id} reason does not match the trusted Base-SHA policy")
    return errors
