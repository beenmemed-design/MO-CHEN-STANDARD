# MO CHEN STANDARD — DEV Repository Gap Assessment

- Date: 2026-12-18
- Role: DEV / repository assessment
- Base branch: `main`
- Base SHA: `5b3676c5883f626cc30ef2b6061d043bf5fe3320`
- Scope: read-only inventory, evidence mapping, and implementation readiness
- Status: advisory engineering record; **not a formal AUDIT, PATRON approval, or merge authorization**

## 1. Executive summary

The current repository already contains the MVP assurance core, test-summary and audit-report contracts, CI validation, GitHub adapter logic, and role/governance documents. The open PRs contain additional work that must be reconciled rather than recreated.

No new orchestrator, memory service, duplicate schema set, or runtime layer is justified by the current evidence.

The only confirmed technical gap suitable for immediate engineering preparation is F-AUDIT-03: the pinned third-party pip-audit Action installs its own runtime dependency with an unconstrained, non-hash-verified requirements file. The actual fix necessarily changes protected workflow/dependency/test paths. It is therefore **prepared as a scoped proposal only**, not implemented in this branch.

## 2. Repository state verified

### Main

- Main SHA: `5b3676c5883f626cc30ef2b6061d043bf5fe3320`
- Main Quality Gate run: [49371279228](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49371279228) — completed/success.
- Three jobs completed successfully: Python 3.11, Python 3.14.10, and quality-gate.
- The repository's `protect-main` Ruleset (ID `29131508`) is active.
- Required status check: `quality-gate`, sourced from GitHub Actions integration ID `15368`.
- Ruleset currently requires **zero approving reviews**. This does not enforce independent AUDIT or PATRON approval; those remain separate governance steps.

### Open pull requests

| PR | Purpose | Verified HEAD | Status | Latest CI |
|---|---|---|---|---|
| [#4](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/4) | Canonical project memory and Intelligence/Trust target architecture | `d368aadabb79d3608441f60e422a663336ae6e5f` | Open, draft, not mergeable against current base | Run 48994680552 success |
| [#5](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/5) | Minimal cross-platform continuity and documentation | `37e71e99091465d8f4031d4e612783168e7fc937` | Open, draft, mergeable | Run 49537841638 success |
| [#9](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/9) | Trusted Policy Gate / F-06 | `2537b25671c1064f0a5823c739f408e75333871e` | Open, draft, mergeable | Run 50136673541 success |
| [#6](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/6) | Ruff 0.17.7 dependency update | `4c3cb44d10616d2179aa633353acebc31f8fd2a1` | Open, ready for review | CI must be rechecked before acceptance |

PR #3 is closed and merged (2026-12-14). Its merge commit is the current main SHA. Some dated documentation snapshots still describe its earlier open state; those records should be corrected through the existing PR #5 documentation work, not by creating a competing update.

## 3. Feature-to-file crosswalk

### Implemented on main

| Capability | Existing files / evidence | Assessment |
|---|---|---|
| Human-controlled roles and authority | `core/ANAYASA.md`, `core/PLANCI.md`, `core/DEV.md`, `core/AUDITOR.md`, `core/RELEASE-OPERATIONS.md` | Present |
| Repository bootstrap and role index | `AGENTS.md`, `README.md` | Present |
| Test-summary / audit-report machine contracts | `contracts/*summary*`, `contracts/*audit-report*`, fixtures, `tools/validate_contracts.py` | Present |
| Hash-locked validation toolchain | `contracts/requirements.in`, `contracts/requirements.txt` | Present for the repository's own validator/linter toolchain |
| CI evidence and fail-closed enforcement | `.github/workflows/quality-gate.yml`, `tools/create_test_summary.py`, `tools/enforce_ci_gate.py`, `tools/ci_policy.py` | Present |
| GitHub PATRON approval parsing | `adapters/github/patron_approval.py` | Present |
| Repository structure/link verification | `tools/verify_standard.py` | Present |

### Designed or prepared in open PRs

| Capability | Existing PR files | Assessment |
|---|---|---|
| Canonical project memory and SHA-pinned snapshots | PR #4: `PROJECT-MEMORY.md`, ADR-0003 | Designed; not on main |
| Session handoff | PR #4: `templates/SESSION-HANDOFF.md` | Prepared; not on main |
| Intelligence Plane and seven task/agent/memory schemas | PR #4: `architecture/INTELLIGENCE-AND-TRUST-CONTROL-PLANES.md`, `contracts/intelligence/**`, fixtures and tests | Target design/contracts; not a running orchestrator |
| Minimal cross-platform continuity / cold-start guidance | PR #5: README, AGENTS, platform instructions, status/roadmap/changelog, verification changes | Prepared; not on main |
| Trusted Policy Gate | PR #9: workflow, `tools/trusted_policy_gate.py`, tests, ADR-0002 update | Code candidate; live trust binding and post-merge bootstrap not proven |

### Confirmed open gaps

1. **F-06 — HIGH:** PR #9's candidate gate is not yet a trusted, main-anchored enforcement mechanism. The current main Ruleset still requires the existing `quality-gate` source. App installation, Environment secret readiness, first App-originated check, Ruleset source binding and negative unauthorized-PR test remain separate evidence requirements.
2. **F-AUDIT-03 — MEDIUM:** the third-party pip-audit Action installs its own runtime dependencies without a hash lock.
3. **Source provenance:** the original 2.1.1 18-file package, lossless 2.1.2 18-file package and v0.2 ZIP are not present as verified source archives in main. ROADMAP correctly treats these as waiting for source input.
4. **Pilot evidence:** Pilot 1 and Pilot 2 have not been demonstrated in two real consumer repositories and different technology stacks.
5. **MVP decision record:** `decisions/ADR-0001-MVP.md` still says PATRON review is pending. The implementation team must not silently mark that decision approved.
6. **Cold-start test:** Issue #8 explicitly waits for PR #4/#5 decisions and synchronized project records.

## 4. PR #4 / PR #5 overlap

The two PRs change eight identical paths:

- `README.md`
- `AGENTS.md`
- `tools/verify_standard.py`
- `tests/test_verify_standard.py`
- `platforms/chatgpt-projects/INSTRUCTIONS.md`
- `platforms/claude/INSTRUCTIONS.md`
- `platforms/google-ai-studio-build/PROMPTS.md`
- `platforms/google-ai-studio-build/SETUP.md`

PR #4 changes 37 files and PR #5 changes 14 files. The 29 PR #4-only files include project memory, session handoff, target architecture, seven Intelligence schemas and their fixtures/tests. The six PR #5-only files include CHANGELOG, ROADMAP, STATUS, ADR-0002, decisions README and PROJECT-STARTER.

Recommended reconciliation:

- Use PR #5's minimal, truthful MVP/cold-start documentation as the continuity baseline.
- Retain PR #4's `PROJECT-MEMORY.md`, `SESSION-HANDOFF.md` and relevant memory decision material only after compatibility review.
- Do not make the seven Intelligence contracts or orchestrator architecture required MVP inputs before pilots prove a consumer need.
- Merge the eight shared-path changes semantically, not by blindly choosing one whole PR.
- Re-run the repository verifier and the complete CI on the final reconciled HEAD.

No files in PR #4 or #5 were changed by this assessment.

## 5. F-AUDIT-03 — source-level root cause and candidate remediation

### Verified root cause

The main workflow invokes:

`pypa/gh-action-pip-audit@1220774d901786e6f652ae159f7b6bc8fea6d266`

At that exact upstream commit, `action.yml` calls `setup/setup.bash`. That script executes:

```bash
python -m pip install --requirement "${GITHUB_ACTION_PATH}/requirements.txt"
```

The same commit's `requirements.txt` contains:

```text
pip-audit ~= 2.0, >= 2.5.6
```

This setup path does not require hashes. Pinning the GitHub Action commit pins the Action source, but does not hash-lock the packages downloaded by that setup command.

The Action's `require-hashes` input applies to requirements-style files passed to the audit command; it does not change the Action's own bootstrap installation above.

### Preferred remediation proposal

1. Replace the Action's self-install path with a repository-managed, isolated audit virtual environment.
2. Add a separate source manifest and compiled lock for pip-audit plus every transitive runtime dependency, with exact versions and SHA-256 hashes.
3. Install that toolchain using `pip install --require-hashes`; installation must fail on a missing or mismatched hash.
4. Invoke the pinned CLI directly to audit both the repository validation dependency lock and the audit-toolchain lock.
5. Preserve independent outputs for the project dependency audit and audit-toolchain self-audit.
6. Add negative tests for missing hash, incorrect hash, unresolved dependency and toolchain audit failure.
7. Validate clean installation on Python 3.11 and 3.14.10, produce machine-readable evidence, and bind the artifact to the Tested SHA.
8. Remove the third-party Action invocation only in the same reviewed change that installs and executes the replacement successfully.

The complete transitive lock and hashes have **not** been generated in this assessment. No dependency versions or digests should be guessed or copied from an unrelated environment.

### Governance blocker

The implementation necessarily changes protected paths: `.github/workflows/**`, dependency manifests under `contracts/**`, and likely `tests/**` / `tools/**`.

ADR-0002 requires a Base-SHA diff, exact protected file set and digest, PATRON pre-approval, independent AUDIT and a separate PATRON merge decision. This assessment does not constitute that approval. Therefore no implementation files were changed here.

## 6. PR #9 approval and audit freshness

PR #9's latest HEAD is `2537b25671c1064f0a5823c739f408e75333871e`.

The OWNER approval and audit-scope comments currently visible on PR #9 reference earlier HEADs (`5fabd68...`, `357ba0c...`, and `177db40...`). None anchors the current HEAD. The PR has no submitted reviews.

The 168/168 tests and three successful CI jobs are positive CI evidence for the current candidate, but they do not replace the current-HEAD protected-file approval, independent AUDIT or live F-06 checks.

## 7. PR #6 maintenance note

PR #6 changes only `contracts/requirements.in` and `contracts/requirements.txt`, both within the protected `contracts/**` area. It upgrades Ruff from 0.17.6 to 0.17.7.

The repository labels endpoint currently lists no `dependencies` label. PR #6's Dependabot comment says the label referenced by its configuration could not be found. This is repository metadata/configuration housekeeping; it does not justify bypassing the protected dependency review. The update must still receive normal exact-scope review and CI evidence.

## 8. Governance-safe work in this branch

- Added this DEV assessment under `reviews/`, a documentation/review-record path not listed among the protected paths in main's ADR-0002.
- No protected files were modified.
- No PR was merged; no release/deploy/Ruleset/Environment/secret setting was changed.
- No PATRON approval, AUDITOR decision or pilot acceptance is claimed.
- This document is not a formal AUDIT report.

## 9. Next implementation gates

1. Obtain fresh PATRON authorization for the exact PR #9 HEAD and protected file set; run independent re-AUDIT against that exact SHA.
2. Prepare F-AUDIT-03 implementation scope and exact protected file digest; obtain PATRON pre-approval before editing.
3. Reconcile PR #4/#5 shared files on a dedicated branch, preserving the MVP boundary; do not merge either PR as-is.
4. Resolve ADR-0001 with PATRON rather than changing its status by assumption.
5. After PR #4/#5 decisions and record synchronization, run Issue #8 cold-start handoff.
6. Obtain original 2.1.1, 2.1.2 and v0.2 source artifacts; inventory and hash them from actual source inputs.
7. Start Pilot 1 only after F-06 and applicable supply-chain controls are demonstrably satisfied.

## 10. Decision summary

**Engineering assessment:** the main assurance core is real and CI-verified; the larger intelligence runtime remains target architecture, not implementation. F-AUDIT-03 is a proven supply-chain gap. F-06 remains a candidate implementation without completed live trust binding. PR #4/#5 require semantic reconciliation.

**Decision:** proceed with scoped preparation only. Protected implementation, PATRON approvals, formal AUDIT, merge and release remain separate gates.
