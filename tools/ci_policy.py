#!/usr/bin/env python3
"""Trusted Base-SHA policy and Git revision checks for CI evidence."""
from __future__ import annotations

import json
import re
import subprocess
from datetime import date, datetime, timezone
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


STATUS_FIELDS = (
    "verified_through_main_sha",
    "verified_by_run_id",
    "verified_run_attempt",
    "verified_artifact_id",
    "verified_artifact_sha256",
    "verified_artifact_expires_at",
    "verified_at",
    "tested_sha",
    "tested_commit_parents",
)
_STATUS_LINE = re.compile(r"^\*\*([a-z0-9_]+):\*\* [\x60]([^\x60]*)[\x60]$", re.ASCII)
_STATUS_SHA = re.compile(r"^[0-9a-f]{40}$", re.ASCII)
_STATUS_DECIMAL = re.compile(r"^[1-9][0-9]*$", re.ASCII)
_STATUS_HEX = re.compile(r"^[0-9a-f]{64}$", re.ASCII)


def parse_status_evidence(text: str) -> dict[str, str]:
    """Parse exactly one occurrence of each canonical root STATUS evidence field."""
    if not isinstance(text, str):
        raise ValueError("STATUS evidence must be UTF-8 text")
    found: dict[str, str] = {}
    for line in text.splitlines():
        match = _STATUS_LINE.fullmatch(line)
        if not match:
            continue
        key, value = match.groups()
        if key not in STATUS_FIELDS:
            continue
        if key in found:
            raise ValueError(f"duplicate STATUS evidence field: {key}")
        found[key] = value
    missing = [key for key in STATUS_FIELDS if key not in found]
    if missing:
        raise ValueError("STATUS evidence is incomplete: " + ", ".join(missing))
    return found


def validate_status_evidence(
    text: str, repo_root: Path, *, now: datetime | None = None
) -> list[str]:
    """Validate canonical field types, timestamps, and commit-derived parent claims."""
    errors: list[str] = []
    try:
        values = parse_status_evidence(text)
    except ValueError as exc:
        return [str(exc)]

    for key in ("verified_through_main_sha", "tested_sha"):
        if not _STATUS_SHA.fullmatch(values[key]):
            errors.append(f"{key} must be a full lowercase 40-character SHA")
    if values["verified_through_main_sha"] != values["tested_sha"]:
        errors.append("tested_sha must equal verified_through_main_sha for a main-push record")
    for key in ("verified_by_run_id", "verified_run_attempt", "verified_artifact_id"):
        if not _STATUS_DECIMAL.fullmatch(values[key]):
            errors.append(f"{key} must be a positive ASCII-decimal value")
    if not _STATUS_HEX.fullmatch(values["verified_artifact_sha256"]):
        errors.append("verified_artifact_sha256 must be 64 lowercase hexadecimal characters")

    timestamps: dict[str, datetime] = {}
    for key in ("verified_artifact_expires_at", "verified_at"):
        try:
            parsed = datetime.fromisoformat(values[key].replace("Z", "+00:00"))
        except ValueError:
            errors.append(f"{key} must be an ISO-8601 timestamp")
            continue
        if parsed.tzinfo is None:
            errors.append(f"{key} must include a timezone")
            continue
        timestamps[key] = parsed.astimezone(timezone.utc)
    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    expiry = timestamps.get("verified_artifact_expires_at")
    verified_at = timestamps.get("verified_at")
    if expiry is not None and current >= expiry:
        errors.append("verified artifact has expired; STATUS cannot be FRESH")
    if expiry is not None and verified_at is not None and verified_at >= expiry:
        errors.append("verified_at must precede artifact expiry")

    try:
        parents = json.loads(values["tested_commit_parents"])
    except json.JSONDecodeError:
        parents = None
        errors.append("tested_commit_parents must be a compact JSON array")
    if parents is not None:
        if (not isinstance(parents, list) or
                any(not isinstance(item, str) or not _STATUS_SHA.fullmatch(item) for item in parents)):
            errors.append("tested_commit_parents must contain only full lowercase commit SHAs")
        elif _STATUS_SHA.fullmatch(values["tested_sha"]):
            try:
                actual = commit_parents(values["tested_sha"], repo_root)
            except (OSError, subprocess.CalledProcessError, ValueError) as exc:
                errors.append(f"cannot read tested commit parents from Git: {exc}")
            else:
                if parents != actual:
                    errors.append("tested_commit_parents differs from the ordered Git commit parents")
                elif json.dumps(parents, separators=(",", ":")) != values["tested_commit_parents"]:
                    errors.append("tested_commit_parents must use canonical compact JSON")
    return errors


def _raw_diff_records(repo_root: Path, parent_sha: str, commit_sha: str) -> list[tuple[str, str, str]]:
    """Return (status, old_mode, path) records from Git's NUL-delimited raw diff."""
    result = subprocess.run(
        [
            "git", "diff", "--raw", "-z", "--no-abbrev",
            "--find-renames", "--find-copies", "--find-copies-harder",
            parent_sha, commit_sha,
        ],
        cwd=repo_root,
        capture_output=True,
        check=True,
    )
    tokens = result.stdout.split(b"\0")
    records: list[tuple[str, str, str]] = []
    index = 0
    header_pattern = re.compile(
        rb"^:(\d{6}) (\d{6}) ([0-9a-f]{40,64}) ([0-9a-f]{40,64}) ([A-Z][0-9]*)$"
    )
    while index < len(tokens) - 1:
        header = tokens[index]
        index += 1
        match = header_pattern.fullmatch(header)
        if match is None:
            raise ValueError("git diff --raw -z returned a malformed record")
        old_mode = match.group(1).decode("ascii")
        new_mode = match.group(2).decode("ascii")
        status = match.group(5).decode("ascii")
        if index >= len(tokens) - 1:
            raise ValueError("git diff --raw -z omitted a pathname")
        try:
            first_path = tokens[index].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("changed path is not valid UTF-8") from exc
        index += 1
        if status.startswith(("R", "C")):
            if index >= len(tokens) - 1:
                raise ValueError("rename/copy record omitted its destination path")
            try:
                second_path = tokens[index].decode("utf-8")
            except UnicodeDecodeError as exc:
                raise ValueError("changed path is not valid UTF-8") from exc
            index += 1
            records.append((status, old_mode, first_path))
            records.append((status, new_mode, second_path))
        else:
            records.append((status, f"{old_mode}:{new_mode}", first_path))
    return records


def validate_status_history(
    repo_root: Path, verified_through_main_sha: str, status_commit_sha: str,
    *, now: datetime | None = None,
) -> list[str]:
    """Require one atomic root STATUS.md-only evidence commit on first-parent history."""
    errors: list[str] = []
    if not _STATUS_SHA.fullmatch(verified_through_main_sha or ""):
        return ["verified_through_main_sha must be a full 40-character SHA"]
    if not _STATUS_SHA.fullmatch(status_commit_sha or ""):
        return ["status commit SHA must be a full 40-character SHA"]

    try:
        history = subprocess.run(
            ["git", "rev-list", "--first-parent", "--reverse", status_commit_sha],
            cwd=repo_root, capture_output=True, text=True, check=True,
        ).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError) as exc:
        return [f"cannot read first-parent history: {exc}"]
    if verified_through_main_sha not in history:
        return ["verified main SHA is not on the status commit's first-parent history"]
    start = history.index(verified_through_main_sha)
    commits = history[start + 1:]
    status_commit_count = 0
    protected_exact = {"STATUS.md", "AGENTS.md", "pyproject.toml"}
    protected_prefixes = (
        "core/", "contracts/", "tools/", "tests/", ".github/",
        "adapters/github/", "platforms/", "verification/", "decisions/",
    )

    def is_protected(path: str) -> bool:
        return path in protected_exact or any(path.startswith(prefix) for prefix in protected_prefixes)

    for commit in commits:
        try:
            parents = commit_parents(commit, repo_root)
            if not parents:
                errors.append("first-parent history contains a commit without a parent")
                continue
            records = _raw_diff_records(repo_root, parents[0], commit)
        except (OSError, subprocess.CalledProcessError, ValueError) as exc:
            errors.append(f"cannot inspect first-parent raw diff for {commit}: {exc}")
            continue
        if not records:
            continue
        status_records = [record for record in records if record[2] == "STATUS.md"]
        if status_records:
            status_commit_count += 1
            if len(records) != 1 or len(status_records) != 1:
                errors.append("STATUS evidence commit must atomically change root STATUS.md and no other file")
                continue
            status, modes, path = status_records[0]
            if status != "M" or modes != "100644:100644" or path != "STATUS.md":
                errors.append("STATUS evidence may not be added, deleted, renamed, copied or change mode")
            continue
        changed_protected = sorted({path for _, _, path in records if is_protected(path)})
        if changed_protected:
            errors.append(
                "protected/normative file changed after verified main SHA: "
                + ", ".join(changed_protected)
            )
    if status_commit_count != 1:
        errors.append("exactly one atomic STATUS.md evidence commit is required after verified main SHA")
    if errors:
        return errors
    try:
        result = subprocess.run(
            ["git", "show", f"{status_commit_sha}:STATUS.md"],
            cwd=repo_root, capture_output=True, text=True, check=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        return [f"root STATUS.md is unavailable at status commit: {exc}"]
    return validate_status_evidence(result.stdout, repo_root, now=now)
