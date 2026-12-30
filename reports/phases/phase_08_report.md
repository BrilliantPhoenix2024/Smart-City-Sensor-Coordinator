# Phase 08 — Model-to-Code Traceability and Verification Review

## Post-publication verification (2026-12-30)

**Current status: ACCEPTED under the previously satisfied conditional acceptance.**
The user's closure authorization recorded below and in the
[phase tracker](../../docs/progress/phase_status.md#phase-08--closure-approval-and-publication-gate-2026-12-30)
explicitly made acceptance conditional on AC08-01-06 and mandatory hosted success.
All six criteria are PASS in the retained acceptance matrix.
[Published revision fa40d7222b5dd34533ee69ca5f0339ed2fd337e1](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/commit/fa40d7222b5dd34533ee69ca5f0339ed2fd337e1)
has successful [push run 52760970864](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52760970864).
Read-only inspection of both job logs confirmed checkout of that exact SHA:

| Hosted environment | Clean-checkout suite | Ordinary suite | Required gates |
|---|---|---|---|
| Windows / Python 3.13 | 237 passed; 0 failures/errors/skips | 237 passed | Ruff lint/format, dependency consistency, repository text/links and privacy/structured checks succeeded |
| Ubuntu / Python 3.13 | 237 passed; 0 failures/errors/skips | 237 passed | Ruff lint/format, dependency consistency, repository text/links and privacy/structured checks succeeded |

The broker extraction step for the other OS was conditionally skipped in each job;
the applicable broker step and required verification steps succeeded. This note
records fulfillment of the prior acceptance condition, not a new approval or test
run. Historical staged-byte checks were not independently reconstructed during the
migration assessment; hosted checks do not substitute for that historical evidence.
The verified 237-test baseline is retained without rerunning accepted work.

DEC-11 and DEC-12 remain OPEN; Phase 09A is REVIEW PENDING without execution authority.
The current approval covers only the seven-file documentation migration, not Git
actions or research execution. See the [active checkpoint](../../docs/progress/phase_status.md#active-execution-checkpoint).

## Historical pre-publication report (preserved)

**Status: CONDITIONALLY APPROVED; final acceptance authorized on hosted success.**
Starting main baseline: `510760ee8182285767b0b3766d2a45c98e72994c`, reconfirmed
locally and on origin/main before publication. The user reviewed this report and
the consolidated mapping and authorized scoped staged checks, the specified commit,
origin/main push and exact-SHA Windows/Ubuntu hosted verification. Phase 08 becomes
ACCEPTED only when all six criteria and mandatory hosted gates pass. Actual commit/
CI outcomes belong in the completion summary, not predictions in this precommit
checkpoint. DEC-11/12 remain open; no Phase 09 is authorized. The accepted Phase 07
[hosted run](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52702675553)
verified 220 cases on both platforms; it does not verify this uncommitted candidate.

## Deliverable and inspection outcome

Expanded the existing [coordinator implementation document](../../docs/coordinator_implementation.md)
into the single consolidated bidirectional compliance record. It maps REQ-01–12,
all six academic deliverables and RQs to the normative model/architecture, source
and evidence, with later-phase research explicitly deferred. It includes all five
states, 19 transition rows, 10 invariants, reachable guard partitions and reverse
mutation paths. Source references identify the accepted baseline; the two changed
implementation files have exact reviewed Git blob identities and named functions.
Existing executed trace tables are retained; earlier accepted versions/evidence
remain in Git. No duplicate formal report, checker framework or manifest system.

Reverse inspection found all authoritative q/state, readiness, slot/admission,
miss, result, operation/receipt and snapshot writes in the core. Watchdog expiry
uses T18, cancellation maps to T16/T17/T90, and read-triggered due-event servicing
is mapped explicitly. Owner helper/transport resources are distinguished from
FSM state. No additional state, transition row or foreign snapshot owner found.
The fixed private F worker, production health evidence, expiry fence, queue bounds,
callback bridge, REST reads and shutdown paths were inspected against Architecture
v1.0. This is inspection plus finite testing, not mathematical proof/model checking.

## Gaps and authorized corrections

- **G08-01 / HIGH:** a frozen owner control batch could commit before a readiness
  change/cancellation queued during an awaited heartbeat reply. Both deterministic
  reproductions failed on the accepted baseline. The owner now merges one
  prefetched item with the live PriorityQueue before each reaction, with FIFO ties
  and a 32-reaction turn bound. Corrected traces are T18 -> T90 or T16 -> T90;
  an equal-priority false/true sequence still permits valid T15.
- **G08-05 / MEDIUM:** RuntimeError/TimeoutError in response projection was misclassified as
  owner-unavailable 503. Reproduction failed expecting 500; narrowing the mailbox
  exception scope preserves both approved outcomes without changing receipts/FSM.
- **G08-02 / MEDIUM, verification:** added five reachable disabled-state cases and
  five health-structure negative cases, including no sequence consumption on reject.
- **G08-03 / LOW:** replaced outdated preliminary future-REST/watchdog descriptions
  with the consolidated current mapping and preserved historical trace appendix.
- **G08-04 / explicit limitation:** exhaustive proof/interleavings, arbitrary float
  horizons, performance trials and full hyperproperty results are not established.
  T03 is inspected/tested on the trusted lifecycle/control interface; the approved
  read-only demo has no REST retry endpoint or automatic retry and restarts a failed
  startup as documented. This is not a new protocol or scientific decision.

All corrective work follows the unchanged approved model and API contracts. The
[17 focused cases](../../tests/unit/test_formal_compliance.py) reuse existing
fixtures/helpers; no prior test file was edited. Actual broker/HTTP evidence comes
from the preserved normal, silence, failure, heartbeat and reconnect integration
suites, not mock replacements. No performance or order-equivalence experiment.

## Acceptance matrix

All six criteria pass within the inspected and locally tested scope. The retained
final complete regression was independently reconciled against the actual candidate
bytes, XML and command record. This is not phase acceptance or a universal proof.

| Criterion | Exact requirement | Status / evidence |
|---|---|---|
| AC08-01 | Every formal state, transition and invariant maps to inspected code and test/evidence. | PASS: all 5/19/10 entries mapped with baseline/candidate source identities, named functions and tests |
| AC08-02 | Every code transition is represented in formal model; no undocumented destination/write path. | PASS by inspection: complete reverse semantic-write inventory and helper/adapter inspection; two architecture/API discrepancies corrected |
| AC08-03 | All reachable transition and guard cases evaluated; gaps explicitly reported with severity and disposition. | PASS by case inspection and bounded tests: disjoint state/event/guard families, positive/negative/boundary evidence mapped; G08-01–05 severity/action/status recorded; unreachable defensive guards and research limits explicitly distinguished |
| AC08-04 | Invalid transitions, incomplete publication, duplicate results, degraded behaviour and recovery tested. | PASS: unchanged core/watchdog/API/fault regressions plus targeted post-await priority, disabled-state and malformed-health cases |
| AC08-05 | Traceability evidence matches actual approved revision, inspection and regression results. | PASS: immutable baseline reference, changed-source Git blobs, all 220 prior cases preserved and final 237-case export matched to candidate bytes |
| AC08-06 | Claims limited to inspection and empirical tests; no false proof/model-checking assertion. | PASS: qualifiers, conditional progress premises and deferred Phase 09/10 work documented |

## Actual environment and verification

Windows 10 build 19045 AMD64, CPython 3.13.16 in the existing isolated `.venv-phase06`,
pytest 9.2.0, Ruff 0.17.8, local Mosquitto 2.1.2. Dependencies, locks, CI and canonical
FSM/architecture/schema are unchanged. Reinstalled the project with
`python -m pip install --no-index --no-build-isolation --no-deps .` (exit 0) before
testing application corrections; imports use the installed package.

Each pytest subprocess uses a fresh process-local PYTEST_DEBUG_TEMPROOT plus the
existing MOSQUITTO_BIN. No persistent environment, ACL, security setting or system
broker change. Standard pytest XML stays in ignored local output; no new public
evidence derivatives. Earlier raw traces/records remain intact.

At completion the worktree already contained the reviewed corrections and final
verification artifacts. Earlier development checkpoints below are retained from
that draft. Independent completion inspection reproduced both defects against
accepted-baseline modules loaded only into an isolated child process, then tested
the installed current candidate. No accepted source file/history was overwritten.
All 377 candidate files were byte-identical to the retained final source export and
its recorded inventory digest; XML/command/summary agree. Thus the successful full
237-case cycle was reused rather than unnecessarily restarted. Only documentation
completion edits follow that comparison; application/tests remain unchanged.

| Command/check | Actual result |
|---|---|
| `python -m pytest -q tests/unit/test_formal_compliance.py` (first priority reproduction) | Exit 1: 2 failed in 0.92s; commit incorrectly reached T15 ahead of queued readiness/cancel |
| `python -m pytest -q tests/unit/test_formal_compliance.py tests/unit/test_coordinator_actor.py` | Exit 0: 9 passed in 0.23s after priority correction, before later focused cases were added |
| `python -m pytest -q --junitxml .cache/phase08-verification-s9lpnj5f/pytest.xml` | Exit 0: 233 passed, 0 failures/errors/skips, 129.69s; started 2026-12-30 07:35:55 UTC, before the final two error-classification cases/correction |
| `python -m pytest -q tests/unit/test_formal_compliance.py -k unexpected_projection` | Before correction: exit 1, 1 failed/1 passed/13 deselected, 0.37s; projection returned 503 rather than 500 |
| `python -m pytest -q tests/unit/test_formal_compliance.py tests/unit/test_rest_publisher.py` | After correction: exit 0, 29 passed in 1.00s |
| `python scripts/verify_clean_checkout.py --output evidence/local/phase08-clean-checkout.json` | Exit 0: preliminary 235 passed, 0 failures/errors/skips, 127.23s; before the final two exception-type cases and refined catch scope |
| `python -m pytest -q tests/unit/test_formal_compliance.py -k unexpected_projection` (expanded exception types) | Exit 1: 1 failed/3 passed/13 deselected, 0.32s; projection TimeoutError also needed 500. After refining the catch scope, focused compliance plus REST suite: **31 passed**, exit 0, 0.96s |
| `python scripts/verify_clean_checkout.py --output evidence/local/phase08-final-clean-checkout.json` | Verified retained result: exit 0, **237 passed, 0 failures/errors/skips**, 127.37s; started 2026-12-30 07:44:51 UTC (11:14:51 Asia/Tehran). All 220 prior plus 17 new cases and actual broker/HTTP suites. Fresh cache-free source export, reusing installed isolated project/interpreter/tools; not an independent installation/platform |
| Independent baseline negative control, `pytest -q tests/unit/test_formal_compliance.py -k 'control_arriving or unavailable_owner_and_unexpected_projection'` | Accepted actor/publisher source read with `git show`, executed in child-process module memory only: expected exit 1, **4 failed/2 passed/11 deselected**, 0.86s. Both control-order cases and both projection exceptions reproduce the defects; owner-unavailable cases pass |
| Fresh current-candidate `python -m pytest -q tests/unit/test_formal_compliance.py` | Exit 0: **17 passed**, 0.35s after non-editable reinstall |
| `python -m ruff check .` / `python -m ruff format --check .` | Both exit 0: All checks passed; 97 files already formatted |
| `python -m pip check` and exact installed pins | Exit 0: No broken requirements found; all 30 locked dependency versions match |
| `actionlint -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | Exit 0: static workflow validation; shellcheck/pyflakes disabled as in prior local checks |
| `python scripts/check_repository.py` | Exit 0: 377 reviewable UTF-8/LF files, zero local-link/text errors |
| `python scripts/evidence_privacy.py --validate-formats` | Exit 0: 377 working candidate files, no privacy/structured findings; contextual diff inspection also applied |
| Git/new-file whitespace and protected scope | Exit 0: tracked changes and both new files have no whitespace findings; approved baseline, all prior tests, model/architecture/schema, dependencies, CI and historical public evidence preserved; index empty |

A one-off transcription check matched the mapping's 19 transition IDs and 10
invariant IDs to the normative tables and resolved 24 explicit named pytest
references to actual functions. These mechanical checks validate transcription,
not reachability, code correctness or mathematical proof. Source review followed
all core write paths, direct `_core` access and dynamic attribute usage; the only
production dynamic setattr sites configure/clear Paho callbacks, not FSM state.

## Limitations and next action

Phase 08 hosted Windows/Ubuntu execution is NOT VERIFIED at this precommit checkpoint.
Actual staged privacy/integrity/whitespace checks are mandatory before committing;
the completion summary records those results and exact-SHA hosted outcomes.
Local results apply to the stated host
and selected deterministic/network cases. No alias-analysis proof, exhaustive
model checking/MC-DC or all-schedule correctness claim. Conditional progress retains
fairness, bounded-backlog, cooperative work and representable-clock assumptions.
Full performance/equivalence research and DEC-11/12 remain assigned to Phases 09/10.
All academic requirements, six mandatory deliverables, 14 phases and 88 original
acceptance criteria are preserved. No new dependency/framework/evidence tooling.

Scope remains the same 8 intended modified/new files; publication approval adds
documentation status updates only. The local recommendation was READY FOR REVIEW;
the user has now conditionally approved publication. Final ACCEPTED status is gated
on successful exact-SHA hosted checks. Authorized commit:
`test(formal): establish model-to-code traceability and invariant verification`.
Do not begin Phase 09 without separate explicit authorization.
