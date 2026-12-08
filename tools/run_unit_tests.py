#!/usr/bin/env python3
"""Run the unittest suite and write machine-readable unique-test counts."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "artifacts" / "unit-test-results.json"


def main() -> int:
    loader = unittest.defaultTestLoader
    suite = loader.discover(str(ROOT / "tests"))
    discovered = suite.countTestCases()

    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2)
    result = runner.run(suite)

    skipped = len(result.skipped)
    expected_failures = len(result.expectedFailures)
    failed = (
        len(result.failures)
        + len(result.errors)
        + len(result.unexpectedSuccesses)
        + expected_failures
    )
    interrupted = 0
    did_not_run = max(discovered - result.testsRun, 0)
    if did_not_run:
        interrupted = did_not_run
    passed = max(result.testsRun - failed - skipped, 0)

    report = {
        "discovered": discovered,
        "passed": passed,
        "failed": failed,
        "flaky": 0,
        "skipped": skipped,
        "interrupted": interrupted,
        "didNotRun": did_not_run,
        "retryAttempts": 0,
        "expectedFailures": expected_failures,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Unique tests: {discovered}; passed: {passed}; failed: {failed}; skipped: {skipped}")

    if discovered == 0 or passed == 0:
        print("ERROR: a successful unit-test run requires at least one passed test.", file=sys.stderr)
        return 1
    return 0 if result.wasSuccessful() and did_not_run == 0 and expected_failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
