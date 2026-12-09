"""Tests for Git ancestry and trusted Base-SHA skip exceptions."""
from __future__ import annotations

import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from ci_policy import validate_skipped_tests, validate_tested_revision  # noqa: E402

BASE = "1" * 40
HEAD = "2" * 40
MERGE = "3" * 40
OTHER = "4" * 40


class TestedRevisionTests(unittest.TestCase):
    def test_exact_head_is_valid(self):
        self.assertEqual([], validate_tested_revision(BASE, HEAD, HEAD, [BASE]))

    def test_merge_candidate_with_exact_base_and_head_parents_is_valid(self):
        self.assertEqual([], validate_tested_revision(BASE, HEAD, MERGE, [BASE, HEAD]))

    def test_unrelated_tested_sha_is_rejected(self):
        self.assertTrue(validate_tested_revision(BASE, HEAD, MERGE, [BASE, OTHER]))

    def test_merge_candidate_with_extra_or_duplicate_parent_is_rejected(self):
        self.assertTrue(validate_tested_revision(BASE, HEAD, MERGE, [BASE, HEAD, OTHER]))
        self.assertTrue(validate_tested_revision(BASE, HEAD, MERGE, [BASE, BASE]))


class SkipPolicyTests(unittest.TestCase):
    def setUp(self):
        self.policy = {
            "schemaVersion": 1,
            "allowedSkips": [{
                "testId": "sample.Test.test_platform_only",
                "reason": "The capability is unavailable on this runner.",
                "approvalRef": "https://github.com/example/project/issues/12",
                "approvedBy": "PATRON",
                "expiresAt": "2099-12-31",
            }],
        }
        self.detail = {
            "id": "sample.Test.test_platform_only",
            "reason": "The capability is unavailable on this runner.",
        }

    def test_no_skips_need_no_allowlist_entry(self):
        self.assertEqual([], validate_skipped_tests([], {"schemaVersion": 1, "allowedSkips": []}))

    def test_base_approved_skip_is_allowed(self):
        self.assertEqual([], validate_skipped_tests([self.detail], self.policy, date(2026, 12, 9)))

    def test_unlisted_skip_is_rejected(self):
        detail = {"id": "sample.Test.test_other", "reason": "not approved"}
        self.assertTrue(validate_skipped_tests([detail], self.policy, date(2026, 12, 9)))

    def test_changed_reason_is_rejected(self):
        detail = dict(self.detail, reason="A different reason.")
        self.assertTrue(validate_skipped_tests([detail], self.policy, date(2026, 12, 9)))

    def test_expired_exception_is_rejected(self):
        self.assertTrue(validate_skipped_tests([self.detail], self.policy, date(2100, 1, 1)))


if __name__ == "__main__":
    unittest.main()
