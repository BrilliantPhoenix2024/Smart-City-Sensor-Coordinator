<!-- Sanitized public derivative; original retained privately; see evidence/public/redaction_manifest.json. -->
# Phase 00 — Authorized Corrective Actions C00-01 and C00-02

<!-- Publication revision 2026-12-28: this is a classified public derivative of
the dated corrective report. Original bytes are privately preserved. The user
subsequently accepted both corrections and granted conditional approval; the
historical status/outcomes below retain their original dated meaning. -->

Current publication handling follows `docs/verification/evidence_publication_policy.md`.
Exact private path bindings remain private; the public absence/create target
relationship is symbolic and unchanged. See the privacy-remediation report for
the authorized prospective revision and publication gate.

## A. Authorization, findings, baseline and status

**Date:** 2026-12-27, Asia/Tehran; command/query timestamps are recorded in UTC.  
**Authority:** User message `PHASE 00 — AUTHORIZED CORRECTIVE ACTIONS`, recorded
in `docs/progress/phase_00_corrections_authorization.md`.  
**Process state:** REVIEW PENDING. No final/conditional approval has been granted.  
**Recommendation:** READY FOR CONDITIONAL APPROVAL, subject to explicit user review
and the outstanding hosted-CI limitation. This is not a waiver or an approval.

Approved baseline: `ba5c296396b0acf82217fe6dfc6d599972d87469`, branch `main`.
It was reconfirmed before corrective work and in post-correction scope checks.
The index was empty. Existing candidate bytes matched the original 109-entry
manifest before edits. No unexpected baseline discrepancy was found.

The pre-approval audit recommended CORRECTIONS REQUIRED for two assurance issues:

| Finding | Root cause | Authorized corrective action |
|---|---|---|
| F-01: Historical workflow query labeled push-specific although event was omitted | An assumed connector default was reported as an explicitly supplied filter | C00-01: preserve originals, date an erratum, identify affected references, execute a new explicit push query and update the index/report |
| F-02: Pristine venv creation not independently evidenced by destination absence | Original setup logs captured successful venv commands/installations but not their nonexistence precondition | C00-02: create a third UUID-named venv only after recording its absence, then evidence isolation, hash-enforced sequential installation and full Phase 00 checks |

The original two environments, their historical records, and the independent
audit remain history. Neither finding was resolved by inventing retrospective
request parameters or absence evidence.

## B. Corrective work and preserved history

### C00-01 — Historical evidence attribution

The dated erratum is `docs/verification/phase_00_ci_query_erratum.md`. It identifies
the affected fields in `evidence/phase00/baseline.json`, the old report's section E
and the old EV00-BASE interpretation. It explains three distinct cases:

- An actually unfiltered API query applies no event restriction at the API boundary.
- Omitting `event` at a connector does not prove an unfiltered API request; a
  connector may add a default. The original request's defensible description is
  **event not explicitly specified**, not explicitly push-filtered.
- A new request with `event: "push"` is explicitly push-filtered and is separate
  evidence; it does not change the original call.

The new read-only request was made using
`mcp__codex_apps__github_fetch_commit_workflow_runs` with exactly:

```json
{
  "repo_full_name": "BrilliantPhoenix2024/Smart-City-Sensor-Coordinator",
  "commit_sha": "ba5c296396b0acf82217fe6dfc6d599972d87469",
  "event": "push"
}
```

Start/completion timestamps, complete tool response and error indicator are in
`evidence/phase00/corrections/push_query.json`. Start was
`2026-12-27 00:50:39 UTC`. The connector returned `workflow_runs: []` without an
error. This API operation has no shell exit code. The empty result is **not
successful hosted CI**, does not execute the uncommitted candidate and does not
exhaust all trigger types. The wrapper returns at most 100 matching runs.

Original baseline/raw command records are unchanged. Before updating working
documentation, byte-identical copies of the old report/index/environment/tracker/
ADR and audit artifacts were preserved under
`evidence/phase00/corrections/history/`. `archive_receipt.json` lists all 60
source/copy pairs and SHA-256 values. Captured audit code/Markdown have `.py.txt`
and `.md.txt` names so snapshot examples are raw evidence, not active code/links;
their contents were not changed. The new report/index clearly mark older inventory
and CI labels as historical and point to the erratum/current corrective evidence.

### C00-02 — Third independently evidenced fresh environment

Exact new environment path:

```text
<REPOSITORY_ROOT>\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403
```

`scripts/verify_fresh_environment.py` generated a UUID4 name and recorded a plan.
A separate logged command verified `os.path.lexists(target) == False`, printing
the exact path, OS, Python and timestamp before creation. Its observed output
included `target_exists: false`, `target_absent: true` at
`2026-12-27T00:52:22.284990+00:00`; exit 0. Only after that command completed did
the logged `python -m venv TARGET` create the environment. No existing directory
was cleared/reused and neither prior venv was copied or reinstalled.

The environment uses Windows-10-10.0.19045-SP0, CPython 3.13.16, AMD64. The actual
interpreter is inside the new path, `sys.prefix` equals that path,
`sys.prefix != sys.base_prefix`, and `include-system-site-packages = false`.
The timestamped isolation command exited 0 with `isolation_verified: true`.

Every required wheel (10 distributions) was hashed and compared against both the
unchanged hash lock and preserved official-source metadata receipt. All 10 match.
Tool installation enforced `--require-hashes --only-binary=:all:` using the existing
local wheelhouse. It completed before the scaffold install began, avoiding the
historical overlapping-pip warning. Both installs exited 0 with no recorded
stderr. No dependency versions, lock files, project metadata or global Python
packages were changed. The runner stops on a failed step without changing locks.

Locked versions remain pip 26.3.1, pytest 9.2.0, Ruff 0.17.8, setuptools 84.2.1,
wheel 0.48.0, colorama 0.4.6, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0 and
Pygments 2.21.0. Project version remains scaffold 0.0.0 with no runtime dependencies.

These are multiple environments on **the same Windows/Python host**. Fresh creation
and installation are now directly evidenced for this new run, not retroactively
for the original runs. No cross-platform or independent-machine claim is made.

## C. Files changed, created and intentionally unchanged

Modified preexisting candidate files, all with preserved pre-correction copies:

| File | Reason |
|---|---|
| reports/phases/phase_00_report.md | Dated correction revision, corrected historical interpretation, fresh evidence, current acceptance/limitations |
| docs/verification/evidence_index.md | Historical/current distinction, erratum, query, archives, third-environment and regression evidence |
| docs/environment.md | Qualify original creation evidence; document the guarded fresh-environment workflow |
| docs/decisions/ADR-0002-python-tooling.md | Dated verification qualification only; original tooling/version decision unchanged |
| docs/progress/phase_status.md | Record limited corrective authorization/results; keep REVIEW PENDING and hosted gate |

New corrective files:

| File/group | Reason |
|---|---|
| docs/progress/phase_00_corrections_authorization.md | Faithful limited authorization and stopping condition |
| docs/verification/phase_00_ci_query_erratum.md | Explicit dated C00-01 correction, affected references and query distinctions |
| scripts/verify_fresh_environment.py | Guarded, evidence-producing infrastructure runner; no application logic |
| reports/phases/phase_00_corrective_actions.md | This report |
| evidence/phase00/corrections/baseline.json | Corrective starting baseline/index/remote observation |
| evidence/phase00/corrections/history/** | Original report/document/audit snapshots and archive receipts; historical bytes preserved |
| evidence/phase00/corrections/push_query.json | New exact explicitly filtered request, timestamps and complete response |
| evidence/phase00/corrections/fresh-environment/**; fresh_environment_run.json | Plan, absence, creation, identity, wheel hashes, sequential installs and test/quality evidence |
| evidence/phase00/corrections/regression/**; regression_run.json | Post-correction regression, static CI, reliable Git check, source/requirements/scope validation and final documentation checks |
| evidence/phase00/corrections/command_transcript.md | Full corrective commands, outputs and exit codes |
| evidence/phase00/corrections/final_git.json; file_manifest.json | Current Git inventory and actual byte checksums, without replacing historical manifests |

No files were deleted. No source under `src/`, original test, research proposal,
RQ/scope text, roadmap, risk register, formal-decision catalogue, governing source,
dependency input/lock, pyproject or CI workflow changed. Original historical raw
evidence outside the new `corrections/` subtree remains unchanged. This was
verified against the original manifest and the archived audit inventory.

## D. Before-and-after acceptance matrix

The **Before** column is the independent pre-approval audit, not a retroactive
rewrite of the first implementation report. Exact criterion wording is preserved.
PASS is scoped technical verification, not user approval. No criterion is weakened.

| ID | Exact acceptance requirement | Before | After | Actual evidence / qualification |
|---|---|---|---|---|
| AC00-01 | Original brief and six mandatory deliverables accurately preserved. | PASS | PASS | Research proposal and governing bytes unchanged; all six DEL entries preserved; working baseline is user-confirmed, not authenticated university text |
| AC00-02 | RQs, scope/exclusions, roadmap and risk register present; unresolved decisions labeled. | PASS | PASS | RQs/scope/roadmap/risks/decision catalogue unchanged; DEC-01–14 OPEN and DEC-15 PROPOSED |
| AC00-03 | Reproducible clean environment setup documented and successfully exercised. | PARTIAL | PASS on recorded Windows/Python host | Unique target absence command, creation, isolation, ten wheel checks, sequential hash-enforced installs and full passing suite; no cross-platform inference |
| AC00-04 | Smoke tests and Ruff pass; dependency consistency verified; CI configuration valid and hosted run status honestly recorded. | PARTIAL | PARTIAL | Local/static checks pass; new explicit push query is empty, not CI success; actual hosted candidate execution NOT VERIFIED |
| AC00-05 | Evidence/logging/approval process established; no application coordinator logic written. | PARTIAL | PASS | Dated erratum and preserved originals/audit; exact new query, independently evidenced third setup, updated index/report and docstring-only source |
| AC00-06 | Repository baseline, identity and visibility recorded when verifiable; no unauthorized remote changes. | PASS | PASS | HEAD/main/index/remote reconfirmed; no Git mutation or visibility action; remote provenance remains point-in-time |

AC00-03 passes because the new creation/installation evidence satisfies the actual
criterion; the historical absence-evidence gap was not erased. AC00-05 passes
because attribution is transparently corrected and the evidence/approval process
and absence of application logic remain verified. AC00-04 remains PARTIAL until
successful hosted CI is independently verified. No waiver has been granted.

## E. Exact commands, actual results and evidence

Every shell command JSON retains its actual argument array (including expanded
absolute paths and inline inspection code), cwd, UTC start time, monotonic duration,
stdout, stderr and real exit code. The complete corrective transcript is
`evidence/phase00/corrections/command_transcript.md`. The API request/response is
recorded separately because it has no shell exit status.

Fresh-environment orchestration actually executed:

```powershell
python scripts/record_command.py --output evidence/phase00/corrections/fresh_environment_run.json -- python scripts/verify_fresh_environment.py --output evidence/phase00/corrections/fresh-environment
```

| Actual operation | Evidence relative to evidence/phase00/corrections/ | Result |
|---|---|---|
| Base Python inline command: OS/Python/exact target and absence precondition | fresh-environment/01-target-absent.json | exit 0; target absent before creation |
| Base Python `-m venv` with full UUID target | fresh-environment/02-create-venv.json | exit 0; only new target created |
| New interpreter `-I -c` identity/config/prefix checks | fresh-environment/03-interpreter-isolation.json | exit 0; isolation_verified=true |
| `python scripts/verify_fresh_environment.py --wheel-check` (full executed path in record) | fresh-environment/04-wheel-hashes.json | exit 0; 10/10 source-receipt and lock hash matches |
| New interpreter `-m pip install --no-index --find-links .cache/lock-wheels --only-binary=:all: --require-hashes -r requirements-dev.lock` | fresh-environment/05-install-locked-tools.json | exit 0; all exact locked tools installed |
| New interpreter `-m pip install --no-index --no-build-isolation --no-deps .` | fresh-environment/06-install-project.json | exit 0; scaffold installed; empty stderr |
| New interpreter `scripts/verify_phase00.py --output .../fresh-environment/checks` | fresh-environment/07-phase00-suite.json and checks/ | exit 0; all six checks returned 0 |
| New interpreter `scripts/verify_phase00.py --output .../regression/checks` after document corrections | regression_run.json and regression/checks/ | exit 0; all six checks returned 0 |
| `.cache/tools/actionlint.exe -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | regression/ci_static.json | exit 0; empty stdout/stderr |
| `git -c core.fsmonitor=false --git-dir=.git --work-tree=. --no-optional-locks diff --check` | regression/git_whitespace_reliable.json | exit 0; empty stdout/stderr |
| Logged inline Python scope/history/requirements/ignore/secret-shape checks | regression/scope_verification.json | exit 0; all assertions passed; 60 archive copies verified |
| Final documentation/path validation after report completion | regression/final_documentation_check.json | exit 0; 210 reviewable files inspected, zero text/local-path errors |

Fresh-environment full suite: **1 collected, 1 passed, 0 failed, 0 skipped, 0
errors**, `1 passed in 1.25s`. Post-documentation regression: **1 collected,
1 passed, 0 failed, 0 skipped, 0 errors**, `1 passed in 0.29s`. There is one
distinct smoke test, not two different tests or scientific experiment samples.

Ruff lint stdout: `All checks passed!`; exit 0 in both full runs. Format stdout
was `33 files already formatted` initially and `34 files already formatted` in
the regression run; both exit 0. Pip consistency stdout:
`No broken requirements found.`; exit 0 in both runs. Repository text/local-link
checks reported zero errors. Their inspected file counts reflect the growing
evidence set, not inflated test counts. Exact output is retained.

The preexisting verifier's Git whitespace invocation emitted a host fsmonitor
diagnostic despite exit 0. It is not hidden or silently called clean: the separate
command-scoped-disabled Git check above is the reliable final whitespace result.
No persistent Git configuration was changed. No dependency defect or failed test
was found; dependency versions and lock bytes stayed unchanged.

Static CI validation is not hosted execution. Optional shellcheck/pyflakes were
disabled as in the original validation; no claim is made that they ran. Coverage,
type checking and application/broker/API/determinism testing are not configured
or applicable to the implemented Phase 00 scaffold. No such results are invented.

## F. Regression, scientific scope and historical integrity

The logged scope command verified that only the five explicitly listed original
documentation files changed. Every other original manifest entry, all original
raw evidence, original manifest bytes and every archived copy remain unchanged.
The previous two `pyvenv.cfg` contents match the independent audit snapshots;
no old environment was cleared, copied, reinstalled or repaired.

The research proposal, all six mandatory deliverable requirements, RQs, scope,
roadmap, risks, source package, tests, dependency versions and lock bytes are
unchanged. Both Master Prompts still match their supplied originals byte-for-byte;
all canonical acceptance lines are unchanged. DEC-01 through DEC-14 remain OPEN;
DEC-15 remains PROPOSED. No publication/timeout/recovery/membership or other FSM
semantics have been approved, implemented or altered.

The only application-source file remains a docstring marker. The new runner is
infrastructure verification only. Smoke tests demonstrate installed-package
infrastructure, not application correctness or scientific properties. No FSM,
sensor simulation, SR, MQTT application logic or REST code was introduced.

Git-eligible candidate paths contain no venv/cache/build/temp directories. Ignore
probes include the actual new UUID target and the two old environments. A bounded
credential-shape screen plus file review found no secret material; this is not an
exhaustive secrecy proof. No secrets, virtual environments, caches or temporary
artifacts are part of the proposed review inventory. No index was populated.

## G. Repository and evidence state

Branch `main` and approved HEAD remain unchanged; staged file count is zero.
README remains the only tracked file and is still modified from the baseline;
Phase 00 and corrective files remain untracked. No baseline file was deleted.
The complete current status and per-file inventory (including new evidence and
history snapshots) are recorded in
`evidence/phase00/corrections/final_git.json` and `file_manifest.json`.

Those are new corrective snapshots. The original `evidence/phase00/final_git.json`
and `file_manifest.json` remain historical and are not overwritten. Checksum
manifests identify filesystem bytes; they do not represent a new commit or grant
approval. No staging, commit, push, tag/release, remote configuration/creation,
visibility change or Phase 01 work occurred. No approved phase commit exists.

## H. Remaining limitations and closure conditions

- **Hosted CI:** AC00-04 remains PARTIAL. The actual candidate has not been
  committed/pushed or run on GitHub Actions. Its successful hosted Windows/Ubuntu
  results, exact SHA and actual evidence require separate authorization and
  subsequent independent verification. An empty baseline run list is not success.
- **Platform:** All environments use this same Windows/Python host. Linux/other
  hosts, the direct online clean-install route and byte-reproducible package builds
  remain unverified. Official source metadata was preserved, not re-fetched as a
  new dependency selection. Cached wheels were rehashed and install-time hash
  enforcement was actually applied.
- **History:** Old unqualified descriptions are preserved in raw historical
  records and must be read with the dated erratum/qualification. The new evidence
  establishes the new run, not hypothetical parameters or preconditions of old runs.
- **Governance:** RQs/tooling/retention artifacts still await phase review; license,
  academic template and future formal decisions remain open as appropriate.
  No scientific requirement was weakened and no acceptance waiver was granted.

Both authorized correction findings are addressed with actual new evidence and
transparent history. No additional unapproved implementation was undertaken.

## I. Final recommendation and stop

**READY FOR CONDITIONAL APPROVAL**

The two authorized corrections and applicable local verification are complete.
The updated matrix is PASS for AC00-01/02/03/05/06 and PARTIAL for AC00-04.
This recommends user review; it does not grant conditional approval or final
phase acceptance. Phase 00 remains **REVIEW PENDING**.

STOP and await explicit user authorization. Do not stage, commit, push, create a
tag/release, change repository visibility or begin Phase 01. The pending hosted
CI condition cannot be closed by this report or by an empty query response.
