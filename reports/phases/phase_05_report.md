# Phase 05 — Synchronous-Reactive Coordinator Review

**Status: CONDITIONALLY APPROVED; final acceptance authorized on hosted success.**
Starting main baseline: `da006479c302ae11323dc77ec92b6eb7a35a4207`, independently
reconfirmed before publication. The user's latest approval authorizes scoped staged
checks, the specified coordinator commit, origin/main push and actual exact-SHA
Windows/Ubuntu verification. Once all seven AC05 criteria and mandatory hosted gates
pass, Phase 05 becomes ACCEPTED under that approval. Actual commit/CI evidence is
reported in the completion summary, not asserted in advance here. Phase 06 remains
unauthorized. FSM v1.0, Architecture v1.0 and wire contracts are unchanged. Earlier
local checkpoints below retain their original scope.

## Implementation and deliverables

[Core owner](../../src/smart_city/coordinator/core.py),
[async owner actor](../../src/smart_city/coordinator/actor.py),
[immutable values/control messages](../../src/smart_city/coordinator/messages.py)
and [fixed approved policy](../../src/smart_city/coordinator/policy.py) implement
five states, all T01–18/T90 rows, timer-first logical slots, canonical admission,
per-sensor cutoff counters, immutable results, explicit history and fenced commits.
The existing policy draft was placed in its package so its relative import works;
no unrelated draft was removed. Existing MQTT actors/schema/queues are reused.

One [implementation/traceability document](../../docs/coordinator_implementation.md)
contains the preliminary transition/invariant mapping and three generated executed
fake-clock traces: normal, second-miss/recovery and expiry/late acknowledgement.
[Core tests](../../tests/unit/test_coordinator.py) and
[owner-queue tests](../../tests/unit/test_coordinator_actor.py) exercise boundaries,
rejections, uniqueness, counters, policy, control priority and ownership.

The coordinator is the sole mutable FSM/snapshot owner. Its fixed policy worker
receives immutable inputs and cannot write core state; its private completion lane
is not an externally injectable EVAL interface. Publication is a controllable test
port only: a matching key requests T15, and the final monotonic sample linearizes
an owner-held candidate/receipt/state installation without await. A different
candidate supplied with a commit request is ignored. Result, attempt, receipt and
confirmed snapshot remain distinct. No real REST publication is claimed.

## Acceptance matrix

PASS below records local Phase 05 implementation/inspection/tests. Conditional
acceptance still requires hosted success; it is not mathematical proof or
production integration.

| Criterion | Exact requirement | Status / actual evidence |
|---|---|---|
| AC05-01 | Exactly five states; every implemented transition has a formal ID and valid guard. | PASS: State enum and owner branches; complete T01–18/T90 preliminary map, source/key/readiness/time guards and rejection tests |
| AC05-02 | SR collection, computation and result resolution follow approved logical timing. | PASS: t0=t_ready+Delta, half-open cutoff, no early close, EXPIRE before identical next OPEN, explicit catch-up and immutable synchronous tuple tests |
| AC05-03 | No invalid/duplicate normal publication; incomplete result follows approved policy. | PASS: incomplete slots skip F/attempt, SUPPRESSED receipt, final ready/fresh/key/time fence; duplicate/cancel/expiry and owner-candidate replacement tests |
| AC05-04 | Admission rules, duplicates, conflict handling and boundary semantics verified with deterministic tests. | PASS: fake-clock just-before/at/after cutoff/expiry, late/future/wrong/malformed readings, canonical equality ignoring sequence, absorbing conflict; final clock advances across E during commit guard |
| AC05-05 | Formal miss counters, timeout, DEGRADED entry and recovery core behaviour covered. | PASS: cutoff-only counters; first/second/continued, alternating/multiple misses and partial return; T09/T12–14/T16–17; recovery diagnostics remain incomplete until T15 |
| AC05-06 | Actor sole ownership, deterministic policy and transition logging verified; no REST/watchdog completeness overclaim. | PASS: owner task/thread enforcement, immutable query views, pending control priority and fixed demo policy; 256-entry transition tail; test-only publication and readiness interfaces explicitly bounded |
| AC05-07 | Model deviations absent or controlled and approved, tests pass. | PASS by inspection/finite tests: approved model/schema/history unchanged; original 100 regressions retained, complete 165-test cycle passed; no new scientific decision or dependency |

## Actual environment and verification

Reused the isolated Phase 03 review environment on Windows 10 build 19045 AMD64,
CPython 3.13.16, pytest 9.2.0, Paho MQTT 2.1.0/jsonschema 4.26.0. Existing Mosquitto
2.1.2 serves the unchanged actual-network regression cases through owned temporary
loopback brokers. No broker installation/service/security change or new dependency.
Project reinstall `python -m pip install --no-index --no-build-isolation --no-deps .`
exited 0. No new clean interpreter/environment reproduction is claimed.

Full cycle began **2026-12-29 17:46:10 UTC**. Pytest received a fresh process-local
PYTEST_DEBUG_TEMPROOT plus the existing MOSQUITTO_BIN; no pre-existing temporary tree,
ACL or persistent environment was modified.

| Command/check | Actual result |
|---|---|
| `python -m pytest tests/unit/test_coordinator.py tests/unit/test_coordinator_actor.py -q` | Exit 0: initial targeted 58 passed in 1.61s; later guard/config/ownership-negative cases added before the full cycle |
| `python -m pytest -q` | Exit 0: 165 passed in 24.06s; 0 failed/errors/skips; all 100 existing cases plus 65 new deterministic cases; 15 existing real-network/lifecycle cases retained |
| `python -m ruff check .` | Exit 0: All checks passed! |
| `python -m ruff format --check .` | Exit 0: 79 files already formatted at the code-cycle checkpoint |
| `python -m pip check` | Exit 0: No broken requirements found. |
| `.cache/tools/actionlint.exe -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | Exit 0, no output; shellcheck/pyflakes subchecks not run |
| `git -c core.fsmonitor=false --git-dir=.git --work-tree=. --no-optional-locks diff --check` | Exit 0, no output |
| `python scripts/verify_clean_checkout.py --output evidence/local/phase05-clean-checkout.json` | Exit 0: 165 passed in 22.33s; 0 failures/errors/skips; byte-verified fresh source export using the installed isolated interpreter/tools |
| `python scripts/check_repository.py` | Exit 0: 361 reviewable files, zero text/local-link errors |
| `python scripts/evidence_privacy.py --validate-formats` | Exit 0: 361 files, findings empty; bounded automated screen plus contextual review |
| Scope/retention inspection | PASS: approved HEAD/index unchanged, 12 scoped unstaged files; all original tests, FSM/architecture/schema/academic/history, actors/sensors, dependencies and workflow protected |

Initial draft lint found line-length issues and a missing import in a newly expanded
test; these were corrected before the successful full cycle. After that cycle,
malformed-reading tests additionally assert the eventual fresh cutoff is not
poisoned. The final clean-checkout gate includes those stronger assertions. Existing
local evidence/check commands are reused; no auxiliary framework or manifests.
Final export/documentation/privacy/scope checks passed as recorded above. The
post-documentation Ruff format check passed with 81 files already formatted.
Clean export reuses the installed interpreter/tools, not a fresh environment.
Only report-result text was appended afterward, followed by final link/privacy/
whitespace checks. Local command outputs remain Git-ignored; no historical evidence
was rewritten and no additional routine manifests were generated.

## Scientific and integration limits

The direct core interface is a trusted test driver. Correct successful F outcomes
are enforced by the fixed private worker/policy route and tested policy contract;
the owner validates correlation and exact frozen input correspondence, without
executing F a second time. No arbitrary network actor may send internal evaluation
outcomes. Readiness is an explicitly correlated test lifecycle source, not a fully
implemented watchdog or real six-component startup barrier.

Logical commits are in-memory and owned here; publication offers/status queries
are test interfaces, not HTTP delivery or durable/exactly-once transport. Only the
confirmed snapshot appears in normal view; internal candidates are available through
clearly identified trusted inspection. Missing data is never substituted as fresh.
The approved 64-slot result/receipt ring and 256-event trace tail are bounded
inspection history, not the later experiment dataset retention policy.

Monotonic/fair servicing, bounded backlog and cooperative evaluation/cancellation
are conditional progress premises. Binary clock arithmetic uses identical E/next-S
formulas and strict comparisons; no hard real-time/unrepresentable-horizon guarantee.
A crashed/stopped actor does not fabricate a completed slot or add a sixth state.
The tests/inspection do not prove all execution schedules or the Phase 10
hyperproperty. Thresholds/readings are synthetic, not calibrated/regulatory data.

Actual coordinator-to-REST publication, complete broker-to-city-status end-to-end
integration, operational watchdog/degraded recovery, timing experiments and full
bidirectional model inspection remain their later phases. The existing actual
MQTT actor regressions run here; queue/fake-clock tests do not masquerade as those
future integrations. **Hosted Phase 05 CI is NOT VERIFIED at this precommit checkpoint.**
Publication is now authorized; actual results must be checked after push. The accepted Phase 04
[run 52523253219](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52523253219)
is historical evidence, not this candidate's hosted result.

All 14 phases, 88 original criteria, six mandatory academic deliverables, RQs and
later unresolved scientific decisions remain preserved. Complete the authorized
publication/hosted gates, finalize ACCEPTED only on success, then stop before
Phase 06. The authorized commit message is
`feat(coordinator): implement formally specified synchronous-reactive FSM`.
