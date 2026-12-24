#!/usr/bin/env python3
"""Trusted Base-SHA policy gate; never checkout or execute pull-request code."""
from __future__ import annotations
import argparse
import base64
import hashlib
import json
import os
import re
import sys
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from fnmatch import fnmatchcase
from pathlib import PurePosixPath
from typing import Any

REPO = "beenmemed-design/MO-CHEN-STANDARD"
OWNER_ID = 247589365
WORKFLOW_ID = 445864732
CHECK = "trusted-policy-gate"
ADR = "decisions/ADR-0002-bootstrap-exception-and-protected-paths.md"
PAGE, MAX_FILES, MAX_PAGES = 100, 3000, 100
SHA = re.compile(r"^[0-9a-f]{40}$")
EXTRA = {"decisions/**"}
REQUIRED = {"STATUS.md", "core/**","contracts/**","tools/**","tests/**","pyproject.toml",
 ".github/workflows/**",".github/CODEOWNERS",".github/dependabot.yml",
 ".github/pull_request_template.md","AGENTS.md","adapters/github/**",
 "platforms/**","verification/**"}

class GateError(ValueError):
    pass

class GitHub:
    def __init__(self, token: str):
        if not token:
            raise GateError("GitHub API token unavailable")
        self.token, self.root = token, "https://api.github.com"
    def request(self, method: str, url: str, payload: dict[str, Any] | None = None):
        if not url.startswith(self.root + "/"):
            raise GateError("Untrusted GitHub API URL")
        data = None if payload is None else json.dumps(payload).encode()
        headers = {"Accept":"application/vnd.github+json","Authorization":f"Bearer {self.token}",
          "User-Agent":"mo-chen-trusted-policy-gate","X-GitHub-Api-Version":"2022-11-28"}
        if data is not None:
            headers["Content-Type"]="application/json"
        try:
            with urllib.request.urlopen(urllib.request.Request(url,data=data,headers=headers,method=method),timeout=20) as r:
                raw, h = r.read(), r.headers
        except urllib.error.HTTPError as e:
            detail=e.read(512).decode("utf-8","replace")
            raise GateError(f"GitHub API HTTP {e.code}: {detail[:180]}") from e
        except (OSError,TimeoutError) as e:
            raise GateError(f"GitHub API failed: {e}") from e
        if not raw:
            return {},h
        try:
            return json.loads(raw.decode("utf-8")),h
        except (UnicodeDecodeError,json.JSONDecodeError) as e:
            raise GateError("GitHub API invalid JSON") from e
    def get(self,path):
        return self.request("GET",self.root+path)[0]
    def post(self,path,data):
        return self.request("POST",self.root+path,data)[0]
    def patch(self,path,data):
        return self.request("PATCH",self.root+path,data)[0]
    def pages(self,path, *, collection_key=None):
        url, seen, out = self.root+path, set(), []
        expected_total = None
        for _ in range(MAX_PAGES):
            if url in seen:
                raise GateError("GitHub pagination cycle")
            seen.add(url)
            page,h=self.request("GET",url)
            if collection_key is None:
                if not isinstance(page,list):
                    raise GateError("Malformed GitHub paginated response")
                items = page
            else:
                if not isinstance(page,dict):
                    raise GateError("Malformed GitHub collection response")
                items = page.get(collection_key)
                total = page.get("total_count")
                if not isinstance(total,int) or isinstance(total,bool) or total < 0:
                    raise GateError("GitHub collection total_count missing or malformed")
                if expected_total is None:
                    expected_total = total
                elif total != expected_total:
                    raise GateError("GitHub collection total_count changed during pagination")
                if not isinstance(items,list):
                    raise GateError("GitHub collection items missing or malformed")
            if any(not isinstance(x,dict) for x in items):
                raise GateError("Malformed GitHub paginated response")
            out.extend(items)
            if expected_total is not None and len(out) > expected_total:
                raise GateError("GitHub collection returned more items than total_count")
            nxt=None
            for part in (h.get("Link") or "").split(","):
                m=re.search(r"<([^>]+)>;\s*rel=.{0,2}next",part)
                if m:
                    nxt=m.group(1)
                    break
            if not nxt:
                if expected_total is not None and len(out) != expected_total:
                    raise GateError(
                        f"GitHub collection pagination mismatch: expected {expected_total}, got {len(out)}"
                    )
                return out
            if not nxt.startswith(self.root+"/"):
                raise GateError("Untrusted pagination Link")
            url=nxt
        raise GateError("GitHub pagination limit exceeded")

def valid_sha(x):
    return isinstance(x,str) and bool(SHA.fullmatch(x))
def repo_context():
    if os.environ.get("GITHUB_REPOSITORY","").casefold()!=REPO.casefold():
        raise GateError("Workflow repository mismatch")
def verify_repo(api):
    r=api.get(f"/repos/{REPO}")
    owner=r.get("owner") or {}
    if r.get("full_name","").casefold()!=REPO.casefold() or owner.get("type")!="User" or owner.get("id")!=OWNER_ID:
        raise GateError("Repository or owner identity mismatch")
    return r
def snap(pr):
    b,h=pr.get("base") or {},pr.get("head") or {}
    bs,hs,state,n=b.get("sha"),h.get("sha"),pr.get("state"),pr.get("changed_files")
    if not valid_sha(bs) or not valid_sha(hs):
        raise GateError("PR Base/HEAD SHA malformed")
    if state not in {"open","closed"} or not isinstance(n,int) or isinstance(n,bool) or n<0:
        raise GateError("PR state or changed_files metadata malformed")
    return bs,hs,state,n
def main_pr(pr):
    b=pr.get("base") or {}
    r=b.get("repo") or {}
    return r.get("full_name","").casefold()==REPO.casefold() and b.get("ref")=="main"
def open_prs(api):
    return [p for p in api.pages(f"/repos/{REPO}/pulls?state=open&base=main&per_page=100") if main_pr(p)]
def grouped(prs):
    groups={}
    for p in prs:
        _,sha,_,_=snap(p)
        groups.setdefault(sha,[]).append(p)
    out=[]
    for sha, group in sorted(groups.items()):
        group.sort(key=lambda x:int(x.get("number",0)))
        out.append({"pr_number":group[0]["number"],"head_sha":sha,
          "matching_pr_count":len(group),"ambiguous":len(group)!=1})
    return out
def resolve(api,event,name):
    verify_repo(api)
    if name == "workflow_run":
        run = event.get("workflow_run") or {}
        if run.get("workflow_id") != WORKFLOW_ID or run.get("event") != "pull_request":
            return []
        if run.get("conclusion") != "success":
            return []

        sha = run.get("head_sha")
        branch = run.get("head_branch")
        head_repository = run.get("head_repository") or {}
        owner = (head_repository.get("owner") or {}).get("login")
        full_name = head_repository.get("full_name")
        if not valid_sha(sha) or not branch or not owner or not full_name:
            raise GateError("workflow_run fork identity missing")

        prs = open_prs(api)
        same_sha = [
            pull_request
            for pull_request in prs
            if (pull_request.get("head") or {}).get("sha") == sha
        ]
        if not same_sha:
            # An older successful run may finish after its PR advances or closes.
            return []

        candidates = []
        for pull_request in same_sha:
            head = pull_request.get("head") or {}
            repository = head.get("repo") or {}
            repository_owner = (repository.get("owner") or {}).get("login")
            if (
                head.get("ref") == branch
                and str(repository_owner).casefold() == str(owner).casefold()
                and repository.get("full_name", "").casefold() == str(full_name).casefold()
            ):
                candidates.append(pull_request)

        if not candidates:
            raise GateError("workflow_run SHA matched a live PR but fork identity did not match")
        return grouped(same_sha)
    if name=="issue_comment":
        issue,comment=event.get("issue") or {},event.get("comment") or {}
        user=comment.get("user") or {}
        if not issue.get("pull_request") or issue.get("state")!="open" or user.get("id")!=OWNER_ID or comment.get("author_association")!="OWNER":
            return []
        n=issue.get("number")
        if not isinstance(n,int) or isinstance(n,bool) or n<1:
            raise GateError("Invalid comment PR number")
        p=api.get(f"/repos/{REPO}/pulls/{n}")
        if p.get("number")!=n or p.get("state")!="open" or not main_pr(p):
            return []
        _,sha,_,_=snap(p)
        same=[x for x in open_prs(api) if (x.get("head") or {}).get("sha")==sha]
        if not same:
            raise GateError("Comment PR disappeared during resolution")
        return grouped(same)
    if name=="push" and event.get("ref")=="refs/heads/main":
        return grouped(open_prs(api))
    return []
def write_matrix(items):
    out=os.environ.get("GITHUB_OUTPUT")
    if not out:
        raise GateError("GITHUB_OUTPUT missing")
    for x in items:
        if not isinstance(x.get("pr_number"),int) or not valid_sha(x.get("head_sha")) or not isinstance(x.get("ambiguous"),bool) or not isinstance(x.get("matching_pr_count"),int):
            raise GateError("Malformed PR matrix")
    with open(out,"a",encoding="utf-8") as f:
        f.write("matrix="+json.dumps({"include":items},separators=(",",":"))+"\n")
        f.write("has_prs="+("true" if items else "false")+"\n")
def valid_path(p):
    if not isinstance(p,str) or not p or p.startswith("/") or "\\" in p or any(x in {"",".",".."} for x in p.split("/")) or any(ord(c)<32 for c in p):
        raise GateError("Non-canonical changed-file path")
    return PurePosixPath(p).as_posix()
def changed_files(api,n,count):
    if count>MAX_FILES:
        raise GateError("PR exceeds GitHub's 3000-file API verification cap")
    if count==0:
        return []
    fs=api.pages(f"/repos/{REPO}/pulls/{n}/files?per_page=100")
    if len(fs)!=count or len(fs)>MAX_FILES:
        raise GateError(f"File pagination mismatch: expected {count}, got {len(fs)}")
    for x in fs:
        valid_path(x.get("filename"))
        if x.get("previous_filename") is not None:
            valid_path(x["previous_filename"])
        if not isinstance(x.get("status"),str):
            raise GateError("Changed-file status missing")
    return fs
def base_patterns(api,base):
    if not valid_sha(base):
        raise GateError("Trusted Base SHA invalid")
    p=urllib.parse.quote(ADR,safe="/")
    d=api.get(f"/repos/{REPO}/contents/{p}?ref={base}")
    if d.get("type")!="file" or d.get("encoding")!="base64":
        raise GateError("ADR-0002 unavailable at Base SHA")
    try:
        text=base64.b64decode(d["content"]).decode("utf-8")
    except Exception as e:
        raise GateError("ADR-0002 cannot be decoded") from e
    marker="## Karar 5-A — Korumalı dosyalar"
    if marker not in text:
        raise GateError("ADR-0002 canonical 5-A section missing")
    section=text.split(marker,1)[1].split("\n## ",1)[0]
    patterns=set()
    for line in section.splitlines():
        if not line.startswith("- "):
            continue
        x=line[2:].strip()
        if x=="platforms/** içindeki rol/ajan yönergeleri":
            patterns.add("platforms/**")
        elif x=="verification/** içindeki zorunlu kalite ve kabul testleri":
            patterns.add("verification/**")
        elif re.fullmatch(r"[A-Za-z0-9_./*-]+",x,flags=re.ASCII):
            patterns.add(x)
        else:
            raise GateError(f"Unsupported ADR protected path declaration: {x}")
    if not REQUIRED.issubset(patterns):
        raise GateError("ADR-0002 Base-SHA path list incomplete")
    return tuple(sorted(patterns|EXTRA))
def protected(files,patterns):
    out=[]
    for x in files:
        new=valid_path(x["filename"])
        old=valid_path(x["previous_filename"]) if x.get("previous_filename") is not None else None
        if any(fnmatchcase(pth,pat) for pth in (new,old) if pth for pat in patterns):
            out.append({"filename":new,"previous_filename":old,"status":x["status"]})
    return sorted(out,key=lambda x:(x["previous_filename"] or "",x["filename"],x["status"]))
def digest(records):
    raw=json.dumps(records,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(raw.encode()).hexdigest()
def visible_lines(body):
    out=[]
    html=False
    fence=None
    quote=False
    tick=chr(96)
    opener=re.compile(r" {0,3}("+re.escape(tick)+r"{3,}|~{3,})")
    closer=re.compile(r" {0,3}("+re.escape(tick)+r"{3,}|~{3,})\s*")
    for raw in body.splitlines():
        chars=[]
        i=0
        while i<len(raw):
            if not html and raw.startswith("<!--",i):
                html=True
                i+=4
                continue
            if html and raw.startswith("-->",i):
                html=False
                i+=3
                continue
            if not html:
                chars.append(raw[i])
            i+=1
        line="".join(chars).rstrip()
        if html:
            continue
        if fence:
            m=closer.fullmatch(line)
            if m and m.group(1)[0]==fence[0] and len(m.group(1))>=fence[1]:
                fence=None
            continue
        if not line.strip():
            quote=False
            out.append("")
            continue
        if quote:
            continue
        if re.match(r"^ {0,3}>",line):
            quote=True
            continue
        m=opener.match(line)
        if m:
            fence=(m.group(1)[0],len(m.group(1)))
            continue
        out.append(line)
    return out
def field(lines,pattern,label):
    vals=[m.group(1) for line in lines if (m:=re.fullmatch(pattern,line))]
    if len(vals)!=1:
        raise GateError(f"PATRON approval must contain exactly one {label}")
    return vals[0]
def parse_approval(body):
    lines=visible_lines(body)
    tick=chr(96)
    if lines.count("**MO CHEN TRUSTED POLICY GATE APPROVAL**")!=1:
        raise GateError("PATRON approval header missing/duplicated")
    return {
      "repository":field(lines,r"- Repository: "+tick+r"([^"+tick+r"]+)"+tick,"repository"),
      "pr":int(field(lines,r"- Pull Request: #([1-9][0-9]*)","PR")),
      "base":field(lines,r"- Base SHA: "+tick+r"([0-9a-f]{40})"+tick,"Base SHA"),
      "head":field(lines,r"- Target HEAD SHA: "+tick+r"([0-9a-f]{40})"+tick,"HEAD SHA"),
      "count":int(field(lines,r"- Protected File Count: "+tick+r"([0-9]+)"+tick,"protected file count")),
      "digest":field(lines,r"- Protected File Set SHA-256: "+tick+r"([0-9a-f]{64})"+tick,"file digest"),
      "decision":field(lines,r"- Decision: (ONAYLANDI)","decision")}
def comment_signature(comments):
    xs=[]
    for c in comments:
        u=c.get("user") or {}
        if u.get("id")==OWNER_ID and c.get("author_association")=="OWNER":
            body=c.get("body")
            body=body if isinstance(body,str) else ""
            xs.append((c.get("id"),c.get("updated_at"),hashlib.sha256(body.encode()).hexdigest()))
    return hashlib.sha256(json.dumps(sorted(xs),separators=(",",":")).encode()).hexdigest()
def patron_approval(api,n,base,head,records):
    path=f"/repos/{REPO}/issues/{n}/comments?per_page=100"
    comments=api.pages(path)
    before=comment_signature(comments)
    expected={"repository":REPO,"pr":n,"base":base,"head":head,"count":len(records),"digest":digest(records),"decision":"ONAYLANDI"}
    approved=False
    for c in comments:
        u=c.get("user") or {}
        body=c.get("body")
        if u.get("id")!=OWNER_ID or c.get("author_association")!="OWNER" or not isinstance(body,str):
            continue
        try:
            approved=parse_approval(body)==expected
        except GateError:
            approved=False
        if approved:
            break
    after=comment_signature(api.pages(path))
    if before!=after:
        raise GateError("PATRON comments changed during evaluation")
    return approved,expected["digest"]
def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
class CheckRun:
    def __init__(self,api,app_id,sha):
        self.api,self.app_id,self.sha,self.id=api,app_id,sha,None
        self.external=f"mo-chen-trusted-policy-gate:{REPO}:{sha}"
    def start(self,url):
        check_runs = self.api.pages(
            f"/repos/{REPO}/commits/{self.sha}/check-runs?filter=latest&per_page={PAGE}",
            collection_key="check_runs",
        )
        matches = [
            x for x in check_runs
            if x.get("name") == CHECK
            and x.get("external_id") == self.external
            and (x.get("app") or {}).get("id") == self.app_id
        ]
        payload={"name":CHECK,"head_sha":self.sha,"external_id":self.external,"status":"in_progress","started_at":now(),"details_url":url,
         "output":{"title":"Trusted policy evaluation in progress","summary":"Checking live PR, Base SHA, changed files and PATRON approval."}}
        if matches:
            self.id = max(
                matches,
                key=lambda x: (
                    str(x.get("started_at") or ""),
                    int(x.get("id", 0)),
                ),
            ).get("id")
            update_payload = {
                key: value for key, value in payload.items() if key != "head_sha"
            }
            result = self.api.patch(
                f"/repos/{REPO}/check-runs/{self.id}", update_payload
            )
        else:
            result=self.api.post(f"/repos/{REPO}/check-runs",payload)
            self.id=result.get("id")
        if not isinstance(self.id,int) or (result.get("app") or {}).get("id")!=self.app_id:
            raise GateError("Check Run App identity mismatch")
    def finish(self,conclusion,title,summary,url):
        if not isinstance(self.id,int) or conclusion not in {"success","failure"}:
            raise GateError("Invalid Check Run completion")
        self.api.patch(f"/repos/{REPO}/check-runs/{self.id}",{"status":"completed","conclusion":conclusion,"completed_at":now(),"details_url":url,
         "output":{"title":title[:255],"summary":summary[:60000]}})
def evaluate(read_api, checks, pr_number, expected_head, ambiguous, matching_count):
    url = f"https://github.com/{REPO}/pull/{pr_number}"
    started = False
    try:
        # Keep startup inside the failure boundary. If a partially-created Check Run
        # already has an ID, try to complete it as failure as well.
        checks.start(url)
        started = True

        if ambiguous or matching_count != 1:
            raise GateError("One HEAD SHA maps to multiple open PRs; approval scope ambiguous")

        verify_repo(read_api)
        pull_request = read_api.get(f"/repos/{REPO}/pulls/{pr_number}")
        if (
            pull_request.get("number") != pr_number
            or pull_request.get("state") != "open"
            or pull_request.get("merged")
            or not main_pr(pull_request)
        ):
            raise GateError("PR not open or canonical main base")

        base, head, state, changed_count = snap(pull_request)
        if head != expected_head:
            raise GateError("Resolved HEAD SHA is stale")

        files = changed_files(read_api, pr_number, changed_count)
        patterns = base_patterns(read_api, base)
        records = protected(files, patterns)
        if records:
            approved, file_set_digest = patron_approval(read_api, pr_number, base, head, records)
            if not approved:
                raise GateError(
                    "Protected files need exact PATRON pre-approval: "
                    f"Base={base}; HEAD={head}; count={len(records)}; "
                    f"SHA256={file_set_digest}"
                )

        for _ in range(2):
            live_pr = read_api.get(f"/repos/{REPO}/pulls/{pr_number}")
            if snap(live_pr) != (base, head, state, changed_count) or live_pr.get("state") != "open":
                raise GateError("PR snapshot changed during policy evaluation")
            if records and not patron_approval(read_api, pr_number, base, head, records)[0]:
                raise GateError("PATRON approval deleted, edited, missing or stale")

        summary = (
            f"Base SHA: {base}\n"
            f"HEAD SHA: {head}\n"
            f"Changed files examined: {changed_count}\n"
            f"Protected files: {len(records)}\n"
            f"Protected File Set SHA-256: {digest(records)}"
        )
        checks.finish("success", "Trusted policy gate passed", summary, url)
    except Exception as error:
        check_id = getattr(checks, "id", None)
        if started or isinstance(check_id, int):
            try:
                checks.finish(
                    "failure",
                    "Trusted policy verification failed",
                    str(error),
                    url,
                )
            except Exception as finish_error:
                print(
                    f"Check Run failure update failed: {finish_error}",
                    file=sys.stderr,
                )
        raise GateError(str(error)) from error


def event_payload():
    path,name=os.environ.get("GITHUB_EVENT_PATH"),os.environ.get("GITHUB_EVENT_NAME")
    if not path or not name:
        raise GateError("GitHub event missing")
    try:
        with open(path,encoding="utf-8") as f:
            payload=json.load(f)
    except (OSError,json.JSONDecodeError) as e:
        raise GateError(f"GitHub event unreadable: {e}") from e
    if not isinstance(payload,dict):
        raise GateError("GitHub event must be an object")
    return name,payload
def verify_main_evidence():
    """Verify the triggering main run and the exact artifact recorded in STATUS."""
    name, payload = event_payload()
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)
    from pathlib import Path
    from adapters.github.actions_evidence import (
        RUN_VERIFIED_ARTIFACT_VERIFIED,
        combine_freshness,
        require_main_push_event,
        verify_main_run_context,
        verify_recorded_main_artifact,
    )
    from ci_policy import parse_status_evidence, validate_status_history

    token = os.environ.get("ACTIONS_READ_TOKEN", "")
    event = require_main_push_event(name, payload)
    trigger = verify_main_run_context(
        token,
        run_id=event["run_id"],
        attempt=event["attempt"],
        repository_id=event["repository_id"],
        expected_sha=event["head_sha"],
    )
    try:
        status_result = subprocess.run(
            ["git", "show", f"{event['head_sha']}:STATUS.md"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise GateError(f"STATUS.md unavailable at verified main SHA: {exc}") from exc

    try:
        status_values = parse_status_evidence(status_result.stdout)
    except ValueError as exc:
        raise GateError(f"STATUS evidence is absent, partial or malformed: {exc}") from exc

    local_errors = validate_status_history(
        Path(repo_root),
        status_values["verified_through_main_sha"],
        event["head_sha"],
    )
    if local_errors:
        raise GateError("local ci_policy validation failed: " + "; ".join(local_errors))

    recorded_artifact = verify_recorded_main_artifact(
        token,
        status_values,
        repository_id=event["repository_id"],
    )
    freshness = combine_freshness(local_errors, recorded_artifact["status"])
    print(f"Trigger run: {trigger['run_id']} attempt {trigger['attempt']}")
    print(f"Trigger main SHA: {trigger['head_sha']}")
    print(
        "Recorded evidence: "
        f"run {recorded_artifact['run_id']} attempt {recorded_artifact['attempt']}; "
        f"artifact {recorded_artifact['artifact_id']}"
    )
    print(f"Recorded main SHA: {recorded_artifact['head_sha']}")
    print(f"Artifact state: {recorded_artifact['status']}")
    print(f"Freshness: {freshness}")
    if freshness != "FRESH" or recorded_artifact["status"] != RUN_VERIFIED_ARTIFACT_VERIFIED:
        raise GateError("STATUS evidence is not FRESH; main-push artifact verification failed")
    return 0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    s=p.add_subparsers(dest="cmd",required=True)
    s.add_parser("resolve")
    s.add_parser("verify-main-evidence")
    e=s.add_parser("evaluate")
    e.add_argument("--pr-number",type=int,required=True)
    e.add_argument("--expected-head-sha",required=True)
    a=p.parse_args()
    try:
        repo_context()
        if a.cmd == "verify-main-evidence":
            return verify_main_evidence()
        read=GitHub(os.environ.get("GH_READ_TOKEN") or os.environ.get("GITHUB_TOKEN") or "")
        if a.cmd=="resolve":
            name,event=event_payload()
            items=resolve(read,event,name)
            write_matrix(items)
            print(f"Resolved {len(items)} item(s)")
            return 0
        if not valid_sha(a.expected_head_sha):
            raise GateError("Expected HEAD SHA invalid")
        app=os.environ.get("TRUSTED_GATE_APP_ID","")
        if not app.isdigit() or int(app)<1:
            raise GateError("TRUSTED_GATE_APP_ID missing")
        check=GitHub(os.environ.get("GH_CHECK_TOKEN",""))
        evaluate(read,CheckRun(check,int(app),a.expected_head_sha),a.pr_number,a.expected_head_sha,
          os.environ.get("AMBIGUOUS_HEAD_SHA","false").lower()=="true",int(os.environ.get("MATCHING_PR_COUNT","1")))
        return 0
    except (GateError,ValueError) as err:
        print(f"trusted-policy-gate: {err}",file=sys.stderr)
        return 1
if __name__=="__main__":
    raise SystemExit(main())
