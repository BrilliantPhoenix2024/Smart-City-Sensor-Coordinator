# Operational watchdog, staleness and recovery

Phase 07 implements the approved [Architecture v1.0](architecture/system_architecture.md)
health refinement of [FSM v1.0](formal/fsm_specification.md). Both references and
the five [GET contracts](rest_api.md) remain unchanged. No additional application
actor, FSM state, service, dependency or competing sensor-miss counter.

## Queue ownership and health monitoring

The existing `LifecycleObserver` is the sixth actor and now performs operational
watchdog checks. Every **0.25 seconds** it sends immutable HealthProbe messages to
the existing three subscriber control mailboxes, coordinator control lane and REST
priority inbox. Each actor replies from its own dispatcher with a Heartbeat through
the existing bounded health queue. No network thread touches asyncio queues or
application state. A separate timer cannot forge a healthy heartbeat for a stalled
actor. A live dispatcher is not evidence that an unobserved physical fault is absent.

| Message | Provenance/data contract |
|---|---|
| HealthProbe | Epoch (null only during bootstrap), increasing correlation sequence; addressed through one actor's queue-only method |
| Heartbeat | Epoch, component, transport generation, matching probe sequence, finite monotonic observation time, health boolean, owner revision where applicable |
| HealthObservation | Increasing observation sequence/time, immutable per-component evidence tuple and coordinator heartbeat revision; Event READINESS carries current epoch and configured lifecycle source/generation |

At most one unanswered probe per component is retained. It can be superseded after
**1 second**, or on an observed subscriber transport change to obtain post-SUBACK
evidence. The superseded response is fenced by sequence. Old epochs, generations,
unmatched/consumed probes and stale/future/malformed heartbeat times cannot restore
health. Disconnection status prevents an older healthy heartbeat from hiding a
current failed transport. The startup barrier requires SUBACK-ready statuses and
responsive healthy components, including the owner, REST publisher and watchdog.
After INIT_OK all bootstrap probes are invalidated; new probes use SessionInfo's
epoch. Failed startup remains INITIALISING without automatic RETRY.

The watchdog reports evidence; **the coordinator computes readiness**. The production
runtime requires the complete fixed component set and rejects bare boolean bypasses.
It checks epoch/source/generation, strictly newer observation sequence, nondecreasing
observation/component times and generations, finite nonfuture timestamps and an
owner revision that cannot refer to the future. Evidence aged **at least 1 second**
is unhealthy. Evidence predating a computation/publication failure cannot restore
readiness: the coordinator heartbeat revision and REST preparation observation must
reach the owner's failure fence. A successful later REST probe validates its basic
JSON preparation/dispatcher capability; it never commits or retries old work. A
persistent injected preparation failure can therefore fail the next recovery too.

The owner schedules the earliest peer/watchdog expiry alongside its formal calendar.
Watchdog silence also expires readiness, even when no fresh report arrives. Due
OPEN/CUTOFF/EXPIRE reactions retain their formal priority; timeout observation uses
existing T18(false), not an invented timeout state. Before T15, the final monotonic
sample also checks health expiry. Validation and snapshot installation still contain
no await, external call or independent commit. Recovery_pending remains set until
successful T15; a fresh heartbeat, zero miss counters or entry into COMPUTING or
PUBLISHING cannot announce full recovery.

Health queue 32, owner controls 32, subscriber control reserves 8 and REST inbox 64
are unchanged. Critical delivery has the existing 0.1-second enqueue budget; loss
raises component failure to TaskGroup and closes normal service. Query saturation
still returns 503. Polling/progress depends on cooperative scheduling and bounded
work; this is not instantaneous detection, a hard real-time bound or process-crash
tolerance. The watchdog itself is supervised by TaskGroup; its silence is also
detected by the owner evidence deadline. Shutdown closes admission and cancels/joins
the watchdog before sealing peer mailboxes, then retains existing attempt fencing,
producer cleanup, subscriber grace and network-thread joins.
Cancelled off-loop transport calls are shielded until the bounded call finishes,
including repeated cancellation. A concurrent transport error is consumed during
that join and the original CancelledError propagates; shutdown cannot resume
simulation by mistaking cancellation for a recoverable publication failure.

## Fault behavior and running scenarios

Use the [existing loopback demo](rest_api.md#install-and-execute):

```text
python -m smart_city.api --slots 20 --seed 42 --scenario silence
python -m smart_city.api --slots 20 --seed 42 --scenario delay
```

Silence/delay consume the same independent seeded logical draws and never repair a
sealed slot. First miss suppresses normal output and exposes UNKNOWN or STALE data;
the last confirmed snapshot, when present, stays historical. A second consecutive
miss by any required sensor enters DEGRADED. Fresh inputs reset only their own
counter. Alternating/multiple faults never remove required membership. Continued
incomplete slots resolve without normal publication, including during DEGRADED.

The integrated simulators now catch expected ConnectionError/TimeoutError from
their existing bounded Paho publisher, record PUBLISH_FAILED transport diagnostics
and continue future absolute releases. `simulate` records an explicit failed outcome
when its publish callback returns False; normal callbacks returning None retain
their existing behavior. RNG draws/slot identities do not shift. No uncontrolled
catch-up or successful broker-receipt claim. An in-flight PUBACK timeout may also
cause later releases to expire under the existing scheduler. Unexpected defects,
critical queue failures and startup failures still propagate rather than being hidden.
The production demo does not terminate or restart an external broker automatically.

Subscribers reconnect/re-SUBACK with a new transport generation. Owner epoch and
fixed sensor set remain unchanged within this process. Fresh readiness can enable
the next complete slot's evaluation, but successful T15 alone clears recovery.
Precommit publication failures remain T16, expiry remains T17/UNCONFIRMED and stale
attempts remain T90. Historical snapshots may coexist with DEGRADED/503 health;
no previous snapshot means city/status 503 and snapshot=null. Missing inputs never
become fresh through HTTP, reconnect or heartbeat restoration.

## Representative executed local traces

These are actual selected Windows/Mosquitto 2.1.2/HTTP test runs, not hypothetical
examples or latency experiments. Tests used Delta=1.5 seconds, W=0.8 seconds and
the normal monotonic scheduler. Manual fault stimuli use fixed validated values;
the integrated-simulator tests use the unchanged seeded sources (base seed 42).
Slot numbers in restart recovery depend on reconnect scheduling and may differ in
other runs. Assertions concern the formal relationships, not that incidental index.

| Actual run / slot | Observed transition/result | HTTP health / confirmed snapshot |
|---|---|---|
| Silence/conflict, 0 | T08 → T11 → T15, misses [0,0,0] | OK / slot 0 |
| Same run, 1 | T06, air first miss [0,1,0] | WARNING / historical slot 0 |
| Same run, 2 | T07, malformed air payload rejected, [0,2,0] | DEGRADED / historical slot 0 |
| Same run, 3 | T10, delayed old-slot reading T90, [0,3,0] | DEGRADED / historical slot 0 |
| Same run, 4 | T10, noise conflict [0,0,1]; future traffic T90 | DEGRADED / historical slot 0 |
| Same run, 5 | Reordered/duplicate valid readings, T08 → T11 → T15 | OK / slot 5 |
| Publication run, 1 | T16 after normal slot 0 | DEGRADED / historical slot 0 |
| Same run, 2 | Recovery pending in PUBLISHING/503; stale slot-1 attempt T90, then another T16 | DEGRADED / historical slot 0 |
| Same run, 3 | T08 → T11 → T15 after fresh readiness | OK / slot 3 |
| Broker restart run | T06(slot 1), T07(2), T10(3), T15(4); re-SUBACK generations >=2, same epoch | DEGRADED then OK / slot 0 then 4 |
| Heartbeat-loss run | Real MQTT readings continue; readiness expires, complete slot 1 uses T09 with all miss counters zero; slot 2 T15 | DEGRADED then OK / slot 2 |
| Integrated simulator/broker run | Six publication drops observed before restart, T06(1), T07(2), T10(3), T15(4); producers remain running | DEGRADED then OK / slot 0 then 4 |

Sources: [actual-network tests](../tests/integration/test_resilience.py),
[deterministic watchdog/counter tests](../tests/unit/test_watchdog.py) and the
preserved [core regression cases](../tests/unit/test_coordinator.py). Selected
tests emit concise `PHASE07_TRACE` JSON with observed HTTP checkpoints and owner
transition IDs. During local verification five unique records were also retained
under ignored `.cache/phase07-fault-traces`; the current verification also captured
five records in a separate unique `.cache/phase07-verification-*` directory.
Earlier records are preserved. These are local test outputs, not new publication
manifests. Reproduce traces with:

```text
python -m pytest -q -s tests/integration/test_resilience.py
python -m pytest -q tests/unit/test_watchdog.py
```

No broker/HTTP mocks substitute for these integration cases. Broker restart tests
terminate only the fixture's owned temporary loopback subprocess and clean up its
replacement. Full model-to-code inspection, performance/repetition planning and
cross-execution hyperproperty analysis remain Phases 08–10. No resilience claim
extends to untested partitions, security attacks, noncooperative blocking, durable
restart, distributed deployment or real urban measurements.
