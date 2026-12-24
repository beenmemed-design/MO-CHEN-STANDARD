"""Read-only verification of trusted GitHub Actions main-push evidence."""
from __future__ import annotations

import hashlib
import json
import re
import stat
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from io import BytesIO
from typing import Any

API_ROOT = "https://api.github.com"
REPOSITORY = "beenmemed-design/MO-CHEN-STANDARD"
WORKFLOW_ID = 445864732
ARTIFACT_NAME = "mo-chen-test-summary"
SUMMARY_NAME = "test-summary.json"
MAX_COMPRESSED_SIZE = 64 * 1024
MAX_UNCOMPRESSED_SIZE = 256 * 1024
MAX_ZIP_SIZE = MAX_COMPRESSED_SIZE + 4096
MAX_API_JSON_SIZE = 1024 * 1024
RUN_VERIFIED_ARTIFACT_VERIFIED = "RUN_VERIFIED_ARTIFACT_VERIFIED"
RUN_VERIFIED_ARTIFACT_EXPIRED = "RUN_VERIFIED_ARTIFACT_EXPIRED"
UNVERIFIABLE = "DOĞRULANAMADI"
_SHA256 = re.compile(r"^sha256:([0-9a-f]{64})$", re.ASCII)
_DECIMAL = re.compile(r"^[0-9]+$", re.ASCII)
_SHA = re.compile(r"^[0-9a-f]{40}$", re.ASCII)


class EvidenceError(ValueError):
    """Evidence is malformed, incomplete, inconsistent, or inaccessible."""


class EvidenceHTTPError(EvidenceError):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def positive_run_id(value: Any) -> str:
    """Normalize a positive ASCII-decimal run ID; bool is never an integer here."""
    if isinstance(value, bool):
        raise EvidenceError("run ID must not be a boolean")
    if isinstance(value, int):
        if value <= 0:
            raise EvidenceError("run ID must be positive")
        return str(value)
    if not isinstance(value, str) or not _DECIMAL.fullmatch(value):
        raise EvidenceError("run ID must be a positive ASCII-decimal string or integer")
    normalized = str(int(value))
    if normalized == "0":
        raise EvidenceError("run ID must be positive")
    return normalized


def positive_attempt(value: Any) -> int:
    """Accept only a strict positive integer attempt number."""
    if type(value) is not int or value <= 0:
        raise EvidenceError("run attempt must be a strict positive integer")
    return value


def _positive_api_id(value: Any, label: str) -> int:
    if type(value) is not int or value <= 0:
        raise EvidenceError(f"{label} must be a positive integer")
    return value


def _utc_datetime(value: Any, label: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise EvidenceError(f"{label} is missing")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise EvidenceError(f"{label} is not a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise EvidenceError(f"{label} must include a timezone")
    return parsed.astimezone(timezone.utc)


def require_main_push_event(event_name: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Apply the six P0 workflow conditions to the actual workflow_run event object."""
    if event_name != "workflow_run":
        raise EvidenceError("event_name must be workflow_run")
    if not isinstance(payload, dict):
        raise EvidenceError("workflow_run event payload must be an object")
    run = payload.get("workflow_run")
    repository = payload.get("repository")
    if not isinstance(run, dict) or not isinstance(repository, dict):
        raise EvidenceError("workflow_run or repository event object is missing")
    if type(run.get("workflow_id")) is not int or run["workflow_id"] != WORKFLOW_ID:
        raise EvidenceError("unexpected workflow ID")
    if run.get("event") != "push":
        raise EvidenceError("source workflow event is not push")
    if run.get("head_branch") != "main":
        raise EvidenceError("source workflow branch is not main")
    if run.get("conclusion") != "success":
        raise EvidenceError("source workflow conclusion is not success")
    nested_repository = run.get("repository")
    if not isinstance(nested_repository, dict):
        raise EvidenceError("workflow_run.repository is missing")
    outer_id = _positive_api_id(repository.get("id"), "event repository ID")
    nested_id = _positive_api_id(nested_repository.get("id"), "workflow_run repository ID")
    if outer_id != nested_id:
        raise EvidenceError("workflow_run repository ID differs from event repository ID")
    if not isinstance(run.get("head_sha"), str) or not _SHA.fullmatch(run["head_sha"]):
        raise EvidenceError("workflow_run head_sha is malformed")
    run_id = positive_run_id(run.get("id"))
    attempt = positive_attempt(run.get("run_attempt"))
    return {
        "run_id": run_id,
        "attempt": attempt,
        "repository_id": outer_id,
        "workflow_id": WORKFLOW_ID,
        "head_sha": run["head_sha"],
    }


class _StripAuthorizationOnRedirect(urllib.request.HTTPRedirectHandler):
    """Do not forward the GitHub bearer token to the artifact storage host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None:
            redirected.remove_header("Authorization")
            redirected.remove_unredirected_header("Authorization")
            redirected.remove_header("Cookie")
            redirected.remove_unredirected_header("Cookie")
        return redirected


def _read_response(token: str, url: str, limit: int, *, api: bool) -> bytes:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise EvidenceError("HTTPS URL required")
    if api and parsed.hostname.casefold() != "api.github.com":
        raise EvidenceError("GitHub API URL host mismatch")
    headers = {"Accept": "application/vnd.github+json" if api else "application/zip",
               "User-Agent": "mo-chen-actions-evidence",
               "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers, method="GET")
    opener = urllib.request.build_opener(_StripAuthorizationOnRedirect())
    try:
        with opener.open(request, timeout=25) as response:
            body = response.read(limit + 1)
    except urllib.error.HTTPError as exc:
        raise EvidenceHTTPError(exc.code, f"GitHub request returned HTTP {exc.code}") from exc
    except (OSError, TimeoutError) as exc:
        raise EvidenceError(f"GitHub request failed: {exc}") from exc
    if len(body) > limit:
        raise EvidenceError("GitHub response exceeded the configured size limit")
    return body


def _api_get(token: str, path: str) -> dict[str, Any]:
    if not path.startswith("/") or path.startswith("//"):
        raise EvidenceError("GitHub API path must be repository-relative")
    raw = _read_response(token, API_ROOT + path, MAX_API_JSON_SIZE, api=True)
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceError("GitHub API returned invalid JSON") from exc
    if not isinstance(payload, dict):
        raise EvidenceError("GitHub API response must be an object")
    return payload


def _download_archive(token: str, url: str) -> bytes:
    return _read_response(token, url, MAX_ZIP_SIZE, api=False)


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def read_summary_zip(archive: bytes) -> dict[str, Any]:
    """Validate the complete ZIP boundary before decoding the one permitted JSON file."""
    if not isinstance(archive, bytes) or not archive or len(archive) > MAX_ZIP_SIZE:
        raise EvidenceError("artifact ZIP is empty or exceeds the archive size limit")
    try:
        with zipfile.ZipFile(BytesIO(archive), "r") as zf:
            infos = zf.infolist()
            names = [item.filename for item in infos]
            if len(infos) != 1 or len(set(names)) != 1:
                raise EvidenceError("artifact ZIP must contain exactly one unique file")
            info = infos[0]
            if info.filename != SUMMARY_NAME or info.is_dir():
                raise EvidenceError("artifact ZIP entry must be exactly test-summary.json")
            if (not info.filename or info.filename.startswith(("/", "\\")) or
                    ".." in info.filename.split("/") or "\\" in info.filename):
                raise EvidenceError("artifact ZIP entry path is unsafe")
            mode = (info.external_attr >> 16) & 0xFFFF
            file_type = stat.S_IFMT(mode)
            if file_type not in (0, stat.S_IFREG):
                raise EvidenceError("artifact ZIP entry is not a regular file")
            if info.flag_bits & 0x1:
                raise EvidenceError("encrypted ZIP entries are not accepted")
            if info.compress_size < 0 or info.file_size < 0:
                raise EvidenceError("artifact ZIP size metadata is invalid")
            if info.compress_size > MAX_COMPRESSED_SIZE:
                raise EvidenceError("compressed artifact entry exceeds 64 KiB")
            if info.file_size > MAX_UNCOMPRESSED_SIZE:
                raise EvidenceError("uncompressed artifact entry exceeds 256 KiB")
            if info.file_size and info.compress_size == 0:
                raise EvidenceError("artifact compression ratio is undefined")
            if info.compress_size and info.file_size / info.compress_size > 20:
                raise EvidenceError("artifact compression ratio exceeds 20:1")
            try:
                raw = zf.read(info)
            except (OSError, RuntimeError, zipfile.BadZipFile) as exc:
                raise EvidenceError("artifact ZIP entry failed CRC/decompression validation") from exc
            if len(raw) != info.file_size:
                raise EvidenceError("artifact entry size differs from ZIP metadata")
    except EvidenceError:
        raise
    except (OSError, zipfile.BadZipFile, ValueError) as exc:
        raise EvidenceError("artifact is not a valid ZIP archive") from exc
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
    except EvidenceError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceError("test-summary.json is not valid UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise EvidenceError("test-summary.json must contain a JSON object")
    return value


def _validate_run_record(run: dict[str, Any], run_id: str, attempt: int) -> None:
    if not isinstance(run, dict):
        raise EvidenceError("test summary run object is missing")
    if positive_run_id(run.get("runId")) != run_id:
        raise EvidenceError("artifact run.runId does not match the verified Actions run")
    if positive_attempt(run.get("attempt")) != attempt:
        raise EvidenceError("artifact run.attempt does not match the verified Actions attempt")


def _validate_workflow_run_record(
    record: dict[str, Any], *, run_id: str, attempt: int,
    repository_id: int, expected_sha: str,
) -> None:
    if positive_run_id(record.get("id")) != run_id:
        raise EvidenceError("Actions API run ID mismatch")
    if positive_attempt(record.get("run_attempt")) != attempt:
        raise EvidenceError("Actions API run attempt mismatch")
    if type(record.get("workflow_id")) is not int or record["workflow_id"] != WORKFLOW_ID:
        raise EvidenceError("Actions API workflow ID mismatch")
    if record.get("event") != "push" or record.get("head_branch") != "main":
        raise EvidenceError("Actions API run is not a main push")
    if record.get("conclusion") != "success":
        raise EvidenceError("Actions API run did not conclude successfully")
    if record.get("head_sha") != expected_sha:
        raise EvidenceError("Actions API head SHA differs from workflow_run event")
    repo = record.get("repository")
    if not isinstance(repo, dict) or _positive_api_id(repo.get("id"), "Actions repository ID") != repository_id:
        raise EvidenceError("Actions API repository identity mismatch")


def verify_main_run(
    token: str, *, run_id: Any, attempt: Any, repository_id: Any,
    expected_sha: str, now: datetime | None = None,
) -> dict[str, Any]:
    """Verify run, attempt, artifact metadata, ZIP digest, and embedded run identity."""
    normalized_run_id = positive_run_id(run_id)
    normalized_attempt = positive_attempt(attempt)
    normalized_repository_id = _positive_api_id(repository_id, "repository ID")
    if not isinstance(expected_sha, str) or not _SHA.fullmatch(expected_sha):
        raise EvidenceError("expected main SHA is malformed")
    if not isinstance(token, str) or not token:
        raise EvidenceError("Actions read token is unavailable")

    run = _api_get(token, f"/repos/{REPOSITORY}/actions/runs/{normalized_run_id}")
    attempt_record = _api_get(
        token, f"/repos/{REPOSITORY}/actions/runs/{normalized_run_id}/attempts/{normalized_attempt}"
    )
    _validate_workflow_run_record(
        run, run_id=normalized_run_id, attempt=normalized_attempt,
        repository_id=normalized_repository_id, expected_sha=expected_sha,
    )
    _validate_workflow_run_record(
        attempt_record, run_id=normalized_run_id, attempt=normalized_attempt,
        repository_id=normalized_repository_id, expected_sha=expected_sha,
    )

    artifacts_response = _api_get(
        token, f"/repos/{REPOSITORY}/actions/runs/{normalized_run_id}/artifacts?per_page=100"
    )
    artifacts = artifacts_response.get("artifacts")
    if not isinstance(artifacts, list) or any(not isinstance(item, dict) for item in artifacts):
        raise EvidenceError("Actions artifact list is missing or malformed")
    matches = [item for item in artifacts if item.get("name") == ARTIFACT_NAME]
    if len(matches) != 1:
        raise EvidenceError("expected exactly one mo-chen-test-summary artifact")
    artifact = matches[0]
    artifact_id = _positive_api_id(artifact.get("id"), "artifact ID")
    digest = artifact.get("digest")
    digest_match = _SHA256.fullmatch(digest) if isinstance(digest, str) else None
    if digest_match is None:
        raise EvidenceError("artifact API digest is missing or malformed")
    expires_at = _utc_datetime(artifact.get("expires_at"), "artifact expires_at")
    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    expired_flag = artifact.get("expired")
    if type(expired_flag) is not bool:
        raise EvidenceError("artifact API expired flag is missing or malformed")
    if expired_flag:
        if current < expires_at:
            raise EvidenceError("artifact is marked expired before its recorded expiry")
        return {
            "status": RUN_VERIFIED_ARTIFACT_EXPIRED,
            "run_id": normalized_run_id,
            "attempt": normalized_attempt,
            "artifact_id": artifact_id,
            "digest": digest_match.group(1),
            "expires_at": expires_at.isoformat().replace("+00:00", "Z"),
            "head_sha": expected_sha,
        }
    if current >= expires_at:
        raise EvidenceError("artifact expiry has passed but API does not confirm expiration")
    archive_url = artifact.get("archive_download_url")
    if not isinstance(archive_url, str) or not archive_url:
        raise EvidenceError("artifact archive_download_url is missing")
    archive = _download_archive(token, archive_url)
    actual_digest = hashlib.sha256(archive).hexdigest()
    if actual_digest != digest_match.group(1):
        raise EvidenceError("downloaded artifact ZIP digest does not match Actions API digest")
    summary = read_summary_zip(archive)
    _validate_run_record(summary.get("run"), normalized_run_id, normalized_attempt)
    return {
        "status": RUN_VERIFIED_ARTIFACT_VERIFIED,
        "run_id": normalized_run_id,
        "attempt": normalized_attempt,
        "artifact_id": artifact_id,
        "digest": actual_digest,
        "expires_at": expires_at.isoformat().replace("+00:00", "Z"),
        "head_sha": expected_sha,
        "summary": summary,
    }


def combine_freshness(local_policy_errors: list[str], artifact_status: str) -> str:
    """FRESH is possible only when local Git policy and verified artifact both pass."""
    if not isinstance(local_policy_errors, list):
        raise EvidenceError("local policy result must be an error list")
    if not local_policy_errors and artifact_status == RUN_VERIFIED_ARTIFACT_VERIFIED:
        return "FRESH"
    return UNVERIFIABLE


def verify_event_evidence(
    token: str, event_name: str, payload: dict[str, Any],
) -> dict[str, Any]:
    event = require_main_push_event(event_name, payload)
    return verify_main_run(
        token,
        run_id=event["run_id"],
        attempt=event["attempt"],
        repository_id=event["repository_id"],
        expected_sha=event["head_sha"],
    )
