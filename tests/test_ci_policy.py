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
    validate_status_history,
    validate_status_evidence,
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


    def test_status_addition_is_rejected_not_treated_as_modification(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "README.md", "base\n", "base")
            (repo / "STATUS.md").write_text(
                status_record(base, commit_parents(base, repo)), encoding="utf-8"
            )
            git(repo, "add", "STATUS.md")
            git(repo, "commit", "--quiet", "-m", "add status evidence")
            head = git(repo, "rev-parse", "HEAD")
            self.assertTrue(validate_status_history(repo, base, head))

    def test_status_deletion_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "historical\n", "base")
            (repo / "STATUS.md").unlink()
            git(repo, "add", "-u", "STATUS.md")
            git(repo, "commit", "--quiet", "-m", "delete status")
            head = git(repo, "rev-parse", "HEAD")
            self.assertTrue(validate_status_history(repo, base, head))

    def test_status_mode_change_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "historical\n", "base")
            (repo / "STATUS.md").write_text(
                status_record(base, commit_parents(base, repo)), encoding="utf-8"
            )
            git(repo, "add", "STATUS.md")
            git(repo, "update-index", "--chmod=+x", "STATUS.md")
            git(repo, "commit", "--quiet", "-m", "change status mode")
            head = git(repo, "rev-parse", "HEAD")
            self.assertTrue(validate_status_history(repo, base, head))

    def test_status_symlink_type_change_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "historical\n", "base")
            (repo / "status-record.txt").write_text(
                status_record(base, commit_parents(base, repo)), encoding="utf-8"
            )
            (repo / "STATUS.md").unlink()
            (repo / "STATUS.md").symlink_to("status-record.txt")
            git(repo, "add", "-A")
            git(repo, "commit", "--quiet", "-m", "replace status with symlink")
            head = git(repo, "rev-parse", "HEAD")
            self.assertTrue(validate_status_history(repo, base, head))


if __name__ == "__main__":
    unittest.main()


def status_record(tested: str, parents: list[str]) -> str:
    return (
        f"**verified_through_main_sha:** \x60{tested}\x60\n"
        "**verified_by_run_id:** \x601234\x60\n"
        "**verified_run_attempt:** \x602\x60\n"
        "**verified_artifact_id:** \x605678\x60\n"
        f"**verified_artifact_sha256:** \x60{'a' * 64}\x60\n"
        "**verified_artifact_expires_at:** \x602099-12-31T23:59:59Z\x60\n"
        "**verified_at:** \x602026-12-24T12:00:00Z\x60\n"
        f"**tested_sha:** \x60{tested}\x60\n"
        f"**tested_commit_parents:** \x60{json.dumps(parents, separators=(',', ':'))}\x60\n"
    )


class StatusEvidenceHistoryTests(unittest.TestCase):
    def test_one_atomic_root_status_commit_is_valid(self):
        from datetime import datetime, timezone
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only.\n", "verified main")
            evidence = status_record(base, commit_parents(base, repo))
            (repo / "STATUS.md").write_text(evidence, encoding="utf-8")
            git(repo, "add", "STATUS.md")
            git(repo, "commit", "--quiet", "-m", "record verified main evidence")
            head = git(repo, "rev-parse", "HEAD")
            errors = validate_status_history(
                repo, base, head,
                now=datetime(2026, 12, 24, 13, 0, tzinfo=timezone.utc),
            )
            self.assertEqual([], errors)

    def test_status_evidence_must_be_complete(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only.\n", "base")
            partial = "**verified_through_main_sha:** \x60" + base + "\x60\n"
            self.assertTrue(validate_status_evidence(partial, repo))

    def test_expiry_is_classified_by_live_actions_evidence_not_local_parser(self):
        from datetime import datetime, timezone
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only.\n", "base")
            record = status_record(base, commit_parents(base, repo)).replace(
                "2099-12-31T23:59:59Z", "2020-01-01T00:00:00Z"
            )
            self.assertTrue(validate_status_evidence(
                record, repo, now=datetime(2026, 12, 24, 13, 0, tzinfo=timezone.utc)
            ), [])

    def test_status_metadata_commit_cannot_change_other_files(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only.\n", "base")
            (repo / "STATUS.md").write_text(
                status_record(base, commit_parents(base, repo)), encoding="utf-8"
            )
            (repo / "README.md").write_text("also changed\n", encoding="utf-8")
            git(repo, "add", "STATUS.md", "README.md")
            git(repo, "commit", "--quiet", "-m", "mixed metadata and docs")
            head = git(repo, "rev-parse", "HEAD")
            self.assertTrue(validate_status_history(repo, base, head))

    def test_status_metadata_must_be_one_atomic_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only.\n", "base")
            (repo / "STATUS.md").write_text("intermediate edit\n", encoding="utf-8")
            git(repo, "add", "STATUS.md")
            git(repo, "commit", "--quiet", "-m", "partial metadata")
            (repo / "STATUS.md").write_text(
                status_record(base, commit_parents(base, repo)), encoding="utf-8"
            )
            git(repo, "add", "STATUS.md")
            git(repo, "commit", "--quiet", "-m", "complete metadata")
            head = git(repo, "rev-parse", "HEAD")
            self.assertTrue(validate_status_history(repo, base, head))

    def test_status_evidence_rejects_rename_and_wrong_root_path(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only\n", "base")
            (repo / "STATUS.md").rename(repo / "docs-status.md")
            (repo / "STATUS.md").write_text(
                status_record(base, commit_parents(base, repo)), encoding="utf-8"
            )
            git(repo, "add", "-A")
            git(repo, "commit", "--quiet", "-m", "rename status")
            head = git(repo, "rev-parse", "HEAD")
            self.assertTrue(validate_status_history(repo, base, head))

    def test_status_parent_claim_must_match_git_parent_order(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only\n", "base")
            fake_parent = "f" * 40
            record = status_record(base, [fake_parent])
            self.assertTrue(validate_status_evidence(record, repo))


    def test_document_commit_after_status_record_makes_record_stale(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only.\n", "base")
            (repo / "STATUS.md").write_text(status_record(base, commit_parents(base, repo)), encoding="utf-8")
            git(repo, "add", "STATUS.md")
            git(repo, "commit", "--quiet", "-m", "record evidence")
            (repo / "README.md").write_text("editorial update\n", encoding="utf-8")
            git(repo, "add", "README.md")
            git(repo, "commit", "--quiet", "-m", "update public readme")
            head = git(repo, "rev-parse", "HEAD")
            self.assertTrue(validate_status_history(repo, base, head))

    def test_verified_main_sha_must_be_on_first_parent_history(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only.\n", "base")
            other = commit_file(repo, "other.txt", "other\n", "unrelated")
            record = status_record(other, commit_parents(other, repo))
            (repo / "STATUS.md").write_text(record, encoding="utf-8")
            git(repo, "add", "STATUS.md")
            git(repo, "commit", "--quiet", "-m", "record unrelated sha")
            head = git(repo, "rev-parse", "HEAD")
            self.assertTrue(validate_status_history(repo, base, head))

    def test_protected_tool_change_after_status_makes_record_stale(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only.\n", "base")
            (repo / "STATUS.md").write_text(status_record(base, commit_parents(base, repo)), encoding="utf-8")
            git(repo, "add", "STATUS.md")
            git(repo, "commit", "--quiet", "-m", "record evidence")
            (repo / "tools").mkdir()
            (repo / "tools/ci_policy.py").write_text("changed\n", encoding="utf-8")
            git(repo, "add", "tools/ci_policy.py")
            git(repo, "commit", "--quiet", "-m", "change protected tool")
            head = git(repo, "rev-parse", "HEAD")
            self.assertTrue(validate_status_history(repo, base, head))


    def test_verified_at_in_future_is_rejected(self):
        from datetime import datetime, timezone
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            init_repo(repo)
            base = commit_file(repo, "STATUS.md", "Historical snapshot only.\n", "base")
            record = status_record(base, commit_parents(base, repo)).replace(
                "2026-12-24T12:00:00Z", "2099-01-01T00:00:00Z"
            )
            self.assertTrue(validate_status_evidence(
                record, repo, now=datetime(2026, 12, 24, 13, 0, tzinfo=timezone.utc)
            ))
