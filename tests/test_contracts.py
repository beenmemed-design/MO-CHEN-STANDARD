"""Regression tests for MO CHEN test-summary and audit-report semantics."""
from __future__ import annotations

import copy
import hashlib
import io
import json
import sys
import subprocess
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from validate_contracts import (  # noqa: E402
    load,
    main as validate_contracts_main,
    load_fixture_scope_context,
    semantic_errors,
    trusted_scope_context_from_args,
)


class TestSummarySemantics(unittest.TestCase):
    def setUp(self):
        self.sample = load(ROOT / "contracts/examples/valid/test-summary.success.json")

    def test_valid_success_summary(self):
        self.assertEqual([], semantic_errors("test-summary", self.sample))

    def test_discovered_count_must_match_outcomes(self):
        data = copy.deepcopy(self.sample)
        data["tests"]["discovered"] = 99
        self.assertTrue(semantic_errors("test-summary", data))

    def test_success_cannot_hide_flaky_tests(self):
        data = copy.deepcopy(self.sample)
        data["tests"]["flaky"] = 1
        data["tests"]["discovered"] += 1
        self.assertTrue(semantic_errors("test-summary", data))

    def test_did_not_run_is_subset_of_interrupted(self):
        data = copy.deepcopy(self.sample)
        data["tests"]["didNotRun"] = 1
        self.assertTrue(semantic_errors("test-summary", data))

    def test_success_requires_a_required_check(self):
        data = copy.deepcopy(self.sample)
        data["checks"][0]["required"] = False
        self.assertTrue(semantic_errors("test-summary", data))

    def test_check_url_requires_absolute_https(self):
        data = copy.deepcopy(self.sample)
        data["checks"][0]["url"] = "http://github.com/example/check"
        self.assertTrue(any("HTTPS URL" in error for error in semantic_errors("test-summary", data)))

        data["checks"][0]["url"] = "https://github.com/example/check"
        self.assertEqual([], semantic_errors("test-summary", data))

    def test_check_url_rejects_userinfo_and_invalid_port(self):
        data = copy.deepcopy(self.sample)
        data["checks"][0]["url"] = "https://user:secret@example.com/check"
        self.assertTrue(semantic_errors("test-summary", data))

        data["checks"][0]["url"] = "https://example.com:99999/check"
        self.assertTrue(semantic_errors("test-summary", data))

    def test_failure_outcome_requires_failure_evidence(self):
        data = copy.deepcopy(self.sample)
        data["outcome"] = "failure"
        self.assertTrue(semantic_errors("test-summary", data))

    def test_failure_outcome_with_failed_check_is_valid(self):
        data = copy.deepcopy(self.sample)
        data["outcome"] = "failure"
        data["checks"][0]["status"] = "failure"
        self.assertEqual([], semantic_errors("test-summary", data))

    def test_started_after_completed_is_rejected(self):
        data = copy.deepcopy(self.sample)
        data["run"]["startedAt"] = "2026-12-08T12:00:00Z"
        data["run"]["completedAt"] = "2026-12-08T11:00:00Z"
        self.assertTrue(semantic_errors("test-summary", data))

    def test_duplicate_check_ids_are_rejected(self):
        data = copy.deepcopy(self.sample)
        data["checks"].append(copy.deepcopy(data["checks"][0]))
        self.assertTrue(semantic_errors("test-summary", data))

    def test_unrelated_tested_sha_is_rejected(self):
        data = copy.deepcopy(self.sample)
        data["commits"]["testedCommitParents"] = ["9" * 40, "8" * 40]
        self.assertTrue(semantic_errors("test-summary", data))

    def test_skip_details_must_match_skip_count(self):
        data = copy.deepcopy(self.sample)
        data["tests"]["skipped"] = 1
        self.assertTrue(semantic_errors("test-summary", data))
        data["tests"]["skippedDetails"] = [{"id": "suite.Test.test_x", "reason": "reason"}]
        data["tests"]["discovered"] += 1
        self.assertEqual([], semantic_errors("test-summary", data))


class AuditReportSemantics(unittest.TestCase):
    def setUp(self):
        self.sample = load(ROOT / "contracts/examples/valid/audit-report.pass.json")
        self.scope_context = load_fixture_scope_context("pr")

    def test_independent_pass(self):
        self.assertEqual([], semantic_errors("audit-report", self.sample, self.scope_context))

    def test_nonblocking_failure_is_a_finding_and_can_coexist_with_pass(self):
        data = copy.deepcopy(self.sample)
        data["findings"] = [{
            "id": "F-ADVISORY",
            "severity": "medium",
            "title": "Non-blocking toolchain issue",
            "summary": "A technical weakness remains open.",
            "status": "fail",
            "blocksMerge": False
        }]
        self.assertEqual([], semantic_errors("audit-report", data, self.scope_context))

    def test_nonblocking_finding_does_not_justify_kaldi(self):
        data = copy.deepcopy(self.sample)
        data["decision"] = "KALDI"
        data["findings"] = [{
            "id": "F-ADVISORY",
            "severity": "medium",
            "title": "Non-blocking toolchain issue",
            "summary": "A technical weakness remains open.",
            "status": "fail",
            "blocksMerge": False
        }]
        self.assertTrue(any(
            "KALDI requires" in error
            for error in semantic_errors("audit-report", data, self.scope_context)
        ))

    def test_any_failed_check_prevents_pass(self):
        data = copy.deepcopy(self.sample)
        data["checks"][0]["status"] = "fail"
        self.assertTrue(any(
            "every mandatory check" in error
            for error in semantic_errors("audit-report", data, self.scope_context)
        ))

    def test_failed_check_justifies_kaldi(self):
        data = copy.deepcopy(self.sample)
        data["decision"] = "KALDI"
        data["checks"][0]["status"] = "fail"
        self.assertEqual([], semantic_errors("audit-report", data, self.scope_context))

    def test_report_cannot_downgrade_a_check_with_required_false(self):
        from validate_contracts import validate_path
        path = ROOT / "contracts/examples/invalid/audit-report-self-downgrade.json"
        with self.assertRaises(ValueError):
            validate_path(path, expected_valid=True, trusted_scope_context=self.scope_context)

    def test_omitting_a_mandatory_manifest_criterion_prevents_pass(self):
        data = copy.deepcopy(self.sample)
        data["checks"] = [item for item in data["checks"] if item["id"] != "scope_coverage"]
        errors = semantic_errors("audit-report", data, self.scope_context)
        self.assertTrue(any("omits mandatory check IDs" in error for error in errors))

    def test_adding_an_unapproved_check_id_is_rejected(self):
        data = copy.deepcopy(self.sample)
        data["checks"].append({"id": "reporter-added-criterion", "status": "pass", "evidence": ["Not in trusted manifest."]})
        errors = semantic_errors("audit-report", data, self.scope_context)
        self.assertTrue(any("outside trusted manifest" in error for error in errors))

    def test_report_cannot_choose_its_own_manifest_digest(self):
        data = copy.deepcopy(self.sample)
        data["scopeManifest"]["sha256"] = "0" * 64
        errors = semantic_errors("audit-report", data, self.scope_context)
        self.assertTrue(any("does not match the independently trusted manifest" in error for error in errors))

    def test_audit_report_without_trusted_context_cannot_pass(self):
        errors = semantic_errors("audit-report", self.sample)
        self.assertTrue(any("without an independently supplied trusted scope manifest" in error for error in errors))

    def test_manifest_binding_requires_exact_base_sha(self):
        data = copy.deepcopy(self.sample)
        data["commits"]["baseSha"] = "9" * 40
        errors = semantic_errors("audit-report", data, self.scope_context)
        self.assertTrue(any("manifest Base SHA" in error for error in errors))

    def test_self_audit_cannot_pass(self):
        data = copy.deepcopy(self.sample)
        data["independence"]["auditorContributedToChange"] = True
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))

    def test_all_not_applicable_cannot_pass(self):
        data = copy.deepcopy(self.sample)
        for check in data["checks"]:
            check["status"] = "not_applicable"
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))

    def test_merge_blocking_finding_prevents_pass(self):
        data = copy.deepcopy(self.sample)
        data["findings"] = [{
            "id": "F-001",
            "severity": "high",
            "title": "Example blocker",
            "summary": "A blocking defect exists.",
            "status": "fail",
            "blocksMerge": True
        }]
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))

    def test_target_sha_must_match_exact_pr_head(self):
        data = copy.deepcopy(self.sample)
        data["targetSha"] = "4444444444444444444444444444444444444444"
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))

    def test_tested_sha_requires_exact_merge_parents_when_not_head(self):
        data = copy.deepcopy(self.sample)
        data["commits"]["testedCommitParents"] = ["9" * 40, "8" * 40]
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))

    def test_patron_decision_pending_blocks_pass_but_unknown_is_valid(self):
        data = copy.deepcopy(self.sample)
        data["requiresPatronDecision"] = True
        data["patronDecisionReason"] = "PATRON must approve the documented residual risk."
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))
        data["decision"] = "DOĞRULANAMADI"
        self.assertEqual([], semantic_errors("audit-report", data, self.scope_context))

    def test_finding_line_range_must_be_ordered(self):
        data = copy.deepcopy(self.sample)
        data["findings"] = [{
            "id": "F-002",
            "severity": "low",
            "title": "Range",
            "summary": "Example line range.",
            "status": "fail",
            "lineStart": 20,
            "lineEnd": 10,
            "blocksMerge": False
        }]
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))


    def test_pass_with_empty_top_level_or_check_evidence_is_rejected(self):
        data = copy.deepcopy(self.sample)
        data["evidence"] = []
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))
        data = copy.deepcopy(self.sample)
        data["checks"][0]["evidence"] = []
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))

    def test_critical_finding_must_block_merge(self):
        data = copy.deepcopy(self.sample)
        data["findings"] = [{
            "id": "F-CRIT", "severity": "critical", "title": "Critical issue",
            "summary": "Critical findings cannot be non-blocking.", "status": "fail", "blocksMerge": False
        }]
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))

    def test_release_audit_requires_revision_provenance(self):
        data = copy.deepcopy(self.sample)
        data["scope"] = "release"
        data.pop("pullRequest", None)
        data.pop("commits", None)
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))

    def test_snapshot_audit_requires_head_and_tested_revision(self):
        data = copy.deepcopy(self.sample)
        data["scope"] = "snapshot"
        data.pop("pullRequest", None)
        data["commits"] = {"baseSha": None, "headSha": None, "testedSha": None}
        self.assertTrue(semantic_errors("audit-report", data, self.scope_context))

    def test_invalid_timestamp_is_rejected_by_schema(self):
        from validate_contracts import validate_path
        path = ROOT / "contracts/examples/invalid/audit-report-bad-created-at.json"
        with self.assertRaises(ValueError):
            validate_path(path, expected_valid=True, trusted_scope_context=self.scope_context)


    def test_invalid_run_url_is_rejected(self):
        from validate_contracts import validate_path
        path = ROOT / "contracts/examples/invalid/audit-report-bad-run-url.json"
        with self.assertRaises(ValueError):
            validate_path(path, expected_valid=True, trusted_scope_context=self.scope_context)


class ExternalManifestApprovalTests(unittest.TestCase):
    APPROVAL_URL = (
        "https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/1"
        "#issuecomment-7596864947"
    )
    HEAD_SHA = "1111111111111111111111111111111111111111"
    APPROVAL_BODY = """## PATRON ONAYI — PR #1 Audit Scope Manifest

**Karar:** ONAYLANDI

- Manifest: \x60contracts/audit-scope-manifests/pr-1-bootstrap.json\x60
- SHA-256: \x6082e241aa4300d66e4d00fadef60e86ff6b577d2707ac000c8fba59d9198c68e3\x60
- Repository: \x60beenmemed-design/MO-CHEN-STANDARD\x60
- Pull Request: #1
- Base SHA: \x600bd4dcba7643980f43a287a5a26430a1eaad3c42\x60

**Güncel AUDIT hedef HEAD:**

1111111111111111111111111111111111111111
"""

    def setUp(self):
        self.manifest_path = ROOT / "contracts/audit-scope-manifests/pr-1-bootstrap.json"
        self.raw = self.manifest_path.read_bytes()
        self.digest = hashlib.sha256(self.raw).hexdigest()
        self.manifest = json.loads(self.raw.decode("utf-8"))

    def args_for(self, manifest_path, approval_url=None, digest=None):
        return Namespace(
            trusted_audit_scope_source="patron_approved_external",
            trusted_audit_scope_manifest=str(manifest_path),
            trusted_audit_scope_manifest_sha256=digest or self.digest,
            trusted_audit_scope_approval_reference=approval_url or self.APPROVAL_URL,
            trusted_audit_base_sha=None,
        )

    def github_response(
        self,
        url,
        *,
        author_association="OWNER",
        author="beenmemed-design",
        body=None,
        base_sha="0bd4dcba7643980f43a287a5a26430a1eaad3c42",
        head_sha=HEAD_SHA,
        payload_overrides=None,
    ):
        repo = "beenmemed-design/MO-CHEN-STANDARD"
        if url.endswith(f"/repos/{repo}"):
            payload = {
                "full_name": repo,
                "owner": {"login": "beenmemed-design", "type": "User"},
            }
        elif "/issues/comments/" in url:
            payload = {
                "id": 7596864947,
                "html_url": self.APPROVAL_URL,
                "issue_url": "https://api.github.com/repos/beenmemed-design/MO-CHEN-STANDARD/issues/1",
                "user": {"login": author},
                "author_association": author_association,
                "body": body if body is not None else self.APPROVAL_BODY,
            }
        elif url.endswith(f"/repos/{repo}/pulls/1"):
            payload = {
                "number": 1,
                "state": "open",
                "merged": False,
                "base": {
                    "sha": base_sha,
                    "repo": {"full_name": repo},
                },
                "head": {
                    "sha": head_sha,
                    "repo": {"full_name": repo},
                },
            }
        else:
            raise AssertionError(f"Unexpected GitHub API URL: {url}")
        endpoint = "repo" if url.endswith(f"/repos/{repo}") else ("comment" if "/issues/comments/" in url else "pull")
        payload.update((payload_overrides or {}).get(endpoint, {}))
        return io.BytesIO(json.dumps(payload).encode("utf-8"))

    def run_external(self, args, **response_options):
        def fake_urlopen(request, timeout=15):
            return self.github_response(request.full_url, **response_options)

        report = {
            "scope": "pr",
            "repository": self.manifest["repository"],
            "pullRequest": self.manifest["pullRequest"],
            "targetSha": self.HEAD_SHA,
            "commits": {
                "baseSha": self.manifest["baseSha"],
                "headSha": self.HEAD_SHA,
            },
        }
        with patch("adapters.github.patron_approval.urllib.request.urlopen", side_effect=fake_urlopen):
            return trusted_scope_context_from_args(args, report)

    def test_external_mode_rejects_noncanonical_approved_manifest_paths(self):
        invalid_bullets = [
            "- Manifest: ``",
            "- Manifest: `contracts/audit-scope-manifests/`",
            "- Manifest: `contracts/audit-scope-manifests/not-a-manifest.md`",
            "- Manifest: `contracts/audit-scope-manifests/../pr-1-bootstrap.json`",
            "- Manifest: `contracts//audit-scope-manifests/pr-1-bootstrap.json`",
            "- Manifest: `contracts/audit-scope-manifests//pr-1-bootstrap.json`",
            "- Manifest: `contracts/audit-scope-manifests/nested/pr-1-bootstrap.json`",
            "- Manifest: `contracts/audit-scope-manifests/pr-1-bootstrap.json/`",
            "- Manifest: `contracts/audit-scope-manifests/pr-1.fixture.json`",
            "- Manifest: `contracts\\\\audit-scope-manifests\\\\pr-1-bootstrap.json`",
            "- Manifest: `contracts/audit-scope-manifests/pr-1-bootstrap.JSON`",
        ]
        original_bullet = (
            "- Manifest: `contracts/audit-scope-manifests/pr-1-bootstrap.json`"
        )
        with tempfile.TemporaryDirectory() as directory:
            external_copy = Path(directory) / "approved-manifest.json"
            external_copy.write_bytes(self.raw)
            for invalid_bullet in invalid_bullets:
                with self.subTest(invalid_bullet=invalid_bullet):
                    body = self.APPROVAL_BODY.replace(original_bullet, invalid_bullet)
                    with self.assertRaisesRegex(ValueError, "canonical repository-relative"):
                        self.run_external(self.args_for(external_copy), body=body)

    def test_external_mode_accepts_exact_repository_owner_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            external_copy = Path(directory) / "approved-manifest.json"
            external_copy.write_bytes(self.raw)
            context = self.run_external(self.args_for(external_copy))
        self.assertIs(context["approvalVerified"], True)
        self.assertEqual(self.digest, context["sha256"])
        self.assertEqual("beenmemed-design", context["approvalEvidence"]["author"])

    def test_external_mode_rejects_repository_local_fixture_path(self):
        fixture = ROOT / "contracts/fixtures/audit-scope-manifest.pr.fixture.json"
        with self.assertRaisesRegex(ValueError, "outside the repository checkout"):
            self.run_external(self.args_for(fixture))

    def test_external_mode_rejects_copied_fixture_without_matching_patron_digest(self):
        fixture = ROOT / "contracts/fixtures/audit-scope-manifest.pr.fixture.json"
        with tempfile.TemporaryDirectory() as directory:
            external_copy = Path(directory) / "copied-fixture.json"
            external_copy.write_bytes(fixture.read_bytes())
            fixture_digest = hashlib.sha256(external_copy.read_bytes()).hexdigest()
            args = self.args_for(external_copy, digest=fixture_digest)
            with self.assertRaisesRegex(ValueError, "fixture manifests cannot be used"):
                self.run_external(args)

    def test_external_mode_rejects_comment_not_authored_by_repository_owner(self):
        with tempfile.TemporaryDirectory() as directory:
            external_copy = Path(directory) / "approved-manifest.json"
            external_copy.write_bytes(self.raw)
            with self.assertRaisesRegex(ValueError, "not associated as repository OWNER"):
                self.run_external(
                    self.args_for(external_copy),
                    author_association="CONTRIBUTOR",
                    author="someone-else",
                )

    def test_external_mode_rejects_fake_comment_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            external_copy = Path(directory) / "approved-manifest.json"
            external_copy.write_bytes(self.raw)
            fake_url = (
                "https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/1"
                "#issuecomment-123"
            )
            with self.assertRaises(ValueError):
                self.run_external(self.args_for(external_copy, approval_url=fake_url))

    def test_external_mode_rejects_mismatched_github_pull_base(self):
        with tempfile.TemporaryDirectory() as directory:
            external_copy = Path(directory) / "approved-manifest.json"
            external_copy.write_bytes(self.raw)
            with self.assertRaisesRegex(ValueError, "pull request Base SHA"):
                self.run_external(self.args_for(external_copy), base_sha="9" * 40)


    def test_external_mode_rejects_wrong_owner_login(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            with self.assertRaisesRegex(ValueError, "not authored by the repository owner"):
                self.run_external(self.args_for(path), author="attacker")

    def test_external_mode_rejects_repository_and_comment_identity_mutations(self):
        cases = [
            ({"repo": {"full_name": "attacker/other"}}, "repository identity"),
            ({"repo": {"owner": {"login": "attacker", "type": "User"}}}, "owner identity"),
            ({"comment": {"id": 1}}, "comment identity"),
            ({"comment": {"html_url": "https://github.com/attacker"}}, "comment identity"),
            ({"comment": {"issue_url": "https://api.github.com/elsewhere"}}, "not attached"),
        ]
        for overrides, message in cases:
            with self.subTest(overrides=overrides), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "manifest.json"
                path.write_bytes(self.raw)
                with self.assertRaisesRegex(ValueError, message):
                    self.run_external(self.args_for(path), payload_overrides=overrides)

    def test_external_mode_rejects_pull_identity_and_base_repository_mutations(self):
        cases = [
            ({"number": 2}, "pull request identity"),
            ({"base": {"sha": "0bd4dcba7643980f43a287a5a26430a1eaad3c42", "repo": {"full_name": "attacker/other"}}}, "pull request identity"),
        ]
        for override, message in cases:
            with self.subTest(override=override), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "manifest.json"
                path.write_bytes(self.raw)
                with self.assertRaisesRegex(ValueError, message):
                    self.run_external(self.args_for(path), payload_overrides={"pull": override})

    def test_external_mode_rejects_url_authority_and_path_mutations(self):
        invalid = [
            self.APPROVAL_URL.replace("https://", "http://"),
            self.APPROVAL_URL.replace("github.com", "github.example"),
            self.APPROVAL_URL.replace("https://github.com", "https://user@github.com"),
            self.APPROVAL_URL.replace("https://github.com", "https://user:secret@github.com"),
            self.APPROVAL_URL.replace("github.com", "github.com:443"),
            self.APPROVAL_URL + "?redirect=elsewhere",
            self.APPROVAL_URL.replace("/pull/1#", "/issues/1#"),
            self.APPROVAL_URL.replace("#issuecomment-", "#comment-"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            for url in invalid:
                with self.subTest(url=url), self.assertRaises(ValueError):
                    self.run_external(self.args_for(path, approval_url=url))

    def test_external_mode_rejects_false_quoted_and_duplicate_decisions(self):
        invalid = [
            self.APPROVAL_BODY.replace("**Karar:** ONAYLANDI", "**Karar:** ONAYLANDI DEĞİL"),
            self.APPROVAL_BODY.replace("**Karar:** ONAYLANDI", "> **Karar:** ONAYLANDI"),
            self.APPROVAL_BODY.replace("**Karar:** ONAYLANDI", "```\n**Karar:** ONAYLANDI\n```"),
            self.APPROVAL_BODY.replace("**Karar:** ONAYLANDI", "**Karar:** ONAYLANDI açıklama"),
            self.APPROVAL_BODY.replace("**Karar:** ONAYLANDI", "**Karar:** ONAYLANDI\n**Karar:** REDDEDİLDİ"),
            self.APPROVAL_BODY.replace("**Karar:** ONAYLANDI", "**Karar:** REDDEDİLDİ; alıntı: **Karar:** ONAYLANDI"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            for body in invalid:
                with self.subTest(body=body), self.assertRaisesRegex(ValueError, "explicit PATRON"):
                    self.run_external(self.args_for(path), body=body)

    def test_external_mode_accepts_one_standalone_decision_line(self):
        body = self.APPROVAL_BODY.replace("**Karar:** ONAYLANDI", "**Karar:** ONAYLANDI  ")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            result = self.run_external(self.args_for(path), body=body)
        self.assertIs(result["approvalVerified"], True)



    def test_external_mode_rejects_manifest_identity_and_digest_mismatches(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            wrong_body = self.APPROVAL_BODY.replace(
                "- SHA-256: `" + self.digest + "`",
                "- SHA-256: `" + ("0" * 64) + "`",
            )
            with self.assertRaisesRegex(ValueError, "does not approve"):
                self.run_external(self.args_for(path), body=wrong_body)

        for key, value, message in [
            ("repository", "attacker/other", "report repository"),
            ("pullRequest", 2, "report repository, PR"),
        ]:
            with self.subTest(key=key), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "manifest.json"
                manifest = copy.deepcopy(self.manifest)
                manifest[key] = value
                raw = json.dumps(manifest).encode("utf-8")
                path.write_bytes(raw)
                args = self.args_for(path, digest=hashlib.sha256(raw).hexdigest())
                with self.assertRaisesRegex(ValueError, message):
                    self.run_external(args)

    def test_external_mode_rejects_approval_comment_repository_pr_and_base_sha(self):
        mutations = [
            (self.APPROVAL_BODY.replace("beenmemed-design/MO-CHEN-STANDARD", "attacker/other"), "comment repository"),
            (self.APPROVAL_BODY.replace("Pull Request: #1", "Pull Request: #2"), "comment pull request"),
            (self.APPROVAL_BODY.replace("0bd4dcba7643980f43a287a5a26430a1eaad3c42", "1" * 40), "comment Base SHA"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            for body, message in mutations:
                with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                    self.run_external(self.args_for(path), body=body)



    def test_external_mode_accepts_current_patron_reaudit_comment_format(self):
        base_sha = "5b0a4dcd1e7034605c2990596254dec2b98c20a7"
        body = """## PATRON ONAYI — PR #3 Güncel HEAD Re-AUDIT Ankrajı

**Karar:** BAĞIMSIZ RE-AUDIT KAPSAMI ONAYLANDI

**Depo:** beenmemed-design/MO-CHEN-STANDARD  
**PR:** #1  
**Base SHA:** \x605b0a4dcd1e7034605c2990596254dec2b98c20a7\x60

**Güncel AUDIT hedef HEAD:**

1111111111111111111111111111111111111111

**Onaylı audit manifesti:**
- Dosya: \x60contracts/audit-scope-manifests/pr-3-maintenance.json\x60
- SHA-256: \x601fa79cff7b9e5540c8d0f7824a4d3b7c13b314de180e03f3dd024648d2b715af\x60
"""
        manifest = copy.deepcopy(self.manifest)
        manifest["baseSha"] = base_sha
        raw = json.dumps(manifest).encode("utf-8")
        body = body.replace(
            "1fa79cff7b9e5540c8d0f7824a4d3b7c13b314de180e03f3dd024648d2b715af",
            hashlib.sha256(raw).hexdigest(),
        )
        report = {
            "scope": "pr",
            "repository": manifest["repository"],
            "pullRequest": manifest["pullRequest"],
            "targetSha": self.HEAD_SHA,
            "commits": {"baseSha": base_sha, "headSha": self.HEAD_SHA},
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(raw)
            args = self.args_for(path, digest=hashlib.sha256(raw).hexdigest())

            def fake_urlopen(request, timeout=15):
                return self.github_response(
                    request.full_url,
                    body=body,
                    base_sha=base_sha,
                    head_sha=self.HEAD_SHA,
                )

            with patch("adapters.github.patron_approval.urllib.request.urlopen", side_effect=fake_urlopen):
                context = trusted_scope_context_from_args(args, report)
        self.assertIs(context["approvalVerified"], True)
        self.assertEqual(self.HEAD_SHA, context["approvalEvidence"]["targetHeadSha"])

    def test_external_mode_rejects_lazy_blockquote_continuation_decision(self):
        for quote_prefix in ("> ", "   > "):
            body = self.APPROVAL_BODY.replace(
                "**Karar:** ONAYLANDI",
                quote_prefix + "quoted paragraph\n**Karar:** ONAYLANDI",
            )
            with self.subTest(quote_prefix=quote_prefix), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "manifest.json"
                path.write_bytes(self.raw)
                with self.assertRaisesRegex(ValueError, "explicit PATRON"):
                    self.run_external(self.args_for(path), body=body)

    def test_external_mode_rejects_lazy_blockquote_continuation_head_label(self):
        body = self.APPROVAL_BODY.replace(
            "**Güncel AUDIT hedef HEAD:**",
            "   > quoted paragraph\n**Güncel AUDIT hedef HEAD:**",
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            with self.assertRaisesRegex(ValueError, "exactly one top-level target HEAD SHA"):
                self.run_external(self.args_for(path), body=body)

    def test_external_mode_rejects_stale_head_approval_reuse(self):
        body = self.APPROVAL_BODY.replace(
            self.HEAD_SHA,
            "0000000000000000000000000000000000000000",
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            with self.assertRaisesRegex(ValueError, "target HEAD SHA"):
                self.run_external(self.args_for(path), body=body)

    def test_external_mode_rejects_live_pull_head_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            with self.assertRaisesRegex(ValueError, "pull request HEAD SHA"):
                self.run_external(self.args_for(path), head_sha="2" * 40)

    def test_external_mode_rejects_non_pr_and_null_pr_base_manifest(self):
        manifest = copy.deepcopy(self.manifest)
        manifest.update({"scope": "release", "pullRequest": None, "baseSha": None})
        raw = json.dumps(manifest).encode("utf-8")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(raw)
            args = self.args_for(path, digest=hashlib.sha256(raw).hexdigest())
            with self.assertRaisesRegex(ValueError, "restricted to PR manifests"):
                self.run_external(args)

    def test_external_mode_rejects_duplicate_top_level_fields(self):
        body = self.APPROVAL_BODY + "\n- SHA-256: \x60" + self.digest + "\x60\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            with self.assertRaisesRegex(ValueError, "exactly one top-level SHA-256"):
                self.run_external(self.args_for(path), body=body)

    def test_external_mode_ignores_html_comments_and_code_fences(self):
        invalid_bodies = [
            self.APPROVAL_BODY.replace(
                "**Karar:** ONAYLANDI",
                "<!--\n**Karar:** ONAYLANDI\n-->",
            ),
            self.APPROVAL_BODY.replace(
                "**Karar:** ONAYLANDI",
                " \t**Karar:** ONAYLANDI",
            ),
            self.APPROVAL_BODY.replace(
                "**Karar:** ONAYLANDI",
                "\x60\x60\x60\n**Karar:** ONAYLANDI\n\x60\x60\x60not-a-closing-fence\n",
            ),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            for body in invalid_bodies:
                with self.subTest(body=body), self.assertRaisesRegex(ValueError, "explicit PATRON"):
                    self.run_external(self.args_for(path), body=body)

    def test_external_mode_rejects_fields_existing_only_inside_code_fence(self):
        body = """## PATRON ONAYI
**Karar:** ONAYLANDI
\x60\x60\x60markdown
- Manifest: \x60contracts/audit-scope-manifests/pr-1-bootstrap.json\x60
- SHA-256: \x6082e241aa4300d66e4d00fadef60e86ff6b577d2707ac000c8fba59d9198c68e3\x60
- Repository: \x60beenmemed-design/MO-CHEN-STANDARD\x60
- Pull Request: #1
- Base SHA: \x600bd4dcba7643980f43a287a5a26430a1eaad3c42\x60
- Target HEAD SHA: \x6011111111111111111111111111111111111111\x60
\x60\x60\x60
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(self.raw)
            with self.assertRaisesRegex(ValueError, "exactly one top-level Manifest/Dosya"):
                self.run_external(self.args_for(path), body=body)


    def _assert_indented_fence_fields_are_ignored(self, fence_char):
        fields = """- Manifest: `contracts/audit-scope-manifests/pr-1-bootstrap.json`
- SHA-256: `82e241aa4300d66e4d00fadef60e86ff6b577d2707ac000c8fba59d9198c68e3`
- Repository: `beenmemed-design/MO-CHEN-STANDARD`
- Pull Request: #1
- Base SHA: `0bd4dcba7643980f43a287a5a26430a1eaad3c42`
- Target HEAD SHA: `1111111111111111111111111111111111111111`"""
        for indentation in (1, 2, 3):
            fence = fence_char * 3
            body = (
                "## PATRON ONAYI\\n"
                "**Karar:** ONAYLANDI\\n"
                f"{' ' * indentation}{fence}markdown\\n"
                f"{fields}\\n"
                f"{' ' * indentation}{fence}\\n"
            )
            with self.subTest(fence_char=fence_char, indentation=indentation), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "manifest.json"
                path.write_bytes(self.raw)
                with self.assertRaisesRegex(ValueError, "exactly one top-level Manifest/Dosya"):
                    self.run_external(self.args_for(path), body=body)

    def test_external_mode_ignores_one_to_three_space_indented_backtick_fences(self):
        self._assert_indented_fence_fields_are_ignored("`")

    def test_external_mode_ignores_one_to_three_space_indented_tilde_fences(self):
        self._assert_indented_fence_fields_are_ignored("~")


class BaseShaManifestTrustTests(unittest.TestCase):
    def create_base_repository(self):
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name)
        subprocess.run(["git", "init", "--quiet"], cwd=root, check=True)
        subprocess.run(["git", "config", "user.name", "MO CHEN Tests"], cwd=root, check=True)
        subprocess.run(["git", "config", "user.email", "tests@example.invalid"], cwd=root, check=True)
        manifest_path = root / "contracts/audit-scope-manifests/base-pr.json"
        manifest_path.parent.mkdir(parents=True)
        manifest = {
            "schemaVersion": 1,
            "manifestId": "base-sha-regression-test",
            "repository": "example/project",
            "scope": "pr",
            "pullRequest": 7,
            "baseSha": None,
            "requiredCheckIds": ["scope_coverage", "sha"],
        }
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        subprocess.run(
            ["git", "add", "contracts/audit-scope-manifests/base-pr.json"],
            cwd=root,
            check=True,
        )
        subprocess.run(
            ["git", "commit", "--quiet", "-m", "test: add trusted base manifest"],
            cwd=root,
            check=True,
        )
        base_sha = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            check=True,
            stdout=subprocess.PIPE,
            text=True,
        ).stdout.strip()
        return temporary, root, base_sha

    def args_for(self, location, base_sha, digest=None, approval=None):
        return Namespace(
            trusted_audit_scope_source="base_sha",
            trusted_audit_scope_manifest=location,
            trusted_audit_scope_manifest_sha256=digest,
            trusted_audit_scope_approval_reference=approval,
            trusted_audit_base_sha=base_sha,
        )

    def test_base_sha_mode_loads_manifest_from_exact_trusted_revision(self):
        temporary, root, base_sha = self.create_base_repository()
        self.addCleanup(temporary.cleanup)
        args = self.args_for("contracts/audit-scope-manifests/base-pr.json", base_sha)
        with patch("validate_contracts.ROOT", root):
            context = trusted_scope_context_from_args(args, {"commits": {"baseSha": base_sha}})
        self.assertEqual("base_sha", context["source"])
        self.assertEqual(base_sha, context["trustedBaseSha"])
        self.assertIsNone(context["manifest"]["baseSha"])

    def test_base_sha_mode_rejects_path_traversal_and_noncanonical_paths(self):
        temporary, root, base_sha = self.create_base_repository()
        self.addCleanup(temporary.cleanup)
        report = {"commits": {"baseSha": base_sha}}
        invalid = [
            "../outside.json",
            "/tmp/manifest.json",
            "contracts//audit-scope-manifests/base-pr.json",
            "contracts\\audit-scope-manifests\\base-pr.json",
            "",
        ]
        with patch("validate_contracts.ROOT", root):
            for location in invalid:
                with self.subTest(location=location):
                    args = self.args_for(location, base_sha)
                    with self.assertRaisesRegex(ValueError, "canonical repository-relative POSIX path"):
                        trusted_scope_context_from_args(args, report)

    def test_base_sha_mode_rejects_invalid_and_mismatched_base_sha(self):
        temporary, root, base_sha = self.create_base_repository()
        self.addCleanup(temporary.cleanup)
        with patch("validate_contracts.ROOT", root):
            invalid = self.args_for("contracts/audit-scope-manifests/base-pr.json", "not-a-sha")
            with self.assertRaisesRegex(ValueError, "independently verified"):
                trusted_scope_context_from_args(invalid, {"commits": {"baseSha": base_sha}})
            mismatched = self.args_for("contracts/audit-scope-manifests/base-pr.json", base_sha)
            with self.assertRaisesRegex(ValueError, "does not match report"):
                trusted_scope_context_from_args(mismatched, {"commits": {"baseSha": "0" * 40}})

    def test_base_sha_mode_rejects_external_digest_or_comment_arguments(self):
        temporary, root, base_sha = self.create_base_repository()
        self.addCleanup(temporary.cleanup)
        args = self.args_for(
            "contracts/audit-scope-manifests/base-pr.json",
            base_sha,
            digest="0" * 64,
        )
        with patch("validate_contracts.ROOT", root):
            with self.assertRaisesRegex(ValueError, "does not accept external digest"):
                trusted_scope_context_from_args(args, {"commits": {"baseSha": base_sha}})

    def test_base_sha_mode_cli_rejects_traversal(self):
        temporary, root, base_sha = self.create_base_repository()
        self.addCleanup(temporary.cleanup)
        report_path = root / "audit-report.cli.json"
        report_path.write_text(
            json.dumps({"commits": {"baseSha": base_sha}}),
            encoding="utf-8",
        )
        argv = [
            "validate_contracts.py",
            "--file",
            str(report_path),
            "--trusted-audit-scope-source",
            "base_sha",
            "--trusted-audit-scope-manifest",
            "../outside.json",
            "--trusted-audit-base-sha",
            base_sha,
        ]
        stderr = io.StringIO()
        with (
            patch("validate_contracts.ROOT", root),
            patch("sys.argv", argv),
            patch("validate_contracts.CONTRACTS", ROOT / "contracts"),
            patch(
                "validate_contracts.SCHEMAS",
                {
                    "test-summary": ROOT / "contracts/test-summary.schema.json",
                    "audit-report": ROOT / "contracts/audit-report.schema.json",
                },
            ),
            patch("validate_contracts.AUDIT_SCOPE_SCHEMA", ROOT / "contracts/audit-scope-manifest.schema.json"),
        ):
            from contextlib import redirect_stderr
            with redirect_stderr(stderr):
                result = validate_contracts_main()
        self.assertEqual(1, result)
        self.assertIn("canonical repository-relative POSIX path", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
