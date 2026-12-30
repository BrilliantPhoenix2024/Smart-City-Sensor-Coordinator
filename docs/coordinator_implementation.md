# Bidirectional Model-to-Code Traceability and Compliance

Phase 08, **CONDITIONALLY APPROVED**; final acceptance requires exact-SHA hosted
success. Normative references:
[FSM v1.0](formal/fsm_specification.md), [Architecture v1.0](architecture/system_architecture.md),
[user-confirmed requirements/academic deliverables](research_proposal.md) and
[unchanged acceptance criteria](governance/Smart_City_Master_Prompt_02_Phased_Roadmap.md).
The working academic baseline is not an independently authenticated/verbatim
university proposal. This consolidates the earlier Phase 05 mapping; its previous
revision remains in Git, and its three executed trace tables are retained below.

## Reviewed revision, source and test references

Inspected accepted baseline: **510760ee8182285767b0b3766d2a45c98e72994c** (Phase 07).
All implementation files below remain byte-identical to that baseline except **A**
and **R**, whose Phase 08 corrections are identified separately. `C:390` means
physical line 390 of C at that reviewed revision, not a moving main-branch claim.
Functions qualify the references when reading the local candidate.

| Alias | Inspected source and location scope |
|---|---|
| C | [coordinator/core.py at reviewed SHA](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/blob/510760ee8182285767b0b3766d2a45c98e72994c/src/smart_city/coordinator/core.py): 56–115 construction, 117–273 ownership/calendar/health, 274–388 slot/result helpers, 390–528 reactions, 530–680 admission/views |
| A | [coordinator/actor.py, local Phase 08 candidate](../src/smart_city/coordinator/actor.py): 31–112 bounded interfaces, 114–156 policy/offers, 162 onward owner loop/cleanup. Reviewed Git blob **f71b794dfe8c2183e7498a3f30283c7fe27efa71**; `git diff 510760ee8182285767b0b3766d2a45c98e72994c -- src/smart_city/coordinator/actor.py` identifies its only implementation change. No future commit SHA is invented |
| M/F | [immutable coordinator messages](../src/smart_city/coordinator/messages.py), State/Kind/SlotResult/Snapshot/Observation; [fixed policy](../src/smart_city/coordinator/policy.py), SENSORS/demo_policy; baseline revision above |
| S/U/B | [wire decoder](../src/smart_city/sensors/protocol.py), Reading/decode/validator; [subscriber](../src/smart_city/actors/subscriber.py), _handle_control/_handle_data/run; [bridge](../src/smart_city/actors/bridge.py), offer/_drain/close; baseline revision above |
| H | [runtime/watchdog](../src/smart_city/api/runtime.py): LifecycleObserver._accept_heartbeat/_poll/_components/_observe/run, Runtime.__init__/run, _blocking; baseline revision above |
| R/P | [REST actor](../src/smart_city/api/publisher.py), request/_read/_publish/_confirmed/run: Phase 08 candidate Git blob **207efef777f842bf682408f12cb0d6f07df39e71**; only _read error classification differs from baseline. [HTTP projections](../src/smart_city/api/projections.py), envelope/sensors/project, and [routes](../src/smart_city/api/app.py) remain at the baseline revision above |

Test aliases below identify actual pytest function names, not inferred coverage:
**TC**=[test_coordinator.py](../tests/unit/test_coordinator.py),
**TA**=[test_coordinator_actor.py](../tests/unit/test_coordinator_actor.py),
**TW**=[test_watchdog.py](../tests/unit/test_watchdog.py),
**TR**=[test_rest_publisher.py](../tests/unit/test_rest_publisher.py),
**TI**=[test_api.py](../tests/integration/test_api.py),
**TF**=[test_resilience.py](../tests/integration/test_resilience.py),
**TN**=[Phase 08 focused cases](../tests/unit/test_formal_compliance.py).
All 220 baseline cases are preserved; TN is the only new test file. Test names in
cells omit the `test_` prefix. The [Phase 08 report](../reports/phases/phase_08_report.md)
records actual commands, final counts and limits. Baseline
[hosted run 52702675553](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52702675553)
verified 220 cases on Windows/Ubuntu; it does not verify this uncommitted candidate.

## Requirements, academic deliverables and research scope

These mappings preserve the original requirements; deferred research work is not
silently marked complete merely because operational tests pass.

| Requirement | Model/architecture obligation | Implementation and actual evidence / scope |
|---|---|---|
| REQ-01 | Three fixed urban sensors, slots and MQTT protocol | F.SENSORS; S; sensor generators/simulate; real sensor/actor MQTT suites and TF; synthetic measurements only |
| REQ-02 | Formal reference precedes application work | Accepted Phase 01 FSM/Phase 02 architecture history precedes Phase 03–07 commits; approved references unchanged |
| REQ-03 | Exactly five states with explicit entry/exit/invariants | State catalogue below, M.State, C reactions; TC.five_states_malformed_provenance_and_empty_trust_map, TN.disabled_event_families_preserve_each_reachable_state |
| REQ-04 | All active sensors fresh before PUBLISHING | T08/T11/T15; C._seal/_valid_candidate/consider; TC first/second-miss, conflict, invalid-candidate and fence cases; TI incomplete/history and pending-recovery cases |
| REQ-05 | Two consecutive misses by any required sensor | T07/T10, INV-04/05; C._seal/_cutoff; TC multiple/alternating misses, TW.independent_counter_resets_alternating_and_multiple_faults, TF silence trace |
| REQ-06 | Synchronous cutoff/evaluation/resolution and explicit stale inputs | T04–14; C._seal/_resolve, A._evaluate, P.sensors; TC.nominal_trace_and_distinct_immutable_result_receipt_snapshot, TC.catchup_resolves_all_indices_and_retention_does_not_authorize_old_commit, TI historical/no-previous conditions. DEC-01 is approved; the Phase 00 OPEN wording is historical |
| REQ-07 | Six independent queue actors, sole application-state ownership | A.claim/run, U.run, R.run, H.run; bounded IngressPorts/TaskGroup and bridge tests; TA owner access/priority, TR saturation/cancellation, TF heartbeat/reconnect |
| REQ-08 | Paho/Python/FastAPI unified REST status | S/U/A/R/P and approved five GETs; all actual MQTT/HTTP integration suites, no mocks in place of required networking |
| REQ-09 | Every actual transition maps to formal row | Complete forward/reverse inventories below; no foreign `_core` write path found; TN closes post-await priority discrepancy |
| REQ-10 | Accessible formal text, diagram and code inspection | FSM/diagram plus this document and inspected/tested guard partitions; no model checker or proof claim |
| REQ-11 | Investigate cross-execution observational equivalence | F is fixed and canonical admission is tested, but full equivalence/control/fault projection and hyperproperty analysis remain Phase 10/DEC-12, not established here |
| REQ-12 | Measure latency/staleness during silence | Operational diagnostics and selected fault traces exist; metric definitions/trials/raw measurement analysis remain Phase 09/DEC-11. Nullable API latency is not a fabricated measurement |

DEL-01: approved FSM/diagram; DEL-02: implemented six-actor Paho/FastAPI application;
DEL-03: unchanged installed MQTT JSON Schema/topics; DEL-04: this consolidated full
mapping/inspection record. DEL-05 measurement report and DEL-06 determinism reflection
remain explicitly assigned to Phases 09 and 10. RQ1 receives bounded inspection/test
evidence here; RQ2's operational fault evidence is not its performance evaluation;
RQ3's cross-execution analysis remains open. All six deliverables and all RQs survive.

## Five-state forward mapping

| State | Entry/resident/exit inspection | Evidence |
|---|---|---|
| INITIALISING | C:85 constructor; T02/03 retain I with correlated startup attempt; no session/slot/counters before T01; readiness rejected without session | TC.startup_failure_retry_and_no_missed_slots_before_success; TI.real_startup_failure_has_no_automatic_retry; TN disabled-state cases |
| COLLECTING | C:420 T01 or C:523 T15 installs C; open collection or settled wait only, no overlapping pending operation; first incomplete T06 stays C; complete cutoff T08/09, breach T07 | TC nominal/miss traces; TA owner queues; TI normal MQTT-to-HTTP |
| COMPUTING | C:372 T08 after complete ready seal; immutable FZ and one evaluation key; T11/12/13/14 consume it; no reading admission | TC due-cutoff/readiness, evaluation-failure/expiry and invalid-candidate cases; TA delayed/failed worker; TN disabled-state cases |
| PUBLISHING | C:489 T11 only after valid correlated F outcome and readiness; one PENDING key/result; T15 succeeds, T16 fails/cancels, T17 expires; no provisional normal view | TC fence/expiry/key cases; TR lost reply/cancellation; TI recovery pending |
| DEGRADED | C:169 _degrade, called only by T07/09/10/12–14/16–17; retains snapshot and opens later slots, T10 continues incomplete operation; T08 can start complete ready recovery, only T15 clears recovery_pending | TC first/second/continued/partial/multiple misses; TW old failure evidence; TF five actual fault scenarios |

## All 19 authoritative transition rows

Internal helpers execute only under the single owner. Implicit structural guards
(e.g. `_open` implies a collecting context) are checked by reverse inspection and
reachable construction, not by corrupting private fields to manufacture coverage.

| ID | Inspected implementation/guard and destination | Relevant executed test evidence |
|---|---|---|
| T01 | C:405–424 consider INIT_OK, I + pending exact integer attempt; create epoch/t0=now+Delta/next=0, C | TC.startup_failure_retry_and_no_missed_slots_before_success; TC nominal; TI normal/startup |
| T02 | C:405–427 same startup correlation, INIT_FAIL leaves I, ready=false, no slot | TC startup failure/retry; TI.real_startup_failure_has_no_automatic_retry |
| T03 | C:428–433 RETRY only I without pending initialization; increment attempt, remain I | TC startup failure/retry; TN disabled-state families |
| T04 | C:179–210 calendar -> C:274–281 _open_slot only settled C/D; next due index establishes current k and increments next; same q | TC catch-up/fractional-calendar/nominal; external timer replay rejected |
| T05 | C:530–549 _reading; installed schema, current epoch/slot, open C/D window; canonical accumulator/idempotent duplicate/absorbing conflict; same q | TC.canonical_duplicates_and_absorbing_conflict_ignore_sequence; TC.reading_admission_at_cutoff_uses_owner_consideration_time; TF combined faults |
| T06 | C:352–365 incomplete/no breach from C; seal once, SUPPRESSED, retain C/history | TC.first_second_continued_miss_and_recovery_only_after_t15; TI incomplete/history |
| T07 | C:352–365 incomplete/any count >=2 from C; _degrade | TC same miss test and multiple sensors; TF.actual_silence_conflict_malformed_delay_and_recovery |
| T08 | C:370–374 complete and ready from C or D; allocate one evaluation and M | TC nominal/recovery; TI.real_pending_candidate_and_recovery_only_after_commit |
| T09 | C:366–369 complete but unready from C or D; NOT_RUN/SUPPRESSED, D | TC.due_cutoff_before_same_time_readiness_and_unready_complete_paths (D); TF.actual_heartbeat_loss_and_restoration_do_not_fake_freshness (C, zero misses) |
| T10 | C:352–365 incomplete from D irrespective of breach/reset details; resolve and retain D | TC continued/multiple/partial misses; TF.actual_silence_conflict_malformed_delay_and_recovery |
| T11 | C:465–490 exact internal evaluation identity/source, valid fixed-policy outcome, ready before E; resolve, allocate one publication key/PENDING, P | TC nominal/policy/invalid-candidate; TA delayed/failed policy; TI normal |
| T12 | C:482–485 same correlated successful evaluation while unready; resolve READY but SUPPRESSED, D | TC.due_cutoff_before_same_time_readiness_and_unready_complete_paths |
| T13 | C:473–478 matching EVAL_FAIL before E; ERROR/SUPPRESSED, ready=false, D | TC.evaluation_failure_or_expiry_does_not_increment_fresh_miss_counters; TA delayed/failed worker |
| T14 | C:376–388 _expire COMPUTING at E, ERROR/deadline, ready=false, D | TC evaluation expiry; TA worker expiry/reclamation |
| T15 | C:491–527 exact live PENDING publication key, owner-held eligible/fresh result, ready and final now<E including health expiry; atomic snapshot/receipt/consumption/C, clear recovery | TC final-clock/key/replacement/duplicate cases; TW.health_expiry_at_final_commit_sample_is_fenced; TR lost reply; TI/TF normal and recovery; TN post-await priority and FIFO |
| T16 | C:499–505 matching PUB_FAIL or mapped CANCEL before E; FAILED, key consumed, ready=false, D | TC.publication_failure_cancel_before_commit_and_late_commit_fenced; TR precommit fencing; TF unsuccessful recovery; TN late-arriving cancellation |
| T17 | C:382–388 _expire PUBLISHING at E; revoke, UNCONFIRMED, ready=false, D before next OPEN | TC.publication_expiry_precedes_next_open_and_external_outcome; fractional calendar; TR expiry |
| T18 | C:434–454 valid session/source/generation, production evidence via _health_value; C:212–221 owner-observed evidence expiry; readiness only, same q, no miss/recovery reset | TC readiness blocks live commit; TW timeout/provenance/post-failure restoration; TN invalid structure and priority; TF heartbeat loss/restoration |
| T90 | C:165–167 _reject reached through failed event/admission/correlation/final-time guards; same q/context after due timers | TC malformed/future/stale/wrong-key/timer replay tests; TN all five disabled-family contexts and invalid health; TA forged public evaluation |

## All 10 invariants

| Invariant | Inspected enforcement/reverse path | Bounded evidence |
|---|---|---|
| INV-01 | M.State exactly five; F.SENSORS fixed; only C writes q, no runtime member deletion | TC five_states; TN disabled-event contexts; actor/schema identity tests |
| INV-02 | _seal freezes all required sensors; T08 complete, T11 valid F/ready, T15 eligible/all FRESH/live key; no stale substitution | TC conflict/incomplete/invalid-candidate/fence; TI no-history/history; TF silence/conflict |
| INV-03 | _resolve rejects replacement; called only by cutoff/evaluation/compute expiry; frozen SlotResult; receipts/snapshot separate | TC nominal immutable result; timer replay, duplicate operation and expiry preserve result |
| INV-04 | _seal is sole post-construction miss-count writer; one seal per open cutoff; fresh resets independently | TC alternating/multiple; TW.independent_counter_resets_alternating_and_multiple_faults; TF actual counters |
| INV-05 | _cutoff branches T07/T10 for unusable inputs; T08 recovery requires complete+ready | TC partial return; TF continued silence/conflict/unsuccessful recovery; TI recovery health |
| INV-06 | T11 sole attempt allocator; T15 sole snapshot writer/normal commit increment; _matches/PENDING/expiry/failure fence consumes key | TC stale/duplicate/cancel/expiry; TR lost reply and read cancellation; TN new priority regression |
| INV-07 | _reading admits only current open context; malformed readings cannot poison V; _seal immutably snapshots FZ; no future buffer | TC cutoff/duplicate/conflict/wrong-context; actual malformed/delayed/future packets in TF |
| INV-08 | missing/conflict values absent from FZ; diagnostics preserve source slot/status/age; normal Observation never contains pending candidate | TC stale/unknown; TA normal view; TI no-previous/historical and pending candidate; TF historical health |
| INV-09 | _calendar_deadline selects one context; E=S_next using identical arithmetic; _advance expires before next OPEN and emits every overdue slot | TC catch-up/fractional calendar; TA owner-time admission; no overlapping publication/evaluation key |
| INV-10 | T15 checks owner readiness and health expiry at final monotonic sample without await; actor controls must precede queued commit | TW final-sample expiry; TA queued priority; TN post-await readiness/cancel and equal-priority FIFO |

## Reverse inspection: every state and semantic write path

Repository-wide searches for authoritative fields/assignments and direct `_core`
access were followed to these functions. This is a source inventory by inspection,
not an automatically proven alias analysis. No foreign component writes core state.

| Write path | Fields mutated and formal origin |
|---|---|
| C.__init__ (85–115) | Initial q=I; session/startup counters/open/ready/recovery/V/m/history/results/receipts/keys/snapshot defaults. Initial configuration, not an undocumented transition |
| C._degrade (169–172) | q=D, recovery=true, failure cause; called only by T07/09/10/12/13/14/16/17 branches |
| C._open_slot (274–281) | k/next/V/FZ/open; T04 only; no miss update or result/snapshot write |
| C._seal (283–317) | m/last/FZ/diagnostics/sealed_slot/quality/open; only _cutoff calls it once for T06–10 |
| C._resolve (319–340) | Append exactly one result, bounded 64-slot eviction and associated receipt eviction; T06/07/09/10/11/12/13/14. T15–17 never mutate SlotResult |
| C._receipt (342–350) | SUPPRESSED from ineligible resolution; PENDING from T11; FAILED from T16; UNCONFIRMED from T17; SUCCEEDED from T15. Counter changes are diagnostic |
| C._expire (376–388) | Clear evaluation or publication key; ready=false and D; T14/T17 only |
| C.consider startup (405–433) | Startup pending/attempt/session/origin/q/ready; T01/02/03 only |
| C.consider evaluation (465–490) | Consume evaluation; restore equivalent key on rejected invalid candidate; T11 allocates publication/P, T12/13 resolve D. Stable T90 semantic context preserved |
| C.consider publication (491–527) | T16 failure/cancel consumes key, D; T15 is sole non-constructor snapshot writer, normal commit increment and recovery=false writer, consumes key/C |
| C._reading (530–549) | V[s] canonical/CONFLICT accumulator, T05 only; invalid events T90 |
| C._health_value / _expire_health / consider READINESS | Validated evidence metadata/deadline; same-q T18 ready true/false; expiry derives a current-session observation, never a miss update or unconditional recovery |
| C._log / _reject / record_diagnostic / _now / claim | Revision/transition tail/counters, post-failure evidence floor, monotonic clock cache/uptime and owner binding. No extra q destination. T90 increments rejection diagnostics only |

`view`, `inspect`, `commit_status`, `advance` and `consider` can first service due
owner calendar/health events. Thus an observational request may cause legitimate
T04/T06–10/T14/T17/T18 before its reply; this is not a hidden read-side transition.
`evaluation_request`/`publication_offer` return immutable work and cannot commit.
A._evaluate delegates only fixed F over immutable data; A.run alone calls core.
R's `_publication` field is a helper Task, not C's authoritative operation key.
H holds heartbeat evidence, U holds transport status, and P builds response copies;
none of those is another FSM/snapshot owner. TaskGroup failure/forced shutdown
terminates the runtime outside its operational FSM and fabricates no sixth state.

## Guard partitions, event order and conditional progress

| Reachable partition inspected | Evidence and qualification |
|---|---|
| I: matching pending INIT success/failure; RETRY only after failure; wrong attempt/state rejected | TC startup case plus TN five reachable disabled-state contexts; no slot precondition on INIT |
| Calendar: C/D settled OPEN; open C/D cutoff; M/P unresolved expiry | TC nominal/miss/catch-up/fractional cases; external timer events always T90; private corruption of impossible open+P contexts is not counted as coverage |
| Cutoff C: incomplete/no breach, incomplete/breach, complete/ready, complete/unready; D: incomplete, complete/ready, complete/unready | T06/07/08/09/10 rows and tests above inspect all seven reachable branches; exactly one atomic seal is shared by branch selection |
| Readings: current/open/required/valid versus invalid epoch/slot/domain/topic, equal duplicate versus conflict | TC, installed-schema sensor tests and actual MQTT tests; just-before/at/after cutoff; no backdating or future buffering |
| Evaluation M: correlation/source failure, invalid candidate, valid ready/unready, failure, due expiry | TC and TA worker/forgery cases. Public actor.send forbids EVAL outcomes; the trusted direct core harness structurally checks a candidate but does not independently recompute F. Correct successful F is inspected at the fixed private worker/policy path |
| Publication P: exact pending key/fresh result/ready; cancel/failure; now<E versus at/after E; consumed/stale key | TC/TW/TR, TN new priority case and actual publication recovery. Defensive inconsistent private result/receipt states are unreachable under inspected public paths; no artificial coverage claimed by mutating them |
| Health: current epoch/source/generation; increasing sequence/times; fixed component set; stale/expired/future/invalid evidence; post-failure revision/time floor | TW and TN structure cases, TF heartbeat/reconnect. Old/future observations cannot restore readiness; a fresh T18 alone never clears recovery |
| Rejection in I/C/M/P/D and every unsupported event family | TN.disabled_event_families_preserve_each_reachable_state plus existing reading/context/key tests. T90 preserves semantic context after all due events, while diagnostics/revision may change |
| Dispatch and infrastructure refinement | Due calendar before external events; bounded controls before data/query; live priority merge before each reaction, including after heartbeat await; FIFO by serial, at most 32 reactions per turn and one prefetched control. S/U/B reject before owner routing; overflow counted or critical fail-stop; no foreign-thread Queue access |

All formal row/guard partitions and invariant enforcement paths were inspected.
This does **not** assert MC/DC, a branch-coverage percentage, all possible event
interleavings, all floating-point horizons or exhaustive continuous-value testing.
Tests sample boundaries and representative values; unreachable defensive guards are
inspection-only. Positive/negative paths above are cases, not a numerical proof target.

LIVE-01: due resolution is supported by catch-up/expiry tests under advancing
monotonic time, bounded backlog and fair owner servicing. LIVE-02: complete fresh
inputs and sustained readiness yield normal commit only when the fixed evaluation
and publication complete inside Delta-W; TI normal and TF recovery supply actual
broker/HTTP witnesses, while TA delay and TC expiry demonstrate premise failures.
LIVE-03: later whole-slot freshness plus readiness/success can recover D; continued
silence, failed preparation or unavailable components legitimately prevent it.
Noncooperative blocking can defeat progress; cancellation/async timeouts are not
hard preemption. No unconditional boot/recovery or wall-clock latency bound is inferred.

## Gaps, corrective action and inspection disposition

| ID / severity | Finding | Action and verification status |
|---|---|---|
| G08-01 / HIGH, implementation | A previously froze a sorted control batch; if a heartbeat reply awaited a full health queue, a newly queued readiness=false or cancellation could be considered after a held commit, contrary to Architecture section 5 ordering | Reproduced on baseline: both TN control cases failed (commit T15; cancel then T90). Corrected A.run to merge one prefetched item with live priority queue before every reaction, bounded to 32. Both now pass: READINESS T18 -> rejected commit T90, or CANCEL T16 -> T90; FIFO positive case still commits T15. No model amendment |
| G08-02 / MEDIUM, verification | No explicit cross-state disabled-family matrix or direct examples for several malformed health-structure guards | Five reachable-state test cases preserve semantic context across disabled families; five structural cases reject NaN/Inf, duplicate peer, boolean generation and future peer, then accept the unconsumed valid sequence. Added to TN; bounded empirical closure |
| G08-03 / LOW, documentation | Phase 05 preliminary mapping still described REST/watchdog as future and grouped invariants | Consolidated this file into current five-state/19-row/10-invariant forward and reverse mapping, preserving old Git revision and executed appendix; no duplicate compliance report/tool |
| G08-05 / MEDIUM, implementation | R._read caught RuntimeError/TimeoutError from both owner unavailability and projection defects as 503, whereas the approved API requires unexpected internal defects to be 500 | Reproduced with controlled internal exception: owner 503 passed, projection 500 failed (received 503). Narrowed the unavailable-owner catch to the mailbox round trip; projection defects use 500. All four TN error-origin/type cases now pass and receipts/commits stay unchanged |
| G08-04 / LIMITATION, open research scope | No exhaustive proof/state-space search, whole-platform fault guarantee, approved timing experiment or full observational-equivalence result | Explicit scope limit, not a hidden PASS or implementation fix. Phase 08 inspection/testing only; Phase 09/10 work and DEC-11/12 remain open |

The application corrections are G08-01 and G08-05; no undocumented control state, sensor
membership change, additional transition row or authoritative foreign writer was
found. All identified normative guard families have an inspection disposition;
remaining limits above are stated rather than converted into proof claims.

## Representative executed fake-clock traces

The tables below are generated from the current deterministic owner implementation.
They are test executions under chosen logical times, not real city measurements
or a performance experiment. Common Delta=10, W=8, t_ready=-10, t0=0.

Individual T05 admissions are omitted below for compactness; complete slots used
all three values at their slot start, and miss slots omitted PM2.5. The tests retain
and inspect T05 entries explicitly. No omitted admission was backdated.

### A. Normal immutable resolution and confirmed commit

| ID | Event | Source -> destination | Context slot | Considered time | Scheduled time | Reason |
|---|---|---|---|---|---|---|
| T01 | INIT_OK | INITIALISING -> COLLECTING | None | -10 | — | — |
| T04 | OPEN | COLLECTING -> COLLECTING | 0 | 0 | 0 | — |
| T08 | CUTOFF | COLLECTING -> COMPUTING | 0 | 8 | 8 | — |
| T11 | EVAL_OK | COMPUTING -> PUBLISHING | 0 | 8 | — | — |
| T15 | PUB_OK | PUBLISHING -> COLLECTING | 0 | 8 | — | — |

Final: q=COLLECTING, misses=(0, 0, 0), snapshot slot=0, health=OK.

### B. First miss, second miss and whole-slot recovery

| ID | Event | Source -> destination | Context slot | Considered time | Scheduled time | Reason |
|---|---|---|---|---|---|---|
| T01 | INIT_OK | INITIALISING -> COLLECTING | None | -10 | — | — |
| T04 | OPEN | COLLECTING -> COLLECTING | 0 | 0 | 0 | — |
| T08 | CUTOFF | COLLECTING -> COMPUTING | 0 | 8 | 8 | — |
| T11 | EVAL_OK | COMPUTING -> PUBLISHING | 0 | 8 | — | — |
| T15 | PUB_OK | PUBLISHING -> COLLECTING | 0 | 8 | — | — |
| T04 | OPEN | COLLECTING -> COLLECTING | 1 | 10 | 10 | — |
| T06 | CUTOFF | COLLECTING -> COLLECTING | 1 | 18 | 18 | — |
| T04 | OPEN | COLLECTING -> COLLECTING | 2 | 20 | 20 | — |
| T07 | CUTOFF | COLLECTING -> DEGRADED | 2 | 28 | 28 | — |
| T04 | OPEN | DEGRADED -> DEGRADED | 3 | 30 | 30 | — |
| T08 | CUTOFF | DEGRADED -> COMPUTING | 3 | 38 | 38 | — |
| T11 | EVAL_OK | COMPUTING -> PUBLISHING | 3 | 38 | — | — |
| T15 | PUB_OK | PUBLISHING -> COLLECTING | 3 | 38 | — | — |

Final: q=COLLECTING, misses=(0, 0, 0), snapshot slot=3, health=OK.

### C. Expiry before next OPEN and late acknowledgement

| ID | Event | Source -> destination | Context slot | Considered time | Scheduled time | Reason |
|---|---|---|---|---|---|---|
| T01 | INIT_OK | INITIALISING -> COLLECTING | None | -10 | — | — |
| T04 | OPEN | COLLECTING -> COLLECTING | 0 | 0 | 0 | — |
| T08 | CUTOFF | COLLECTING -> COMPUTING | 0 | 8 | 8 | — |
| T11 | EVAL_OK | COMPUTING -> PUBLISHING | 0 | 8 | — | — |
| T17 | EXPIRE | PUBLISHING -> DEGRADED | 0 | 10 | 10 | UNCONFIRMED |
| T04 | OPEN | DEGRADED -> DEGRADED | 1 | 10 | 10 | — |
| T90 | PUB_OK | DEGRADED -> DEGRADED | 1 | 10 | — | WRONG_CONTEXT |

Final: q=DEGRADED, misses=(0, 0, 0), snapshot slot=unavailable, health=DEGRADED.
