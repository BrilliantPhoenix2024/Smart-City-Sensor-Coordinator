# Coordinator FSM/SR Implementation and Preliminary Traceability

Phase 05, conditionally approved for publication; acceptance requires hosted CI. The [approved FSM v1.0](formal/fsm_specification.md) and
[Architecture v1.0](architecture/system_architecture.md) are normative, unchanged.
This document maps the implementation to them; it does not amend scientific choices
or replace the later full bidirectional Phase 08 inspection.

## Implementation and bounded ownership

- [core.py](../src/smart_city/coordinator/core.py): synchronous, non-awaiting owner
  reactions, calendar, admission, seal/counters, immutable results, receipts and
  authoritative in-memory snapshot. Direct use is a trusted fake-clock test driver.
- [actor.py](../src/smart_city/coordinator/actor.py): single owner task, existing
  IngressPorts.readings queue, control PriorityQueue(32), query Queue(32) and
  publication-test offers Queue(64). At most one receive waiter per lane and one
  current evaluation helper are tracked/joined; no parallel per-reading handlers.
- [messages.py](../src/smart_city/coordinator/messages.py): frozen values and keys;
  [policy.py](../src/smart_city/coordinator/policy.py): approved demo-threshold-v1,
  canonical traffic/air_quality/noise order, ALERT iff traffic>=20, PM2.5>=35 or
  noise>=70. These synthetic demonstration thresholds are not regulatory values.

The actor claims the core; its public core methods reject another task/thread.
Other components use send/view/commit_status mailboxes. Python private attributes
are not a hostile-code security boundary. Queues/reply Futures are transport
resources, not shared mutable FSM state. No new dependency/framework/CLI is added.
Existing sensor/subscriber code, schema, broker configuration and locks are reused.

INIT outcomes are controlled lifecycle messages correlated to startup attempt.
READINESS additionally requires the current epoch and an explicitly configured
source/generation (test-control/1 by default in this Phase 05 harness). An empty
trust map permits no readiness source. This is not a production watchdog or a
six-component startup-health implementation. Each production session must create
a fresh owner/epoch/ports and later use approved component observations.

The fixed evaluation worker receives only immutable frozen readings/key, executes
F once if not cancelled/faulted, and posts an internal correlated outcome. A test
only evaluation_gate may delay or fail before F, never substitute a successful
policy. Public control calls cannot inject EVAL_OK/EVAL_FAIL; the data lane accepts
only existing ValidatedReading messages. The core's trusted direct-test interface
assumes its internal evaluation event came from that worker, and checks key,
candidate shape/policy ID and exact frozen input correspondence. It does not
recompute F as a second invocation. Policy truth is inspected/tested at the fixed
worker/policy path, not established by accepting arbitrary external candidates.

## Calendar, results and commit boundary

Defaults remain Delta=1s/W=0.8s. T01 establishes t0=t_ready+Delta. OPEN/CUTOFF/EXPIRE
come from the owner calendar, never an external timer replay. E_k is calculated as
S_(k+1), so expiry/release ties use identical floating-point arithmetic. Comparisons
are strict, without epsilon grace: a cutoff reading or expiry-time commit is late.
Binary floating-point/monotonic scheduling assumptions remain explicit; there is
no hard real-time claim or assertion about arbitrary unrepresentable horizons.

Due timers precede all considered events. Catch-up emits every index; actor timer
batches yield after 32 reactions when needed without processing external inputs
before due events. A previously popped control plus the bounded queue backlog are
sorted together: readiness/cancellation/lifecycle precede evaluation/commit, FIFO
within priority. Ordinary data and queries cannot bypass the due calendar.

Readings are revalidated/normalized by the existing installed-schema decoder at
owner consideration time. Identical canonical values are idempotent independent
of sequence; distinct valid values produce an absorbing conflict. Invalid data
never poisons a valid value. Incomplete slots do not invoke F. Only cutoff changes
miss counts or last usable samples, once per slot, independently per sensor.

Each resolution creates one frozen SlotResult; receipt changes never edit it.
Results/receipts retain the approved 64-slot ring, transitions a bounded 256-event
inspection tail, and latest usable sensor values/snapshot independently. Forgotten
attempts return NOT_RETAINED, never a false NEVER_COMMITTED. No experiment dataset
retention decision is made here; later phases must retain their required raw data.

Publication is a controllable test port: consume PublishOffer, then send PUB_OK,
PUB_FAIL or CANCEL with its exact key. PUB_OK requests the owner transaction;
it cannot supply/replace the owner-held candidate. After due timers and control
ordering, the owner checks current epoch/slot/state, live pending key, readiness,
fresh input/result eligibility and final monotonic time < E. That successful last
clock sample is the T15 linearization point; snapshot/receipt/consumption/state/
revision are installed without await before another observer can run. If that
sample reaches E, advance expiry/next OPEN and reject instead. No earlier queued
acknowledgement timestamp can authorize a late commit.

CANCEL before commit/expiry maps to PUB_FAIL/T16, FAILED and a fenced key. At E,
T17/UNCONFIRMED wins; after T15, cancellation/duplicate outcomes take T90 and cannot
undo success or allocate a retry. commit_status retrieves retained outcomes even
if the original reply was lost. Queue saturation/control delivery failure raises
through existing supervision; termination is outside the operational FSM, never
a sixth state or a fabricated SlotResult. Conditional progress assumes fair
servicing, bounded backlog and cooperative evaluation/cancellation.

view returns only immutable confirmed snapshot and explicit current diagnostics,
source slot/age and recovery_pending. Pending candidates are confined to trusted
inspect/test offers, not the normal view. A stale snapshot stays distinguishable;
missing values are absent, sensor history is STALE/UNKNOWN, and undefined ages
are None. Fresh per-sensor history can advance even when publication fails.
Recovery health remains RECOVERING through T08/T11 and clears only at T15. These
are owner diagnostic labels, not another control state or a production REST API.

## Preliminary model-to-code map

The transition table remains authoritative. Tests are in
[test_coordinator.py](../tests/unit/test_coordinator.py) and
[test_coordinator_actor.py](../tests/unit/test_coordinator_actor.py).

| Formal row | Implementation / principal guard | Representative test |
|---|---|---|
| T01 | core.consider INIT_OK, matching pending startup; create epoch/origin | startup_failure_retry; nominal_trace |
| T02 | core.consider INIT_FAIL, same startup correlation | startup_failure_retry |
| T03 | core.consider RETRY, INITIALISING and no pending attempt | startup_failure_retry |
| T04 | advance -> _open_slot, expected next index, settled context; assign current slot | nominal_trace; catchup; fractional_calendar |
| T05 | consider -> _reading, schema/epoch/current open window; canonical accumulator | canonical_duplicates; reading_admission |
| T06 | _cutoff incomplete/no breach, normal source | first_second_continued_miss |
| T07 | _cutoff incomplete with any consecutive count>=2, normal source | first_second_continued_miss; multiple_sensor_misses |
| T08 | _cutoff complete and ready; allocate one evaluation key | nominal_trace; recovery_only_after_t15 |
| T09 | _cutoff complete/unready, resolve NOT_RUN/SUPPRESSED | due_cutoff_before_same_time_readiness |
| T10 | _cutoff incomplete in DEGRADED; continue collection | first_second_continued_miss; multiple_sensor_misses |
| T11 | consider internal EVAL_OK; matching fixed worker result, ready, before E | nominal_trace; approved_policy_thresholds |
| T12 | same correlated EVAL_OK while unready; no attempt | due_cutoff_before_same_time_readiness |
| T13 | correlated evaluation failure before E | evaluation_failure_or_expiry; delayed_or_failed_fixed_policy_worker |
| T14 | _expire unresolved computation at E | evaluation_failure_or_expiry; delayed_or_failed_fixed_policy_worker |
| T15 | consider PUB_OK, final live owner fence and atomic install | final_clock_guard; commit_request_cannot_replace; owner_queues |
| T16 | consider PUB_FAIL / mapped CANCEL; live pending key before E | publication_failure_cancel; queued_readiness_or_cancellation |
| T17 | _expire unconfirmed publication; revoke before next OPEN | publication_expiry; fractional_calendar |
| T18 | consider READINESS with current-session provenance; no recovery/reset | readiness_blocks_live_commit; untrusted_readiness |
| T90 | all unmatched/malformed/stale/repeated events; diagnostic only after due timers | malformed_wrong_epoch; wrong_evaluation_identity; stale_wrong_keys |

| Invariant | Implementation / bounded evidence |
|---|---|
| INV-01, INV-09 | State enum exactly five, fixed SENSORS, calendar/current key; five_states, catchup, expiry/OPEN tie tests |
| INV-02, INV-08 | _seal/FRESH guards, missing values absent, immutable diagnostics/normal view; incomplete, conflict, staleness and no-snapshot tests |
| INV-03, INV-07 | _resolve uniqueness, frozen values, canonical admission, no external seal/release replay; immutable result/T90 semantic-preservation tests |
| INV-04, INV-05 | _seal-only counters and _cutoff branches; independent resets, multiple sensors, partial/whole recovery tests |
| INV-06, INV-10 | exact operation key/pending receipt, final deadline/readiness fence, cancellation and consumed attempts; duplicate commit and actor priority/owner-access tests |

This is preliminary inspection plus finite tests, not exhaustive state-space or
hyperproperty proof. Full reverse write-path/test coverage inspection is Phase 08;
REST, production watchdog and full broker-to-city-status integration remain later.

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
