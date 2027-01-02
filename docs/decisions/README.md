# Decision register

## Current decision boundary — Phase 10A, 2026-12-31

Phase 09 is ACCEPTED at `9a82d11c55081ab98aae6acdcf7de6c76fc4ff01`;
[push run 52980781696](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52980781696)
passed Windows/Ubuntu, 257 cases in each clean/full cycle. DEC-11 remains APPROVED.
Only Phase 10A design is authorized. The [DEC-12 proposal v0.1](../formal/observational_determinism_proposal.md)
is REVIEW PENDING; full DEC-12 remains OPEN and its Phase 01 premise remains
approved. No implementation, comparison execution, experiments, staging, commit or
push is authorized. Earlier boundaries below retain their historical scope.

## Current decision boundary - 2026-12-31

DEC-11 is APPROVED by explicit user authorization of protocol v1.0 and Phase 09B
execution. The primary latency estimand equally weights valid run-level means;
administrative horizon censoring is distinct from execution FAILURE and telemetry
UNKNOWN. Historical design, accepted execution baseline and actual instrumented
source identity remain distinct. See the [approved protocol](../experiments/phase_09_experimental_plan.md).
Phase 09B implementation, two pilots, 96 serial main runs and local analysis are
authorized and now locally completed, REVIEW PENDING; final acceptance and Git
publication are not granted. DEC-12 remains OPEN;
Phase 10 is unauthorized. Earlier boundaries below retain their historical scope.

## Current decision boundary - 2026-12-30

Phase 08 is ACCEPTED under its previously approved conditional closure: AC08-01-06
are PASS in the [report](../../reports/phases/phase_08_report.md), and
[hosted push run 52760970864](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52760970864)
passed both Windows/Ubuntu jobs for `fa40d7222b5dd34533ee69ca5f0339ed2fd337e1`.
See the [active checkpoint](../progress/phase_status.md#active-execution-checkpoint).
DEC-11 measurement planning and DEC-12 full equivalence remain OPEN; Phase 09A is
REVIEW PENDING without execution permission. The seven-file documentation migration
does not approve either decision or any Git action. Entries below preserve their
historical scope and original approval/evidence records.

## Phase 08 inspection boundary — 2026-12-30

The user accepted Phase 07 and authorized bidirectional inspection/verification.
[Consolidated mapping](../coordinator_implementation.md) records all formal rows,
invariants, guards, reverse mutation paths and gap dispositions. G08-01 corrects
live control ordering after a heartbeat-delivery await, preserving the approved
readiness/cancellation priority and atomic owner fence. No normative FSM amendment
or new scientific decision. G08-05 narrows error handling to preserve the approved
owner-unavailable 503 versus unexpected-defect 500 contract. Measurement design/DEC-11 and full observational
equivalence/DEC-12 remain OPEN for Phases 09/10. Phase 08 remains REVIEW PENDING;
publication and Phase 09 require explicit authorization.

## Phase 07 implementation boundary — 2026-12-30

The user accepted Phase 06 and authorized completing the existing watchdog under
Architecture v1.0: 0.25-second checks, 1-second heartbeat expiry, bounded queue
probes/evidence and coordinator-computed readiness. See [resilience](../resilience.md).
Recovery still requires a complete fresh slot and successful T15. No additional
actor, state, sensor membership change or normative amendment. Expected local MQTT
publication failures are recorded without terminating future logical generation;
unexpected/critical delivery defects remain fail-stop. Dependency pins are unchanged.
DEC-11 measurement planning and DEC-12 full equivalence remain OPEN; Phase 08 and
Git publication require separate authorization. Earlier entries retain their scope.

## Phase 06 implementation boundary — 2026-12-30

The user accepted Phase 05 and authorized the approved FastAPI/Uvicorn architecture
and necessary locked dependencies for Phase 06. FastAPI 0.170.1/Uvicorn 0.58.0 and
required transitives installed under hash enforcement in isolated CPython 3.13;
existing pins and normative contracts are preserved. See the [API guide](../rest_api.md)
for official version/API references and the limited queue-based lifecycle observer.
DEC-08's read direction/sole owner remains binding. No full operational watchdog,
automatic publisher-repair policy or normative FSM change is introduced. DEC-11
latency/sample definitions and DEC-12's full equivalence remain OPEN; the API latency
field is null. Phase 06 remains REVIEW PENDING without Git publication authorization.

## Phase 05 implementation boundary — 2026-12-29

Implement approved FSM/architecture semantics with one owner, immutable results,
fixed demo-threshold-v1 policy, correlated attempts and the existing queue contracts.
The direct fake-clock core and controllable publication port are test interfaces,
not a REST publisher or new scientific policy. Readiness sources are explicitly
configured current-session test controls; production health aggregation remains
later. Retention uses the approved 64-slot result/receipt ring, with no experiment
retention decision inferred. No approved model/guard/priority is amended; DEC-11,
full DEC-12 and later academic/release choices remain OPEN. See
[Phase 05 traceability](../coordinator_implementation.md) and [review](../../reports/phases/phase_05_report.md).

## Phase 04 implementation boundary — 2026-12-29

Implement the approved bounded ingress/bridge/lifecycle design with standard
asyncio TaskGroup, queues and immutable message dataclasses. Normal stop drains
accepted mailboxes; failure/cancellation uses explicit fail-stop cleanup. Common
Actor protocol and queue-only ports are interfaces for future roles, not an FSM,
REST service or watchdog implementation. Connection generations are transport
provenance and never approve epoch/slot admission or recovery. Existing dependencies,
wire schema and approved DEC-01–10 scopes remain unchanged; later scientific
choices, including DEC-11/full DEC-12, remain OPEN. See
[lifecycle scope](../actor_lifecycle.md) and [Phase 04 review](../../reports/phases/phase_04_report.md).

## Phase 03 implementation choices — 2026-12-29

Within the latest sensor/MQTT authorization, implement the approved topics/schema,
synthetic distributions, seeds and timing. Paho MQTT 2.1.0 supplies transport;
jsonschema 4.26.0 validates the authoritative installed schema without duplicating
its constraints. Necessary transitives are pinned/hash-locked; existing tool pins
remain unchanged. No FastAPI or later-phase dependency is introduced. Actual
Python 3.13 compatibility is checked on Windows; cross-platform runtime claims
and architecture candidate Mosquitto 2.1.4 remain unverified. Local broker tests
use the existing 2.1.2 executable without changing its system installation/service.
DEC-11 and later-scoped DEC-12–15 remain unresolved. No formal decision changes.
See [Phase 03 verification](../../reports/phases/phase_03_report.md).

## Phase 02 approved architecture v1.0 — 2026-12-29

The user's Phase 02 closure approval accepts **DEC-07, DEC-08 and DEC-09 within
Phase 02 scope**, and **only the Phase 02 subset of DEC-10**. The authoritative
[architecture v1.0](../architecture/system_architecture.md#10-consolidated-approved-decisions-and-remaining-scope)
incorporates the four requested clarifications: health recovery completes only at
T15; bounded bridge draining continues without new packets; CancelAttempt maps to
T16 before commit, T17 at expiry and T90 after completion; critical control delivery
failure uses existing lifecycle supervision to fail-stop with owner-observation
ordering. No additional FSM state, transition or shared snapshot owner is approved.

The MQTT/schema contracts and six-actor design are preserved. Numeric demonstration
and queue defaults are approved design choices, not measured capacity. Candidate
package versions require actual installation/compatibility verification in their
implementation phases; no lock change is authorized by this design approval.
FSM v1.0 and Phase 01 approvals remain unchanged. Later experiment, full equivalence,
academic and release decisions remain OPEN. Scoped final checks and Phase 02
commit/push/hosted verification are authorized; Phase 03 is not. Earlier proposal
and approval entries below retain their original dated scope.

## Phase 02 architecture/protocol proposals — 2026-12-29

The user authorized design only on baseline
`4c7c1918d64c814b090dd700bb660dac14f0ef29`. The consolidated
[architecture/protocol candidate](../architecture/system_architecture.md#10-consolidated-approved-decisions-and-remaining-scope)
proposes the remaining DEC-07 wire contract, DEC-08 FastAPI read interface and
single-owner snapshot design, DEC-09 bounded actor/bridge/lifecycle/fencing design,
and the Phase 02 subset of DEC-10 broker/simulation choices. **All are PROPOSED,
not approved or implemented.** The coordinator is the sole commit/snapshot owner;
the independent REST publisher requests commits/reads through mailboxes.

Approved FSM v1.0, DEC-01–06 and the approved Phase 01 subsets of DEC-07/12 remain
unchanged. Architecture proposals do not approve later experimental, full
observational-equivalence, academic or release decisions. No Phase 03 or Git
operation is authorized. Earlier status entries below retain their dated scope.

## Phase 01 approved formal reference — 2026-12-29

The user's Phase 01 closure approval accepts **DEC-01 through DEC-06**, only the
Phase 01 formal-membership subset of DEC-07 and only the Phase 01 input-equivalence
premise of DEC-12. The approved [FSM v1.0](../formal/fsm_specification.md) incorporates
all three requested clarifications: event-specific guards and explicit OPEN slot
assignment; distinct result/attempt/confirmed commit/UNCONFIRMED outcome with a
binding ownership-safe commit-fencing requirement for Phase 02; and readiness,
control and failure events in eventual Phase 10 observational equivalence.

See [approved decisions and scope](../formal/fsm_specification.md#10-approved-decisions-and-remaining-scope).
All remaining architecture, wire protocol, implementation, experiment and release
choices remain OPEN for their designated phases. Numeric Delta/W examples are not
approved deployment defaults. The user authorized final local checks and a separate
Phase 01 commit/push/hosted verification only after all mandatory checks pass.
No Phase 02 implementation is authorized. Earlier v0.1 artifacts are retained
outside Git; this register records the actual approval, not an inferred decision.

Phase 00 infrastructure entries below retain their original dated wording;
Phase 00 and the Lean migration have since been accepted by the user.

Infrastructure choices below are implemented within the authorized Phase 00
scope and await Phase 00 review. They do not imply scientific-specification
approval. OPEN items are requirements for future controlled decisions, not defects
silently resolved by implementation.

| ID | Topic | Status | Resolution gate |
|---|---|---|---|
| ADR-0001 | Requirements provenance and approval boundaries | User-confirmed baseline; recorded | Phase 00 review |
| ADR-0002 | Python 3.13, venv, pinned/hash-checked tooling, src layout | Implemented; review pending | Phase 00 review |
| DEC-01 | Fresh-only publication vs one resolved output per slot and explicit stale tokens | APPROVED: Phase 01 closure, FSM v1.0 | Normative changes require approval; later-phase detail remains scoped |
| DEC-02 | Slot duration/origin/IDs, monotonic deadlines, cutoff and tie policy; simulator alignment | APPROVED: Phase 01 closure, FSM v1.0 | Normative changes require approval; later-phase detail remains scoped |
| DEC-03 | Late/future/duplicate/conflicting/malformed/unmatched reading admission; deterministic conflict policy | APPROVED: Phase 01 closure, FSM v1.0 | Normative changes require approval; later-phase detail remains scoped |
| DEC-04 | First miss path, exact second-miss timing, per-sensor reset, continued DEGRADED and recovery readiness | APPROVED: Phase 01 closure, FSM v1.0 | Normative changes require approval; later-phase detail remains scoped |
| DEC-05 | Initialisation/publish failure, next-slot scheduling, no-transition event rejection and guard priority/completeness | APPROVED: Phase 01 closure, FSM v1.0 | Normative changes require approval; later-phase detail remains scoped |
| DEC-06 | UNKNOWN city condition, health, data quality, stale age and no previous snapshot | APPROVED: Phase 01 closure, FSM v1.0 | Normative changes require approval; later-phase detail remains scoped |
| DEC-07 | Required stable sensor membership; IDs and topic mapping; QoS/retain/session/reconnect and schema limits | APPROVED: formal membership and Phase 02 wire/protocol scope | Later deployment/security/schema amendments require approval |
| DEC-08 | FastAPI recommended vs Flask; read API vs outbound HTTP; snapshot ownership and errors | APPROVED: Phase 02 read API and sole-owner design | Outbound/durable/multi-worker design not approved |
| DEC-09 | Queue bounds/backpressure, watchdog event ownership, MQTT callback bridge, lifecycle/cancellation | APPROVED: Phase 02 design, including closure clarifications | Runtime implementation/races require later tests |
| DEC-10 | Simulation distributions, thresholds/units, seeds and actual broker deployment approach | APPROVED: Phase 02 illustrative simulation/local-broker subset only | Phase 03 implementation/compatibility; later experiment design remains open |
| DEC-11 | Measurement sample size, metrics, repetitions, warm-up/exclusions, uncertainty and metadata | APPROVED: explicit Phase 09B authorization, protocol v1.0 | Equal-weight run-mean primary estimand; administrative censoring separate from FAILURE/UNKNOWN; preserve design/execution/source identities |
| DEC-12 | Equivalent inputs, observable projection, fault/control events and admissibility assumptions | APPROVED: explicit Phase 10B authorization, specification v1.0 | Bounded evaluation authorized; preserve I/P, control ordering, independent conformance and honest UNKNOWN; no universal proof |
| DEC-13 | Final report/slide/question counts, instructor template, timing and submission constraints | OPEN | Phase 12 |
| DEC-14 | License, release assets/rights and portfolio audience/publication | OPEN | Explicit user decisions before distribution |
| DEC-15 | Evidence retention limits and eventual distribution selection | PROPOSED in evidence index | Phase 00 review; revisit before large datasets |

## Historical Phase 00 candidate interpretations

The strict interpretation below is now approved as DEC-01 by the Phase 01 user
authorization above. The alternative remains unapproved. Its previously proposed
timing/recovery details were not automatically approved with DEC-01; they are now
approved through the separate Phase 01 closure decision recorded above.

Recommended strict candidate: each completed slot has a logical SlotResult,
including an explicit incomplete/stale result. Normal publication needs fresh
readings from every required active sensor. A first miss suppresses normal
publication, exposes diagnostics and retains any last valid snapshot with age.
Its complete path back to collection, second-miss DEGRADED timing and recovery
must be specified without a sixth state or implicit membership changes.

Alternative candidate: publish a resolved fresh-or-stale token result each slot.
This changes the original publication guard and requires explicit approval of the
amendment; it cannot be claimed to satisfy the unchanged strict guard.

## Change procedure

Propose a versioned ADR with context, alternatives, consequences and affected REQ,
formal, test and evidence IDs. Obtain explicit approval of normative changes.
Update model and code together within authorized scope, rerun relevant and full
regression checks, preserve prior evidence and record the superseded revision.
No later implementation may silently retrofit the model. Formal transition IDs
are intentionally absent from Phase 00.
