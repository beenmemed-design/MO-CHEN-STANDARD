"""Regression tests for fail-closed CI evidence enforcement."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from enforce_ci_gate import validate_ci_evidence  # noqa: E402

BASE = "1" * 40
HEAD = "2" * 40
MERGE = "3" * 40


def sample():
    return {
        "run": {"event": "change_request"},
        "commits": {
            "baseSha": BASE, "headSha": HEAD, "testedSha": MERGE,
            "testedCommitParents": [BASE, HEAD],
        },
        "tests": {
            "discovered": 2, "passed": 2, "failed": 0, "flaky": 0,
            "skipped": 0, "skippedDetails": [], "interrupted": 0,
            "didNotRun": 0, "expectedFailures": 0,
        },
        "checks": [{"id": "unit-tests", "required": True, "status": "success"}],
        "outcome": "success",
    }


def payload():
    return {"pull_request": {
        "base": {"sha": BASE}, "head": {"sha": HEAD}
    }}


class CiGateEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.summary = sample()
        self.policy = {"schemaVersion": 1, "allowedSkips": []}

    def errors(self, summary=None, sha=MERGE, parents=None, policy=None):
        return validate_ci_evidence(
            summary or self.summary, "pull_request", payload(), sha,
            parents if parents is not None else [BASE, HEAD],
            policy or self.policy,
        )

    def test_valid_merge_candidate_passes(self):
        self.assertEqual([], self.errors())

    def test_unrelated_tested_sha_fails(self):
        self.assertTrue(self.errors(sha="4" * 40, parents=[BASE, "4" * 40]))

    def test_forged_parent_list_fails(self):
        self.assertTrue(self.errors(parents=[BASE, "4" * 40]))

    def test_mismatched_summary_head_fails(self):
        data = copy.deepcopy(self.summary)
        data["commits"]["headSha"] = "4" * 40
        self.assertTrue(self.errors(summary=data))

    def test_non_success_summary_fails(self):
        data = copy.deepcopy(self.summary)
        data["outcome"] = "unknown"
        self.assertTrue(self.errors(summary=data))

    def test_unapproved_skip_fails(self):
        data = copy.deepcopy(self.summary)
        data["tests"].update({
            "discovered": 2, "passed": 1, "skipped": 1,
            "skippedDetails": [{"id": "suite.Test.test_x", "reason": "not approved"}],
        })
        self.assertTrue(self.errors(summary=data))

    def test_base_approved_skip_passes(self):
        data = copy.deepcopy(self.summary)
        reason = "Only available on hardware runner."
        test_id = "suite.Test.test_hardware"
        data["tests"].update({
            "discovered": 2, "passed": 1, "skipped": 1,
            "skippedDetails": [{"id": test_id, "reason": reason}],
        })
        policy = {"schemaVersion": 1, "allowedSkips": [{
            "testId": test_id, "reason": reason,
            "approvalRef": "https://github.com/example/project/issues/10",
            "approvedBy": "PATRON", "expiresAt": "2099-12-31",
        }]}
        self.assertEqual([], self.errors(summary=data, policy=policy))


if __name__ == "__main__":
    unittest.main()
