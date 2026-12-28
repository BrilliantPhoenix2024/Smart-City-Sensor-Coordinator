# Phase 00 — Project Setup & Research Planning: Verification Report

## A. Authorization, overall status, baseline and environment

**Date:** 2026-12-21 (user-facing timezone Asia/Tehran).  
**Authorization:** Explicit user message `PHASE 00 — OFFICIAL AUTHORIZATION`,
faithfully recorded in `docs/progress/phase_00_authorization.md`.  
**Process status:** REVIEW PENDING.  
**Technical verdict:** READY FOR APPROVAL REVIEW, with hosted CI NOT VERIFIED.  
**Acceptance:** Not granted; no conditional waiver has been requested or recorded.

Authorized work is Phase 00 only. The academic working baseline is Section 2 of
Master Prompt 01 as confirmed by the user. It is not independently authenticated
and is not claimed to be a verbatim university proposal.

Approved and reconfirmed starting commit:
`ba5c296396b0acf82217fe6dfc6d599972d87469`, branch `main`, repository
`BrilliantPhoenix2024/Smart-City-Sensor-Coordinator`. Before edits, the worktree
and index were clean and README.md was the only tracked file. A read-only GitHub
connector query of `/commit/main` independently returned that exact SHA; repository
metadata returned `private=false`, visibility `public`, default branch `main`.
No discrepancy was observed. Visibility and remote configuration were not changed.

Actual environment: CPython 3.13.16, MSC v.1944 64-bit AMD64; Windows 10
10.0.19045; Intel64 Family 6 Model 142 Stepping 12, 8 logical processors reported;
Git 2.36.1.windows.1. Main `.venv` and a separately created `.venv-repro` share the
same base interpreter. Supported interpreter target is restricted to 3.13.x.
Full executable paths and package inventories are retained in each environment
record. Ubuntu and hosted Windows CI remain unexecuted.

## B. Scope, implementation summary and decisions

- Preserved all six original deliverables and defined REQ-01 through REQ-12,
  DEL-01 through DEL-06 and proposed RQ1-RQ3 with planned evidence and limitations.
- Preserved byte-identical copies of both supplied Master Prompts, with source
  paths and hashes. Created the fourteen-phase roadmap and exact acceptance
  criterion text extracted from the authoritative roadmap.
- Established risk, decision, source, approval, phase and evidence registers.
  All scientific-specification decisions remain explicitly open.
- Added a src-layout installable package containing only a docstring marker,
  reserved future directories, isolated development environment, pinned/hashed
  dependencies, pytest/Ruff configuration and infrastructure verification scripts.
- Configured a read-only-permission GitHub Actions Windows/Ubuntu Python 3.13
  matrix with explicit venv isolation and immutable inspected action commit refs.
- No FSM, sensor simulation, SR coordinator, MQTT application logic or REST API
  was implemented. No runtime dependencies were installed by this project.

ADR-0001 records the user's requirements-provenance and authorization decisions.
ADR-0002 records the implemented Python/tooling choices for review. Neither
approves the unresolved publication interpretation or other formal semantics.
Pytest temp storage was moved to dedicated ignored `.cache/pytest` after a real
shared-host-temp access failure. No original scientific requirement was amended.

## C. Changed, created and deleted files

Only the existing title README was modified. No baseline file was deleted.
The exact per-file inventory, sizes and actual-byte SHA-256 values are in
`evidence/phase00/file_manifest.json`; it excludes itself and ignored caches.
`evidence/phase00/final_git.json` records actual unstaged/untracked status.

| File group | Purpose / reason |
|---|---|
| README.md | Working status, scope, setup/check instructions and navigation |
| .gitignore, .gitattributes, .editorconfig | Exclude disposable/private data; UTF-8/LF policy; Markdown whitespace handling |
| AGENTS.md, CONTRIBUTING.md | Durable language, scientific integrity and distinct action-approval rules |
| pyproject.toml, requirements-dev.in, requirements-dev.lock | Package/build metadata, narrow Python target, test/lint settings and complete tool pins/hashes |
| .github/workflows/ci.yml | Future isolated hosted quality checks; no workflow dispatched |
| src/smart_city/__init__.py | Importable scaffold marker only |
| tests/smoke/test_installed_package.py | One meaningful installed-distribution import smoke test |
| scripts/record_command.py, verify_phase00.py, check_repository.py | Preserve exact commands; run suite/quality checks; inspect reviewable text and local Markdown paths |
| scripts/lock_dependencies.py, fetch_actionlint.py | Explicit dependency provenance/hash generation and pinned upstream Windows validator retrieval |
| scripts/snapshot_phase00.py | Read-only Git inspection and candidate-byte inventory |
| docs/governance/*.md | Unmodified source copies of both supplied governing documents |
| docs/research_proposal.md, project_roadmap.md, acceptance_criteria.md | Working brief, RQs, scope, mandatory deliverables and all phase gates |
| docs/environment.md, sources.md, risk_register.md | Reproduction, official-source uses, research/engineering risks |
| docs/decisions/*.md | Decision catalogue and two infrastructure/provenance ADRs |
| docs/progress/*.md | User authorization record and separate phase process status |
| docs/verification/evidence_index.md | Evidence mapping and proposed retention policy |
| reports/phases/phase_00_report.md | This mandatory report |
| evidence/phase00/** | Setup/check commands, stdout/stderr, exit codes, failed attempts, environment, source metadata, normalization and final review records |
| docs/{formal,architecture,protocols}/.gitkeep | Future specification locations; no Phase 01/02 work |
| tests/{unit,integration,formal,resilience,determinism}/.gitkeep | Future test categories; no implied tests |
| experiments/{scenarios,scripts,results,figures}/.gitkeep | Future experiment locations; no results |
| academic/{report,presentation,study_guides,examination,demonstration}/.gitkeep | Future academic locations; no Phase 12 deliverables claimed |
| infrastructure/mosquitto/.gitkeep | Future broker configuration location; no broker implemented |

Virtual environments, downloaded wheels/tools, package build caches and local
temporary files are ignored. They are not intended commit content. No unrelated
application files or user edits were overwritten.

## D. Acceptance matrix

| Criterion | Requirement | Actual status | Evidence | Qualification |
|---|---|---|---|---|
| AC00-01 | Original brief and six mandatory deliverables accurately preserved | VERIFIED, documentary scope | docs/research_proposal.md REQ/DEL tables; preserved Master Prompt 01; authorization record | User-confirmed working baseline, not authenticated/verbatim university text |
| AC00-02 | RQs, scope/exclusions, roadmap, risk register; unresolved decisions labeled | VERIFIED, documentary scope | docs/research_proposal.md; project_roadmap.md; risk_register.md; decisions/README.md | RQs and artifacts await phase review; DEC-01 through DEC-14 remain OPEN, DEC-15 proposed |
| AC00-03 | Documented reproducible clean environment successfully exercised | VERIFIED on this Windows/Python host | 01-04 setup records; 06/09/12 reproduction setup records; reproduction/environment.json and check records | Second clean same-host venv, not independent machine; offline wheelhouse route exercised; Linux not run |
| AC00-04 | Smoke tests/Ruff/dependency checks pass; valid CI config; honest hosted status | PARTIAL overall: local checks and static workflow validation VERIFIED; hosted CI NOT VERIFIED | checks-final/; reproduction/; ci-static-validation.json; actionlint-tool.json | No new commit/push authorized; no hosted candidate execution; no criterion waiver implied |
| AC00-05 | Evidence/logging/approval process; no coordinator application logic | VERIFIED, scaffold scope | CONTRIBUTING.md; progress/phase_status.md; evidence index; final manifest; src marker inspection | User approval and formal verification remain separate and pending |
| AC00-06 | Baseline, identity, visibility recorded; no unauthorized remote changes | VERIFIED for inspected baseline and local action scope | baseline.json; final_git.json | Live remote main matched before edits; remote observations are point-in-time; no claim of ongoing synchronization |

No mandatory requirement is reported as waived. No unresolved failed local check
is carried as PASS. The pending hosted portion of AC00-04 remains visible and
prevents claiming final verified/accepted phase closure.

## E. Commands, test suite and actual results

Every command evidence JSON contains its actual argument array, working directory,
UTC start time, monotonic duration, stdout/stderr and exit code. Paths below are
relative to the project root. Wrapper calls use:

```text
python scripts/record_command.py --output EVIDENCE.json -- COMMAND ...
```

| Command / operation actually executed | Evidence | Result |
|---|---|---|
| Explicit-git-dir status, rev-parse HEAD, branch, remote and file inspection before edits | baseline.json, pre-edit tool observations transcribed with provenance | Expected baseline; clean index/worktree |
| GitHub connector repository metadata, /commit/main, official action /commit/v6 and baseline workflow query | baseline.json | Public repo; exact SHA match; default push-event baseline run list empty |
| python scripts/lock_dependencies.py | 01-lock-generation.json; dependency_sources.json | Exit 0; 10 resolved tool distributions, downloaded wheel hashes matched official metadata |
| python -m venv .venv | 02-create-environment.json | Exit 0 |
| .venv/Scripts/python.exe -m pip install --no-index --find-links .cache/lock-wheels --only-binary=:all: --require-hashes -r requirements-dev.lock | 03-install-locked-tools.json | Exit 0; complete exact tool set installed |
| .venv/Scripts/python.exe -m pip install --no-index --no-build-isolation --no-deps . | 04-install-project.json | Exit 0; preliminary pip-cleanup warning, qualified below |
| python scripts/fetch_actionlint.py | 05-fetch-validator.json; actionlint-tool.json | Exit 0; upstream archive checksum matched |
| .cache/tools/actionlint.exe -color -shellcheck= -pyflakes= .github/workflows/ci.yml | ci-static-validation.json | Exit 0; no static validation diagnostics |
| python -m venv .venv-repro | 06-create-reproduction.json | Exit 0; separate clean venv |
| Ruff initial check and format --check | 07-initial-lint.json; 08-initial-format.json | Exit 1; four line-length diagnostics / five files needing format; corrected |
| Reproduction hash-locked offline tool install | 09-reproduction-tools.json | Exit 0; completed before reproduction package install |
| Initial repository text check | 10-text-check-initial.json | Exit 1; README CRLF policy mismatch; corrected and recorded |
| Initial main verification runner | 11-main-suite.json; checks-initial/ | Exit 1; 1 collected test with 1 setup error, 0 passes; other five checks passed |
| Reproduction local package install, no index/build isolation/dependencies | 12-reproduction-project.json | Exit 0; no preliminary cleanup warning |
| Corrected main verification runner | 13-main-corrected-suite.json; checks-corrected/ | Exit 0; all six checks passed |
| Reproduction verification runner | 14-reproduction-suite.json; reproduction/ | Exit 0; all six checks passed |
| Final main runner after report and scaffold review | 15-final-suite.json; checks-final/ | Exit 0; all six checks passed; 1 collected test, 1 passed, 0 failed/skipped/errors |
| python scripts/snapshot_phase00.py | final_git.json; file_manifest.json | Baseline/index reconfirmed; actual candidate bytes recorded |

The current full pytest suite has **one distinct test**: isolated import and
distribution-metadata lookup from a temporary working directory without source
path injection. Corrected main and reproduction executions each recorded
**1 collected, 1 passed, 0 failed, 0 skipped, 0 errors**. Repeated runs do not
increase the number of distinct tests. No prior regression tests existed at the
baseline. Final main results are retained separately in `checks-final/pytest.json`
and `pytest.xml`: 1 collected, 1 passed, 0 failed, 0 skipped, 0 errors.

Ruff lint and formatting and pip check passed in corrected and reproduction
runs. Repository text/local-link and Git whitespace checks passed. Git diff covers
the modified tracked README; the repository checker also covers new untracked
files. New-file Python formatting is covered by Ruff. Raw pytest XML is preserved
as tool evidence and exempted from hand-authored text newline normalization.

Initial failures are retained: shared Windows temp directory access caused the
pytest setup error; use of a dedicated ignored repository temp directory fixed
it. LF normalization of JSON record containers and README is listed with actual
before/after hashes in `text_normalization.json`; governance copies are unchanged.
The preliminary main package install overlapped completion of the initial pip
tool upgrade and logged an incompletely removed `~ip` metadata warning. It is
not used as sole reproduction evidence. The sequential fresh reproduction setup
and package inventory/checks are the clean-environment evidence; no warning
suppression or global cleanup was used.

**Not run / not applicable:** Hosted CI has no candidate run because no commit or
push is authorized. The baseline connector push-event query returned an empty
list; this is not a successful CI result. actionlint static validation does not
execute GitHub runners; optional shellcheck and pyflakes integrations were
disabled because they were not installed. No Ubuntu execution, broker tests,
REST/API tests, FSM tests or experiments occurred. Broker/application tests are
not applicable to Phase 00. Coverage was not measured and no type checker is
configured; no percentages or type-check results are claimed.

## F. Scientific validation and provenance limits

The document review preserves all six required outputs and the five specified
states, fresh-publication restriction, two-consecutive-miss requirement, SR
collection/resolution, queue-based actors and cross-execution determinism task.
The canonical criterion list covers all fourteen phases without marking future
criteria as satisfied. REQ/DEL IDs are documentary traceability anchors only;
no formal transition IDs, implementation mapping or compliance proof is invented.

Publication/staleness tension remains DEC-01 OPEN. Strict SlotResult plus
suppressed incomplete normal publication is only a candidate, as is the altered
fresh-or-stale guard alternative. Timing/admission, fault/recovery, membership,
UNKNOWN/health/quality and REST direction also remain open for their proper gates.

No experimental dataset or measured coordination result exists. Tool durations
in command logs measure verification commands, not sensor/coordinator latency.
No illustration is presented as an observation. Planned measurements require
predefined units/origins/NA rules, raw/failed runs, seeds, environment metadata
and uncertainty; planned determinism tests require explicit equivalence and
projection with material fault differences preserved. Finite tests and code
inspection will not be described as proof.

Official engineering references and exact supported uses are in docs/sources.md;
exact package metadata/hashes are in dependency_sources.json. No academic paper,
bibliography, experimental statistic or external university authentication was
invented. Copies of governing sources remain byte-identical to the supplied files.

## G. Git and evidence state

Branch remains `main`; HEAD remains the approved starting SHA. The candidate is
intentionally **uncommitted and unstaged**: README modified and Phase 00 files
untracked. No phase commit SHA exists. No staging, commit, push, tag, release,
remote creation/configuration change or visibility change was performed.
The exact final state is in final_git.json and the review inventory is in
file_manifest.json. Files outside scope, caches and environments are excluded
from intended commit content.

Proposed future commit message, **not an authorization**:

```text
chore: initialize smart city sensor coordinator research project
```

A future authorized commit must recheck actual index/worktree, intended files,
whitespace and bytes; approved text normalization may change Git blob bytes and
must be reconciled. The current manifest hashes filesystem bytes, not a fictional
commit or release. Hosted CI and actual pushed revision require independent
verification after separate action authorization.

## H. Risks, deviations and recommendations

- AC00-04 hosted execution is pending, with no silent waiver or final acceptance.
  Review the local candidate first; later separately authorize the concrete
  commit/push and inspect actual hosted results before closure.
- The initial host temp permission error and preliminary pip-install overlap
  are preserved and corrected/qualified, not hidden. Sequential clean reproduction
  is successful on the same host only. No claim of independent-machine or Linux
  verification is made.
- The direct online README dependency-install route was not separately exercised
  as a clean install: official wheels were downloaded and verified, and the
  documented offline wheelhouse installation route was exercised in clean venvs.
  Future retrieval depends on PyPI availability and matching platform wheels.
- No license, final academic size/template or evidence-distribution selection has
  been approved. The retention proposal (DEC-15) awaits review. Public repository
  metadata is preserved without copying account-email/profile payloads.
- Scientific ambiguities remain visible. Do not start Phase 01 or choose a
  publication interpretation from this tooling report.
- Byte-reproducible wheel builds are not claimed: recorded local scaffold wheel
  hashes differ across builds; source, dependencies and installation are the
  reproduction target here. Immutable academic/release artifacts need their own
  exact-byte manifests later.

No scientific scope deviation or application implementation occurred. Reserved
directories are placeholders only. The risk register remains the living record.

## I. Verdict and requested review

**READY FOR APPROVAL REVIEW** of the Phase 00 local implementation and evidence.
Process status is **REVIEW PENDING**, with the hosted portion of AC00-04
**NOT VERIFIED**. This report does not declare the phase VERIFIED/ACCEPTED.

Requested next action: user review of this candidate, research questions,
infrastructure decisions and proposed evidence-retention policy. The user may
request revisions or approve the reviewed scope. Staging, the exact commit scope
and message, push, hosted closure and Phase 01 each remain subject to separate
explicit authorization as applicable. Stop here; no next phase begins automatically.
