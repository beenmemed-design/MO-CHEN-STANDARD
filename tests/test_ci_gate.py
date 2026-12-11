"""Regression tests for fail-closed CI evidence enforcement."""
from __future__ import annotations

import copy
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import enforce_ci_gate as gate  # noqa: E402

BASE = "1" * 40
HEAD = "2" * 40
MERGE = "3" * 40
CHECK_MAP = gate.SUMMARY_CHECK_STEPS


def actual_tests():
    return {
        "discovered": 2, "passed": 2, "failed": 0, "flaky": 0,
        "skipped": 0, "skippedDetails": [], "interrupted": 0,
        "didNotRun": 0, "retryAttempts": 0, "expectedFailures": 0,
    }


def step_outcomes():
    return {name: "success" for name in CHECK_MAP.values()}


def expected_run():
    return {
        "repository": "example/project", "workflow": "Quality Gate",
        "runId": "123", "attempt": 1,
    }


def sample():
    return {
        "run": {"event": "change_request", **expected_run()},
        "commits": {
            "baseSha": BASE, "headSha": HEAD, "testedSha": MERGE,
            "testedCommitParents": [BASE, HEAD],
        },
        "tests": actual_tests(),
        "checks": [
            {"id": check_id, "required": True, "status": "success"}
            for check_id in CHECK_MAP
        ],
        "outcome": "success",
    }


def pr_payload():
    return {"pull_request": {
        "base": {"sha": BASE}, "head": {"sha": HEAD}
    }}


class CiGateEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.summary = sample()
        self.policy = {"schemaVersion": 1, "allowedSkips": []}
        self.actual = actual_tests()
        self.steps = step_outcomes()
        self.run = expected_run()

    def errors(self, summary=None, event="pull_request", payload=None, sha=MERGE,
               parents=None, policy=None, steps=None, actual=None, run=None):
        return gate.validate_ci_evidence(
            summary or self.summary,
            event,
            pr_payload() if payload is None and event == "pull_request" else (payload or {}),
            sha,
            parents if parents is not None else [BASE, HEAD],
            policy or self.policy,
            steps if steps is not None else self.steps,
            actual if actual is not None else self.actual,
            run if run is not None else self.run,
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

    def test_event_base_sha_mismatch_fails(self):
        data = copy.deepcopy(self.summary)
        data["commits"]["baseSha"] = "4" * 40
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
        actual = copy.deepcopy(data["tests"])
        policy = {"schemaVersion": 1, "allowedSkips": [{
            "testId": test_id, "reason": reason,
            "approvalRef": "https://github.com/example/project/issues/10",
            "approvedBy": "PATRON", "expiresAt": "2099-12-31",
        }]}
        self.assertEqual([], self.errors(summary=data, policy=policy, actual=actual))

    def test_summary_check_set_must_be_exact(self):
        data = copy.deepcopy(self.summary)
        data["checks"].pop()
        self.assertTrue(self.errors(summary=data))

    def test_duplicate_check_id_is_rejected(self):
        data = copy.deepcopy(self.summary)
        data["checks"].append(copy.deepcopy(data["checks"][0]))
        self.assertTrue(self.errors(summary=data))

    def test_summary_check_status_must_match_real_step(self):
        data = copy.deepcopy(self.summary)
        data["checks"][0]["status"] = "failure"
        self.assertTrue(self.errors(summary=data))

    def test_summary_check_must_remain_required(self):
        data = copy.deepcopy(self.summary)
        data["checks"][0]["required"] = False
        self.assertTrue(self.errors(summary=data))

    def test_actual_step_failure_is_rejected(self):
        steps = dict(self.steps, PYTHON_LINT="failure")
        self.assertTrue(self.errors(steps=steps))

    def test_summary_counts_must_match_unit_test_results(self):
        actual = dict(self.actual, passed=1)
        self.assertTrue(self.errors(actual=actual))

    def test_summary_run_id_must_match_actual_environment(self):
        run = dict(self.run, runId="999")
        self.assertTrue(self.errors(run=run))

    def test_push_event_uses_before_and_after_sha(self):
        data = copy.deepcopy(self.summary)
        data["run"]["event"] = "branch_update"
        data["commits"].update({"baseSha": BASE, "headSha": HEAD, "testedSha": HEAD,
                                "testedCommitParents": [BASE]})
        self.assertEqual([], self.errors(
            summary=data, event="push", payload={"before": BASE, "after": HEAD},
            sha=HEAD, parents=[BASE],
        ))

    def test_merge_group_event_reads_nested_payload(self):
        data = copy.deepcopy(self.summary)
        data["run"]["event"] = "merge_queue"
        payload = {"merge_group": {"base_sha": BASE, "head_sha": HEAD}}
        self.assertEqual([], self.errors(summary=data, event="merge_group", payload=payload))

    def test_workflow_dispatch_does_not_invent_pr_revisions(self):
        data = copy.deepcopy(self.summary)
        data["run"]["event"] = "manual"
        data["commits"].update({
            "baseSha": None, "headSha": None, "testedSha": MERGE,
            "testedCommitParents": [BASE, HEAD],
        })
        self.assertEqual([], self.errors(
            summary=data, event="workflow_dispatch", payload={}, sha=MERGE,
            parents=[BASE, HEAD],
        ))

    def test_unknown_event_is_rejected(self):
        self.assertTrue(self.errors(event="schedule", payload={}))

    def test_main_uses_real_event_and_unit_result_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifacts = root / "artifacts"
            artifacts.mkdir()
            summary_path = artifacts / "test-summary.json"
            results_path = artifacts / "unit-test-results.json"
            event_path = root / "event.json"
            summary_path.write_text(json.dumps(self.summary), encoding="utf-8")
            results_path.write_text(json.dumps(self.actual), encoding="utf-8")
            event_path.write_text(json.dumps(pr_payload()), encoding="utf-8")
            environment = {
                "GITHUB_EVENT_PATH": str(event_path),
                "GITHUB_EVENT_NAME": "pull_request",
                "GITHUB_SHA": MERGE,
                "GITHUB_REPOSITORY": "example/project",
                "GITHUB_WORKFLOW": "Quality Gate",
                "GITHUB_RUN_ID": "123",
                "GITHUB_RUN_ATTEMPT": "1",
            }
            for step in gate.REQUIRED_STEPS:
                environment[f"STEP_{step.upper()}"] = "success"
            for check_step in CHECK_MAP.values():
                environment[f"STEP_{check_step}"] = "success"
            output = StringIO()
            with (
                patch.object(gate, "ROOT", root),
                patch.object(gate, "SUMMARY_PATH", summary_path),
                patch.object(gate, "UNIT_RESULTS_PATH", results_path),
                patch.object(gate, "commit_parents", return_value=[BASE, HEAD]),
                patch.object(gate, "load_base_skip_policy", return_value=self.policy),
                patch.dict(os.environ, environment, clear=True),
                redirect_stdout(output),
            ):
                self.assertEqual(0, gate.main())
            self.assertIn("QUALITY GATE PASSED", output.getvalue())

    def test_main_fails_closed_when_test_results_are_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifacts = root / "artifacts"
            artifacts.mkdir()
            summary_path = artifacts / "test-summary.json"
            summary_path.write_text(json.dumps(self.summary), encoding="utf-8")
            event_path = root / "event.json"
            event_path.write_text(json.dumps(pr_payload()), encoding="utf-8")
            environment = {
                "GITHUB_EVENT_PATH": str(event_path), "GITHUB_EVENT_NAME": "pull_request",
                "GITHUB_SHA": MERGE, "GITHUB_REPOSITORY": "example/project",
                "GITHUB_WORKFLOW": "Quality Gate", "GITHUB_RUN_ID": "123",
                "GITHUB_RUN_ATTEMPT": "1",
            }
            for step in gate.REQUIRED_STEPS:
                environment[f"STEP_{step.upper()}"] = "success"
            for check_step in CHECK_MAP.values():
                environment[f"STEP_{check_step}"] = "success"
            output = StringIO()
            with (
                patch.object(gate, "ROOT", root),
                patch.object(gate, "SUMMARY_PATH", summary_path),
                patch.object(gate, "UNIT_RESULTS_PATH", artifacts / "missing.json"),
                patch.object(gate, "commit_parents", return_value=[BASE, HEAD]),
                patch.object(gate, "load_base_skip_policy", return_value=self.policy),
                patch.dict(os.environ, environment, clear=True),
                redirect_stdout(output),
            ):
                self.assertEqual(1, gate.main())
            self.assertIn("QUALITY GATE FAILED", output.getvalue())


if __name__ == "__main__":
    unittest.main()
