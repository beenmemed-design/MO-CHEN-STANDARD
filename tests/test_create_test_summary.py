"""Tests for constructing test summaries from actual event and runner evidence."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import create_test_summary as creator  # noqa: E402
from create_test_summary import build_summary, load_tests as load_unit_test_results  # noqa: E402

BASE = "1" * 40
HEAD = "2" * 40
MERGE = "3" * 40


class CreateTestSummaryTests(unittest.TestCase):
    def setUp(self):
        self.environ = {
            "GITHUB_REPOSITORY": "example/project",
            "GITHUB_WORKFLOW": "Quality",
            "GITHUB_RUN_ID": "123",
            "GITHUB_RUN_ATTEMPT": "1",
            "GITHUB_SHA": MERGE,
            "CI_STARTED_AT": "2026-12-09T10:00:00Z",
        }
        for name in (
            "RUNTIME_SETUP", "PYTHON_COMPATIBILITY", "INSTALL_VALIDATION_TOOLS",
            "SECRET_SCAN", "PYTHON_LINT",
            "STANDARD_STRUCTURE", "CONTRACT_FIXTURES", "PYTHON_COMPILE", "UNIT_TESTS",
            "DEPENDENCY_AUDIT",
        ):
            self.environ[f"CHECK_{name}"] = "success"
        self.tests = {
            "discovered": 1, "passed": 1, "failed": 0, "flaky": 0,
            "skipped": 0, "skippedDetails": [], "interrupted": 0,
            "didNotRun": 0, "retryAttempts": 0, "expectedFailures": 0,
        }

    def test_pull_request_summary_records_exact_revisions_and_parents(self):
        event = {"pull_request": {"base": {"sha": BASE}, "head": {"sha": HEAD}}}
        summary = build_summary(
            "pull_request", event, self.tests, self.environ, [BASE, HEAD],
            "2026-12-09T10:01:00Z",
        )
        self.assertEqual("success", summary["outcome"])
        self.assertEqual(BASE, summary["commits"]["baseSha"])
        self.assertEqual(HEAD, summary["commits"]["headSha"])
        self.assertEqual(MERGE, summary["commits"]["testedSha"])
        self.assertEqual([BASE, HEAD], summary["commits"]["testedCommitParents"])

    def test_push_summary_uses_before_and_after(self):
        summary = build_summary(
            "push", {"before": BASE, "after": HEAD}, self.tests,
            dict(self.environ, GITHUB_SHA=HEAD), [BASE],
        )
        self.assertEqual(BASE, summary["commits"]["baseSha"])
        self.assertEqual(HEAD, summary["commits"]["headSha"])

    def test_merge_group_summary_reads_nested_payload(self):
        payload = {"merge_group": {"base_sha": BASE, "head_sha": HEAD}}
        summary = build_summary("merge_group", payload, self.tests, self.environ, [BASE, HEAD])
        self.assertEqual(BASE, summary["commits"]["baseSha"])
        self.assertEqual(HEAD, summary["commits"]["headSha"])

    def test_workflow_dispatch_does_not_invent_pr_base_or_head(self):
        summary = build_summary("workflow_dispatch", {}, self.tests, self.environ, [BASE])
        self.assertIsNone(summary["commits"]["baseSha"])
        self.assertIsNone(summary["commits"]["headSha"])

    def test_unknown_step_never_becomes_success(self):
        env = dict(self.environ, CHECK_SECRET_SCAN="unknown")
        summary = build_summary(
            "pull_request",
            {"pull_request": {"base": {"sha": BASE}, "head": {"sha": HEAD}}},
            self.tests, env, [BASE, HEAD],
        )
        self.assertEqual("unknown", summary["outcome"])

    def test_load_tests_reads_all_counts_and_skip_details(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unit-test-results.json"
            path.write_text(json.dumps(self.tests), encoding="utf-8")
            self.assertEqual(self.tests, load_unit_test_results(path))

    def test_load_tests_fails_instead_of_fabricating_zero_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.json"
            with self.assertRaises(ValueError):
                load_unit_test_results(path)

    def test_load_tests_rejects_invalid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("{invalid", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_unit_test_results(path)

    def test_load_tests_rejects_skip_detail_count_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unit-test-results.json"
            bad = dict(self.tests, skipped=1)
            path.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_unit_test_results(path)

    def test_main_writes_summary_from_event_and_real_git_parent_reader(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            results = root / "unit-test-results.json"
            event = root / "event.json"
            output = root / "test-summary.json"
            results.write_text(json.dumps(self.tests), encoding="utf-8")
            event.write_text(json.dumps({
                "pull_request": {"base": {"sha": BASE}, "head": {"sha": HEAD}}
            }), encoding="utf-8")
            environ = dict(self.environ, GITHUB_EVENT_PATH=str(event), GITHUB_EVENT_NAME="pull_request")
            with (
                patch.object(creator, "ROOT", root),
                patch.object(creator, "UNIT_RESULTS", results),
                patch.object(creator, "OUTPUT", output),
                patch.object(creator, "commit_parents", return_value=[BASE, HEAD]),
                patch.dict(os.environ, environ, clear=True),
            ):
                self.assertEqual(0, creator.main())
            written = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(HEAD, written["commits"]["headSha"])
            self.assertEqual([BASE, HEAD], written["commits"]["testedCommitParents"])


if __name__ == "__main__":
    unittest.main()
