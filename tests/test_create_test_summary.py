"""Tests for constructing test summaries from actual event and runner evidence."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from create_test_summary import build_summary  # noqa: E402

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
            "RUNTIME_SETUP", "INSTALL_VALIDATION_TOOLS", "SECRET_SCAN", "PYTHON_LINT",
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

    def test_unknown_step_never_becomes_success(self):
        env = dict(self.environ, CHECK_SECRET_SCAN="unknown")
        summary = build_summary(
            "pull_request",
            {"pull_request": {"base": {"sha": BASE}, "head": {"sha": HEAD}}},
            self.tests, env, [BASE, HEAD],
        )
        self.assertEqual("unknown", summary["outcome"])


if __name__ == "__main__":
    unittest.main()
