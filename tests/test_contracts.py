"""Regression tests for MO CHEN test-summary and audit-report semantics."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from validate_contracts import load, semantic_errors  # noqa: E402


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

    def test_independent_pass(self):
        self.assertEqual([], semantic_errors("audit-report", self.sample))

    def test_non_required_failure_does_not_prevent_pass(self):
        data = copy.deepcopy(self.sample)
        data["checks"][0]["required"] = True
        data["checks"].append({
            "id": "advisory-toolchain",
            "status": "fail",
            "required": False,
            "reason": "This advisory toolchain pinning is not a mandatory PR #1 merge criterion.",
            "evidence": ["The advisory toolchain check was not satisfied."]
        })
        self.assertEqual([], semantic_errors("audit-report", data))

    def test_non_required_check_requires_reason(self):
        data = copy.deepcopy(self.sample)
        data["checks"][0]["required"] = False
        data["checks"][0]["status"] = "fail"
        errors = semantic_errors("audit-report", data)
        self.assertTrue(any("requires a reason" in error for error in errors))

    def test_required_failure_prevents_pass(self):
        data = copy.deepcopy(self.sample)
        data["checks"][0]["status"] = "fail"
        self.assertTrue(any(
            "required check" in error
            for error in semantic_errors("audit-report", data)
        ))

    def test_non_required_failure_does_not_justify_kaldi(self):
        data = copy.deepcopy(self.sample)
        data["decision"] = "KALDI"
        data["checks"][0]["required"] = False
        data["checks"][0]["reason"] = "This check is advisory, not mandatory."
        data["checks"][0]["status"] = "fail"
        self.assertTrue(any(
            "KALDI requires" in error
            for error in semantic_errors("audit-report", data)
        ))

    def test_required_failure_justifies_kaldi(self):
        data = copy.deepcopy(self.sample)
        data["decision"] = "KALDI"
        data["checks"][0]["status"] = "fail"
        self.assertEqual([], semantic_errors("audit-report", data))

    def test_legacy_check_without_required_defaults_to_required(self):
        data = copy.deepcopy(self.sample)
        data["checks"][0].pop("required", None)
        data["checks"][0]["status"] = "fail"
        self.assertTrue(any(
            "required check" in error
            for error in semantic_errors("audit-report", data)
        ))

    def test_self_audit_cannot_pass(self):
        data = copy.deepcopy(self.sample)
        data["independence"]["auditorContributedToChange"] = True
        self.assertTrue(semantic_errors("audit-report", data))

    def test_all_not_applicable_cannot_pass(self):
        data = copy.deepcopy(self.sample)
        for check in data["checks"]:
            check["status"] = "not_applicable"
        self.assertTrue(semantic_errors("audit-report", data))

    def test_merge_blocking_finding_prevents_pass(self):
        data = copy.deepcopy(self.sample)
        data["findings"] = [{
            "id": "F-001",
            "severity": "high",
            "title": "Example blocker",
            "summary": "A blocking defect exists.",
            "blocksMerge": True
        }]
        self.assertTrue(semantic_errors("audit-report", data))

    def test_target_sha_must_match_exact_pr_head(self):
        data = copy.deepcopy(self.sample)
        data["targetSha"] = "4444444444444444444444444444444444444444"
        self.assertTrue(semantic_errors("audit-report", data))

    def test_tested_sha_requires_exact_merge_parents_when_not_head(self):
        data = copy.deepcopy(self.sample)
        data["commits"]["testedCommitParents"] = ["9" * 40, "8" * 40]
        self.assertTrue(semantic_errors("audit-report", data))

    def test_patron_decision_pending_blocks_pass_but_unknown_is_valid(self):
        data = copy.deepcopy(self.sample)
        data["requiresPatronDecision"] = True
        data["patronDecisionReason"] = "PATRON must approve the documented residual risk."
        self.assertTrue(semantic_errors("audit-report", data))
        data["decision"] = "DOĞRULANAMADI"
        self.assertEqual([], semantic_errors("audit-report", data))

    def test_finding_line_range_must_be_ordered(self):
        data = copy.deepcopy(self.sample)
        data["findings"] = [{
            "id": "F-002",
            "severity": "low",
            "title": "Range",
            "summary": "Example line range.",
            "lineStart": 20,
            "lineEnd": 10,
            "blocksMerge": False
        }]
        self.assertTrue(semantic_errors("audit-report", data))


    def test_pass_with_empty_top_level_or_check_evidence_is_rejected(self):
        data = copy.deepcopy(self.sample)
        data["evidence"] = []
        self.assertTrue(semantic_errors("audit-report", data))
        data = copy.deepcopy(self.sample)
        data["checks"][0]["evidence"] = []
        self.assertTrue(semantic_errors("audit-report", data))

    def test_critical_finding_must_block_merge(self):
        data = copy.deepcopy(self.sample)
        data["findings"] = [{
            "id": "F-CRIT", "severity": "critical", "title": "Critical issue",
            "summary": "Critical findings cannot be non-blocking.", "blocksMerge": False
        }]
        self.assertTrue(semantic_errors("audit-report", data))

    def test_release_audit_requires_revision_provenance(self):
        data = copy.deepcopy(self.sample)
        data["scope"] = "release"
        data.pop("pullRequest", None)
        data.pop("commits", None)
        self.assertTrue(semantic_errors("audit-report", data))

    def test_snapshot_audit_requires_head_and_tested_revision(self):
        data = copy.deepcopy(self.sample)
        data["scope"] = "snapshot"
        data.pop("pullRequest", None)
        data["commits"] = {"baseSha": None, "headSha": None, "testedSha": None}
        self.assertTrue(semantic_errors("audit-report", data))

    def test_invalid_timestamp_is_rejected_by_schema(self):
        from validate_contracts import validate_path
        path = ROOT / "contracts/examples/invalid/audit-report-bad-created-at.json"
        with self.assertRaises(ValueError):
            validate_path(path, expected_valid=True)


    def test_invalid_run_url_is_rejected(self):
        from validate_contracts import validate_path
        path = ROOT / "contracts/examples/invalid/audit-report-bad-run-url.json"
        with self.assertRaises(ValueError):
            validate_path(path, expected_valid=True)


if __name__ == "__main__":
    unittest.main()
