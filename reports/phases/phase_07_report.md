# Phase 07 — Fault Tolerance, Staleness and Recovery Review

**Status: CONDITIONALLY APPROVED; final acceptance authorized on hosted success.**
Starting main baseline: `f954cc052d4bb58a28e607dff1ee6e0a803bd42f`, reconfirmed
locally and on origin/main before publication. The user reviewed this report and
the resilience guide and authorized scoped staged checks, the specified resilience
commit, origin/main push and exact-SHA Windows/Ubuntu hosted verification. Phase 07
becomes ACCEPTED only after all six criteria and mandatory hosted gates pass.
Actual commit/CI outcomes belong in the completion summary, not predictions in
this precommit checkpoint. No public deployment or Phase 08. Phase 06's accepted
[hosted run](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52638569382)
does not verify this uncommitted work. Phase 07 hosted execution is NOT VERIFIED.

## Implementation and scope

Completed the existing [LifecycleObserver](../../src/smart_city/api/runtime.py)
as the operational watchdog, preserving six independent actors. It polls the
three subscribers, coordinator and REST publisher through their bounded control
mailboxes every 0.25 seconds. Heartbeats originate in each target dispatcher;
timeouts are 1 second. Correlation, epoch, transport generation, observation times
and owner revision fence outdated evidence. The owner validates the complete fixed
component set, computes readiness and observes health/watchdog expiry through T18.
The watchdog cannot write FSM state, snapshot or sensor-miss counters.

[Owner health refinement](../../src/smart_city/coordinator/core.py) preserves formal
timer priority, the five states, cutoff-only per-sensor miss accounting and T15's
sole-owner non-awaiting commit. Health expiry is rechecked at the final commit
sample. Evidence predating an operation failure cannot restore readiness. Fresh
health enables evaluation but cannot clear recovery_pending; only successful T15
does. Expected bounded MQTT publication failures produce diagnostics and continue
future absolute sensor releases; cancelled transport calls join safely and retain
CancelledError even with simultaneous failure or repeated cancellation.

[Resilience guide and actual traces](../../docs/resilience.md) document behavior,
queue/provenance contracts, reproduction and bounded claims. The worktree already
contained the Phase 07 draft and earlier local traces at entry; those were retained
and inspected rather than recreated. Final review also fixed malformed internal
component-ID rejection and the two shutdown cancellation races, with focused tests.
README, API lifecycle guidance, decisions and tracker now match Phase 07 scope.
No new dependency, service, actor framework or evidence infrastructure.

## Acceptance matrix

All six criteria pass within the locally tested scope, including the final complete
source-export regression. Inspection and tests are empirical evidence, not proof,
hosted cross-platform verification or user acceptance.

| Criterion | Exact requirement | Status / evidence |
|---|---|---|
| AC07-01 | First miss and two consecutive misses behave exactly as formal model; no silent stale substitution. | PASS: existing fake-clock cases and live T06/T07 silence trace; historical/null snapshots and STALE/UNKNOWN diagnostics |
| AC07-02 | Consecutive misses counted/reset per sensor; multi-sensor and nonconsecutive misses covered. | PASS: deterministic alternating, multiple, nonconsecutive and consecutive failures; expected independent counters checked at every cutoff |
| AC07-03 | Continued DEGRADED operation and recovery guard verified, including previously silent sensor return and unsuccessful recovery conditions. | PASS: live continued T10, noise conflict after air return, repeated publication T16, recovery PUBLISHING/503 and eventual T15; heartbeats alone never clear recovery |
| AC07-04 | Watchdog communicates over queues without unauthorized transition ownership. | PASS: same sixth actor, bounded probes/replies, provenance/expiry tests, production boolean bypass rejected; owner performs T18 and fences T15 |
| AC07-05 | Late/malformed/duplicate/reconnect scenarios and publication failure follow approved behaviour. | PASS: actual malformed/delayed/future/reordered/duplicate/conflicting MQTT packets, broker restart/re-SUBACK, stale publication key T90 and repeated preparation failures; expected producer failures retain RNG/slots |
| AC07-06 | Actual broker fault run with REST health evidence; regression/lint pass and limitations documented. | PASS: five new actual Mosquitto/Uvicorn fault runs and concise PHASE07_TRACE records; all 186 prior tests plus 34 new cases passed; final checks below |

## Actual verification

Environment: existing isolated `.venv-phase06`, Windows 10 build 19045 AMD64,
CPython 3.13.16, local Mosquitto 2.1.2, pytest 9.2.0, Ruff 0.17.8. No new environment
or cross-platform reproducibility claim. All 30 installed locked dependency pins
match; dependency/lock/build configuration and CI are unchanged. Reinstalled the
project non-editably before testing each source correction.

Full initial cycle started **2026-12-30 06:58:11 UTC** (10:28:11 Asia/Tehran).
Each pytest subprocess uses a fresh process-local PYTEST_DEBUG_TEMPROOT plus the
existing MOSQUITTO_BIN. No persistent environment, ACL, firewall or system broker
service changed. Tests terminate/restart only their owned private broker processes
and exercise a running loopback Uvicorn service; mocks do not replace networking.

| Command/check | Actual result |
|---|---|
| `python -m pip install --no-index --no-build-isolation --no-deps .` | Exit 0; installed project updated, approved dependencies retained |
| `python -m pytest -q --junitxml .cache/phase07-verification-ud5lh4_r/pytest.xml` | Exit 0: 218 passed, 0 failures/errors/skips, 136.89s, before the final two cancellation regression cases/fix |
| `python -m pytest -q tests/unit/test_watchdog.py -k cancelled_transport` | Before correction: exit 1, 2 failed/27 deselected, 0.74s; simultaneous failure replaced cancellation, repeated cancellation stopped waiting before thread completion |
| `python -m pytest -q tests/unit/test_watchdog.py` | After correction: exit 0, 29 passed, 0.39s |
| `python scripts/verify_clean_checkout.py --output evidence/local/phase07-clean-checkout.json` | Exit 0: final **220 passed, 0 failures/errors/skips**, 130.03s; 375 source files byte-verified, no pre-existing cache; reuses installed isolated project/interpreter/tools, not an independent installation/platform |
| `python -m ruff check .` / `python -m ruff format --check .` | Both exit 0: All checks passed; 95 files already formatted |
| `python -m pip check` | Exit 0: No broken requirements found; exact 30-pin metadata comparison also passed |
| `actionlint -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | Exit 0; static workflow validation, shellcheck/pyflakes disabled as in prior local checks |
| `python scripts/check_repository.py` | Exit 0: 375 reviewable files, UTF-8/LF and local links, 0 errors |
| `python scripts/evidence_privacy.py --validate-formats` | Exit 0: 375 working candidate files, no privacy/structured findings; contextual diff inspection also applied |
| `git diff --check` and new-file whitespace inspection | Both exit 0: tracked changes and all 4 new files have no whitespace findings; no staging |

The five live scenarios cover combined silence/input faults, unsuccessful publication
recovery, broker reconnect with manual producers, heartbeat loss despite continuing
MQTT readings, and continuing integrated simulators across broker restart.
Representative transitions/HTTP snapshots are in the resilience guide; five unique
fresh trace records and standard pytest XML were captured in the ignored local
verification directory. Earlier traces remain intact. Incidental reconnect slot
indices are not scientific timing guarantees or performance measurements.
The final source-export suite repeated all five real fault scenarios after the
cancellation fix. Only this report and the tracker were completed afterward;
application/test bytes are unchanged since that successful final cycle.

## Repository, limitations and next action

The approved governance, all acceptance criteria, FSM/Architecture v1.0, topic/JSON
schema and six academic deliverables are unchanged. All 17 prior test files are
byte-identical to the accepted baseline. No historical public evidence/manifests or
accepted reports were regenerated. Runtime environments, caches and local test output
remain ignored; the index was empty at local review. Essential quality/privacy
gates are preserved. Scope is the same 15 intended modified/new files; publication
approval adds documentation status updates only.

Phase 07 Windows/Ubuntu hosted CI is NOT VERIFIED at this precommit checkpoint.
Actual staged privacy/integrity/whitespace checks are mandatory before committing;
the completion summary records results and exact-SHA hosted outcomes. Local results
apply to the stated Windows/broker
environment and selected cooperative failures. No untested partition/security,
noncooperative blocking, process-crash/durable restart or distributed-resilience
claim. Recovery still requires complete fresh inputs and T15; required sensors
are never removed. Full model-to-code verification, measurement/performance and
observational-equivalence/hyperproperty work remain Phases 08–10; DEC-11/12 stay open.

The local recommendation was READY FOR REVIEW; the user has now conditionally
approved publication. Final ACCEPTED status is gated on successful exact-SHA CI.
Authorized commit:
`feat(resilience): implement watchdog staleness detection and degraded recovery`.
Do not begin Phase 08 without separate explicit authorization.
