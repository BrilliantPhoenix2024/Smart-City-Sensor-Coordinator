# MASTER PROMPT 02 — Lean Scientific Engineering: Phase Roadmap (v2.0)

**Project:** Formally Modelled Smart City Sensor Coordinator: FSM Specification, Python Simulation, and SR Coordination  
**Author:** Atefeh Mohammadi Dinani  
**Companion:** Smart_City_Master_Prompt_01_Governance.md  
**Revision:** 2026-12-28 — approved prospective revision  
**Lifecycle:** Phase 00–13; one authorized phase at a time

**Adoption:** The user approved this migration and accepted Phase 00 at `c410191bab0a4e93269bb77729699e08e562598d`. Phase 00 is closed; references below to finishing its remediation describe the transition context, not a new instruction to repeat completed work. Phase 01 requires separate authorization.

## 0. Universal execution contract

Read Master Prompt 01. This roadmap is a plan, not execution or Git authorization. Preserve the working academic brief and original acceptance criteria; all criterion IDs and wording below are retained from v1. Planned filenames/formats are adaptable: combine closely related documents and reuse existing artifacts rather than generating redundant files. Scientific requirements, required outputs and actual integration/experimental evidence must not be reduced.

At phase start inspect actual repository/status and confirm scope. Build the minimum complete deliverable and run targeted plus full regression/quality checks as applicable. Ordinary in-scope bug fixes/retries are allowed under implementation authority; stop only for genuine unresolved blockers or decisions outside scope. One concise phase report, actual test results, relevant evidence and links suffice unless a scientific deliverable needs more detail. Use actual staged checks and exact-SHA hosted CI following approved Git operations; no unsupported PASS. No next phase before explicit acceptance/authorization. Preserve historical evidence and currently active gates until an approved prospective migration (Master Prompt 01 Section 8). Do not restart completed work or weaken Phase 00 AC00-04.

## PHASE 00 — Project Setup & Research Planning

**Prerequisite:** Explicit Phase 00 authorization; resolve workspace/repository identity, confirm copy of original proposal. If repository exists, inspect it without overwriting user work.

**Objective:** Establish a reproducible research foundation without application implementation.

**Implementation:** Keep the existing project foundation; do not rebuild Phase 00. Preserve the brief, six deliverables, RQs, scope/exclusions, roadmap, risks, decisions and baseline. Maintain only necessary README/setup, isolated Python, locked dependencies, Git hygiene, pytest/Ruff and CI. Finish the current authorized clean-checkout/temp-directory correction and verify actual hosted CI; do not expand evidence tooling. No application code. Keep the publication/staleness decision OPEN.

**Deliverables:** Existing research proposal, roadmap/criteria/risk/status/decision records, scaffold, smoke tests and CI; one concise closure report with actual CI links.

**Acceptance criteria (unchanged)**
- AC00-01 Original brief and six mandatory deliverables accurately preserved.
- AC00-02 RQs, scope/exclusions, roadmap and risk register present; unresolved decisions labeled.
- AC00-03 Reproducible clean environment setup documented and successfully exercised.
- AC00-04 Smoke tests and Ruff pass; dependency consistency verified; CI configuration valid and hosted run status honestly recorded.
- AC00-05 Evidence/logging/approval process established; no application coordinator logic written.
- AC00-06 Repository baseline, identity and visibility recorded when verifiable; no unauthorized remote changes.

**Prohibited:** FSM code, sensor implementation, unrequested release/repository publication.
**Commit proposal:** chore: initialize smart city sensor coordinator research project

## PHASE 01 — Formal FSM Specification

**Prerequisite:** Phase 00 accepted; original brief verified. Resolve policy choice with user/instructor before approval.

**Objective:** Establish the formal reference before application code exists.

**Implementation:** Define the exact five-state FSM, entry/exit/invariants, complete transition catalogue (ID/source/event/guard/action/destination/priority), mutually exclusive/complete guards for reachable events and rejection rules. Obtain explicit decision on normal versus incomplete publication; define slot clock, deadlines, boundary tie rules, admission/duplicates/conflicts/future/late, per-sensor miss/reset/stale ages, degraded operation, recovery, startup/publish failure and next-slot paths. Include nominal and negative traces; separate safety and conditional progress; reconcile text and diagram before approval. No application implementation.

**Deliverables:** One authoritative FSM specification including state/transition tables, invariant IDs, SR/slot rules, example traces, editable diagram and decision/review record (separate only if useful).

**Acceptance criteria (unchanged)**
- AC01-01 All five states and their entry/exit conditions explicitly documented.
- AC01-02 Transition table contains source, event, guard, action, destination, unique ID, and documented priority/completeness for reachable events.
- AC01-03 Approved publication interpretation resolves contradiction; clear incomplete-slot, normal and degraded behaviour.
- AC01-04 Two consecutive missed slots trigger DEGRADED according to explicitly defined timing; reset/recovery rules and stale-age semantics defined.
- AC01-05 All logical timing and message admission rules, including boundary, duplicates/conflicts and non-current slot messages are unambiguous.
- AC01-06 Invariants and conditional progress assumptions have IDs and example verification obligations.
- AC01-07 Diagram, text and nominal/fault traces agree; inspection limitations stated.
- AC01-08 User approval of formal reference recorded before any coordinator implementation.

**Prohibited:** Coordinator code, silent modification of brief, unsupported claims of model checking/proof.
**Commit proposal:** docs(formal): establish coordinator FSM and synchronous-reactive specification

## PHASE 02 — System Architecture & Communication Protocol

**Prerequisite:** Approved Phase 01 specification and decision record.

**Objective:** Translate formal requirements into implementable interfaces and actor architecture.

**Implementation:** Design six required independent actors (three MQTT subscribers, SR coordinator, REST publisher, watchdog), simulators and clock/control events. Define ownership, typed messages/mailboxes, request-reply, thread-safe bridge, lifecycle, queue bounds and cancellation. Specify topic/schema/units/limits, ID mapping, QoS/retain/session/reconnect and transport duplicates. Agree REST direction and endpoints (status, health, sensors, metrics), initial/unavailable/stale semantics and ownership. Plan local broker, runtime, logs with formal IDs and real integration testing; verify version-sensitive APIs and dependency choices.

**Deliverables:** Architecture and actor/sequence diagrams, message contracts, MQTT schema/topic contract, REST contract, decisions and integration test plan; combine into a practical architecture/protocol document plus machine-readable schemas.

**Acceptance criteria (unchanged)**
- AC02-01 Every required actor has a distinct responsibility, mailbox and state ownership.
- AC02-02 All message contracts, MQTT schema/topic/QoS/reconnect policies documented and traceable.
- AC02-03 REST semantics preserve formal publishing guard and distinguish health/data quality/city status.
- AC02-04 Slot clock, actor lifecycle, message priority/admission, queue/cancellation and callback bridge designed consistently with model.
- AC02-05 Architecture/diagrams/ADR agree with approved FSM, no unapproved semantic change.
- AC02-06 Dependency choices and integration test plan reproducible and sources verified.

**Prohibited:** Full actor/coordinator implementation, unofficial unverified API assumptions, shared state architecture.
**Commit proposal:** docs(architecture): define actor architecture and IoT communication protocols

## PHASE 03 — MQTT Infrastructure & Sensor Simulation

**Prerequisite:** Phase 02 accepted; approved broker/topic/schema choices.

**Objective:** Create three reproducible virtual sensor nodes and an actual MQTT test environment.

**Implementation:** Set up local Mosquitto with safe local-only configuration. Implement traffic, air quality and noise simulators with fixed intervals, correct slot IDs/units, independent seeded generation, validation and controlled delay/silence. Test repeatable logical payloads and actual broker delivery for all nodes, timeouts and cleanup; exercise startup/shutdown instructions. Distinguish dynamic timestamps from deterministic data.

**Deliverables:** Sensor modules, broker config and run instructions, fixtures/scenarios, unit and actual broker integration tests/results.

**Acceptance criteria (unchanged)**
- AC03-01 Three node identities publish on the approved distinct topics using actual broker.
- AC03-02 Payloads match schemas and correct logical slot/unit semantics.
- AC03-03 Fixed intervals/configurations and seed reproduce logical readings; metadata qualifications stated.
- AC03-04 Controlled silence and delay settings function and are recorded.
- AC03-05 Unit and actual broker integration tests pass; unavailable broker cannot be reported PASS.
- AC03-06 Broker and simulators shut down reliably; instructions independently exercised.

**Prohibited:** Implementing SR coordinator or changing FSM; representing simulated readings as measured real city data.
**Commit proposal:** feat(sensors): implement three simulated MQTT urban sensor nodes

## PHASE 04 — Asyncio Actor Framework

**Prerequisite:** Phase 03 accepted, actual MQTT contract verified.

**Objective:** Create concurrent, queue-based infrastructure independent of coordinator business logic.

**Implementation:** Implement minimal actor lifecycle, message types, mailboxes, queue bounds, runtime and error paths. Implement three independent Paho subscriber actors with safe thread-to-event-loop bridge, validated routing and immutable/ownership-transferred messages. Only introduce needed interfaces/stubs for future components, labeled as such. Test routing, isolation, invalid inputs, backpressure, connection errors and cancellation/shutdown without fragile sleeps.

**Deliverables:** Actor/adaptor modules, lifecycle/ownership documentation and focused unit/integration tests.

**Acceptance criteria (unchanged)**
- AC04-01 Required actor interfaces and ownership map agree with architecture.
- AC04-02 Three subscriber actors receive and route validated messages independently over queues.
- AC04-03 MQTT bridge uses supported thread-safe mechanism; tests cover delivery and invalid data.
- AC04-04 Lifecycle, backpressure, cancellation/error handling validated; no orphaned tasks in tested shutdown scenarios.
- AC04-05 No shared mutable coordinator state; stubs explicitly marked and no next-phase claims.
- AC04-06 Targeted and prior regression tests pass.

**Prohibited:** Implementing coordinator policy, REST production endpoint behaviour, full watchdog/degraded feature before respective phases except pre-approved dependencies.
**Commit proposal:** feat(actors): implement asyncio message-driven coordination infrastructure

## PHASE 05 — Synchronous-Reactive Coordinator

**Prerequisite:** Approved formal model, Phase 04 accepted.

**Objective:** Implement five-state FSM and core SR logical coordination according to specification.

**Implementation:** Implement five-state FSM with explicit formal transition IDs/guards and sole coordinator state ownership. Implement slot clock/admission/normalization, SR computation and result/publication intent; handle incomplete results, timeout/miss counters, degradation/recovery core and logical result uniqueness exactly as approved. Use fake clock and transition/slot traces to test boundary, late/future/duplicate/conflicting/malformed events, reset/recovery, illegal transitions and guards. REST transport and operational watchdog belong to later phases.

**Deliverables:** Coordinator FSM/SR/slot/policy code, deterministic tests and traces, preliminary model-to-code table.

**Acceptance criteria (unchanged)**
- AC05-01 Exactly five states; every implemented transition has a formal ID and valid guard.
- AC05-02 SR collection, computation and result resolution follow approved logical timing.
- AC05-03 No invalid/duplicate normal publication; incomplete result follows approved policy.
- AC05-04 Admission rules, duplicates, conflict handling and boundary semantics verified with deterministic tests.
- AC05-05 Formal miss counters, timeout, DEGRADED entry and recovery core behaviour covered.
- AC05-06 Actor sole ownership, deterministic policy and transition logging verified; no REST/watchdog completeness overclaim.
- AC05-07 Model deviations absent or controlled and approved, tests pass.

**Prohibited:** Changing formal specification without approval; using actual REST publication as already verified; hiding missing sensor data.
**Commit proposal:** feat(coordinator): implement formally specified synchronous-reactive FSM

## PHASE 06 — REST API & End-to-End Integration

**Prerequisite:** Phase 05 accepted; REST contract approved.

**Objective:** Demonstrate MQTT-to-SR-to-REST integration with valid snapshots.

**Implementation:** Implement REST publisher actor and approved API/endpoint contract with mailbox-based snapshots, health and initial/unavailable/stale/diagnostic/normal representations. Preserve atomicity and logical uniqueness; handle publication failure. Wire actual MQTT broker, simulated sensors, subscribers, coordinator and running HTTP service into a simple runnable CLI/demo with controlled shutdown. Test real end-to-end flows and API negative paths.

**Deliverables:** REST/API code, application entry point, API contract/run instructions and actual broker-to-HTTP integration tests/results.

**Acceptance criteria (unchanged)**
- AC06-01 Approved REST endpoints/contracts implemented and validated.
- AC06-02 Actual broker sensor messages lead to expected SR normal result and retrievable REST status.
- AC06-03 No missing reading is represented as fresh; incomplete/no-previous conditions explicit.
- AC06-04 REST snapshot/state ownership and one logical normal publication per slot preserved.
- AC06-05 End-to-end startup/shutdown reproducible, failure paths and API contract tests pass.
- AC06-06 Documentation matches actual endpoint/publishing direction; no theoretical/transport guarantees overclaimed.

**Prohibited:** Bypassing FSM to serve new normal results directly; publishing public service without approval.
**Commit proposal:** feat(api): integrate REST status publishing with the SR coordinator

## PHASE 07 — Fault Tolerance, Staleness & Recovery

**Prerequisite:** Phase 06 accepted, Phase 01 failure semantics unchanged or approved amendment.

**Objective:** Demonstrate integrated watchdog and robust, explicit failure/recovery behaviour.

**Implementation:** Implement watchdog with queues and clear ownership (no competing authoritative miss counters). Verify first miss, consecutive miss count/reset per sensor, multi-sensor faults, continued DEGRADED and recovery, unsuccessful recovery, age and absent first snapshot. Exercise silence/delay, malformed/duplicate/reordered inputs, reconnect/publish failures via controllable tests and selected actual broker/REST fault runs. Document scope and limitations.

**Deliverables:** Watchdog/resilience code, fault scenarios, tests and selected real traces plus concise resilience documentation.

**Acceptance criteria (unchanged)**
- AC07-01 First miss and two consecutive misses behave exactly as formal model; no silent stale substitution.
- AC07-02 Consecutive misses counted/reset per sensor; multi-sensor and nonconsecutive misses covered.
- AC07-03 Continued DEGRADED operation and recovery guard verified, including previously silent sensor return and unsuccessful recovery conditions.
- AC07-04 Watchdog communicates over queues without unauthorized transition ownership.
- AC07-05 Late/malformed/duplicate/reconnect scenarios and publication failure follow approved behaviour.
- AC07-06 Actual broker fault run with REST health evidence; regression/lint pass and limitations documented.

**Prohibited:** Claiming fault-tolerance against untested network/system failures, redefining active sensor membership implicitly.
**Commit proposal:** feat(resilience): implement watchdog staleness detection and degraded recovery

## PHASE 08 — Model-to-Code Traceability & Verification

**Prerequisite:** Phases 01–07 accepted.

**Objective:** Inspect the complete system against the approved FSM and SR/protocol requirements.

**Implementation:** Finish bidirectional traceability: requirements, state/transition/invariant IDs, source locations tied to revision, test/evidence and reverse check of all transition write paths. Inspect reachable guards, entry/exit and examples. Test negative safety paths and conditional progress with relevant real broker tests; report gaps/coverage by kind, not as proof. Fix implementation discrepancies in phase; obtain approval for model changes.

**Deliverables:** One complete model-to-code traceability and compliance document, coverage/gaps and inspection record; focused regression tests/trace fixtures.

**Acceptance criteria (unchanged)**
- AC08-01 Every formal state, transition and invariant maps to inspected code and test/evidence.
- AC08-02 Every code transition is represented in formal model; no undocumented destination/write path.
- AC08-03 All reachable transition and guard cases evaluated; gaps explicitly reported with severity and disposition.
- AC08-04 Invalid transitions, incomplete publication, duplicate results, degraded behaviour and recovery tested.
- AC08-05 Traceability evidence matches actual approved revision, inspection and regression results.
- AC08-06 Claims limited to inspection and empirical tests; no false proof/model-checking assertion.

**Prohibited:** Artificial coverage inflation; retrofitting FSM without approval; unsupported universal correctness.
**Commit proposal:** test(formal): establish model-to-code traceability and invariant verification

## PHASE 09 — Performance Measurement & Experimental Evaluation

**Prerequisite:** Phase 08 accepted, measurement plan reviewed before collection.

**Objective:** Measure coordination latency and staleness under controlled scenarios, including node silence.

**Implementation:** Before trials approve metric definitions (monotonic origins/units/denominators/NA), including round, collection/computation and REST availability latency, normal publication ratio, missingness, stale age, degradation and recovery timing. Execute actual broker/API normal, cutoff/delay, first/second miss, continued/multiple silence, recovery and arrival-order scenarios with repeated runs/seeds/configuration and sample-size rationale. Retain raw data, failures/exclusions, script reproducible analysis; summarize n, distributions/variability/percentiles and limitations; no fabricated data or zero for undefined latency.

**Deliverables:** Metric/scenario plan, raw CSV/JSON/traces and reproducible analysis/figures; one measurement report, compact metadata/manifest for the actual experiment dataset.

**Acceptance criteria (unchanged)**
- AC09-01 Measurement plan and all metric definitions/units/origins/NA rules documented before trials.
- AC09-02 Normal and silence/degraded/recovery scenarios actually executed through broker; sample sizes/repetitions/seeds recorded.
- AC09-03 Raw results preserve provenance and failed/omitted observations with reasons; no illustrative data as real.
- AC09-04 Summary and figures reproducible from preserved data with analysis script.
- AC09-05 Latency, staleness and recovery reported with proper units/denominators/variability; no comparison of undefined publication latency as zero.
- AC09-06 Interpretations and limitations are bounded by measured configurations; regression checks pass.

**Prohibited:** Fabricated metrics, unsupported real-city performance claims, hidden exclusion/selection.
**Commit proposal:** feat(evaluation): measure coordination latency staleness and recovery performance

## PHASE 10 — Observational Determinism & Hyperproperty Analysis

**Prerequisite:** Phase 09 accepted and approved policy stable.

**Objective:** Establish bounded evidence about equivalence of logical output traces across executions.

**Implementation:** Define eligible-input equivalence (initial state/config/seed, slots, messages/missing/control/boundary policy) and observable projection before testing. Compare logical city outcomes, freshness, slot IDs, publication presence/results and required state/diagnostic events; justify excluded nonlogical metadata. Test all six permutations of three distinct messages, seeded multi-slot/fault/recovery/duplicate/conflict/cutoff cases, positive and negative controls, controlled harness and selected live broker runs when feasible. Preserve traces/counterexamples; discuss assumptions and cross-run property limits without proof claims.

**Deliverables:** One observational determinism specification/reflection and results report (may be combined), projection/runner, tests and actual trace data.

**Acceptance criteria (unchanged)**
- AC10-01 Input/observable equivalence precisely documented and consistent with approved timing/spec.
- AC10-02 All six complete-slot arrival permutations actually tested and evidence retained.
- AC10-03 Repeated multi-slot comparisons + missing/recovery/duplicate/conflicting/cutoff cases covered as applicable; negative control distinguishes changed input.
- AC10-04 Comparisons reproducible from preserved traces and documented projection, results honestly reported.
- AC10-05 Any counterexample investigated; material failure not masked or labeled PASS; remaining property scope stated.
- AC10-06 Reflection explains cross-run nature, assumptions and limitations; no universal proof claim.

**Prohibited:** Ignoring material output differences, treating different accepted inputs as equivalent, claiming finite tests prove general hyperproperty.
**Commit proposal:** test(determinism): evaluate order-independent synchronous-reactive behaviour

## PHASE 11 — Reproducibility & Final Quality Assurance

**Prerequisite:** Phase 10 accepted; all required deliverables have evidence.

**Objective:** Independently reproduce, audit and quality-check the full software and research outputs.

**Implementation:** Reproduce clean install with declared pinned versions and isolated environment(s), run all tests, Ruff, dependency checks and actual broker/API integrations, coverage if configured, inspect actual hosted matrix. Run live demo, regenerate analysis from existing raw data and repeat selected experiments with variability caveats. Cross-check formal/empirical claims, traceability, references, privacy/security/hygiene, shutdown and README instructions; record remaining limits, unsupported platforms and any defects.

**Deliverables:** Verified setup/README, one final QA/scientific integrity report with compact claim-to-evidence map and actual regression/CI/demo evidence.

**Acceptance criteria (unchanged)**
- AC11-01 Clean install independently reproduced in declared environment(s); exact versions recorded.
- AC11-02 Regression, lint, dependency and integration checks pass; all skips/errors/unsupported environments accounted for.
- AC11-03 Demo and analysis regeneration pass; raw results reproducible; runtime variability candidly explained.
- AC11-04 Formal and empirical claims cross-checked against source, code and evidence.
- AC11-05 Documentation commands, privacy/security/hygiene checks and traceability audited; no uncontrolled mutation.
- AC11-06 CI verification reflects actual hosted run or documented unverified status requiring explicit decision; final QA decision evidence-backed.

**Prohibited:** Claiming cross-platform support without tests, changing experiments/results without provenance, accepting broken CI silently.
**Commit proposal:** chore(qa): establish reproducibility scientific integrity and final verification

## PHASE 12 — Final Academic Deliverables, Presentation & Examination Preparation

**Prerequisite:** Phase 11 accepted, approved final scientific results and evidence. Confirm any instructor template, length, time and submission constraints.

**Objective:** Produce academic-grade materials and ensure the author can explain and defend the work.

**Implementation:** Confirm instructor constraints; assemble all six original deliverables and agreed additional academic materials from the accepted revision. Research report (suggested 15–20 pages, editable + PDF): background/related work with verified references, RQs, design, implementation, traceability, methodology, actual results/units/limitations and conclusion. Standalone approved FSM package with diagram/table/invariants/timing/faults/traceability. Presentation (suggested 18 slides, 15–20 minutes, editable PPTX + PDF) with speaker notes, speaking script and timing; use diagrams and actual figures. English and Persian study guides; bilingual oral question bank (suggested 80, adjustable to course/user): short oral answer, detailed English, simple Persian, project example/follow-up. Code walkthrough and runnable demo showing normal, misses, degraded/recovery, arrival order and API with troubleshooting/backup. Validate exports open/render, slide legibility and numeric/source consistency. Use concise references/claim mapping, not duplicate evidence reports.

**Deliverables:** Academic report, formal package, presentation/PDF/notes, study guides, question bank, code walkthrough, demonstration guide and submission checklist with hashes for distributed immutable artifacts.

**Acceptance criteria (unchanged)**
- AC12-01 All six original deliverables included in final academic package; report reflects actual approved revision.
- AC12-02 Report methodology/results/limitations and references fact-checked; all numeric claims from preserved data.
- AC12-03 Presentation has approved slide count, editable source, PDF and all notes; render and visually inspect every slide; no material content omitted or unreadable.
- AC12-04 English/Persian study guides and bilingual question bank accurate, simple and project-specific; agreed counts verified.
- AC12-05 Code walkthrough and demo script map to real files/commands and actual verified behaviour.
- AC12-06 Formal package and claim-to-evidence map complete and mutually consistent; no proof or test overclaim.
- AC12-07 Generated academic files open, PDF readable, checksums verified; private/PII material reviewed; scope deviations approved.

**Prohibited:** Pretending report/presentation output was verified without render/open check; unverified references, numbers, exam claims; replacing original mandatory outputs with unrelated extras.
**Commit proposal:** docs(academic): prepare research report presentation and examination materials

## PHASE 13 — Official Release & Portfolio Preparation

**Prerequisite:** Phase 12 accepted; final repository and academic artifact review; explicit permission for intended release actions, license and visibility.

**Objective:** Package and verify a reproducible academic release; prepare a truthful CodeMitRad case study.

**Implementation:** Verify accepted revision and all distribution outputs, license/rights/privacy, changelog/release notes and release artifact hashes. Obtain explicit permission for any release preparation commit/push, annotated tag, publication and visibility (private package if requested). Verify actual tag/release/remote SHA and downloaded artifact hashes where available. Prepare truthful CodeMitRad portfolio case study with problem, architecture, demo, measured metrics, context, limitations and verified links; no automatic publication or claim of real industrial deployment.

**Deliverables:** CHANGELOG/release notes, approved v1.0.0 tag/release or private package, exact artifact checksum manifest, short release verification and portfolio case study.

**Acceptance criteria (unchanged)**
- AC13-01 Final accepted revision and all distribution files verified; hashes computed from actual bytes; repository status clean/understood.
- AC13-02 Release authorization, visibility, rights and privacy explicitly resolved.
- AC13-03 Annotated tag and remote release target exact approved commit if authorized; actual hosted status documented.
- AC13-04 Published assets retrieved and checksums match where access permits; otherwise flagged unverified.
- AC13-05 Portfolio case study reflects real achievements and limitations; links verified; no unauthorized publication.
- AC13-06 Final project tracker marks each phase accepted/conditional/unknown with evidence; all remaining limits explicit; final verdict factual.

**Prohibited:** Publicizing private code/assets, inventing release links/SHAs, bypassing approval or publishing unsupported claims.
**Commit proposal:** release: prepare v1.0.0 academic research distribution

## Final completion checklist

- Five-state approved specification, complete textual transition catalogue, diagram, invariants and slot/timeout/recovery decision.
- Three simulated MQTT sensor nodes with reproducible data and actual broker tests.
- Independent asyncio actors using queue communication, single-owner coordinator state.
- Formally traceable SR logic, valid normal status publication and explicit incomplete/degraded diagnostics/recovery.
- REST contract and end-to-end operation verified.
- Bidirectional model-to-code matrix, inspection and invariant tests.
- Reproducible latency/staleness/fault experiments, raw data, metrics and report.
- Precisely scoped observational determinism analysis and multi-run traces, with limitations.
- Reproducible environment, clean QA and tested CI scope documented.
- Academic report, formal package, presentation/speaker notes, English/Persian study guides, bilingual examination bank, code walkthrough and live demonstration.
- Approved release and portfolio package with actual SHA/checksum verification.

Do not declare completion based on a checklist alone. The acceptance and evidence state of each phase controls the final verdict.

END OF MASTER PROMPT 02 — LEAN v2.0
