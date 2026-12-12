"""GitHub-specific verification of explicit PATRON approval comments.

The general contract validator delegates repository identity, comment retrieval,
and PATRON approval parsing to this provider adapter.
"""
from __future__ import annotations

import json
import os
import re
import urllib.request
from typing import Any
from urllib.parse import urlsplit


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


def has_exact_approval_decision(body: str) -> bool:
    """Accept one standalone, top-level PATRON decision line and nothing ambiguous."""
    decision = "**Karar:** ONAYLANDI"
    marker = "**Karar:**"
    if not isinstance(body, str) or body.count(marker) != 1:
        return False

    in_fence: tuple[str, int] | None = None
    in_blockquote = False
    for line in body.splitlines():
        fence_match = re.match(r"^\s{0,3}(\`{3,}|~{3,})", line)
        if in_fence is not None:
            if (
                fence_match
                and fence_match.group(1)[0] == in_fence[0]
                and len(fence_match.group(1)) >= in_fence[1]
            ):
                in_fence = None
            continue
        if fence_match:
            fence = fence_match.group(1)
            in_fence = (fence[0], len(fence))
            continue

        stripped = line.strip()
        if not stripped:
            in_blockquote = False
            continue
        if line.lstrip().startswith(">"):
            in_blockquote = True
            continue
        if in_blockquote:
            continue
        if stripped == decision:
            indentation = len(line) - len(line.lstrip(" "))
            return indentation < 4 and not line.startswith("\t")
    return False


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
    if not has_exact_approval_decision(body):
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

