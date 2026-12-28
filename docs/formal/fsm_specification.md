# Coordinator FSM and Synchronous-Reactive Specification

Version: **1.0 — APPROVED FORMAL REFERENCE**, 2026-12-29. Starting revision:
`98606be576a5ce557fd08977a8ef8b64fb3cd346`. The user accepted the reviewed v0.1
model subject to the three limited clarifications now incorporated here: event-
specific correlation/OPEN assignment, binding ownership-safe commit fencing, and
readiness/control/failure-aware equivalence. DEC-01–06 are approved; only the
Phase 01 formal-membership subset of DEC-07 and input-equivalence premise of
DEC-12 are approved. Other phase decisions remain OPEN. The transition table is
authoritative; the diagram and traces illustrate the same five-state model.
No redesign, additional state or application implementation is authorized.

Sources: [working requirements](../research_proposal.md),
[governance](../governance/Smart_City_Master_Prompt_01_Governance.md),
[decision register](../decisions/README.md). The academic brief is user-confirmed,
not an independently authenticated/verbatim university proposal. No application,
protocol schema, actor implementation or Phase 02 architecture is provided.

## 1. Approved policy and fixed scientific boundaries

**DEC-01, explicitly approved by the user for Phase 01:** every completed logical
slot resolves to one SlotResult. Normal city-status publication requires fresh
readings from every required active sensor. Incomplete slots suppress normal
publication and expose explicit incomplete/stale diagnostics. A previous valid
snapshot remains distinguishable from fresh data. Two consecutive missed slots
by any sensor trigger DEGRADED. No silent membership removal or sixth FSM state.

Required control states are exactly INITIALISING, COLLECTING, COMPUTING,
PUBLISHING and DEGRADED. SlotResult resolution, normal publication and a diagnostic
observation are different events. A first-miss diagnostic is not normal publication.
The original academic requirements and all 88 acceptance criteria are unchanged.

## 2. State, data and event vocabulary

Approved formal membership `R = {traffic, air_quality, noise}` is fixed throughout
a session. These symbolic sensor identities do not select protocol identifiers,
topics, schema, QoS or other Phase 02 choices.
Each accepted session has a unique epoch `e`, preventing earlier-session traffic
from satisfying a new session. All logical events are serialized; context is owned
by the coordinator. This is a semantic ownership requirement, not an actor design.

| Symbol | Meaning |
|---|---|
| `q` | One of the five control states; initial value INITIALISING |
| `a, init_pending` | Startup attempt identity and whether its outcome is outstanding |
| `ready` | Abstract readiness predicate for computation and normal publication; initially false |
| `k, next` | Current slot if one exists, and next expected release index; indices start at zero |
| `open` | Admission window is open; false before first release and after cutoff |
| `V[s]` | Set of distinct canonical valid measurement values admitted for sensor `s` in the open slot |
| `FZ[k]` | Immutable cutoff snapshot, with each sensor FRESH, MISSING or CONFLICT |
| `m[s]` | Consecutive slots without a usable fresh reading, initially zero |
| `last[s]` | Last non-conflicting fresh cutoff reading and its epoch/slot, or absent |
| `results[k]` | Single immutable SlotResult once resolved; never overwritten |
| `receipt[k]` | Separate publication outcome: SUPPRESSED, PENDING, SUCCEEDED or FAILED/UNCONFIRMED |
| `snapshot` | Last confirmed normally published snapshot and source slot, or absent |

Initially epoch/slot/origin are absent, open=false, V/results/receipts are empty,
all m are zero, all last values and snapshot are absent, and attempt a=0 is pending.
No calendar is active until T01 establishes the first session.

Context variables are data, not additional control states. DEGRADED may have all
miss counters zero after a publication failure. Conversely, historic miss counts
do not alone authorize recovery. No explicit STOPPED, RECOVERING or ERROR state.
Process termination/crash is outside this operational FSM and removes progress
assumptions; it is not disguised as a sixth state or a completed slot.

Events: `INIT_OK(a)`, `INIT_FAIL(a)`, `RETRY`, `OPEN(e,k)`,
`READING(e,k,s,v)`, `CUTOFF(e,k)`, `EVAL_OK(e,k,value)`, `EVAL_FAIL(e,k)`,
`EXPIRE(e,k)`, `PUB_OK(e,k)`, `PUB_FAIL(e,k)` and `READINESS(v)`.
Work/publication events must identify the active operation as well as epoch/slot;
that abstract correlation must be preserved by a later implementation.
External payload types, health signalling and transport encoding belong to Phase 02.

## 3. Logical time, eligibility and scheduling — approved DEC-02/03

Choose configured `Delta > 0` and collection width `0 < W < Delta`. Startup
success at monotonic time `t_ready` establishes `t0 = t_ready + Delta`.
`S_k = t0 + k*Delta`, `C_k = S_k + W`, `E_k = S_k + Delta = S_(k+1)`.
Collection is half-open `[S_k, C_k)`; evaluation/publication has the remaining
budget `[C_k, E_k)`. Values such as Delta=10 seconds and W=8 seconds in section 9
are illustrative, not approved defaults or measured performance requirements.

Admission time is the monotonic time when the coordinator considers the reading,
not its sensor timestamp, network arrival or an earlier queue timestamp. Check
due timers before considering external events. A queued reading considered at
or after cutoff is late even if it arrived elsewhere earlier. This deliberately
makes identical admitted eligible sensor inputs a necessary premise, not a
sufficient definition of whole-trace equivalence. Relevant readiness, control and
failure events must also be accounted for by the eventual Phase 10 definition;
see the limited DEC-12 approval in section 10.

At a timestamp, dispatch due calendar events in increasing scheduled-time order.
For equal timestamps: phase EXPIRE precedes next OPEN; all due internal timers
precede external events, including acknowledgements and READINESS. Thus a reading
at `C_k` is excluded, and publication acknowledgement at `E_k` is too late.
No early close when all three sensors have arrived: retain the entire admission
window so conflict detection does not become arrival-first-wins.

Release every index, without overlap or silent omission. An idle COLLECTING or
DEGRADED state opens the expected slot at S_k. Finish or expire any pending work
at E_k before opening k+1. If event servicing is delayed, process overdue calendar
events chronologically; expired windows receive no backdated readings. Each
elapsed empty slot is explicitly resolved and counted. Catch-up may require
several reactions; bounded progress assumes bounded backlog and fair servicing,
not hard real-time Python/OS guarantees. Do not silently jump the slot index.

A reading is admissible only while `open`, in COLLECTING or DEGRADED, with the
current epoch/slot, a required sensor and a valid finite canonical value/unit.
Validation domains/units are abstract contracts until the Phase 02 schema and
simulation policy are approved. Unknown IDs, wrong epoch, malformed data,
non-current slots and readings outside the window are rejected with a reason.
Future readings are not buffered; late readings never repair a sealed slot.

For each sensor-slot key, canonical measurement equality ignores arrival time,
transport metadata and sequence numbering. Equal logical values are idempotent
duplicates. Two or more distinct valid values make that sensor-slot CONFLICT;
it stays unusable even if one value is repeated later. No maximum-sequence or
first-arrival selection. Invalid messages are rejected without poisoning an
otherwise valid value. CONFLICT counts as a missing usable reading at cutoff.
These conflict semantics are approved under DEC-03 and preserve DEC-01 fresh-only publication.

## 4. Cutoff, results, freshness and recovery — approved DEC-04/06

`seal(k)` atomically freezes V once at C_k and sets `open=false`. A sensor is
FRESH iff its valid canonical set has cardinality one. Cardinality zero gives
MISSING; more than one gives CONFLICT. Let `complete` mean every sensor is FRESH.
Update **once** at this cutoff, before choosing its transition:

`m'[s] = 0 if FRESH else m[s] + 1`; `breach = any(m'[s] >= 2)`.

Store last[s] only for FRESH cutoff values, independently of policy/publication
success. Neither rejected events, computation failures nor transport failures
increment sensor misses. A fresh slot resets that sensor's consecutive count;
silence by alternating sensors is not a two-consecutive-miss breach for either.
First miss in normal collection resolves an incomplete result and remains in
COLLECTING; a second consecutive miss enters DEGRADED **in the cutoff reaction**,
not after another slot or a computation timeout. Continued degraded incomplete
slots resolve normally as diagnostics and increment/reset each sensor separately.

`resolve(k, ...)` creates exactly one immutable SlotResult containing epoch/slot,
cutoff inputs and reasons, per-sensor miss counts/freshness, data quality
COMPLETE/INCOMPLETE, evaluation READY/NOT_RUN/ERROR, optional normal candidate and
the publication eligibility decision. Missing sensor values are absent, never zero
or a stale value relabelled fresh. Receipt changes do not mutate SlotResult.
Resolution with no eligible normal attempt creates a SUPPRESSED receipt; T11 is
the sole creator of PENDING. Eligibility recorded at resolution does not override
later readiness/expiry checks at the actual publication commit.

Incomplete slots skip city-policy evaluation, resolve at cutoff, and get SUPPRESSED
receipts. Complete but unready slots also resolve at cutoff with COMPLETE input
quality, NOT_RUN evaluation and SUPPRESSED normal publication. These two causes
remain distinguishable. Complete ready slots enter COMPUTING with immutable FZ;
a deterministic policy F over the canonical, sensor-ordered tuple produces a
candidate or an explicit evaluation error. Thresholds and numeric city-condition
rules are not invented here. F's contract must later be approved before code.

DEGRADED itself collects successive slots; no hidden collection state is added.
Recovery requires a **whole complete current slot** and ready=true at cutoff.
Only then does T08 leave DEGRADED for COMPUTING. Normal operation is restored
only after successful publication T15; failure returns to DEGRADED. READINESS=true
alone or the return of only the formerly missing sensor cannot recover the system.
The paths through COMPUTING/PUBLISHING are visible recovery work, not new states.

If last[s] is from slot j and current k is missing/conflicted, expose STALE with
logical age `k-j >= 1`, or UNKNOWN with absent value/age if no previous sample.
An optional logical elapsed age at cutoff is `C_k-S_j`; its origin is the slot
start, not an untrusted measurement timestamp. A current fresh reading has
logical age zero even though elapsed collection time W is nonzero. Snapshot age
uses the source slot of the last confirmed publication, independently of last[s].
A previous snapshot remains explicitly historical when the current slot fails.
With no snapshot, expose unavailable, never an invented normal city value.
Data quality, system health and application city condition are distinct concepts;
UNKNOWN is not a measured traffic/air/noise value or an extra FSM state.

## 5. State catalogue and invariants

| State | Entry conditions/action | Resident invariant | Exit conditions |
|---|---|---|---|
| INITIALISING | Initial control state; attempt 0 pending, no epoch/slot, ready=false | No collection/result/publication; retries do not create missed slots | Matching pending INIT_OK only (T01); failure/retry stay here |
| COLLECTING | Startup succeeds, first-miss slot resolves, or publication succeeds | Open-window admissions or idle wait for next release; no pending F/publication | Complete ready cutoff -> COMPUTING; breach/unready complete -> DEGRADED |
| COMPUTING | Complete immutable cutoff inputs, all m'=0; execute F once | No new slot admissions or normal publication; cutoff snapshot immutable | Evaluation ready -> PUBLISHING; unready/error/expiry -> DEGRADED |
| PUBLISHING | Complete evaluated SlotResult; live guard ready; allocate one logical attempt | All required inputs FRESH for this slot; result exists; no second attempt | Confirmed success -> COLLECTING; failure/expiry -> DEGRADED |
| DEGRADED | Second miss or operation unavailability/error; retain prior snapshot | Can collect or wait; incomplete/unready slots resolve without normal publication | Complete ready cutoff -> COMPUTING; success thereafter required for recovery |

Invariant scope is every reachable **stable reaction boundary**, with seal,
counter update, result resolution and destination committed atomically. No claim
of thread-safe implementation is made before application phases.

| ID | Safety obligation | Transition/inspection obligation |
|---|---|---|
| INV-01 | q has exactly the five values above; R constant within epoch | All rows; no implicit destination or membership reduction |
| INV-02 | Enter PUBLISHING/commit normal output only with all R FRESH in this slot | T08 seals completeness; T11/T15 enforce guards; T06/07/09/10 never publish |
| INV-03 | At most one SlotResult per opened index; immutable after creation | resolve uniqueness; T06/07/09/10/11/12/13/14; T15–17 only receipt/snapshot |
| INV-04 | m updates exactly once per slot, equals consecutive unusable-cutoff count | All CUTOFF rows only; rejected/operation events cannot change it |
| INV-05 | At a breached cutoff destination is DEGRADED; recovery begins only at complete ready cutoff | T07/T10; T08 from DEGRADED resets all m to zero |
| INV-06 | At most one normal logical attempt and commit per (e,k) | T11 allocates once; T15 consumes once; duplicates/late events T90 |
| INV-07 | Sealed/previous/future inputs cannot alter current or finalized results | T05 window/epoch/key guards, T90; immutable FZ |
| INV-08 | Missing/conflicted data cannot masquerade as fresh; prior snapshot has source slot and age | Result/diagnostic contracts, T06/07/09/10/13/14/16/17 |
| INV-09 | No overlapping admission/work contexts; no silently skipped release | T04 expected index, explicit current-slot assignment and settled context; EXPIRE before next OPEN |
| INV-10 | ready=false prevents successful normal commit and does not erase diagnostics/history | T09/T12/T15 guards and T18; failures retain snapshot |

Progress is conditional, not a safety invariant or a mathematical proof:

- LIVE-01: every opened slot resolves by its end reaction if the monotonic clock
  advances, due-event servicing is fair/bounded and expiry handling can run.
  An incomplete slot resolves at C; complete evaluation resolves or expires by E.
- LIVE-02: complete fresh inputs plus sustained readiness yield normal publication
  before E only if F and the publication operation terminate successfully within
  `Delta-W` and the event/commit ordering contract is respected.
- LIVE-03: DEGRADED eventually recovers only if a later entire slot is complete,
  readiness persists and evaluation/publication succeed. A permanently silent
  required sensor or unavailable publisher defeats this premise legitimately.
- No unconditional startup success, outage recovery, bounded Python wall latency,
  persistence across crashes or end-to-end exactly-once MQTT/HTTP is claimed.

## 6. Authoritative transition table

Guards are **event-specific**, not a blanket requirement for an existing active
slot or pending operation on every event:

- INIT_OK/INIT_FAIL correlate only the pending startup attempt; RETRY checks that
  no attempt is pending. No session epoch or active slot is required before T01.
- OPEN checks the established session epoch, incoming release index j=next, its
  scheduled time and a settled previous context. It **establishes current k=j**;
  it does not require the new slot to exist or match the previous current k.
- READING/CUTOFF require the existing active epoch/slot. CUTOFF additionally needs
  open=true and no previous seal; its branch guards use the same atomic seal.
- EVAL/PUB outcomes require the active epoch/slot **and** matching pending
  evaluation/publication identity. An unrelated operation cannot satisfy them.
  They must arrive before E; PUB_OK also requires the live commit guard.
- EXPIRE checks the scheduled active phase/slot context and due deadline, not a
  received external acknowledgement token. READINESS requires valid current-session
  provenance but neither an active slot nor a pending work operation.
- Apply due-timer priority before external events; unmatched cases use T90.

`same` means the source q. Slots stay idle after resolution until the next OPEN.

| ID | Source | Event | Guard after common checks | Atomic action | Destination |
|---|---|---|---|---|---|
| T01 | INITIALISING | INIT_OK(a) | Matching pending startup attempt | Clear pending; ready=true; create epoch, origin and next=0 | COLLECTING |
| T02 | INITIALISING | INIT_FAIL(a) | Matching pending startup attempt | Clear pending; retain failure reason; ready=false; no slot | INITIALISING |
| T03 | INITIALISING | RETRY | No attempt pending | Increment attempt ID; mark pending; retry initialization | INITIALISING |
| T04 | COLLECTING, DEGRADED | OPEN(e,j) | Established session epoch, j=next, time S_j due, no open/pending previous context | Set current k=j; initialize empty V; open=true; next=j+1 | same |
| T05 | COLLECTING, DEGRADED | READING(e,k,s,v) | Open, s in R, valid value, S_k <= admission time < C_k | Add canonical value to V[s]; equal duplicates idempotent | same |
| T06 | COLLECTING | CUTOFF(e,k) | Incomplete and not breach | seal; resolve INCOMPLETE/NOT_RUN; SUPPRESSED diagnostic; retain snapshot | COLLECTING |
| T07 | COLLECTING | CUTOFF(e,k) | Incomplete and breach | seal; resolve INCOMPLETE/NOT_RUN; SUPPRESSED; record missed-sensor cause | DEGRADED |
| T08 | COLLECTING, DEGRADED | CUTOFF(e,k) | Complete and ready | seal; start one F evaluation; no result/normal publication yet | COMPUTING |
| T09 | COLLECTING, DEGRADED | CUTOFF(e,k) | Complete and not ready | seal; resolve COMPLETE/NOT_RUN; SUPPRESSED readiness diagnostic | DEGRADED |
| T10 | DEGRADED | CUTOFF(e,k) | Incomplete | seal; resolve INCOMPLETE/NOT_RUN; SUPPRESSED; retain degraded operation | DEGRADED |
| T11 | COMPUTING | EVAL_OK(e,k,value) | ready and correct F outcome before E | resolve COMPLETE/READY; allocate sole publication attempt; receipt PENDING | PUBLISHING |
| T12 | COMPUTING | EVAL_OK(e,k,value) | Not ready, before E | resolve COMPLETE/READY; SUPPRESSED due to readiness | DEGRADED |
| T13 | COMPUTING | EVAL_FAIL(e,k) | Matching evaluation before E | resolve COMPLETE/ERROR; SUPPRESSED; ready=false, error reason | DEGRADED |
| T14 | COMPUTING | EXPIRE(e,k) | Evaluation unresolved at E | resolve COMPLETE/ERROR with computation-deadline reason; ready=false | DEGRADED |
| T15 | PUBLISHING | PUB_OK(e,k) | Matching live attempt, ready, commit before E | Commit one normal snapshot; receipt SUCCEEDED; retain slot identity | COLLECTING |
| T16 | PUBLISHING | PUB_FAIL(e,k) | Matching pending attempt before E | receipt FAILED; ready=false; retain last confirmed snapshot | DEGRADED |
| T17 | PUBLISHING | EXPIRE(e,k) | No confirmed success by E | Revoke attempt; receipt UNCONFIRMED; ready=false; retain confirmed history | DEGRADED |
| T18 | COLLECTING, COMPUTING, PUBLISHING, DEGRADED | READINESS(v) | Valid current-session readiness observation | Set ready=v; no implicit recovery, retry, result or counter change | same |
| T90 | all five states | Any event not matched above | Invalid/stale/duplicate/out-of-window/unsupported or no enabled row | Reject with reason; preserve q and semantic context | same |

T90 may append a rejection diagnostic; it cannot change V, m, results, receipts,
snapshot, epoch or readiness. Invalid readings are thus explicit rejections, not
silent transitions. Repeated seal, release, completed operation or wrong attempt
events also take T90. READINESS in INITIALISING is rejected; INIT_OK establishes
initial readiness. RETRY outside INITIALISING is rejected; publication is never
retried inside the same slot.

### Priority and reachable-event coverage

After due calendar events have been ordered as section 3 specifies, evaluate a
matching table row; T90 has strictly last priority. Rows for each event are
disjoint: COLLECTING cutoff has incomplete/breach, incomplete/no-breach,
complete/ready and complete/not-ready; DEGRADED cutoff has incomplete,
complete/ready and complete/not-ready. COMPUTING EVAL_OK has ready/not-ready.
INIT outcome guards bind the current pending attempt. Other enabled event types
have one row. Thus every admitted event has exactly one selected row, including
rejection; completeness is by explicit case inspection, not model checking.

| Source | Enabled event families | Every other event |
|---|---|---|
| INITIALISING | Matching INIT outcomes; RETRY when not pending | T90 |
| COLLECTING | OPEN when idle, valid READING while open, matching CUTOFF, READINESS | T90 |
| COMPUTING | Matching EVAL outcomes/EXPIRE, READINESS | T90 |
| PUBLISHING | Matching PUB outcomes/EXPIRE, READINESS | T90 |
| DEGRADED | OPEN when idle, valid READING while open, matching CUTOFF, READINESS | T90 |

## 7. Startup, publication failure and operation boundaries — approved DEC-05

Startup failure remains INITIALISING, with an explicit failure diagnostic and no
slot/miss accounting before the session exists. RETRY is an explicit operator/
test-controlled decision with a new attempt identity; no automatic unbounded loop
or reboot resets required membership. A late outcome of a prior attempt is rejected.

The publication contract is **logical**, not an MQTT/HTTP exactly-once assertion.
T15 denotes a confirmed, uniquely identified normal snapshot commit. An attempt
must be fenced against commit at/after expiry or cancellation, and while
ready=false. READINESS(false) blocks commit but does not itself allocate/cancel
an attempt; readiness restored before E may enable the same still-live attempt.
T16 denotes known failure; T17 denotes no confirmed success, not proof that an
arbitrary remote side effect never occurred. Never relabel UNCONFIRMED as success,
retry that logical attempt, or revise SlotResult based on a late acknowledgement.
**Binding Phase 02 architecture requirement:** establish an ownership-safe,
correlated/fenced snapshot-commit contract that enforces the live attempt identity,
readiness and expiry/cancellation at the commit linearization point (INV-06/10).
This is a required architecture obligation, not approval of a particular actor,
API or transport design. SlotResult is the immutable resolution; the attempt is
one separately identified operation; T15 is its confirmed logical snapshot commit;
UNCONFIRMED means an external outcome is not established. These four objects/events
must not be conflated. No exactly-once transport delivery is claimed. Without
that contract an external ambiguous commit cannot satisfy INV-06/10 or LIVE-02;
it must be reported as a deviation/unknown, not hidden by this abstract model.

Failure sets ready=false; only a valid later readiness observation can restore
it. Even with ready=true, DEGRADED waits for an entire complete slot before T08.
No last reading, earlier candidate or repeated callback can authorize publication
for a later slot. Each next slot opens on the fixed calendar regardless of the
previous result's publication outcome, after its work expires or terminates.

## 8. Diagram and requirement coverage

Editable source: [fsm_diagram.mmd](fsm_diagram.mmd).
Rendered overview: [fsm_diagram.svg](fsm_diagram.svg).
Grouped edge labels identify **all** table rows; multi-source/same destinations
expand into individual edges. Self-loops include rejections and context-only actions.
The table/guards, not diagram geometry, define timing and action semantics.

| Requirement | Formal coverage | Representative review evidence |
|---|---|---|
| REQ-01/03/07 | Constant R, five states and sole semantic owner | Sections 2/5, diagram; no implementation claim |
| REQ-02/09/10 | Versioned model before application; stable T/INV IDs | Table and review report; model-to-code links deferred to 05/08 |
| REQ-04 | Fresh-only entry/commit | INV-02/08; T06/07/09/10 suppress; trace A/B/C |
| REQ-05 | Per-sensor cutoff count; second-miss degradation | INV-04/05, T07/T10; traces B/C |
| REQ-06 | One result, explicit stale/unknown, nonoverlapping calendar | INV-03/07/09; sections 3/4 |
| REQ-08 | Abstract normal snapshot commit only | Section 7; HTTP/API/protocol design deferred |
| REQ-11 | Set-based conflict policy and fixed cutoff; scoped equivalence | Trace D; Phase 10 tests/projection remain unapproved |
| REQ-12 | Logical age and distinct result/publication times | Section 4; actual latency trials deferred to 09 |

## 9. Representative traces — illustrative, not measured executions

Notation: T/A/N are the three required sensors; counters shown in that order.
Unless stated otherwise, ready=true, common epoch, Delta=10 and W=8 seconds,
t0=0 (startup succeeded at -10). Evaluation/publishing examples complete within
the available budget. Every OPEN is T04; accepted readings use T05.

### A. Nominal slot and startup retry

Before t0: INIT_FAIL(a0) T02 leaves INITIALISING; RETRY T03 starts a1; late
INIT_OK(a0) T90 is rejected; INIT_OK(a1) T01 establishes the session.
At 0 OPEN(0); T/A/N readings at 2/3/7. At 8 T08 seals complete inputs and resets
m=(0,0,0), enters COMPUTING. EVAL_OK at 8.1 T11 resolves slot 0 COMPLETE/READY
and enters PUBLISHING. PUB_OK at 8.2 T15 confirms snapshot 0 and returns to idle
COLLECTING. At 10 OPEN(1); no early new slot or second result for 0.

### B. First miss, second miss, continued silence and recovery

Start after A with confirmed snapshot 0 and last[A] from slot 0.

| Slot/cutoff | Cutoff inputs | Counters after seal | Transition/path | SlotResult / publication |
|---|---|---|---|---|
| 1 / 18 | T,N fresh; A absent | (0,1,0) | T06, COLLECTING stays | INCOMPLETE/NOT_RUN; SUPPRESSED; A STALE age_slots=1, elapsed age=18 |
| 2 / 28 | T,N fresh; A absent | (0,2,0) | T07 -> DEGRADED immediately | INCOMPLETE; SUPPRESSED; snapshot 0 remains historical |
| 3 / 38 | T,N fresh; A absent | (0,3,0) | T10, DEGRADED stays | INCOMPLETE; SUPPRESSED; no implicit removal of A |
| 4 / 48 | All fresh, ready | (0,0,0) | T08 -> COMPUTING; T11 at 48.1 -> PUBLISHING; T15 at 48.2 -> COLLECTING | COMPLETE/READY; one confirmed snapshot 4 |

Until 48.2, snapshot 0 is still the last confirmed snapshot; having a fresh A
reading in slot 4 does not itself publish or retroactively repair slots 1–3.
If no prior A value had existed, its missing diagnostic would be UNKNOWN with
absent value/age rather than STALE or zero. The times above are chosen examples.

### C. Nonconsecutive and multiple-sensor misses

From counters zero in COLLECTING: slot 0 misses A -> (0,1,0), T06; slot 1
misses N but A returns -> (0,0,1), T06; slot 2 misses A but N returns -> (0,1,0),
T06; slot 3 misses both A and N -> (0,2,1), T07. A alone suffices for degradation.
In DEGRADED a subsequent incomplete slot with A fresh and N missing resets A but
gives N its second consecutive miss; T10 retains DEGRADED. Recovery needs all R.

### D. Duplicates, conflicts, boundary, future and invalid events

Within slot 0, A=10 twice gives a singleton set; both T05, no extra result. A=10
and A=12 before cutoff give CONFLICT regardless of arrival permutation; with T/N
fresh the cutoff uses T06 and m[A]=1. A third repeated value cannot repair that
conflict. A malformed message takes T90; a later valid value can still satisfy A.
A reading considered exactly at 8 follows CUTOFF and takes T90; it cannot change
FZ or the miss count. Wrong epoch, unknown sensor, slot 1 before its release,
old slot 0 after finalization and READING while COMPUTING all take T90.
This is manual set/guard inspection, not execution of all permutations or a proof
of the Phase 10 hyperproperty. Different admission sets may produce different
results. Even identical admitted sensor values can give different behavior when
readiness, control or failure histories differ; the eventual equivalence relation
must explicitly address those relevant events rather than ignore them.

### E. Operation failure, unready complete slot and return

Complete slot 0 follows T08/T11. PUB_FAIL at 8.2 uses T16: SlotResult remains
COMPLETE/READY, receipt FAILED, ready=false, q=DEGRADED; no confirmed snapshot
exists if this was the first attempt. Complete slot 1 at 18 with ready=false
uses T09: COMPLETE/NOT_RUN, SUPPRESSED, m all zero, still DEGRADED. READINESS(true)
at 19 uses T18 and does not recover. A complete slot 2 at 28 may use T08/T11/T15.
If F instead fails, T13 resolves COMPLETE/ERROR; if it never returns before 10,
T14 resolves COMPLETE/ERROR. Neither failure increments fresh sensors' miss counts.

### F. Publication timeout and same-time next release

Slot 0 follows T08/T11 but has no confirmed commit before 10. At 10, T17 first
revokes its attempt and records UNCONFIRMED in DEGRADED. T04 then opens slot 1.
PUB_OK for slot 0 considered at 10 takes T90, as does a late EVAL_OK. There is
no second result/attempt for 0 and no mutation of the new slot. OPEN(1) establishes
current k=1; it is not rejected for failing to match the previous k=0. A publisher that
actually makes the expired ticket externally visible violates the required commit
contract; that behavior is not declared safe merely because its acknowledgement
was rejected. If wakeup is delayed past 18, overdue cutoff 1 is also processed;
unadmitted readings are absent, not backdated or silently skipped.

## 10. Approved decisions and remaining scope

The user's Phase 01 closure approval accepts DEC-01–06 below, the Phase 01 formal-
membership subset of DEC-07 and the Phase 01 input-equivalence premise of DEC-12,
subject to the incorporated clarifications. No other decision is automatically
approved. Altering this version's normative semantics requires controlled approval.

| Decision | Approved Phase 01 resolution | Boundary / alternative needing approval |
|---|---|---|
| DEC-01 | Strict fresh-only interpretation in section 1 | APPROVED; no change to academic brief |
| DEC-02 | Parameterized Delta/W, t0=t_ready+Delta, fixed half-open calendar, timer-first ties and explicit catch-up | Numeric defaults still unset; alternative sliding/early-close schedule changes eligibility and comparisons |
| DEC-03 | Coordinator-consideration admission time; current epoch/slot only; no future buffer; equal duplicate idempotence; conflicting valid values invalidate sensor-slot | Rejects delayed-queue inputs even if broker receipt was early; alternatives require revised traces and determinism scope |
| DEC-04 | Cutoff-only per-sensor counters; conflict counts unusable; second miss immediate; DEGRADED collects; whole complete ready slot plus successful publication for recovery | One full successful recovery slot, not a multi-slot hysteresis policy; threshold remains the approved two misses |
| DEC-05 | Explicit correlated startup retries; phase expiry at E before next OPEN; one publication attempt; error/unconfirmed outcomes; readiness gates | Commit fencing/correlation must be realizable in Phase 02; ambiguous remote effects are not exactly-once guarantees |
| DEC-06 | Separate input quality/evaluation/health/city condition; UNKNOWN if no history; logical ages from source slot; immutable result plus receipt | Seconds use logical slot origin, not physical measurement age; API encoding remains OPEN |
| DEC-07 (formal subset) | Constant three-member R and session epoch | Literal ID/schema/topic/QoS/session mapping and validation limits remain Phase 02 decisions |
| DEC-12 (Phase 01 premise only) | Identical canonical admitted sets under comparable configuration/epoch-relative slots are a premise; relevant readiness, control and failure events must also be accounted for | Full observable projection, event equivalence and empirical determinism acceptance remain OPEN for Phase 10 |

No choice is made here for DEC-08/09 architecture/API, DEC-10 simulation thresholds,
DEC-11 experiment design or DEC-13/14 academic/release constraints. Final specification
approval and explicit Phase 01 Git permission have now been granted by the user;
Phase 02 execution still requires separate explicit authorization.

## 11. Validation boundary

The model was reviewed by inspection of state/event partitions, guards, counter
updates, expiry ordering, result/receipt separation and the representative traces.
Mechanical document/diagram ID checks can detect transcription drift, not prove
reachability, liveness or implementation correctness. No model checker, executable
coordinator, custom verification framework or empirical performance data exists.
See the [Phase 01 review report](../../reports/phases/phase_01_report.md) for actual
checks, remaining approval criteria and limitations.
