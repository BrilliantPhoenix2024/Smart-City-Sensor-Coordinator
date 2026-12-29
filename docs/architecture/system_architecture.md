# System Architecture and Communication Protocol

Version **1.0 — APPROVED DESIGN**, 2026-12-29. Starting baseline:
`4c7c1918d64c814b090dd700bb660dac14f0ef29`.
The [approved FSM v1.0](../formal/fsm_specification.md) is normative and unchanged.
The user approved DEC-07, DEC-08, DEC-09 and only the Phase 02 subset of DEC-10,
subject to the four closure clarifications incorporated below. Numeric design
defaults are approved within this scope, not measurements or amendments to the
FSM's parameterized time. Candidate package versions still require installation
and compatibility verification in their designated implementation phases.
No actor, sensor, adapter, coordinator or HTTP application is implemented here.

## 1. Minimal topology and ownership

One Python 3.13 process, one asyncio event loop and one ASGI worker host six
independent long-lived actor tasks. Three simulated publishers and a local
Mosquitto process are external to these six service roles. Simulators may run
as separate tasks in the local demonstration process to share an immutable session
description; they still exchange readings through an actual broker. No database,
cloud service, distributed actor framework or outbound HTTP publishing service.

```mermaid
flowchart LR
    S["Three simulated MQTT publishers"] --> B["Local Mosquitto"]
    B --> T["Traffic subscriber actor"]
    B --> A["Air-quality subscriber actor"]
    B --> N["Noise subscriber actor"]
    T -->|"ValidatedReading"| C["SR coordinator actor<br/>sole FSM and snapshot owner"]
    A -->|"ValidatedReading"| C
    N -->|"ValidatedReading"| C
    C -->|"PublishOffer"| P["REST publisher actor"]
    P -->|"CommitRequest / ReadView"| C
    C -->|"CommitReply / immutable view"| P
    H["HTTP client"] --> F["FastAPI async routes"]
    F -->|"ApiRequest"| P
    P -->|"ApiReply"| F
    F --> H
    W["Health watchdog actor"] -->|"HealthObservation"| C
    C -->|"Heartbeat / HealthView"| W
    T -.->|"SubscriberStatus"| W
    A -.->|"SubscriberStatus"| W
    N -.->|"SubscriberStatus"| W
    P -.->|"PublisherStatus"| W
```

Arrows denote message transfer, not shared dictionaries. Timer/evaluation helper
tasks and the ASGI lifespan supervisor are not additional application actors.

| Actor | Owns mutable state/resources | Mailbox/API responsibility | Forbidden ownership |
|---|---|---|---|
| Traffic subscriber | Traffic Paho client lifecycle, validation/rejection statistics and bridge resource | Receive raw traffic envelopes; validate; send immutable ValidatedReading and health observations | No FSM, miss counter, snapshot or current-slot assignment |
| Air-quality subscriber | Same responsibilities for air_quality only | Independent mailbox/task/client; exact air topic binding | No reading selection or retrospective slot repair |
| Noise subscriber | Same responsibilities for noise only | Independent mailbox/task/client; exact noise topic binding | No mutable application data shared with other subscribers |
| SR coordinator | Epoch/slot calendar, q, readiness, V/FZ, per-sensor misses, immutable results, attempt lifecycle, receipts, **confirmed snapshot**, owner revision and aggregate counters | Serialize FSM events; evaluate/expire work; make fenced commits; produce consistent immutable views | No blocking broker/HTTP calls; no state writes delegated to foreign callbacks |
| REST publisher | HTTP request correlation, bounded pending reads and presentation preparation for one PublishOffer | Independent actor receives publication offers; requests commit from owner; serves mailbox-based read projections to FastAPI | No independently writable authoritative snapshot, FSM or commit fence |
| Health watchdog | Latest component heartbeats, observation times and health evidence | Poll/check components; send provenance-tagged HealthObservation; never perform FSM transitions | No authoritative miss counters, timeout transitions or recovery decisions |

The REST publisher still has its required independent task, inbox, lifecycle and
publication responsibility. It prepares the normal representation and initiates
the logical commit request; the coordinator is the sole commit authority. This
satisfies actor separation without introducing a second unfenced normal publisher.
An immutable reply is a copy/value, not a reference to the owner's mutable state.
Queues, reply futures and bridge locks are transport/synchronization resources;
they do not authorize shared mutable FSM, snapshot or sensor-selection state.

## 2. Lifecycle, readiness and cancellation

FastAPI lifespan owns a standard asyncio.TaskGroup for the six actor tasks and
bounded helper tasks. Start actor mailboxes, then broker clients and health checks.
The lifespan may yield once these local tasks are alive while broker startup is
pending; /health then exposes STARTING/503. INIT_FAIL remains a readable diagnostic
in INITIALISING rather than falsely reporting broker readiness.
Each subscriber reports ready only after successful connection **and SUBACK** for
its exact topic. A startup attempt completes only after all three subscriptions,
REST publisher, policy configuration and watchdog are ready. The coordinator
alone emits matching INIT_OK/INIT_FAIL for that attempt. Approved startup timeout:
5 seconds; an unavailable broker yields explicit INITIALISING failure, not PASS.
FSM RETRY remains explicit; transport reconnect does not invent an FSM retry.

After INIT_OK, distribute immutable SessionInfo(e,t0,Delta,W,protocol_version) to
local simulators; t0 remains t_ready+Delta. No producer mutates this description.
Freshness never uses producer wall-clock time. No slot starts before its owner
release. Approved demonstration defaults Delta=1 second, W=0.8 seconds require
later budget tests; the normative inequalities remain 0<W<Delta.

Watchdog check interval 0.25 seconds and heartbeat timeout 1 second are approved
operational design defaults, not replacements for the slot cutoff. Effective readiness
is computed **by the coordinator** from current-session component evidence and
its own policy/publication status. Missing/failed evidence sets it false through
T18; restoration does not recover DEGRADED without the approved complete-slot path.
Silence/missed readings are counted only at cutoff, never by the watchdog.

Recovery is not complete merely because T08 leaves DEGRADED for COMPUTING or T11
enters PUBLISHING. The owner records the diagnostic boolean recovery_pending on
entry to DEGRADED, retains it through recovery computation/publication and clears
it **only on successful T15** (initially false in a new session). This is derived
health bookkeeping, not a sixth control state, transition guard or independent
watchdog decision. While recovery_pending remains true, /health cannot return OK
or 200, even with ready=true and miss counters reset. A failed recovery retains it.

Shutdown stops accepting new HTTP requests and publication offers, stops simulator
production, and sends ordered stop/cancel messages. The owner fences live attempts
before their tasks are stopped. Drain bounded mailboxes, call Queue.shutdown with
normal draining and task_done/join, and impose an overall approved 2-second stop
budget. Then cancel remaining tasks, await them, disconnect Paho and join its
network threads off the event-loop thread. Never swallow CancelledError or leave
untracked fire-and-forget tasks. A crash/forced termination does not fabricate a
completed SlotResult, durable snapshot or sixth FSM state. Persistence is out of scope.

Cancelling an HTTP read cancels that request's reply interest only. CancelAttempt
is a publication-attempt command, not a new FSM event or an evaluation cancellation.
The owner services due timers first, then maps it to the existing semantics:

| Owner-observed situation | Formal mapping and result |
|---|---|
| Matching PENDING publication in PUBLISHING before E, not committed | Known local cancellation maps to PUB_FAIL/T16, reason CANCELLED: atomically fence the attempt, set receipt FAILED and ready=false, retain snapshot, enter DEGRADED. No cancelled attempt can later pass T15 |
| Deadline E already due without confirmed success | EXPIRE/T17 wins first: revoke and record UNCONFIRMED; the late cancellation uses T90 and cannot relabel that receipt |
| T15 already confirmed | T90 rejection of the completed operation; return known SUCCEEDED if retained, without rollback, new attempt or readiness change |
| Wrong epoch/key, no allocated attempt or otherwise unmatched | T90; preserve semantic context and report rejection (NOT_RETAINED does not assert no historical commit) |

Task.cancel alone is not an acknowledged logical cancellation or a receipt. A
CancelAttempt is accepted only when the owner performs its T16 reaction; enqueue
success alone is not acceptance. If T15 linearized first it remains committed.
Matching evaluation failure/cancellation, when applicable, uses EVAL_FAIL/T13;
its due deadline uses T14, not a publication CancelAttempt. A fresh epoch on
restart rejects all prior-session work, including delayed callbacks.

## 3. MQTT and machine-readable payload contract — approved DEC-07

| Sensor / exact identity | Exact topic | Value/unit | Approved validation domain |
|---|---|---|---|
| traffic | smartcity/sensors/traffic/readings | Integer vehicles/slot | 0–100000 vehicles in one logical Delta |
| air_quality | smartcity/sensors/air_quality/readings | Number ug/m3 | 0–5000 simulated PM2.5 micrograms per cubic metre |
| noise | smartcity/sensors/noise/readings | Number dB | 0–200 simulated noise level |

The identity set refines approved formal membership; topic strings and bounds are
approved Phase 02 choices. These are simulation validation domains, not calibration or public
health standards. Topic and payload identity must match exactly; no wildcard data
subscription or silent coercion. Each required sensor remains a member when silent.

[sensor_reading.schema.json](../protocols/sensor_reading.schema.json) is one
Draft 2020-12 schema with three exclusive identity/value/unit branches. Required
fields: schema_version="1.0", epoch, slot_id, sensor_id, sequence, value and unit.
Epoch is a 32-character lowercase hexadecimal session token; slot/sequence are
integers 0..9007199254740991. sequence is diagnostic metadata, **not** a winner
selection rule. Unknown fields and mismatched units/types are rejected. No timestamp
is needed on this minimal wire contract. Schema/version changes need review.

Illustrative traffic payload, not a measured reading:

```json
{"schema_version":"1.0","epoch":"00000000000000000000000000000001","slot_id":0,"sensor_id":"traffic","sequence":0,"value":12,"unit":"vehicles/slot"}
```

Before schema validation enforce payload <=1024 UTF-8 bytes, strict JSON object
parsing, no duplicate keys, no NaN/Infinity and finite decoded numbers. Reject
booleans as numeric readings. Mathematically integral traffic numbers (12 and 12.0)
normalize to the same canonical integer; strings and booleans are not coerced.
JSON Schema alone does not impose byte limits or
perform the epoch/clock/topic checks. The subscriber validates structure/domain;
the coordinator alone decides epoch, slot, deadline and canonical conflict status.

Use MQTT 3.1.1 over TCP, approved localhost port 1883, QoS 1 for publication and
subscription, retain=false, clean_session=true and keepalive=30 seconds. QoS 1
permits duplicate delivery; it is not application exactly-once. Subscribers reject
retained deliveries; publishers never retain readings. Start Mosquitto with an
explicit loopback-only listener, persistence disabled and an approved maximum MQTT
packet size 2048 bytes. A localhost-only demonstration may allow anonymous access;
binding a public interface requires separately approved authentication/security.
No production security or multi-host deployment is claimed.

Clients use unique bounded IDs such as scc-sub-traffic-<run-fragment> and one client
per subscriber. Subscribe again on every successful reconnect and confirm SUBACK.
Approved reconnect backoff doubles from 1 to 8 seconds; stop it during shutdown.
Clean sessions deliberately avoid broker offline backlog. Paho may still retransmit
outgoing QoS messages after reconnect: all current-key duplicates use the approved
canonical policy, old epoch/slot messages are rejected and no old publish is treated
as recovery. Approved outgoing queue limit 16, inflight QoS limit 4; neither is an
incoming application queue bound. An unsuccessful publish enqueue is a recorded
transport failure, not proof of broker receipt or a normal snapshot commit.

At the coordinator, identical canonical values are idempotent and distinct valid
values for the same sensor/epoch/slot yield absorbing CONFLICT. Canonical equality
uses the validated value/unit and key, not sequence, receipt order or DUP flag.
A compact representation (unset, one value, CONFLICT) may refine V without storing
an unbounded conflicting set; no arbitrary winning value is exposed after conflict.
No early close, future buffering, late repair or admission based on broker timestamps.

## 4. Typed internal contracts and bounded mailboxes — approved DEC-09

Contracts below describe future frozen dataclasses/immutable tuples, not implemented
Python classes. Identities include epoch, slot and operation where applicable;
never add a blanket active-slot requirement to OPEN, startup or READINESS.

Type vocabulary: Epoch is the 32-hex string; SlotId is a nonnegative integer;
SensorId is the traffic/air_quality/noise literal union. Wire IDs stay within the
schema bounds. OperationKey is (epoch,slot,kind,ordinal), kind EVALUATION or
PUBLICATION; ordinal=1 because each has one operation per slot. QueryId and
owner_revision are monotonic nonnegative process-local integers. Deadline/observation
times are finite monotonic floats on this event loop. CanonicalReading is immutable
(sensor,value,unit); a candidate is (policy_id,city_condition,three ordered readings).
ReplyHandle is asyncio.Future[immutable reply] used only for synchronization;
requesting actors never obtain mutable owner storage through it. Status/reason
fields are closed string enums, not arbitrary executable payloads.

| Message | Required logical fields / source -> destination | Meaning and rejection |
|---|---|---|
| StartupOutcome / RetryInitialization / Stop | startup attempt, component, outcome-or-reason; lifecycle source -> owner/actors | No invented epoch requirement before INIT_OK; retry remains explicit and correlated |
| SessionInfo | e,t0,Delta,W,protocol_version; owner -> local components | Immutable session bootstrap; no writable clock sharing |
| RawEnvelope | connection_generation, topic, payload bytes, retained flag; bridge -> subscriber | Bounded copy; foreign-thread message object is not retained |
| ValidatedReading | e,slot,sensor,value,unit,sequence; subscriber -> owner | Still subject to owner consideration time and T05/T90 |
| SubscriberStatus / PublisherStatus | component,session/generation,connected/subscribed/alive,reason; actor -> watchdog | Health evidence, not a transition or miss update |
| Heartbeat / HealthView | component,epoch,owner_revision,observation time; actor -> watchdog | Copied observations, not live object access |
| HealthObservation | e,component,generation,healthy,reason; watchdog -> owner | Owner validates provenance and computes T18 readiness |
| EvalComplete / EvalFailed | e,k,evaluation_id,value-or-reason; bounded child -> owner | Matching pending operation only; T11–14; late result rejected |
| PublishOffer | e,k,attempt_id,immutable candidate,expires_at; owner -> REST publisher | One logical attempt allocated by T11; cannot commit independently |
| CommitRequest | e,k,attempt_id; REST publisher -> owner | Request to apply live T15 checks to owner-held candidate, not an arbitrary supplied snapshot |
| PublishFailed | e,k,attempt_id,reason; REST publisher -> owner | PUB_FAIL only for matching pending work before known commit; cannot undo T15 |
| CancelAttempt | e,k,attempt_id,reason; authorized lifecycle source -> owner | Section 2: matching pre-expiry cancellation is PUB_FAIL/T16; due expiry T17 wins; completed/unmatched T90, no rollback |
| CommitReply / CommitStatusQuery | key,outcome,revision or key,reply; owner <-> REST publisher | Confirm/retrieve outcome; a status query is not a retry/new attempt |
| ApiRequest / ReadView | query_id,view_kind,sensor_id?,reply,deadline; route -> publisher -> owner | Bounded request/reply; one coherent projection at an owner revision |
| ApiReply | query_id,immutable response-or-error,owner_revision | Discard cancelled/expired reply interest without mutating owner state |

Approved queue bounds: subscriber data inbox 64 each, subscriber status/control
reserve 8 each; owner control 32, owner readings 256, owner queries 32; REST
publisher 64, watchdog 32. Outstanding HTTP requests capped at 32; one publication
offer/commit operation can be live because FSM v1.0 forbids overlapping slots.
Sizes are explicit reviewable defaults, not proven throughput capacity. Only bounded
standard queues and fixed helper tasks; do not spawn a task per incoming packet.
The owner's bounded control lane uses asyncio.PriorityQueue: readiness/cancel/
lifecycle observations precede evaluation/commit requests, with a loop-local
mailbox insertion serial for FIFO ties. The REST inbox likewise prioritizes
PublishOffer/CommitReply above ordinary reads. Other inboxes use asyncio.Queue.
Read round trips must not block REST actor dispatch: at most 32 bounded reply
waiters are tracked while publication offers/outcomes continue to be serviced.

On the event-loop side use asyncio.Queue(maxsize=...), never its unlimited default.
Await bounded critical/control delivery with an explicit approved 0.1-second
enqueue budget or remaining phase budget, whichever is smaller. Exhaustion is an
observable component failure requiring the fail-safe below, never a successful
delivery or silent drop of readiness/cancel/other critical control. HTTP/query saturation
returns 503. Reading overflow drops the incoming reading with an explicit transport
diagnostic; its absence can later cause the normal formal miss path. Do not repair
it with stale data or modify m in the subscriber/watchdog. Backpressure changes
the eligible input set and must be recorded in future determinism experiments.

### Critical control delivery failure

An actor unable to deliver critical control within its budget raises a component
failure to the existing lifespan TaskGroup supervisor; it must not try to signal
shutdown solely through the same saturated mailbox. The supervisor stops normal
service: close admission of new requests/offers and cancel/await the owner and
other actors. Available HTTP paths return 503; once stopped, connections may fail
instead. No stale readiness observation authorizes continued normal service after
the failure has been observed and shutdown has taken effect. Restart uses a new
epoch and startup barrier; never resume the old pending attempt.

A Paho-thread failure is handed to the event loop through a coalesced, reserved
failure notification (one outstanding notification per client), not the full data
queue. If the event loop is closed/unavailable, stop that client's transfers and
report local transport failure; no timely owner observation, healthy service or
instantaneous physical-fault detection is promised. Queue saturation never
authorizes a foreign-thread write to readiness, receipts or snapshot.

Owner observation still defines formal ordering. Successfully observed readiness
uses T18; accepted cancellation uses T16 as above. Supervisor task cancellation
takes effect at a cooperative checkpoint, outside the non-awaiting T15 section:
a commit linearized before failure/cancellation observation cannot be undone.
Forced teardown is termination outside the operational FSM, not an invented
transition, FAILED receipt or fabricated SlotResult. This fail-stop path ends
normal publication rather than continuing on stale readiness; bounds on fault
detection require the stated scheduling/progress assumptions and later tests.

### Paho network-thread to event-loop handoff

Use the 2.x CallbackAPIVersion.VERSION2 explicitly, connect_async and loop_start.
Callbacks only copy bounded payload/header data and operate a thread-safe bounded
bridge buffer; they never touch asyncio.Queue, a reply future, FSM state or snapshot
directly. A per-client queue.Queue(maxsize=64) plus a small lock-protected
wake-pending flag coalesces scheduling to **at most one pending drain callback**.
Schedule that callback with loop.call_soon_threadsafe. On the loop it transfers
bounded batches using subscriber put_nowait. QueueFull becomes a counted overload
diagnostic in the reserved status path, not an uncaught callback exception.
Repeated overload notifications may aggregate counts, never merge meaningful
readiness/control transitions. If the reserved critical path cannot operate, use
the critical control fail-safe above; do not pretend the owner already saw it.

The buffer, wake flag and transport-overflow accumulator are synchronized bridge
resources, not shared application state. Their updates use one bridge lock; no
lock spans network calls or await. A drain removes at most a fixed batch (design
default 16 envelopes), then under the same lock examines remaining buffered data.
If messages remain, **keep wake_pending=true and schedule one loop.call_soon
continuation**, even if no new packets arrive. If empty, clear wake_pending under
that lock; a later arrival claims false->true and schedules the next drain.
Producers never schedule while the flag is true. Thus one active drain has at
most one queued continuation, with no lost empty-check/arrival wakeup. Downstream
QueueFull records/drops that incoming data explicitly; it must not busy-spin or
prevent draining the remaining bridge batches. Each continuation yields to the
loop between bounded batches. This avoids an unlimited ready queue. A closed
loop/shutdown race rejects new transfers; loop_stop is joined outside the loop.
The later bridge tests must cover a partial batch followed by zero new arrivals,
empty-check/arrival races, full-mailbox overload and shutdown races.

## 5. Slot clock and event-order refinement

The coordinator uses loop.time as its monotonic clock and owns the next scheduled
OPEN/CUTOFF/EXPIRE. A timer may wake it but never changes q independently. Before
each external event and before any commit, it advances all due formal calendar
events in scheduled-time order, with EXPIRE before next OPEN at a tie. OPEN(e,j)
follows T04 and sets current k=j. No queued sensor timestamp becomes its admission time.

After due timers, service bounded control events before a data event, and bounded
queries without starving timers/control. Readiness/cancel observations already
pending in the control lane precede a newly considered commit request; use explicit
FIFO order for equal-priority observations. Recheck timers between events/batches.
Only the owner classifies these ordered events against v1.0, so no adapter or
watchdog creates a second authoritative clock. Unexpected/outdated events use T90.

F is invoked once over immutable cutoff values in canonical sensor order. Any
evaluation child returns a correlated outcome; it cannot mutate the owner. The
approved demonstration F is short, nonblocking and deterministic. A CPU-blocking
or non-cooperative implementation violates the stated progress premise; async
timeouts alone do not magically preempt it. Late child results are ignored after
owner expiry, and cancelled/expired work cannot commit a snapshot.

The normal three-input rate is small, but deadlines remain real admission guards.
Catch-up creates explicit empty expired slots and results rather than skipping
indices. Fairness/bounded-backlog assumptions and no hard real-time guarantee
remain exactly those of FSM v1.0. Failure does not create another state.

## 6. Ownership-safe commit fencing contract

The coordinator is the **only authoritative normal snapshot owner**. The REST
publisher requests rather than performs a commit. Its presentation work and HTTP
delivery are not linearization points. At T11 the owner stores an immutable
SlotResult and a separately identified live attempt and emits one PublishOffer.
The candidate is owner-held; CommitRequest cannot replace its payload. It maps to
formal PUB_OK/T15 only when the owner successfully performs the guarded commit;
the REST actor must not announce an independently performed PUB_OK.

Upon a CommitRequest, the owner first services due timers/control observations.
Within one bounded **non-awaiting** event-loop section it then checks:

1. Session epoch equals the current epoch; slot equals current k; q=PUBLISHING.
2. The exact attempt belongs to k, is PENDING, live, not consumed/cancelled/revoked.
3. Current owner readiness is true; all required FZ entries are FRESH, and the
   immutable SlotResult contains the approved evaluated normal candidate.
4. No prior normal commit exists for the key.
5. As the **last guard**, sample monotonic time and require it strictly below E_k;
   at E_k expiry wins. Do not reuse a pre-queue or earlier preparation timestamp.

If all hold, the owner installs one new immutable published view containing the
snapshot, SUCCEEDED receipt, consumed attempt and q=COLLECTING (T15), and increments
owner_revision; the same installation clears recovery_pending if set.
**The successful final clock sample linearizes this atomic logical
owner transaction**; install its new state before yielding. This point lies within
the operation, with readiness/identity stable throughout the non-awaiting section.
The physical write need not be a hard real-time instruction at the sampled instant:
no owner read/control event can observe an intervening state. An earlier time check
followed by yielding or blocking is not an acceptable fence.
Validation through installation contains no await, network call, task delegation
or foreign-thread access. This is indivisible relative to the single cooperative
event loop, not a durable database transaction or cross-process consensus claim.
All owner reads and all readiness/cancel/expiry writes serialize with that point.
Increment owner_revision on every observable owner-state mutation, not only T15;
read-time ages additionally carry their observation time rather than pretending
that elapsed time itself caused a new state mutation.

ReadView/CommitStatusQuery are observational interface operations, not new FSM
control events; their own handling preserves the formal state after due timers
have been serviced. They must not be used to inject unsupported transitions.

No HTTP handler or REST actor may write a normal snapshot or read the mutable
owner object directly. ReadView is processed by the same owner and returns an
immutable projection of one revision. A read before T15 gets the previous snapshot
or unavailable; a read after gets the committed one. Pending candidates are never
leaked as normal status in diagnostics, sensors or the city endpoint.

```mermaid
sequenceDiagram
    participant C as Coordinator / sole owner
    participant P as REST publisher actor
    participant W as Watchdog
    participant H as FastAPI route
    C->>C: T11 resolve immutable SlotResult; allocate attempt
    C->>P: PublishOffer(e,k,attempt,expiry)
    opt Matching cancellation observed before commit and expiry
        P->>C: CancelAttempt(e,k,attempt)
        C->>C: T16 FAILED, fence attempt, ready=false, DEGRADED
    end
    P->>C: CommitRequest(e,k,attempt)
    Note over C: Drain due timers and ordered control; no await in guard/install
    alt Live, ready, fresh and now before expiry
        C->>C: T15 final clock guard and atomic owner-state installation
        C-->>P: CommitReply(SUCCEEDED,revision)
    else Expired, cancelled or invalid key
        C->>C: T17 due expiry or T90 rejection; no new snapshot
        C-->>P: Rejected / UNCONFIRMED / known outcome
    end
    W->>C: HealthObservation (serialized; cannot race the installation)
    H->>P: ApiRequest(city,status,query)
    P->>C: ReadView(query)
    C-->>P: Immutable snapshot plus current diagnostics at one revision
    P-->>H: ApiReply
```

If readiness=false is processed first, commit cannot succeed while false; later
true can enable the same still-live attempt before E, as v1.0 allows. If cancel
or EXPIRE is processed first, that attempt remains fenced. If T15 wins first,
later HTTP disconnect, cancelled reply future or mailbox reply loss cannot undo
the known commit or trigger a new attempt. A bounded CommitStatusQuery may retrieve
the owner's receipt. Do not retry publication; a duplicate request takes T90 and
may return existing outcome without changing state.

At E with no confirmed owner success, T17 revokes the attempt and records
UNCONFIRMED; a later commit request cannot install anything. UNKNOWN/UNCONFIRMED
is not proof that arbitrary external effects did not occur. In this design
there is no independent external normal commit: only HTTP reads deliver copies.
Delivery/acknowledgement loss, broker QoS and crashes do not become exactly-once
HTTP/MQTT guarantees. A crash after in-memory commit loses durability; a new session
uses a new epoch. Future outbound/multi-worker/durable publication requires a
separately approved design, not an unfenced second owner.

Keep current/last confirmed snapshot plus an approved 64-slot diagnostic/receipt
ring; old keys outside retention return NOT_RETAINED, not NEVER_COMMITTED. Even
without an old receipt, a non-current epoch/slot cannot pass the live fence.
Full experimental raw retention is a separate Phase 09 decision.

## 7. REST contract — approved DEC-08

Approved design: FastAPI async routes, one Uvicorn worker on loopback port 8000, no
reload/multi-worker mode in demonstrations. The HTTP direction is a **read API**
for unified status, not outbound HTTP pushes. Routes send ApiRequest to the
independent REST publisher and await a bounded reply; the publisher asks the owner.
No route accesses coordinator fields or an independent snapshot cache.

| Endpoint | Success / unavailable semantics |
|---|---|
| GET /city/status | 200 when a confirmed snapshot exists, even when historical; 503 with snapshot=null before first confirmation. Always include current diagnostics and explicit snapshot age/currentness; never serve a PENDING candidate |
| GET /health | 200 only when ready, q is neither INITIALISING nor DEGRADED and recovery_pending=false; otherwise 503. Recovery through COMPUTING/PUBLISHING remains 503 until successful T15. A first incomplete slot outside recovery can report WARNING/200; health is not city condition |
| GET /sensors | 200 with all three sensors, last sealed slot, freshness/reason, miss counters through that slot, last valid value/unit/age or null; no mutable provisional V |
| GET /sensors/{sensor_id} | Same individual projection; 404 for an unknown sensor ID |
| GET /metrics | 200 with coherent JSON counters/uptime and defined nullable measurements; no Prometheus service/dependency |

All endpoints return 503 for owner/publisher unavailability, queue saturation or
an approved total 0.25-second query deadline. 500 denotes an unexpected internal
defect, not silent fallback; malformed supported request input is 422. Read-only
endpoints do not accept publication, readiness or epoch mutations. Cache-Control:
no-store; no response may imply that a stale snapshot is fresh for the current slot.

Common envelope (contract fields, not fabricated observations): schema_version,
owner_revision, epoch or null, observed_slot or null, last_resolved_slot or null,
fsm_state, ready, recovery_pending, health, current_data_quality, diagnostic reasons, snapshot or
null, snapshot_is_current, snapshot_age_slots/seconds or null. A snapshot contains
its epoch/slot, policy_id, canonical fresh sensor values and city_condition.
While a new slot collects, the last sealed data and snapshot are explicitly from
earlier slots. Ages use the approved source-slot clock origin, not measurement
timestamps. With no history, values/ages are null, never zero-filled measurements.

The owner computes each response's observation time/ages and copied projection at
one revision; results and receipts remain separate. Cancellation/expiry callbacks
check reply.done before completion. A client timeout cannot cancel an already
linearized normal commit. HTTP serialization failures do not forge PUB_FAIL after
a successful T15. A valid snapshot may therefore coexist with degraded health.

Envelope health uses this priority: STARTING in INITIALISING, DEGRADED in DEGRADED,
UNAVAILABLE when otherwise unready, RECOVERING when recovery_pending=true,
WARNING for an operational incomplete last result, and OK otherwise. RECOVERING
is an API diagnostic, not an FSM control state. Only T15 can clear a prior
degradation's recovery_pending; fresh readings, T08/T11 or T18(true) cannot.
current_data_quality is UNKNOWN before any active slot,
PENDING during an unsealed window, or COMPLETE/INCOMPLETE from the current cutoff.
Include last_result_data_quality separately when the last resolved slot differs.
city_condition is only NORMAL/ALERT under the approved demo policy, never a health
or freshness label. Reasons are bounded typed codes (MISSING, CONFLICT, NOT_READY,
COMPUTE_ERROR/DEADLINE, PUBLICATION_FAILED, CANCELLED, RECOVERY_INCOMPLETE,
UNCONFIRMED, TRANSPORT_OVERFLOW or a
typed rejection reason), not raw private payloads/tracebacks.

Metrics keys: slots_opened, results_resolved, normal_commits, suppressed_results,
publication_failures, unconfirmed_outcomes, rejections_by_reason,
bridge_overflows_by_sensor, uptime_seconds, last_round_latency_ms (nullable).
Counters measure actual observed events; unavailable latency is null, not zero.
Final performance sample origins/analysis remain DEC-11/Phase 09 work.

## 8. Approved Phase 02 simulation/policy boundary — DEC-10

Use the approved local seeded synthetic sources, one independent Random generator per
sensor with demo seeds base+0/+1/+2 (illustrative base=42). Generate one logical
value per slot even during configured silence, so later values do not shift when
messages are suppressed. Publish at S_k+W/4 with period Delta, using absolute
release scheduling rather than accumulating sleep drift. No catch-up publish of
old-slot payloads. Control scenarios specify missing/delayed slots explicitly.
For the one-reading-per-slot demo, sequence=slot_id; retransmission preserves the
payload. Sequence never overrides the approved canonical duplicate/conflict rule.

Approved demonstration distributions: traffic uniform integer 0..30; PM2.5
uniform 0..60 rounded to one decimal; noise uniform 40..90 rounded to one decimal.
Use approved deterministic policy_id=demo-threshold-v1: ALERT iff traffic>=20,
PM2.5>=35 or noise>=70; otherwise NORMAL, using all three fresh inputs together.
These are arbitrary demonstration thresholds, **not regulatory/medical standards**,
not actual measured distributions. The user approved this illustrative Phase 02
subset at closure, not by Phase 01 acceptance. Calibration,
distribution sensitivity, experimental seeds/repetition/sample counts remain open.

## 9. FSM refinement and failure-path inspection

| Approved obligation | Architectural enforcement / future evidence |
|---|---|
| INV-02 fresh-only normal publication | Owner-held FZ/result and live T15 guard; never publish an RP cache or incomplete result; IT-05 |
| INV-06 single logical attempt/commit | One current attempt; consume atomically with snapshot; status-query-only recovery after reply loss; IT-06 |
| INV-09 no overlapping contexts/skipped slots | Owner clock, EXPIRE before OPEN, explicit catch-up, correlated late work rejection; IT-04 |
| INV-10 readiness prevents invalid commit | Owner readiness and fence in same no-await section; queued control before new commit; IT-06 |
| T01–03 startup | Correlated startup barrier, explicit failure/retry, no slots before INIT_OK; IT-03 |
| T05/T90 admission | Schema/topic checks then owner consideration time; no sequence/DUP winner rule; IT-01/02/04 |
| T06/07/08/10/T15 misses/recovery | Owner alone counts; DEGRADED still collects; recovery_pending survives T08/T11, clears only T15; RECOVERING is a health diagnostic, not control state; IT-05 |
| T11–17 result/attempt/receipt separation | Immutable result before attempt, atomic confirmed commit, expiry UNCONFIRMED and fences; IT-06/07 |

Publication preparation failure before commit sends the matching PUB_FAIL for T16;
after a known T15, failure to deliver its reply is not a second FSM failure.
Malformed packets, old callbacks, overload and HTTP cancellation have observable
bounded failure paths, not permission to change formal semantics. No sixth state,
shared mutable snapshot or first-arrival selection is introduced.

## 10. Consolidated approved decisions and remaining scope

| Decision | Approved Phase 02 design | Still open / later boundary |
|---|---|---|
| DEC-07 remaining protocol | Topics/schema/units/domains above; MQTT 3.1.1, QoS 1, non-retained clean sessions, bounded queues and reconnect | Deployment authentication beyond loopback; schema changes require review |
| DEC-08 | FastAPI read interface; independent REST actor with mailbox reads/commit requests; coordinator sole snapshot owner; one worker | No outbound HTTP/durable/multi-worker publication approval |
| DEC-09 | Standard bounded queues/bridge, owner calendar/control ordering, watchdog observations, structured lifecycle and atomic commit fence | Exact implementation/APIs require future tests; no new actor framework |
| DEC-10 Phase 02 subset | Local broker, three fixed-period seeded generators and explicitly illustrative distributions/policy thresholds | Actual simulators Phase 03; experimental design/real-world interpretation not approved |

Candidate software versions checked from official sources on 2026-12-29:
Paho MQTT 2.1.0 (explicit callback API v2), Mosquitto 2.1.4, FastAPI 0.170.1 and
Uvicorn 0.58.0 (minimal package, no standard extras). Python stays 3.13. These are
candidate versions, **not installed, compatibility-approved or locked changes**. Future dependency addition
must resolve/hash-lock transitives and exercise actual Python 3.13 Windows/Ubuntu
compatibility. Paho's published >=3.7 requirement alone is not proof of 3.13 testing.
No runtime/install/integration success is inferred from reading documentation.
DEC-11 experiment design, full DEC-12 equivalence/projection and DEC-13–15 academic/
release/large-data constraints stay open in their existing scopes. This approved design
does not modify approved DEC-01–06 or FSM v1.0.

## 11. Practical integration test plan — planned, not executed

| ID / implementation phase | Setup and action | Observable acceptance / formal link |
|---|---|---|
| IT-01 / 03 | Actual local Mosquitto, three producers, three exact subscriptions | Topic/schema/unit/identity match; all three payloads received; retain and QoS policy checked; invalid encodings/duplicate keys rejected |
| IT-02 / 03–04 | Reconnect broker, inject QoS duplicates/conflicts and bounded flood; stop arrivals after a partial bridge batch; race empty check with arrival | No unsafe Queue access; remaining buffered messages drain without new packets; no lost wakeup, bounded continuations; overflow counted; duplicate idempotence, conflict unusable, no current-slot replay |
| IT-03 / 04 | Broker unavailable at startup; retry with new attempt; cancel during connect | INITIALISING failure, no fake slot; only matching attempt succeeds; all Paho threads/tasks terminate |
| IT-04 / 05 | Controlled clock plus actual-broker boundary cases: just before/at/after C and E, old epoch/future/queued inputs, delayed wake | Owner-time admission; timer-first expiry/OPEN; explicit catch-up results and no overlapping work; INV-09 |
| IT-05 / 05–07 | Complete slot, first/second/multiple misses, continued silence and whole-slot return; hold recovery in COMPUTING/PUBLISHING and fail recovery | No incomplete normal snapshot, exact counters/reset; recovery health stays 503 until T15, no sixth control state; stale/unknown honest; INV-02 |
| IT-06 / 05–06 | Force CommitRequest before/at/after E; readiness false/true, cancel before/at expiry/after commit, duplicate request and lost reply | Precommit cancel T16/FAILED, due expiry T17/UNCONFIRMED, postcommit T90 preserves SUCCEEDED; one owner installation; no cancelled/expired commit; status query retrieves success; INV-06/10 |
| IT-07 / 06 | Real running FastAPI and broker; hold PUBLISHING/force fail; concurrent GETs | No candidate leaks; coherent owner revision; historical 200 vs unavailable 503; health/data/condition separate; HTTP timeout never undoes T15 |
| IT-08 / 04–07 | Saturate each queue including readiness/cancel paths; fail reserved notification; cancel clients/actors; expire evaluation; repeated startup/shutdown | Supervisor fail-stop bypasses saturated queue; no silent critical-event loss or continued service on stale readiness; owner-observation ordering and already-linearized commit preserved; no instant fault-detection claim; proper 503/transport failure, bounded callbacks and no orphan threads |
| IT-09 / 03,10 | Same seeds/slot-indexed data, six in-slot orders, altered readiness/control/failure history | Deterministic canonical inputs; positive/negative controls; full projection approved before Phase 10 claims |

Each test must retain actual configuration/versions, counts, failures/skips and
bounded claims. In-memory tests cannot replace the designated broker/HTTP tests.
Use existing pytest/Ruff/CI, not a new verification framework. No test above is
claimed run in this design phase; current existing regression is infrastructure only.

## 12. Verified engineering references and limits

Official references were inspected on 2026-12-29; these are API facts, not claimed
runtime compatibility. The existing [source register](../sources.md) records the
same reference IDs and versions; no literature review is fabricated.

- **SRC-10, Python 3.13 queues:** positive maxsize bounds a queue; Queue is not
  thread-safe, and shutdown/QueueShutDown are available in 3.13. Queue operations
  need external timeout handling. [Official queue API](https://docs.python.org/3.13/library/asyncio-queue.html).
- **SRC-11, Python 3.13 threading/event loop/tasks:** call_soon_threadsafe is the
  cross-thread callback entry. Cooperative tasks do not interleave without yielding;
  TaskGroup/cancellation and monotonic loop.time support the approved lifecycle/
  ordering. They do not prove hard real-time behavior. [Concurrency notes](https://docs.python.org/3.13/library/asyncio-dev.html),
  [event loop](https://docs.python.org/3.13/library/asyncio-eventloop.html),
  [tasks](https://docs.python.org/3.13/library/asyncio-task.html).
- **SRC-12, Paho 2.x/2.1.0:** explicit CallbackAPIVersion.VERSION2; loop_start runs
  the network thread, loop_stop blocks joining it; connect_async, subscribe/SUBACK,
  reconnect_delay_set and outgoing queue/inflight controls are documented. Paho
  transport/session behavior is not a snapshot-commit guarantee. [Client API](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html),
  [v2 migration](https://eclipse.dev/paho/files/paho.mqtt.python/html/migrations.html),
  [2.1.0 metadata](https://pypi.org/pypi/paho-mqtt/2.1.0/json).
- **SRC-13, MQTT 3.1.1 / Mosquitto:** use the documented QoS/session/retain contract
  and explicit loopback listener/packet limits. Limits/security settings are project
  design choices. [OASIS standard](https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html),
  [Mosquitto configuration](https://mosquitto.org/man/mosquitto-conf-5.html),
  [2.1.4 download reference](https://mosquitto.org/download/).
- **SRC-14, FastAPI:** lifespan context-manager support and async request/response
  models permit the approved task lifecycle and typed read API; no module-global
  mutable coordinator reads. [Lifespan API](https://fastapi.tiangolo.com/advanced/lifespan/),
  [response models](https://fastapi.tiangolo.com/tutorial/response-model/),
  [0.170.1 release metadata](https://pypi.org/project/fastapi/0.170.1/),
  [Uvicorn 0.58.0 metadata](https://pypi.org/project/uvicorn/0.58.0/).
- **SRC-15, JSON Schema Draft 2020-12:** type/const/oneOf, required keys and numeric
  bounds describe the three reading branches; byte/strict-decoder and contextual
  checks remain separate. [Validation vocabulary](https://json-schema.org/draft/2020-12/json-schema-validation).

No universal proof, measured latency, exactly-once transport or current application
correctness is claimed. See the [Phase 02 report](../../reports/phases/phase_02_report.md)
for actual review checks and approval limitations.
