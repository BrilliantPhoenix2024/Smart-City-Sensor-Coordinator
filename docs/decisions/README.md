# Decision register

Infrastructure choices below are implemented within the authorized Phase 00
scope and await Phase 00 review. They do not imply scientific-specification
approval. OPEN items are requirements for future controlled decisions, not defects
silently resolved by implementation.

| ID | Topic | Status | Resolution gate |
|---|---|---|---|
| ADR-0001 | Requirements provenance and approval boundaries | User-confirmed baseline; recorded | Phase 00 review |
| ADR-0002 | Python 3.13, venv, pinned/hash-checked tooling, src layout | Implemented; review pending | Phase 00 review |
| DEC-01 | Fresh-only publication vs one resolved output per slot and explicit stale tokens | OPEN | Phase 01 explicit user/instructor decision |
| DEC-02 | Slot duration/origin/IDs, monotonic deadlines, cutoff and tie policy; simulator alignment | OPEN | Phase 01 |
| DEC-03 | Late/future/duplicate/conflicting/malformed/unmatched reading admission; deterministic conflict policy | OPEN | Phase 01, protocol detail 02 |
| DEC-04 | First miss path, exact second-miss timing, per-sensor reset, continued DEGRADED and recovery readiness | OPEN | Phase 01 |
| DEC-05 | Initialisation/publish failure, next-slot scheduling, no-transition event rejection and guard priority/completeness | OPEN | Phase 01 |
| DEC-06 | UNKNOWN city condition, health, data quality, stale age and no previous snapshot | OPEN | Phase 01; API representation 02 |
| DEC-07 | Required stable sensor membership; IDs and topic mapping; QoS/retain/session/reconnect and schema limits | OPEN | Formal membership 01, protocols 02 |
| DEC-08 | FastAPI recommended vs Flask; read API vs outbound HTTP; snapshot ownership and errors | OPEN | Phase 02, consistent with 01 |
| DEC-09 | Queue bounds/backpressure, watchdog event ownership, MQTT callback bridge, lifecycle/cancellation | OPEN | Phase 02 |
| DEC-10 | Simulation distributions, thresholds/units, seeds and actual broker deployment approach | OPEN | Phases 02-03 |
| DEC-11 | Measurement sample size, metrics, repetitions, warm-up/exclusions, uncertainty and metadata | OPEN | Approved before Phase 09 trials |
| DEC-12 | Equivalent inputs, observable projection, fault/control events and admissibility assumptions | OPEN | Phase 10 definition before comparison |
| DEC-13 | Final report/slide/question counts, instructor template, timing and submission constraints | OPEN | Phase 12 |
| DEC-14 | License, release assets/rights and portfolio audience/publication | OPEN | Explicit user decisions before distribution |
| DEC-15 | Evidence retention limits and eventual distribution selection | PROPOSED in evidence index | Phase 00 review; revisit before large datasets |

## DEC-01 candidate interpretations (neither approved)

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
