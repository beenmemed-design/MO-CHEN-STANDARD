"""Unit tests for the GitHub provider adapter transport."""
from __future__ import annotations

import io
import hashlib
import zipfile
import stat
import json
import os
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from adapters.github.patron_approval import fetch_github_json  # noqa: E402


class GitHubAdapterTransportTests(unittest.TestCase):
    def test_fetch_github_json_sends_read_only_identity_and_optional_token(self):
        payload = {"full_name": "owner/repository"}
        response = io.BytesIO(json.dumps(payload).encode("utf-8"))
        with patch.dict(os.environ, {"GITHUB_TOKEN": "test-read-token"}):
            with patch(
                "adapters.github.patron_approval.urllib.request.urlopen",
                return_value=response,
            ) as urlopen:
                result = fetch_github_json("https://api.github.com/repos/owner/repository")

        self.assertEqual(payload, result)
        request = urlopen.call_args.args[0]
        self.assertEqual("Bearer test-read-token", request.get_header("Authorization"))
        self.assertEqual("application/vnd.github+json", request.get_header("Accept"))
        self.assertEqual("mo-chen-standard-audit-validator", request.get_header("User-agent"))
        self.assertEqual(15, urlopen.call_args.kwargs["timeout"])

    def test_fetch_github_json_works_without_token_for_public_read(self):
        response = io.BytesIO(b'{"ok": true}')
        with patch.dict(os.environ, {}, clear=True):
            with patch(
                "adapters.github.patron_approval.urllib.request.urlopen",
                return_value=response,
            ) as urlopen:
                result = fetch_github_json("https://api.github.com/repos/owner/repository")

        self.assertEqual({"ok": True}, result)
        request = urlopen.call_args.args[0]
        self.assertIsNone(request.get_header("Authorization"))

    def test_fetch_github_json_rejects_non_object_response(self):
        response = io.BytesIO(b'["not", "an", "object"]')
        with patch(
            "adapters.github.patron_approval.urllib.request.urlopen",
            return_value=response,
        ):
            with self.assertRaisesRegex(ValueError, "non-object JSON response"):
                fetch_github_json("https://api.github.com/repos/owner/repository")

    def test_fetch_github_json_wraps_network_failures(self):
        with patch(
            "adapters.github.patron_approval.urllib.request.urlopen",
            side_effect=OSError("connection refused"),
        ):
            with self.assertRaisesRegex(ValueError, "cannot verify PATRON approval"):
                fetch_github_json("https://api.github.com/repos/owner/repository")


if __name__ == "__main__":
    unittest.main()


from adapters.github.actions_evidence import (  # noqa: E402
    ARTIFACT_NAME,
    RUN_VERIFIED_ARTIFACT_EXPIRED,
    RUN_VERIFIED_ARTIFACT_VERIFIED,
    EvidenceError,
    combine_freshness,
    positive_attempt,
    positive_run_id,
    read_summary_zip,
    require_main_push_event,
    verify_main_run,
    verify_recorded_main_artifact,
    _download_archive,
)


def make_evidence_zip(summary: bytes | None = None, *, entries: list[tuple[str, bytes]] | None = None) -> bytes:
    if entries is None:
        if summary is None:
            summary = b'{"run":{"runId":"77","attempt":2}}'
        entries = [("test-summary.json", summary)]
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in entries:
            archive.writestr(name, content)
    return buffer.getvalue()


def valid_main_event() -> dict:
    repository = {"id": 1488549096}
    run = {
        "id": 77,
        "run_attempt": 2,
        "workflow_id": 445864732,
        "event": "push",
        "head_branch": "main",
        "conclusion": "success",
        "head_sha": "a" * 40,
        "repository": dict(repository),
    }
    return {"repository": repository, "workflow_run": run}


class ActionsEvidenceParsingTests(unittest.TestCase):
    def test_run_id_accepts_only_positive_ascii_decimal_string_or_integer(self):
        self.assertEqual("77", positive_run_id("77"))
        self.assertEqual("77", positive_run_id(77))
        for value in (True, False, 0, -1, "", "0", "+7", "-7", "７", " 7"):
            with self.subTest(value=value), self.assertRaises(EvidenceError):
                positive_run_id(value)

    def test_attempt_requires_strict_positive_integer(self):
        self.assertEqual(2, positive_attempt(2))
        for value in (True, 0, -1, "2", 2.0, None):
            with self.subTest(value=value), self.assertRaises(EvidenceError):
                positive_attempt(value)

    def test_exact_six_main_workflow_conditions_pass(self):
        result = require_main_push_event("workflow_run", valid_main_event())
        self.assertEqual("77", result["run_id"])
        self.assertEqual(2, result["attempt"])
        self.assertEqual(1488549096, result["repository_id"])
        self.assertEqual("a" * 40, result["head_sha"])

    def test_each_main_workflow_condition_is_enforced(self):
        event = valid_main_event()
        self.assertRaises(EvidenceError, require_main_push_event, "push", event)
        mutations = (
            ("workflow_id", 445864733),
            ("event", "pull_request"),
            ("head_branch", "feature"),
            ("conclusion", "failure"),
            ("repository_id", 123),
        )
        for field, value in mutations:
            changed = json.loads(json.dumps(event))
            if field == "repository_id":
                changed["workflow_run"]["repository"]["id"] = value
            else:
                changed["workflow_run"][field] = value
            with self.subTest(field=field), self.assertRaises(EvidenceError):
                require_main_push_event("workflow_run", changed)

    def test_repository_ids_must_be_integer_and_identical(self):
        event = valid_main_event()
        event["repository"]["id"] = "1488549096"
        with self.assertRaises(EvidenceError):
            require_main_push_event("workflow_run", event)
        event = valid_main_event()
        event["workflow_run"]["repository"]["id"] = True
        with self.assertRaises(EvidenceError):
            require_main_push_event("workflow_run", event)

    def test_zip_accepts_one_expected_summary(self):
        value = read_summary_zip(make_evidence_zip())
        self.assertEqual({"runId": "77", "attempt": 2}, value["run"])

    def test_zip_rejects_wrong_name_and_multiple_entries(self):
        for entries in (
            [("other.json", b'{"run":{}}')],
            [("test-summary.json", b'{"run":{}}'), ("extra.json", b'{}')],
        ):
            with self.subTest(entries=len(entries)), self.assertRaises(EvidenceError):
                read_summary_zip(make_evidence_zip(entries=entries))

    def test_zip_rejects_duplicate_json_keys(self):
        payload = b'{"run":{"runId":"77","runId":"78","attempt":2}}'
        with self.assertRaises(EvidenceError):
            read_summary_zip(make_evidence_zip(payload))

    def test_zip_rejects_high_compression_ratio(self):
        payload = b"0" * 4096
        with self.assertRaises(EvidenceError):
            read_summary_zip(make_evidence_zip(payload))

    def test_zip_rejects_path_traversal(self):
        with self.assertRaises(EvidenceError):
            read_summary_zip(make_evidence_zip(entries=[("../test-summary.json", b'{}')]))


    def test_zip_rejects_duplicate_entry_names(self):
        with self.assertRaises(EvidenceError):
            read_summary_zip(make_evidence_zip(entries=[
                ("test-summary.json", b'{"run":{}}'),
                ("test-summary.json", b'{"run":{}}'),
            ]))

    def test_zip_rejects_symlink_entry(self):
        buffer = io.BytesIO()
        info = zipfile.ZipInfo("test-summary.json")
        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr(info, b"target.json")
        with self.assertRaises(EvidenceError):
            read_summary_zip(buffer.getvalue())

    def test_zip_rejects_absolute_entry_path(self):
        with self.assertRaises(EvidenceError):
            read_summary_zip(make_evidence_zip(entries=[("/test-summary.json", b"{}")]))

    def test_zip_rejects_uncompressed_size_over_256_kib(self):
        payload = b"0" * (256 * 1024 + 1)
        with self.assertRaises(EvidenceError):
            read_summary_zip(make_evidence_zip(payload))

    def test_zip_rejects_compressed_entry_over_64_kib(self):
        payload = b"".join(
            hashlib.sha256(index.to_bytes(4, "big")).digest()
            for index in range(2063)
        )
        self.assertGreater(len(payload), 64 * 1024)
        with self.assertRaises(EvidenceError):
            read_summary_zip(make_evidence_zip(payload))


class ActionsEvidenceAPITests(unittest.TestCase):
    def setUp(self):
        self.run_record = {
            "id": 77,
            "run_attempt": 2,
            "workflow_id": 445864732,
            "event": "push",
            "head_branch": "main",
            "conclusion": "success",
            "head_sha": "a" * 40,
            "repository": {"id": 1488549096},
        }
        self.archive = make_evidence_zip()
        self.artifact = {
            "id": 900,
            "name": ARTIFACT_NAME,
            "digest": "sha256:" + hashlib.sha256(self.archive).hexdigest(),
            "expires_at": "2099-12-31T23:59:59Z",
            "expired": False,
            "archive_download_url": "https://api.github.com/repos/beenmemed-design/MO-CHEN-STANDARD/actions/artifacts/900/zip",
        }

    def test_verified_main_push_and_artifact_pass(self):
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": [self.artifact]}
        ]), patch(
            "adapters.github.actions_evidence._download_archive", autospec=True, return_value=self.archive
        ):
            result = verify_main_run(
                "read-token", run_id=77, attempt=2, repository_id=1488549096,
                expected_sha="a" * 40,
            )
        self.assertEqual(RUN_VERIFIED_ARTIFACT_VERIFIED, result["status"])
        self.assertEqual(900, result["artifact_id"])

    def test_old_attempt_artifact_is_rejected(self):
        old_archive = make_evidence_zip(b'{"run":{"runId":"77","attempt":1}}')
        old_artifact = dict(self.artifact, digest="sha256:" + hashlib.sha256(old_archive).hexdigest())
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": [old_artifact]}
        ]), patch(
            "adapters.github.actions_evidence._download_archive", autospec=True, return_value=old_archive
        ), self.assertRaises(EvidenceError):
            verify_main_run(
                "read-token", run_id=77, attempt=2, repository_id=1488549096,
                expected_sha="a" * 40,
            )

    def test_digest_mismatch_is_rejected(self):
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": [self.artifact]}
        ]), patch(
            "adapters.github.actions_evidence._download_archive", autospec=True, return_value=b"not the artifact"
        ), self.assertRaises(EvidenceError):
            verify_main_run(
                "read-token", run_id=77, attempt=2, repository_id=1488549096,
                expected_sha="a" * 40,
            )

    def test_expired_artifact_is_historical_not_verified(self):
        from datetime import datetime, timezone
        expired = dict(
            self.artifact,
            expires_at="2020-01-01T00:00:00Z",
            expired=True,
        )
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": [expired]}
        ]):
            result = verify_main_run(
                "read-token", run_id=77, attempt=2, repository_id=1488549096,
                expected_sha="a" * 40,
                now=datetime(2026, 12, 24, tzinfo=timezone.utc),
            )
        self.assertEqual(RUN_VERIFIED_ARTIFACT_EXPIRED, result["status"])

    def test_fresh_requires_both_local_policy_and_verified_artifact(self):
        self.assertEqual("FRESH", combine_freshness([], RUN_VERIFIED_ARTIFACT_VERIFIED))
        self.assertNotEqual("FRESH", combine_freshness(["local error"], RUN_VERIFIED_ARTIFACT_VERIFIED))
        self.assertNotEqual("FRESH", combine_freshness([], RUN_VERIFIED_ARTIFACT_EXPIRED))
        self.assertNotEqual("FRESH", combine_freshness([], "DOĞRULANAMADI"))



    def _status_values(self, **overrides):
        values = {
            "verified_through_main_sha": "a" * 40,
            "verified_by_run_id": "77",
            "verified_run_attempt": "2",
            "verified_artifact_id": "900",
            "verified_artifact_sha256": hashlib.sha256(self.archive).hexdigest(),
            "verified_artifact_expires_at": "2099-12-31T23:59:59Z",
            "verified_at": "2026-12-24T12:00:00Z",
            "tested_sha": "a" * 40,
            "tested_commit_parents": "[]",
        }
        values.update(overrides)
        return values

    def test_recorded_status_fields_are_reverified_against_exact_api_artifact(self):
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": [self.artifact]}
        ]), patch(
            "adapters.github.actions_evidence._download_archive", autospec=True, return_value=self.archive
        ):
            result = verify_recorded_main_artifact(
                "read-token", self._status_values(), repository_id=1488549096
            )
        self.assertEqual(RUN_VERIFIED_ARTIFACT_VERIFIED, result["status"])
        self.assertEqual("77", result["run_id"])
        self.assertEqual(2, result["attempt"])
        self.assertEqual(900, result["artifact_id"])
        self.assertEqual("a" * 40, result["head_sha"])

    def test_recorded_status_run_sha_must_match_live_actions_run(self):
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record
        ]), self.assertRaises(EvidenceError):
            verify_recorded_main_artifact(
                "read-token",
                self._status_values(verified_through_main_sha="b" * 40, tested_sha="b" * 40),
                repository_id=1488549096,
            )

    def test_recorded_status_attempt_must_match_exact_attempt_endpoint(self):
        wrong_attempt = dict(self.run_record, run_attempt=1)
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, wrong_attempt
        ]), self.assertRaises(EvidenceError):
            verify_recorded_main_artifact(
                "read-token", self._status_values(), repository_id=1488549096
            )

    def test_recorded_status_artifact_id_must_match_api(self):
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": [self.artifact]}
        ]), self.assertRaises(EvidenceError):
            verify_recorded_main_artifact(
                "read-token", self._status_values(verified_artifact_id="901"),
                repository_id=1488549096,
            )

    def test_recorded_status_artifact_digest_must_match_api(self):
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": [self.artifact]}
        ]), self.assertRaises(EvidenceError):
            verify_recorded_main_artifact(
                "read-token",
                self._status_values(verified_artifact_sha256="b" * 64),
                repository_id=1488549096,
            )

    def test_recorded_status_expiry_must_match_api(self):
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": [self.artifact]}
        ]), self.assertRaises(EvidenceError):
            verify_recorded_main_artifact(
                "read-token",
                self._status_values(verified_artifact_expires_at="2099-12-30T23:59:59Z"),
                repository_id=1488549096,
            )

    def test_recorded_expired_artifact_never_becomes_fresh(self):
        from datetime import datetime, timezone
        expired_artifact = dict(
            self.artifact,
            expires_at="2020-01-01T00:00:00Z",
            expired=True,
        )
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": [expired_artifact]}
        ]):
            result = verify_recorded_main_artifact(
                "read-token",
                self._status_values(verified_artifact_expires_at="2020-01-01T00:00:00Z"),
                repository_id=1488549096,
                now=datetime(2026, 12, 24, tzinfo=timezone.utc),
            )
        self.assertEqual(RUN_VERIFIED_ARTIFACT_EXPIRED, result["status"])
        self.assertNotEqual("FRESH", combine_freshness([], result["status"]))

    def test_missing_recorded_artifact_after_expiry_is_historical_expired(self):
        from datetime import datetime, timezone
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": []}
        ]):
            result = verify_recorded_main_artifact(
                "read-token",
                self._status_values(verified_artifact_expires_at="2020-01-01T00:00:00Z"),
                repository_id=1488549096,
                now=datetime(2026, 12, 24, tzinfo=timezone.utc),
            )
        self.assertEqual(RUN_VERIFIED_ARTIFACT_EXPIRED, result["status"])

    def test_missing_recorded_artifact_before_expiry_is_unverifiable(self):
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            self.run_record, self.run_record, {"artifacts": []}
        ]), self.assertRaises(EvidenceError):
            verify_recorded_main_artifact(
                "read-token", self._status_values(), repository_id=1488549096
            )

    def test_latest_run_attempt_does_not_replace_requested_historical_attempt(self):
        latest = dict(self.run_record, run_attempt=3, conclusion="failure")
        with patch("adapters.github.actions_evidence._api_get", side_effect=[
            latest, self.run_record, {"artifacts": [self.artifact]}
        ]), patch(
            "adapters.github.actions_evidence._download_archive", autospec=True, return_value=self.archive
        ):
            result = verify_recorded_main_artifact(
                "read-token", self._status_values(), repository_id=1488549096
            )
        self.assertEqual(RUN_VERIFIED_ARTIFACT_VERIFIED, result["status"])


    def test_archive_download_url_must_be_exact_github_artifact_endpoint(self):
        bad_urls = (
            "https://example.invalid/repos/beenmemed-design/MO-CHEN-STANDARD/actions/artifacts/900/zip",
            "https://api.github.com/repos/another/repo/actions/artifacts/900/zip",
            "https://api.github.com@evil.invalid/repos/beenmemed-design/MO-CHEN-STANDARD/actions/artifacts/900/zip",
            "http://api.github.com/repos/beenmemed-design/MO-CHEN-STANDARD/actions/artifacts/900/zip",
        )
        for url in bad_urls:
            with self.subTest(url=url), self.assertRaises(EvidenceError):
                _download_archive("read-token", url, 900)
