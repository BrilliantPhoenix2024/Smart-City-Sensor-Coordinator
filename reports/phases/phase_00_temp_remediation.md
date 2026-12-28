# Phase 00 — Process-Local Pytest Temporary-Root Remediation

## A. Authority and status

The user's later 2026-12-28 authorization permits bounded temp diagnostics,
process-local unique writable roots, scoped retries, complete gates and the
previously authorized single corrective commit/push/new push-event CI sequence.
Starting main and remote-main SHA: `d21d3a9c1b2f5e46489b4640e8d299e20994a55d`.
Phase 00 remains REVIEW PENDING. AC00-04 remains PARTIAL before hosted success.
This checkpoint records actual local verification before conditional staging.
Final acceptance, corrective SHA and hosted success are not invented here.

## B. Preserved failures and selected strategy

Initial push run 52313917270 failed both jobs with FileNotFoundError for the
missing `.cache` parent of fixed global basetemp. The first local clean-export
retry then recorded 8 passed/3 setup errors from WinError 5 enumerating the
existing default OS-temp pytest root. Those failures and their complete raw
original records remain preserved. The earlier blocker report is not rewritten.

Diagnostics observed an existing default root, optimistic `os.access` values,
failed actual enumeration, and a successful unique synthetic create/write/read/
enumeration probe. The evidence does not establish an ACL/ownership/sandbox cause.
The authorized reusable helper creates and probes a unique root and supplies
`PYTEST_DEBUG_TEMPROOT` only in each pytest child's copied environment. Both
verification paths share it. No ACL, ownership, persistent environment, security
control or existing user cache/temp directory is changed. The default root is
not claimed repaired. The broken global fixed basetemp remains removed.

## C. Corrective files

The reviewed scope comprises pytest configuration, the clean-export verifier,
the shared temp-root helper, an optional child environment argument in command
recording, the ordinary verifier, one matrix regression step, current environment/
status/index documentation, this checkpoint and necessary evidence/manifests.
No dependency, scientific specification, assertion or application behavior changes.

## D. Acceptance checkpoint

| Criterion | Exact requirement | Actual result and qualification |
|---|---|---|
| AC00-01 | Original brief and six mandatory deliverables accurately preserved. | PASS: documentary baseline and all six requirements byte-identical to initial commit |
| AC00-02 | RQs, scope/exclusions, roadmap and risk register present; unresolved decisions labeled. | PASS: research/scope/roadmap/risk and decision documents unchanged |
| AC00-03 | Reproducible clean environment setup documented and successfully exercised. | PASS: retained independently evidenced fresh same-host venv; current source-export regression also passes; no universal portability inference |
| AC00-04 | Smoke tests and Ruff pass; dependency consistency verified; CI configuration valid and hosted run status honestly recorded. | PARTIAL: all current local checks pass; new exact-commit hosted success still required |
| AC00-05 | Evidence/logging/approval process established; no application coordinator logic written. | PASS within recorded local process scope; final actual staged-byte gates remain mandatory |
| AC00-06 | Repository baseline, identity and visibility recorded when verifiable; no unauthorized remote changes. | PASS: main/origin/starting SHA independently matched; authorized conditional single corrective Git sequence only |

## E. Current verification

New execution evidence is under `evidence/public/temp-remediation/`. Prior passes
are historical, not current gate results. Current actual commands/results:

| Command (isolated Python 3.13.16) | Actual result | Evidence |
|---|---|---|
| `python scripts/verify_clean_checkout.py --output evidence/public/temp-remediation/clean-export.json` | Exit 0; 11 collected, 11 passed, 0 failed/errors/skips; 0.77s | clean-export command, counts, XML, absence/export/root records |
| `python scripts/verify_phase00.py --output evidence/public/temp-remediation/checks` | Exit 0; ordinary pytest 11 passed, 0 failed/errors/skips; 0.86s | complete-suite.json and checks/ |
| `python -m ruff check .` | Exit 0; All checks passed! | checks/ruff-lint.json |
| `python -m ruff format --check .` | Exit 0; 46 files already formatted | checks/ruff-format.json |
| `python -m pip check` | Exit 0; No broken requirements found. | checks/pip-check.json |
| `python scripts/check_repository.py` | Exit 0; Text/link errors: 0 | checks/repository-check.json |
| `git -c core.fsmonitor=false --git-dir=.git --work-tree=. diff --check` | Exit 0; stdout/stderr empty | checks/git-whitespace.json |
| `.cache/tools/actionlint.exe -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | Exit 0; stdout/stderr empty; shellcheck/pyflakes not run | actionlint.json |
| `python scripts/verify_fresh_environment.py --wheel-check` | Exit 0; all ten wheel/source/unchanged-lock digests match | lock-and-wheel.json |

Both pytest processes used a documented controlled child-only temporary-root
override. All three formerly blocked tmp_path tests completed. Export/cache absence
and per-file byte equality were recorded before execution; each root was previously
absent, exclusively created and write/read/enumeration-probed. Parent environment
remained unchanged. No existing root was repaired or deleted. The source export
reuses the installed isolated interpreter/tools and excludes inherited ignored state.

Scope verification preserves all 218 original custody records, protected scientific/
dependency/source files and all nine previous local-failure files. Generated
original receipt hashes are independently checked. Three new diagnostic records
initially used the documented default temporary private custody; all original
hashes matched before copying to approved durable private custody, with source
copies retained. The private lookup attempt assumed centralized custody and was
qualified; no original was missing or altered. Public custody_transfer.json records
the bounded result without publishing locations or private bindings.

The final documentation/privacy/structured/public-manifest and actual staged-byte
checks follow this checkpoint and must also pass before the authorized commit.
No current staged success, corrective SHA or new hosted run is claimed here.

## F. Scientific preservation

All six deliverable requirements, RQ1–RQ3, scope/exclusions and phases 00–13 remain
unchanged. All FSM decisions remain open. The user-confirmed working brief is not
an independently authenticated university proposal. Infrastructure tests establish
no coordinator correctness, formal proof, MQTT/API behavior or performance result.

## G. Conditional Git authorization

Only after all worktree/staged gates pass, use the exact separate message
`fix(ci): make pytest temporary directories clean-checkout safe`, then normal
existing origin/main push and independent exact-new-SHA push-event verification.
Do not amend initial history or change visibility. Postcommit outcomes are reported
separately so this verified checkpoint is not silently rewritten after committing.

## H. Limitations

Controlled root override is explicit. Plain pytest outside these wrappers may
still encounter this host's default-root restriction. A source export reuses the
installed isolated environment; actual hosted checks must establish both OS jobs.
Screening and local custody are bounded assurance, not third-party certification.

## I. Required stop

Local root remediation is verified within the declared environment. Continue only
with the authorized final worktree/index gates and conditional Git/hosted sequence.
Stop if no safe root exists, elevated/security changes are required, an unrelated
defect appears or scientific/dependency changes are needed. After authorized
verification/publication, stop for explicit final Phase 00 approval; no Phase 01.
