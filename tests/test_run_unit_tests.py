"""Tests for machine-readable unittest accounting."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from run_unit_tests import summarize_result  # noqa: E402


class RunUnitTestsTests(unittest.TestCase):
    def test_skipped_test_identity_and_reason_are_preserved(self):
        case = SimpleNamespace(id=lambda: "suite.Test.test_platform")
        result = SimpleNamespace(
            skipped=[(case, "platform dependency unavailable")],
            expectedFailures=[], failures=[], errors=[], unexpectedSuccesses=[],
            testsRun=2, wasSuccessful=lambda: True,
        )
        report = summarize_result(result, discovered=2)
        self.assertEqual(1, report["skipped"])
        self.assertEqual(
            [{"id": "suite.Test.test_platform", "reason": "platform dependency unavailable"}],
            report["skippedDetails"],
        )
        self.assertEqual(1, report["passed"])

    def test_did_not_run_is_reported_as_interrupted(self):
        result = SimpleNamespace(
            skipped=[], expectedFailures=[], failures=[], errors=[], unexpectedSuccesses=[],
            testsRun=1, wasSuccessful=lambda: True,
        )
        report = summarize_result(result, discovered=3)
        self.assertEqual(2, report["didNotRun"])
        self.assertEqual(2, report["interrupted"])


if __name__ == "__main__":
    unittest.main()
