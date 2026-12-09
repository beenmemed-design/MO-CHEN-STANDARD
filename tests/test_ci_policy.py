"""Integration tests for trusted Git ancestry and Base-SHA skip policy loading."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from ci_policy import (  # noqa: E402
    EMPTY_POLICY,
    commit_parents,
    load_base_skip_policy,
    validate_skipped_tests,
    validate_tested_revision,
)

BASE = "1" * 40
HEAD = "2" * 40
MERGE = "3" * 40
OTHER = "4" * 40


def git(repo: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True, check=check
    )
    return result.stdout.strip()


def init_repo(repo: Path) -> None:
    git(repo, "init", "--quiet")
    git(repo, "config", "user.name", "MO CHEN Test")
    git(repo, "config", "user.email", "test@example.invalid")


def commit_file(repo: Path, relative: str, content: str, message: str) -> str:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    git(repo, "add", relative)
    git(repo, "commit", "--quiet", "-m", message)
    return git(repo, "rev-parse", "HEAD")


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

    def test_commit_parents_reads_real_merge_commit_from_git(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "base.txt", "base\n", "base")
            head = commit_file(repo, "head.txt", "head\n", "head")
            tree = git(repo, "rev-parse", f"{head}^{{tree}}")
            merge = git(repo, "commit-tree", tree, "-p", base, "-p", head, "-m", "merge candidate")
            self.assertEqual([base, head], commit_parents(merge, repo))

    def test_commit_parents_reads_real_single_parent_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "base.txt", "base\n", "base")
            head = commit_file(repo, "head.txt", "head\n", "head")
            self.assertEqual([base], commit_parents(head, repo))

    def test_commit_parents_rejects_bad_sha_shape(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                commit_parents("not-a-sha", Path(directory))

    def test_commit_parents_reports_unknown_git_object(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(subprocess.CalledProcessError):
                commit_parents("a" * 40, Path(directory))


class SkipPolicyGitTests(unittest.TestCase):
    def test_policy_is_loaded_from_exact_base_commit_not_working_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base_policy = {"schemaVersion": 1, "allowedSkips": [{
                "testId": "suite.Test.test_platform", "reason": "approved at base",
                "approvalRef": "https://github.com/example/project/issues/1",
                "approvedBy": "PATRON", "expiresAt": "2099-12-31",
            }]}
            base = commit_file(
                repo, "verification/SKIP-POLICY.json",
                json.dumps(base_policy), "base policy",
            )
            pr_policy = {"schemaVersion": 1, "allowedSkips": [{
                "testId": "suite.Test.test_evil", "reason": "self-approved",
                "approvalRef": "https://github.com/example/project/issues/2",
                "approvedBy": "PR author", "expiresAt": "2099-12-31",
            }]}
            commit_file(
                repo, "verification/SKIP-POLICY.json",
                json.dumps(pr_policy), "untrusted PR policy",
            )
            self.assertEqual(base_policy, load_base_skip_policy(base, repo))

    def test_missing_policy_at_base_means_no_skip_exceptions(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "README.md", "base\n", "base")
            self.assertEqual(EMPTY_POLICY, load_base_skip_policy(base, repo))

    def test_unavailable_base_commit_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            with self.assertRaises(ValueError):
                load_base_skip_policy("a" * 40, repo)

    def test_malformed_base_policy_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(
                repo, "verification/SKIP-POLICY.json", "{invalid", "bad policy"
            )
            with self.assertRaises(ValueError):
                load_base_skip_policy(base, repo)

    def test_base_sha_must_be_a_full_git_object_id(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                load_base_skip_policy("refs/heads/main", Path(directory))


class SkipPolicyRulesTests(unittest.TestCase):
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
        self.assertEqual([], validate_skipped_tests([], EMPTY_POLICY))

    def test_base_approved_skip_is_allowed(self):
        from datetime import date
        self.assertEqual([], validate_skipped_tests([self.detail], self.policy, date(2026, 12, 9)))

    def test_unlisted_skip_is_rejected(self):
        detail = {"id": "sample.Test.test_other", "reason": "not approved"}
        self.assertTrue(validate_skipped_tests([detail], self.policy))

    def test_changed_reason_is_rejected(self):
        detail = dict(self.detail, reason="A different reason.")
        self.assertTrue(validate_skipped_tests([detail], self.policy))

    def test_expired_exception_is_rejected(self):
        from datetime import date
        self.assertTrue(validate_skipped_tests([self.detail], self.policy, date(2100, 1, 1)))

    def test_non_https_approval_reference_is_rejected(self):
        policy = json.loads(json.dumps(self.policy))
        policy["allowedSkips"][0]["approvalRef"] = "http://example.invalid/approval"
        self.assertTrue(validate_skipped_tests([self.detail], policy))


if __name__ == "__main__":
    unittest.main()
