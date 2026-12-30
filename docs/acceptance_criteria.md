# Phase acceptance criteria

Normative criterion text below is preserved from Master Prompt 02. Phase 00 actual
results and evidence are in the phase report; this document defines the gates.
Execution and acceptance status are maintained in the
[active checkpoint](progress/phase_status.md#active-execution-checkpoint), not here.
The 88 criterion identifiers and normative wording below remain unchanged;
this documentation migration grants no waiver or next-phase execution permission.
All criteria are mandatory unless explicitly amended. Hosted CI pending is not PASS.

## Phase 00 — Project Setup & Research Planning

- AC00-01 Original brief and six mandatory deliverables accurately preserved.
- AC00-02 RQs, scope/exclusions, roadmap and risk register present; unresolved decisions labeled.
- AC00-03 Reproducible clean environment setup documented and successfully exercised.
- AC00-04 Smoke tests and Ruff pass; dependency consistency verified; CI configuration valid and hosted run status honestly recorded.
- AC00-05 Evidence/logging/approval process established; no application coordinator logic written.
- AC00-06 Repository baseline, identity and visibility recorded when verifiable; no unauthorized remote changes.

## Phase 01 — Formal FSM Specification

- AC01-01 All five states and their entry/exit conditions explicitly documented.
- AC01-02 Transition table contains source, event, guard, action, destination, unique ID, and documented priority/completeness for reachable events.
- AC01-03 Approved publication interpretation resolves contradiction; clear incomplete-slot, normal and degraded behaviour.
- AC01-04 Two consecutive missed slots trigger DEGRADED according to explicitly defined timing; reset/recovery rules and stale-age semantics defined.
- AC01-05 All logical timing and message admission rules, including boundary, duplicates/conflicts and non-current slot messages are unambiguous.
- AC01-06 Invariants and conditional progress assumptions have IDs and example verification obligations.
- AC01-07 Diagram, text and nominal/fault traces agree; inspection limitations stated.
- AC01-08 User approval of formal reference recorded before any coordinator implementation.

## Phase 02 — System Architecture & Communication Protocol

- AC02-01 Every required actor has a distinct responsibility, mailbox and state ownership.
- AC02-02 All message contracts, MQTT schema/topic/QoS/reconnect policies documented and traceable.
- AC02-03 REST semantics preserve formal publishing guard and distinguish health/data quality/city status.
- AC02-04 Slot clock, actor lifecycle, message priority/admission, queue/cancellation and callback bridge designed consistently with model.
- AC02-05 Architecture/diagrams/ADR agree with approved FSM, no unapproved semantic change.
- AC02-06 Dependency choices and integration test plan reproducible and sources verified.

## Phase 03 — MQTT Infrastructure & Sensor Simulation

- AC03-01 Three node identities publish on the approved distinct topics using actual broker.
- AC03-02 Payloads match schemas and correct logical slot/unit semantics.
- AC03-03 Fixed intervals/configurations and seed reproduce logical readings; metadata qualifications stated.
- AC03-04 Controlled silence and delay settings function and are recorded.
- AC03-05 Unit and actual broker integration tests pass; unavailable broker cannot be reported PASS.
- AC03-06 Broker and simulators shut down reliably; instructions independently exercised.

## Phase 04 — Asyncio Actor Framework

- AC04-01 Required actor interfaces and ownership map agree with architecture.
- AC04-02 Three subscriber actors receive and route validated messages independently over queues.
- AC04-03 MQTT bridge uses supported thread-safe mechanism; tests cover delivery and invalid data.
- AC04-04 Lifecycle, backpressure, cancellation/error handling validated; no orphaned tasks in tested shutdown scenarios.
- AC04-05 No shared mutable coordinator state; stubs explicitly marked and no next-phase claims.
- AC04-06 Targeted and prior regression tests pass.

## Phase 05 — Synchronous-Reactive Coordinator

- AC05-01 Exactly five states; every implemented transition has a formal ID and valid guard.
- AC05-02 SR collection, computation and result resolution follow approved logical timing.
- AC05-03 No invalid/duplicate normal publication; incomplete result follows approved policy.
- AC05-04 Admission rules, duplicates, conflict handling and boundary semantics verified with deterministic tests.
- AC05-05 Formal miss counters, timeout, DEGRADED entry and recovery core behaviour covered.
- AC05-06 Actor sole ownership, deterministic policy and transition logging verified; no REST/watchdog completeness overclaim.
- AC05-07 Model deviations absent or controlled and approved, tests pass.

## Phase 06 — REST API & End-to-End Integration

- AC06-01 Approved REST endpoints/contracts implemented and validated.
- AC06-02 Actual broker sensor messages lead to expected SR normal result and retrievable REST status.
- AC06-03 No missing reading is represented as fresh; incomplete/no-previous conditions explicit.
- AC06-04 REST snapshot/state ownership and one logical normal publication per slot preserved.
- AC06-05 End-to-end startup/shutdown reproducible, failure paths and API contract tests pass.
- AC06-06 Documentation matches actual endpoint/publishing direction; no theoretical/transport guarantees overclaimed.

## Phase 07 — Fault Tolerance, Staleness & Recovery

- AC07-01 First miss and two consecutive misses behave exactly as formal model; no silent stale substitution.
- AC07-02 Consecutive misses counted/reset per sensor; multi-sensor and nonconsecutive misses covered.
- AC07-03 Continued DEGRADED operation and recovery guard verified, including previously silent sensor return and unsuccessful recovery conditions.
- AC07-04 Watchdog communicates over queues without unauthorized transition ownership.
- AC07-05 Late/malformed/duplicate/reconnect scenarios and publication failure follow approved behaviour.
- AC07-06 Actual broker fault run with REST health evidence; regression/lint pass and limitations documented.

## Phase 08 — Model-to-Code Traceability & Verification

- AC08-01 Every formal state, transition and invariant maps to inspected code and test/evidence.
- AC08-02 Every code transition is represented in formal model; no undocumented destination/write path.
- AC08-03 All reachable transition and guard cases evaluated; gaps explicitly reported with severity and disposition.
- AC08-04 Invalid transitions, incomplete publication, duplicate results, degraded behaviour and recovery tested.
- AC08-05 Traceability evidence matches actual approved revision, inspection and regression results.
- AC08-06 Claims limited to inspection and empirical tests; no false proof/model-checking assertion.

## Phase 09 — Performance Measurement & Experimental Evaluation

- AC09-01 Measurement plan and all metric definitions/units/origins/NA rules documented before trials.
- AC09-02 Normal and silence/degraded/recovery scenarios actually executed through broker; sample sizes/repetitions/seeds recorded.
- AC09-03 Raw results preserve provenance and failed/omitted observations with reasons; no illustrative data as real.
- AC09-04 Summary and figures reproducible from preserved data with analysis script.
- AC09-05 Latency, staleness and recovery reported with proper units/denominators/variability; no comparison of undefined publication latency as zero.
- AC09-06 Interpretations and limitations are bounded by measured configurations; regression checks pass.

## Phase 10 — Observational Determinism & Hyperproperty Analysis

- AC10-01 Input/observable equivalence precisely documented and consistent with approved timing/spec.
- AC10-02 All six complete-slot arrival permutations actually tested and evidence retained.
- AC10-03 Repeated multi-slot comparisons + missing/recovery/duplicate/conflicting/cutoff cases covered as applicable; negative control distinguishes changed input.
- AC10-04 Comparisons reproducible from preserved traces and documented projection, results honestly reported.
- AC10-05 Any counterexample investigated; material failure not masked or labeled PASS; remaining property scope stated.
- AC10-06 Reflection explains cross-run nature, assumptions and limitations; no universal proof claim.

## Phase 11 — Reproducibility & Final Quality Assurance

- AC11-01 Clean install independently reproduced in declared environment(s); exact versions recorded.
- AC11-02 Regression, lint, dependency and integration checks pass; all skips/errors/unsupported environments accounted for.
- AC11-03 Demo and analysis regeneration pass; raw results reproducible; runtime variability candidly explained.
- AC11-04 Formal and empirical claims cross-checked against source, code and evidence.
- AC11-05 Documentation commands, privacy/security/hygiene checks and traceability audited; no uncontrolled mutation.
- AC11-06 CI verification reflects actual hosted run or documented unverified status requiring explicit decision; final QA decision evidence-backed.

## Phase 12 — Final Academic Deliverables, Presentation & Examination Preparation

- AC12-01 All six original deliverables included in final academic package; report reflects actual approved revision.
- AC12-02 Report methodology/results/limitations and references fact-checked; all numeric claims from preserved data.
- AC12-03 Presentation has approved slide count, editable source, PDF and all notes; render and visually inspect every slide; no material content omitted or unreadable.
- AC12-04 English/Persian study guides and bilingual question bank accurate, simple and project-specific; agreed counts verified.
- AC12-05 Code walkthrough and demo script map to real files/commands and actual verified behaviour.
- AC12-06 Formal package and claim-to-evidence map complete and mutually consistent; no proof or test overclaim.
- AC12-07 Generated academic files open, PDF readable, checksums verified; private/PII material reviewed; scope deviations approved.

## Phase 13 — Official Release & Portfolio Preparation

- AC13-01 Final accepted revision and all distribution files verified; hashes computed from actual bytes; repository status clean/understood.
- AC13-02 Release authorization, visibility, rights and privacy explicitly resolved.
- AC13-03 Annotated tag and remote release target exact approved commit if authorized; actual hosted status documented.
- AC13-04 Published assets retrieved and checksums match where access permits; otherwise flagged unverified.
- AC13-05 Portfolio case study reflects real achievements and limitations; links verified; no unauthorized publication.
- AC13-06 Final project tracker marks each phase accepted/conditional/unknown with evidence; all remaining limits explicit; final verdict factual.
