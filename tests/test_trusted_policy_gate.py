"""Security regression tests for the F-06 trusted policy gate."""
from __future__ import annotations
import base64
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from trusted_policy_gate import (  # noqa: E402
    OWNER_ID, REPO, WORKFLOW_ID, EXTRA, REQUIRED, GateError, GitHub,
    CheckRun, base_patterns, changed_files, digest as file_digest, evaluate, grouped,
    parse_approval, patron_approval, protected, resolve, valid_path,
)

BASE="1"*40
HEAD="2"*40
def pr(number=7, sha=HEAD):
    return {
      "number":number,"state":"open","merged":False,"changed_files":1,
      "base":{"ref":"main","sha":BASE,"repo":{"full_name":REPO}},
      "head":{"ref":"feature/test","sha":sha,"repo":{"full_name":"fork/repo","owner":{"login":"fork"}}},
    }
def approval_body(number, base, head, records):
    tick=chr(96)
    return (
      "**MO CHEN TRUSTED POLICY GATE APPROVAL**\n\n"
      f"- Repository: {tick}{REPO}{tick}\n"
      f"- Pull Request: #{number}\n"
      f"- Base SHA: {tick}{base}{tick}\n"
      f"- Target HEAD SHA: {tick}{head}{tick}\n"
      f"- Protected File Count: {tick}{len(records)}{tick}\n"
      f"- Protected File Set SHA-256: {tick}{file_digest(records)}{tick}\n"
      "- Decision: ONAYLANDI\n"
    )

class WorkflowResolutionTests(unittest.TestCase):
    def setUp(self):
        self.event={
          "workflow_id":WORKFLOW_ID,"event":"pull_request","conclusion":"success","head_sha":HEAD,
          "head_branch":"feature/test",
          "head_repository":{"full_name":"fork/repo","owner":{"login":"fork"}},
          "pull_requests":[],
        }
    def test_fork_pull_requests_empty_resolves_from_live_pr_data(self):
        p=pr()
        api=Mock()
        api.get.return_value={"full_name":REPO,"owner":{"type":"User","id":OWNER_ID}}
        api.pages.return_value=[p]
        items=resolve(api,{"workflow_run":self.event},"workflow_run")
        self.assertEqual(1,len(items))
        self.assertEqual(7,items[0]["pr_number"])
    def test_wrong_workflow_id_is_ignored(self):
        api=Mock()
        api.get.return_value={"full_name":REPO,"owner":{"type":"User","id":OWNER_ID}}
        e={"workflow_run":dict(self.event,workflow_id=123)}
        self.assertEqual([],resolve(api,e,"workflow_run"))
        api.pages.assert_not_called()
    def test_non_success_workflow_run_is_ignored(self):
        api = Mock()
        api.get.return_value = {"full_name": REPO, "owner": {"type": "User", "id": OWNER_ID}}
        event = {"workflow_run": dict(self.event, conclusion="cancelled")}
        self.assertEqual([], resolve(api, event, "workflow_run"))
        api.pages.assert_not_called()

    def test_superseded_head_sha_is_ignored(self):
        api = Mock()
        api.get.return_value = {"full_name": REPO, "owner": {"type": "User", "id": OWNER_ID}}
        api.pages.return_value = [pr(7, sha="3" * 40)]
        self.assertEqual([], resolve(api, {"workflow_run": self.event}, "workflow_run"))

    def test_matching_sha_with_wrong_fork_identity_fails_closed(self):
        api = Mock()
        api.get.return_value = {"full_name": REPO, "owner": {"type": "User", "id": OWNER_ID}}
        changed_pr = pr()
        changed_pr["head"]["repo"] = {
            "full_name": "other/repo",
            "owner": {"login": "other"},
        }
        api.pages.return_value = [changed_pr]
        with self.assertRaises(GateError):
            resolve(api, {"workflow_run": self.event}, "workflow_run")
    def test_duplicate_open_pr_head_is_marked_ambiguous(self):
        items=grouped([pr(7),pr(8)])
        self.assertTrue(items[0]["ambiguous"])
        self.assertEqual(2,items[0]["matching_pr_count"])
    def test_main_push_resolves_all_open_prs(self):
        api=Mock()
        api.get.return_value={"full_name":REPO,"owner":{"type":"User","id":OWNER_ID}}
        api.pages.return_value=[pr(7),pr(8,sha="3"*40)]
        items=resolve(api,{"ref":"refs/heads/main"},"push")
        self.assertEqual({7,8},{x["pr_number"] for x in items})
    def test_non_main_push_has_no_items(self):
        api=Mock()
        api.get.return_value={"full_name":REPO,"owner":{"type":"User","id":OWNER_ID}}
        self.assertEqual([],resolve(api,{"ref":"refs/heads/release"},"push"))
    def test_only_owner_comment_triggers_resolution(self):
        api=Mock()
        api.get.return_value={"full_name":REPO,"owner":{"type":"User","id":OWNER_ID}}
        event={"issue":{"pull_request":{"url":"x"},"state":"open","number":7},
               "comment":{"user":{"id":999},"author_association":"CONTRIBUTOR"}}
        self.assertEqual([],resolve(api,event,"issue_comment"))
        api.pages.assert_not_called()
    def test_owner_comment_reloads_live_pr(self):
        api=Mock()
        api.get.side_effect=[
          {"full_name":REPO,"owner":{"type":"User","id":OWNER_ID}},
          pr(),
        ]
        api.pages.return_value=[pr()]
        event={"issue":{"pull_request":{"url":"x"},"state":"open","number":7},
               "comment":{"user":{"id":OWNER_ID},"author_association":"OWNER"}}
        self.assertEqual(7,resolve(api,event,"issue_comment")[0]["pr_number"])

class PaginationAndPathTests(unittest.TestCase):
    def test_api_follows_link_header(self):
        api=GitHub("token")
        api.request=Mock(side_effect=[
          ([{"x":1}],{"Link":'<https://api.github.com/repos/a/b/pulls?page=2>; rel="next"'}),
          ([{"x":2}],{}),
        ])
        self.assertEqual([{"x":1},{"x":2}],api.pages("/repos/a/b/pulls"))
    def test_api_rejects_untrusted_link(self):
        api=GitHub("token")
        api.request=Mock(return_value=([{"x":1}],{"Link":'<https://evil.example/p>; rel="next"'}))
        with self.assertRaises(GateError):
            api.pages("/repos/a/b/pulls")
    def test_101_files_returned_across_two_pages(self):
        api=GitHub("token")
        api.pages=Mock(return_value=[{"filename":f"file-{i}.txt","status":"modified"} for i in range(101)])
        self.assertEqual(101,len(changed_files(api,7,101)))
    def test_3001_files_fail_closed_before_api(self):
        api=GitHub("token")
        api.pages=Mock()
        with self.assertRaises(GateError):
            changed_files(api,7,3001)
        api.pages.assert_not_called()
    def test_file_count_mismatch_fail_closed(self):
        api=GitHub("token")
        api.pages=Mock(return_value=[{"filename":"a","status":"modified"}])
        with self.assertRaises(GateError):
            changed_files(api,7,2)
    def test_invalid_traversal_path_rejected(self):
        for path in ("../secret","a/../b","/root","a\\b"):
            with self.subTest(path=path),self.assertRaises(GateError):
                valid_path(path)
    def test_rename_from_protected_path_is_detected(self):
        result=protected([{"filename":"docs/new.md","previous_filename":"tools/old.py","status":"renamed"}],("tools/**",))
        self.assertEqual(1,len(result))
    def test_rename_into_protected_path_is_detected(self):
        result=protected([{"filename":"decisions/new.md","previous_filename":"docs/old.md","status":"renamed"} ,],EXTRA)
        self.assertEqual(1,len(result))
    def test_unprotected_files_do_not_require_approval(self):
        self.assertEqual([],protected([{"filename":"README.md","status":"modified"}],("tools/**",)))
    def test_base_adr_parser_handles_human_explained_patterns(self):
        items=sorted(REQUIRED)
        lines=[]
        for item in items:
            if item=="platforms/**":
                item="platforms/** içindeki rol/ajan yönergeleri"
            elif item=="verification/**":
                item="verification/** içindeki zorunlu kalite ve kabul testleri"
            lines.append("- "+item)
        text="## Karar 5-A — Korumalı dosyalar\n"+"\n".join(lines)+"\n"
        api=Mock()
        api.get.return_value={"type":"file","encoding":"base64","content":base64.b64encode(text.encode()).decode()}
        patterns=base_patterns(api,BASE)
        self.assertIn("verification/**",patterns)
        self.assertIn("platforms/**",patterns)
        self.assertIn("decisions/**",patterns)

class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.records=[{"filename":"tools/gate.py","previous_filename":None,"status":"added"}]
        self.body=approval_body(7,BASE,HEAD,self.records)
    def test_exact_approval_fields_parse(self):
        fields=parse_approval(self.body)
        self.assertEqual(REPO,fields["repository"])
        self.assertEqual(7,fields["pr"])
        self.assertEqual(file_digest(self.records),fields["digest"])
    def test_approval_inside_fence_rejected(self):
        t=chr(96)
        with self.assertRaises(GateError):
            parse_approval(t*3+"text\n"+self.body+t*3)
    def test_approval_inside_blockquote_rejected(self):
        quoted="\n".join("> "+x for x in self.body.splitlines())
        with self.assertRaises(GateError):
            parse_approval(quoted)
    def test_duplicate_decision_rejected(self):
        with self.assertRaises(GateError):
            parse_approval(self.body+"- Decision: ONAYLANDI\n")
    def test_file_digest_is_order_independent(self):
        reverse=list(reversed(self.records))
        self.assertEqual(file_digest(self.records),file_digest(reverse))
    def test_owner_approval_passes_when_comment_stable(self):
        c={"id":1,"updated_at":"2026-12-17T00:00:00Z","body":self.body,
           "user":{"id":OWNER_ID},"author_association":"OWNER"}
        api=Mock()
        api.pages.side_effect=[[c],[c]]
        ok,d=patron_approval(api,7,BASE,HEAD,self.records)
        self.assertTrue(ok)
        self.assertEqual(file_digest(self.records),d)
    def test_deleted_approval_during_check_fails_closed(self):
        c={"id":1,"updated_at":"t","body":self.body,"user":{"id":OWNER_ID},"author_association":"OWNER"}
        api=Mock()
        api.pages.side_effect=[[c],[]]
        with self.assertRaises(GateError):
            patron_approval(api,7,BASE,HEAD,self.records)
    def test_non_owner_comment_never_authorizes(self):
        c={"id":1,"updated_at":"t","body":self.body,"user":{"id":999},"author_association":"OWNER"}
        api=Mock()
        api.pages.side_effect=[[c],[c]]
        self.assertFalse(patron_approval(api,7,BASE,HEAD,self.records)[0])

class CheckRunTests(unittest.TestCase):
    def test_existing_check_run_reused_and_updated_with_null_timestamp(self):
        api = Mock()
        api.pages.return_value = [
            {
                "id": 99,
                "name": "trusted-policy-gate",
                "external_id": f"mo-chen-trusted-policy-gate:{REPO}:{HEAD}",
                "app": {"id": 100},
                "started_at": None,
            },
            {
                "id": 41,
                "name": "trusted-policy-gate",
                "external_id": f"mo-chen-trusted-policy-gate:{REPO}:{HEAD}",
                "app": {"id": 100},
                "started_at": "2026-12-16T23:00:00Z",
            },
            {
                "id": 42,
                "name": "trusted-policy-gate",
                "external_id": f"mo-chen-trusted-policy-gate:{REPO}:{HEAD}",
                "app": {"id": 100},
                "started_at": "2026-12-17T00:00:00Z",
            },
            {
                "id": 43,
                "name": "trusted-policy-gate",
                "external_id": f"mo-chen-trusted-policy-gate:{REPO}:{HEAD}",
                "app": {"id": 100},
                "started_at": "2026-12-17T00:00:00Z",
            },
        ]
        api.patch.return_value = {"id": 43, "app": {"id": 100}}
        check = CheckRun(api, 100, HEAD)
        check.start("https://github.com/example/pr/7")
        self.assertEqual(43, check.id)
        api.pages.assert_called_once_with(
            f"/repos/{REPO}/commits/{HEAD}/check-runs?filter=latest&per_page=100",
            collection_key="check_runs",
        )
        start_payload = api.patch.call_args_list[0].args[1]
        self.assertNotIn("head_sha", start_payload)
        self.assertEqual("in_progress", start_payload["status"])
        check.finish("success", "Passed", "Evidence", "https://github.com/example/pr/7")
        self.assertEqual("success", api.patch.call_args.args[1]["conclusion"])

    def test_new_check_run_creation_keeps_head_sha(self):
        api = Mock()
        api.pages.return_value = []
        api.post.return_value = {"id": 44, "app": {"id": 100}}
        check = CheckRun(api, 100, HEAD)
        check.start("https://github.com/example/pr/7")
        self.assertEqual(44, check.id)
        self.assertEqual(HEAD, api.post.call_args.args[1]["head_sha"])
        self.assertEqual("in_progress", api.post.call_args.args[1]["status"])

    def test_new_check_run_created_by_expected_app(self):
        api = Mock()
        api.pages.return_value = []
        api.post.return_value = {"id": 43, "app": {"id": 100}}
        check = CheckRun(api, 100, HEAD)
        check.start("https://github.com/example/pr/7")
        self.assertEqual(43, check.id)

    def test_wrong_check_app_is_rejected(self):
        api = Mock()
        api.pages.return_value = []
        api.post.return_value = {"id": 43, "app": {"id": 999}}
        check = CheckRun(api, 100, HEAD)
        with self.assertRaises(GateError):
            check.start("https://github.com/example/pr/7")


class CheckRunPaginationTests(unittest.TestCase):
    def test_check_run_collection_follows_all_pages_and_checks_total(self):
        api = GitHub("token")
        first_page = [
            {"id": index, "name": "other-check", "app": {"id": 1}}
            for index in range(1, 101)
        ]
        second_page = [{"id": 101, "name": "trusted-policy-gate", "app": {"id": 100}}]
        api.request = Mock(side_effect=[
            (
                {"total_count": 101, "check_runs": first_page},
                {"Link": f'<https://api.github.com/repos/{REPO}/commits/{HEAD}/check-runs?filter=latest&per_page=100&page=2>; rel="next"'},
            ),
            ({"total_count": 101, "check_runs": second_page}, {}),
        ])
        result = api.pages(
            f"/repos/{REPO}/commits/{HEAD}/check-runs?filter=latest&per_page=100",
            collection_key="check_runs",
        )
        self.assertEqual(101, len(result))
        self.assertEqual(101, result[-1]["id"])
        self.assertEqual(2, api.request.call_count)

    def test_check_run_collection_fails_closed_when_a_page_is_missing(self):
        api = GitHub("token")
        api.request = Mock(return_value=({"total_count": 2, "check_runs": [{"id": 1}]}, {}))
        with self.assertRaisesRegex(GateError, "pagination mismatch"):
            api.pages(
                f"/repos/{REPO}/commits/{HEAD}/check-runs?filter=latest&per_page=100",
                collection_key="check_runs",
            )

    def test_check_run_collection_rejects_changed_total_count(self):
        api = GitHub("token")
        api.request = Mock(side_effect=[
            (
                {"total_count": 2, "check_runs": [{"id": 1}]},
                {"Link": f'<https://api.github.com/repos/{REPO}/commits/{HEAD}/check-runs?per_page=1&page=2>; rel="next"'},
            ),
            ({"total_count": 1, "check_runs": [{"id": 2}]}, {}),
        ])
        with self.assertRaisesRegex(GateError, "total_count changed"):
            api.pages(
                f"/repos/{REPO}/commits/{HEAD}/check-runs?per_page=1",
                collection_key="check_runs",
            )


class EvaluationTests(unittest.TestCase):
    def test_check_start_error_is_reported_without_masking(self):
        api = Mock()
        check = Mock()
        check.start.side_effect = RuntimeError("GitHub Check API unavailable")
        with self.assertRaisesRegex(GateError, "GitHub Check API unavailable"):
            evaluate(api, check, 7, HEAD, False, 1)
        check.finish.assert_not_called()

    def test_partial_check_start_failure_is_completed_as_failure(self):
        api = Mock()
        check = Mock()
        check.id = 43
        check.start.side_effect = RuntimeError("Check Run identity mismatch")
        with self.assertRaisesRegex(GateError, "Check Run identity mismatch"):
            evaluate(api, check, 7, HEAD, False, 1)
        self.assertEqual("failure", check.finish.call_args.args[0])

    def test_stale_head_fails_and_check_fails(self):
        api=Mock()
        api.get.side_effect=[
          {"full_name":REPO,"owner":{"type":"User","id":OWNER_ID}},
          {**pr(),"head":{"sha":"3"*40,"ref":"feature/test","repo":{"full_name":"fork/repo","owner":{"login":"fork"}}}},
        ]
        check=Mock()
        with self.assertRaises(GateError):
            evaluate(api,check,7,HEAD,False,1)
        self.assertEqual("failure",check.finish.call_args.args[0])
    def test_ambiguous_head_fails_closed(self):
        api=Mock()
        check=Mock()
        with self.assertRaises(GateError):
            evaluate(api,check,7,HEAD,True,2)
        self.assertEqual("failure",check.finish.call_args.args[0])

if __name__=="__main__":
    unittest.main()

class StatusProtectionTests(unittest.TestCase):
    def test_status_is_a_protected_root_file(self):
        self.assertIn("STATUS.md", REQUIRED)
        result = protected([{"filename": "STATUS.md", "status": "modified"}], ("STATUS.md",))
        self.assertEqual(1, len(result))

    def test_readme_is_not_added_to_status_only_protection(self):
        self.assertNotIn("README.md", REQUIRED)
        self.assertEqual([], protected([{"filename": "README.md", "status": "modified"}], ("STATUS.md",)))

    def test_status_rename_out_of_root_remains_protected(self):
        result = protected([{"filename": "docs/STATUS.md", "previous_filename": "STATUS.md", "status": "renamed"}], ("STATUS.md",))
        self.assertEqual(1, len(result))


class MainEvidenceWorkflowContractTests(unittest.TestCase):
    def test_verify_main_evidence_is_an_isolated_workflow_run_job(self):
        workflow = (ROOT / ".github/workflows/trusted-policy-gate.yml").read_text(encoding="utf-8")
        quality = (ROOT / ".github/workflows/quality-gate.yml").read_text(encoding="utf-8")
        start = workflow.index("  verify-main-evidence:")
        end = workflow.index("\n  resolve:", start)
        job = workflow[start:end]
        self.assertIn("github.event_name == 'workflow_run'", job)
        self.assertIn("github.event.workflow_run.workflow_id == 445864732", job)
        self.assertIn("github.event.workflow_run.event == 'push'", job)
        self.assertIn("github.event.workflow_run.head_branch == 'main'", job)
        self.assertIn("github.event.workflow_run.conclusion == 'success'", job)
        self.assertIn("github.event.workflow_run.repository.id == github.event.repository.id", job)
        self.assertIn("actions: read", job)
        self.assertIn("contents: read", job)
        self.assertIn("ref: main", job)
        self.assertIn("fetch-depth: 0", job)
        self.assertNotIn("pull_request", job)
        self.assertNotIn("actions: read", quality)
        self.assertNotIn("ACTIONS_READ_TOKEN", quality)

    def test_quality_gate_upload_is_exact_single_summary_and_retains_14_days(self):
        quality = (ROOT / ".github/workflows/quality-gate.yml").read_text(encoding="utf-8")
        self.assertIn("path: artifacts/test-summary.json", quality)
        self.assertIn("retention-days: 14", quality)
        self.assertNotIn("path: artifacts/*.json", quality)
