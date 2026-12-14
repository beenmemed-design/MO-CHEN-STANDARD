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


def _without_html_comments(body: str) -> str:
    output: list[str] = []
    index = 0
    in_comment = False
    while index < len(body):
        if not in_comment and body.startswith("<!--", index):
            output.extend("    ")
            index += 4
            in_comment = True
            continue
        if in_comment and body.startswith("-->", index):
            output.extend("   ")
            index += 3
            in_comment = False
            continue
        char = body[index]
        output.append(char if not in_comment or char in "\r\n" else " ")
        index += 1
    return "".join(output)


def top_level_markdown_lines(body: str) -> list[str]:
    """Only top-level lines outside code fences and blockquotes are trusted."""
    visible: list[str] = []
    in_fence: tuple[str, int] | None = None
    in_blockquote = False
    for raw_line in _without_html_comments(body).splitlines():
        # GitHub comments commonly use two trailing spaces for a Markdown hard
        # line break. They are formatting, not part of the field value.
        line = raw_line.rstrip(" \t")
        if in_fence is not None:
            closer = re.fullmatch(r" {0,3}(\x60{3,}|~{3,})[ \t]*", line)
            if closer and closer.group(1)[0] == in_fence[0] and len(closer.group(1)) >= in_fence[1]:
                in_fence = None
            continue
        if not line.strip():
            visible.append("")
            # A blank line terminates a lazy blockquote continuation.
            in_blockquote = False
            continue
        if in_blockquote:
            continue
        # CommonMark/GFM blockquote markers may be indented by up to three spaces.
        if re.match(r"^ {0,3}>", line):
            in_blockquote = True
            continue
        # CommonMark fenced blocks may start after up to three leading spaces.
        # Detect the opener before discarding indented lines, otherwise the
        # fence contents could be misread as top-level PATRON approval fields.
        opener = re.match(r"^ {0,3}(\x60{3,}|~{3,})(.*)$", line)
        if opener:
            fence, info = opener.groups()
            if fence[0] != "\x60" or "\x60" not in info:
                in_fence = (fence[0], len(fence))
                continue
        if line[0] in " \t":
            continue
        visible.append(line)
    return visible


def _single_approval_field(lines: list[str], label: str, patterns: tuple[str, ...]) -> str:
    matches: list[str] = []
    for line in lines:
        for pattern in patterns:
            match = re.fullmatch(pattern, line)
            if match:
                matches.append(match.group(1))
                break
    if len(matches) != 1:
        raise ValueError(f"PATRON approval must contain exactly one top-level {label} field")
    return matches[0]


def parse_approval_fields(body: str) -> dict[str, str]:
    lines = top_level_markdown_lines(body)
    decisions = [line.rstrip(" \t") for line in lines if "**Karar:**" in line]
    accepted = {
        "**Karar:** ONAYLANDI",
        "**Karar:** BAĞIMSIZ RE-AUDIT KAPSAMI ONAYLANDI",
    }
    if len(decisions) != 1 or decisions[0] not in accepted:
        raise ValueError("GitHub comment does not contain one explicit PATRON ONAYLANDI decision")

    path = _single_approval_field(
        lines, "Manifest/Dosya", (r"- (?:Manifest|Dosya): \x60([^\x60]*)\x60",),
    )
    digest = _single_approval_field(
        lines, "SHA-256", (r"- SHA-256: \x60([0-9a-f]{64})\x60",),
    )
    repository = _single_approval_field(
        lines, "Repository/Depo",
        (
            r"- Repository: \x60([^ \x60]+)\x60",
            r"\*\*Depo:\*\* ([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)",
        ),
    )
    pull_request = _single_approval_field(
        lines, "Pull Request/PR",
        (r"- Pull Request: #([1-9][0-9]*)", r"\*\*PR:\*\* #([1-9][0-9]*)"),
    )
    base_sha = _single_approval_field(
        lines, "Base SHA",
        (
            r"- Base SHA: \x60([0-9a-f]{40}|[0-9a-f]{64})\x60",
            r"\*\*Base SHA:\*\* \x60([0-9a-f]{40}|[0-9a-f]{64})\x60",
        ),
    )
    head_values = [
        match.group(1)
        for line in lines
        if (match := re.fullmatch(
            r"- Target HEAD SHA: \x60([0-9a-f]{40}|[0-9a-f]{64})\x60", line
        ))
    ]
    head_labels = [i for i, line in enumerate(lines) if line == "**Güncel AUDIT hedef HEAD:**"]
    if len(head_labels) > 1:
        raise ValueError("PATRON approval must contain exactly one target HEAD SHA field")
    if head_labels:
        target = next(
            (line.strip().strip("\x60") for line in lines[head_labels[0] + 1:] if line.strip()),
            "",
        )
        if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", target):
            raise ValueError("PATRON approval target HEAD SHA field is malformed")
        head_values.append(target)
    if len(head_values) != 1:
        raise ValueError("PATRON approval must contain exactly one top-level target HEAD SHA field")
    return {
        "manifestPath": path,
        "manifestSha256": digest,
        "repository": repository,
        "pullRequest": pull_request,
        "baseSha": base_sha,
        "headSha": head_values[0],
    }


def has_exact_approval_decision(body: str) -> bool:
    if not isinstance(body, str):
        return False
    decisions = [line.rstrip(" \t") for line in top_level_markdown_lines(body) if "**Karar:**" in line]
    return len(decisions) == 1 and decisions[0] in {
        "**Karar:** ONAYLANDI",
        "**Karar:** BAĞIMSIZ RE-AUDIT KAPSAMI ONAYLANDI",
    }


def verify_github_patron_approval(
    approval_reference: str,
    manifest: dict[str, Any],
    expected_sha256: str,
    expected_head_sha: str,
) -> dict[str, Any]:
    if manifest.get("scope") != "pr":
        raise ValueError("GitHub PR comment approval is valid only for a PR-scope manifest")
    pull_number_value = manifest.get("pullRequest")
    base_sha_value = manifest.get("baseSha")
    if (
        not isinstance(pull_number_value, int)
        or isinstance(pull_number_value, bool)
        or pull_number_value < 1
        or not isinstance(base_sha_value, str)
        or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", base_sha_value)
    ):
        raise ValueError("GitHub PR comment approval requires non-null pullRequest and Base SHA manifest fields")
    if not isinstance(expected_head_sha, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", expected_head_sha):
        raise ValueError("external PR audit approval requires a valid report HEAD SHA")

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
    if pull_number_value != pull_number:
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
    if not isinstance(body, str):
        raise ValueError("PATRON approval comment body must be text")
    fields = parse_approval_fields(body)

    if not is_canonical_approved_manifest_path(fields["manifestPath"]):
        raise ValueError(
            "PATRON approval must name one canonical repository-relative .json manifest path "
            "under contracts/audit-scope-manifests/"
        )
    if fields["manifestSha256"] != expected_sha256:
        raise ValueError("PATRON GitHub comment does not approve the supplied manifest SHA-256")
    if fields["repository"] != repository:
        raise ValueError("PATRON comment repository does not match the manifest")
    if int(fields["pullRequest"]) != pull_number:
        raise ValueError("PATRON comment pull request does not match the approval URL")
    if fields["baseSha"] != base_sha_value:
        raise ValueError("PATRON comment Base SHA does not match the trusted manifest")
    if fields["headSha"] != expected_head_sha:
        raise ValueError("PATRON comment target HEAD SHA does not match the expected report HEAD SHA")

    pull = fetch_github_json(f"{api_root}/pulls/{pull_number}")
    base = pull.get("base") or {}
    base_repo = base.get("repo") or {}
    head = pull.get("head") or {}
    if pull.get("number") != pull_number or base_repo.get("full_name", "").lower() != repository.lower():
        raise ValueError("referenced GitHub pull request identity is invalid")
    if pull.get("state") != "open" or pull.get("merged") is True:
        raise ValueError("PATRON PR scope approval requires the referenced pull request to remain open")
    if base.get("sha") != base_sha_value:
        raise ValueError("referenced GitHub pull request Base SHA does not match the trusted manifest")
    if head.get("sha") != expected_head_sha:
        raise ValueError("referenced GitHub pull request HEAD SHA does not match the PATRON-approved target HEAD SHA")

    return {
        "reference": approval_reference,
        "commentId": comment_id,
        "author": user.get("login"),
        "authorAssociation": comment.get("author_association"),
        "manifestPath": fields["manifestPath"],
        "manifestSha256": fields["manifestSha256"],
        "targetHeadSha": fields["headSha"],
    }

