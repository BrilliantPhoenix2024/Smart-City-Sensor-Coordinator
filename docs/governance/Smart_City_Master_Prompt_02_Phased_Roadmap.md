# MASTER PROMPT 02 — Detailed Phase-by-Phase Implementation Roadmap

**Project:** Formally Modelled Smart City Sensor Coordinator: FSM Specification, Python Simulation, and SR Coordination  
**Author:** Atefeh Mohammadi Dinani  
**Companion:** Smart_City_Master_Prompt_01_Governance.md (mandatory)  
**Lifecycle:** Phase 00 through Phase 13; one authorized phase at a time

## 0. Universal execution contract

Read Master Prompt 01 first. Follow its language, scientific integrity, baseline verification, approval and Git rules. This roadmap is a plan, not an authorization. All deliverables, file names, test requirements and criteria below are planned; none has been verified yet. Adapt file paths to the actual approved repository layout and record changes. Each phase must have a durable completion report with the actual acceptance matrix, commands and evidence. Do not invent test counts or force a fixed count. All criteria are mandatory unless explicitly amended with a documented decision; absence of evidence is not a pass. At the end of each phase, stop before commit/push and next phase, request review, and follow the separately authorized closure process. If blocked, describe the blocker and precise decision needed.

Common definition of done: all phase criteria evaluated; prior regression suite and applicable quality checks executed; no unexplained failures; changed-file scope reviewed; documentation/evidence consistent; explicit limitations; user approval and subsequently verified commit/push/CI, where applicable, before starting the next phase. Report unavailable remote/CI separately. Do not convert an unapproved failure into a pass.

## PHASE 00 — Project Setup & Research Planning

**Prerequisite:** Explicit Phase 00 authorization; resolve workspace/repository identity, confirm copy of original proposal. If repository exists, inspect it without overwriting user work.

**Objective:** Establish a reproducible research foundation without application implementation.

**Tasks**
- Preserve the original academic brief and all expected deliverables; define RQ1–RQ3, scope, research contribution, exclusions, risks and expected evidence.
- Create minimal repository structure, README, pyproject, environment setup, ignore/line-ending policy, test and Ruff configuration and CI workflow. Select supported Python/dependency versions from actual environment and verified documentation; avoid unnecessary runtime packages.
- Establish phase acceptance matrix, evidence index, phase status/decision log, contribution/approval rules and initial smoke tests limited to infrastructure.
- If remote configuration/creation is necessary, ask user for authorization; do not make public. Record baseline and installation commands.
- Record publication/staleness semantic tension as open Phase 01 decision, not a resolved approval.

**Deliverables:** docs/research_proposal.md, docs/project_roadmap.md, docs/acceptance_criteria.md, docs/risk_register.md, docs/progress/phase_status.md, docs/decisions/, README.md, pyproject.toml, CI/test scaffolding, baseline report.

**Acceptance criteria**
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

**Tasks**
- Define exactly INITIALISING, COLLECTING, COMPUTING, PUBLISHING and DEGRADED. Create diagram and structured state catalogue including entry/exit conditions and invariants.
- Resolve strict publishing vs every-slot-result tension described in governance. Recommended strict policy is NOT pre-approved. Define internal slot result, health diagnostic and normal REST status separately, or obtain approval for a revised stale-token guard.
- Specify transitions by ID with triggering event, guard, action, destination and priority. Include first missed slot (without normal publication under strict policy), second consecutive miss, continued degraded operation, recovery, startup failures, publication failures, next round and invalid-event handling. Do not use implicit state changes or a sixth state.
- Specify required active sensor set, slot IDs, scheduling, monotonic deadlines, cutoff/tie policy, per-sensor miss counter/reset, staleness age, recovery guard, completeness, duplicate/conflict/future/late admission rules and timeout semantics. Define how failure cases affect health, result and publication.
- Define safety invariants and progress assumptions separately; enumerate reachable state's event categories and guard coverage. Add example traces for nominal, first miss, second miss, recovery, late/no input and publish failure.
- Review diagram against textual transition catalogue, state and transition IDs. Document ambiguities and decisions; structured text is authoritative if diagrams are illustrative.

**Deliverables:** docs/formal/fsm_specification.md, fsm_diagram.svg or equivalent editable source + render, transition_table.md, invariants.md, coordination_policy.md, slot_semantics.md, example_traces.md, specification_review.md, ADR for publication decision.

**Acceptance criteria**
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

**Tasks**
- Define actors: traffic subscriber, air-quality subscriber, noise subscriber, coordinator, REST publisher, watchdog; supporting simulated sensor publishers and slot-clock/control events with ownership and lifecycle.
- Establish message types/queues, input ownership, request/reply for API, thread-safe MQTT integration approach, backpressure and graceful cancellation. Avoid shared mutable application state and global coordinator variables.
- Define topics (proposed smartcity/sensors/traffic/readings, /air_quality/readings, /noise/readings), schema fields (sensor identity, slot, sequence, value/unit, timestamp if needed), validation, size/range limits, QoS/retain/session/reconnect and correlation. Specify accepted sensor ID↔topic mappings. Explain transport duplicate handling.
- Define REST contracts for city/status, health, sensors, metrics; freshness and status model; choose FastAPI or Flask, endpoint direction and rationale. Specify no prior snapshot, missing slot, unavailable status, error and versioning semantics.
- Plan broker config, local runtime, event logs (transition IDs/slot IDs/logical result IDs), actor lifecycle and reproducible scenarios. Map architecture to formal IDs.
- Verify selected dependencies and integration APIs from official version-appropriate sources. Record source register and ADRs.

**Deliverables:** docs/architecture/system_architecture.md + diagram, actor_communication.md + sequence diagram, docs/protocols/mqtt_topics.md and JSON schemas, rest_api.md, event_contracts.md, architecture ADRs.

**Acceptance criteria**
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

**Tasks**
- Implement local Mosquitto setup with documented installation/start/stop; config safe for local use, no publicly exposed unauthenticated service. Choose optional container approach only if approved and available; document environment.
- Implement traffic count, PM2.5 and noise simulator modules with fixed intervals, correct slot IDs and units, seeded deterministic data (no dependence on interleaving of unrelated RNGs). Configure nominal and controlled silence/delay.
- Validate payloads/topic assignments. Document timestamps and replay fixtures; distinguish logical deterministic payloads from dynamic metadata.
- Implement broker integration tests that subscribe, receive and validate messages from all three sensors; timeout/cleanup without arbitrary sleeps where avoidable. Unit tests for deterministic generation and config.

**Deliverables:** src/smart_city/sensors/, MQTT configuration and launch instructions, fixture/scenario definitions, schema tests, broker integration logs, reproducibility record.

**Acceptance criteria**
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

**Tasks**
- Implement actor lifecycle/base, typed message contracts, mailboxes and runtime; configurable queue limits and error paths.
- Implement one MQTT subscriber actor per sensor with Paho adapter, correct thread-safe callback→asyncio bridging; validate metadata and route immutable/ownership-transferred messages.
- Establish coordinator/REST/watchdog actor interfaces or stubs only as needed; don't implement their phase-specific behaviour yet. Clearly label stubs.
- Test routing, actor isolation, startup, queue full policy, cancellation, connection errors and graceful shutdown. Avoid relying on timing-sensitive sleep assertions.
- Record task lifecycle and queue ownership; test no shared mutable coordinator state.

**Deliverables:** src/smart_city/actors/ base, messages, MQTT adapters, runtime, integration tests, actor lifecycle and concurrency evidence.

**Acceptance criteria**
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

**Tasks**
- Implement explicit enum/state machine and centralized transition mechanism with formal transition IDs/guards; reject illegal transitions. Single coordinator actor owns mutable FSM and slot state.
- Implement clock/slot manager, event-to-slot admission, synchronous collection, stable input normalization, pure computation policy, slot result and guarded logical publication intent (REST transport in Phase 06). Keep output uniqueness and data quality semantics.
- Implement the formally specified timeout/miss/degraded transitions and core recovery guards needed for a coherent FSM; Phase 07 adds watchdog, operational fault injection, notifications and integrated fault evidence. Do not leave an undocumented state/transition or claim operational resilience before Phase 07.
- Use deterministic fake clock for boundary tests; record transition events and slot results. Implement runtime invariant checks where appropriate without treating asserts as proof.
- Test normal traces, incomplete-slot result, publication guard, two missed slots, reset/recovery, invalid event, duplicates, out-of-order/late/future, exact cutoff, at-most-one result and normal publication. Validate requirements against approved model.

**Deliverables:** src/smart_city/coordinator/{fsm,sr_coordinator,coordination_policy,slot_manager}.py or equivalent, formal-ID transition logs, policy tests, trace fixtures and preliminary traceability.

**Acceptance criteria**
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

**Tasks**
- Implement REST publisher actor, approved FastAPI/Flask application and endpoints, API validation and mailbox-based access to snapshots/health.
- Implement REST representation of initial/unavailable, current, previous/stale, diagnostic and complete results according to Phase 01; no direct read of coordinator mutable state. Address atomic snapshot consistency and publication failure.
- Wire broker, simulators, subscribers, coordinator and API into documented CLI/runtime with controlled shutdown. Provide reproducible demo and sample payloads clearly labeled examples.
- Test API contract, normal and incomplete slots, no initial result, logical publication uniqueness and integration through actual Mosquitto and running HTTP surface.

**Deliverables:** src/smart_city/api/, REST actor, app entry point, API/OpenAPI documentation, run/demo scripts, integration tests and recorded sample runs.

**Acceptance criteria**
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

**Tasks**
- Implement health watchdog independent actor with clear event/ownership contract; receive state/slot/health events, send approved notifications or triggers; no duplicate authoritative miss-count state inconsistent with FSM.
- Integrate operational tracking/diagnostics for missing age, consecutive miss count, stale last snapshot, DEGRADED and recovery. Implement injected silence, delay, malformed/duplicate/reordered messages, reconnect and agreed publication errors.
- Ensure single miss, two consecutive misses, continued silence and recovery follow exact guarded paths. Verify reset between nonconsecutive misses, per-sensor isolation, multi-sensor faults and first stale value unavailable.
- Use controllable time/fixtures for regression; run actual-broker fault scenarios and capture trace. Document limits of simulation and API availability under faults.

**Deliverables:** health_watchdog.py, fault scenario runner/configs, unit/integration evidence, fault traces and docs/resilience.md.

**Acceptance criteria**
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

**Tasks**
- Build bidirectional traceability: formal requirement/state/transition/invariant -> file/class/function/line reference anchored to commit -> test ID -> evidence path/status; reverse review each code transition. Include actor/REST limits and event rejection cases.
- Review all reachable transition catalogue entries, entry/exit conditions, guard priority and model examples; compare execution traces and coverage. Inspect transition write sites or enforced single transition API.
- Verify safety invariants and conditional progress obligations; targeted negative cases and actual broker integration where appropriate. Clarify state, transition, branch and requirement coverage separately.
- Identify unknowns and mismatches; stop for controlled amendment if normative spec changes; fix only authorized discrepancies and rerun regression. Do not conflate coverage with proof.

**Deliverables:** docs/verification/model_to_code_traceability.md, transition_coverage.md, invariant_verification.md, fsm_compliance_report.md, automated regression checks/trace fixtures, inspection record with revision identifiers.

**Acceptance criteria**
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

**Tasks**
- Define metrics precisely: elapsed round latency from slot start to finalized logical slot result; collection/computation duration; successful REST availability latency with defined start/end; normal publications/scheduled slots; missing readings/expected required readings; degradation detection and recovery latency referencing documented events; logical stale age. Define NA for unavailable measurement, not zero.
- Define scenario matrix: normal, delay within/around cutoff, one missed slot, two consecutive misses, continued silence, multiple silent nodes, recovery, arrival-order variation; alternate publishing intervals only as model-consistent/explicit sensitivity test.
- Plan repeated runs, sample size rationale, seeds, clock instrumentation, warm-up, config/OS/hardware/Python/broker metadata, logs, measurement overhead, exclusions and uncertainty. Distinguish deterministic logical tests from timing experiments.
- Execute actual broker and API experiments; preserve raw CSV/JSON/event data and manifest; retain failed runs with cause; analyze scripted, reproducible measurements. Report n, mean/median, variability and percentiles where meaningful, denominators, missing/failures and units. Do not cherry-pick or invent results.
- Produce charts/tables with descriptive captions and interpretation; compare only comparable metrics, expose timeouts and publication suppression; document simulation limits.

**Deliverables:** experiments/{scenarios,scripts,results,figures}/, experiment manifest, metric definitions, reproducible analysis, reports/measurement_report.md (+ PDF if requested), raw evidence and hashes.

**Acceptance criteria**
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

**Tasks**
- Define input equivalence: same initial state/configuration/seed, sequence of slots, admissible logical sensor messages, missingness and control events, boundary decisions and duplicate/conflict policy. Distinguish differences in actual timing that change admissibility. Specify equivalence before running tests.
- Define observable projection: logical city status, slot ID, normalized accepted inputs/data quality, required diagnostic/state events if included, normal publication absence/presence and logical slot result; exclude only documented nonlogical timestamps/latency/transport metadata. Never hide material output or fault differences.
- State the property for equivalent traces (I_A ≡ I_B => O_A ≡ O_B), scope, assumptions and conditional claim; explain why a cross-trace comparison is not a single-run property.
- Test all 3! = 6 permutations for a slot with three distinct messages; compare full normalized traces for seeded multi-slot schedules, silence/recovery, admissible duplicates, conflicts and boundary examples. Include positive and negative controls; different eligible inputs may legitimately differ.
- Use both deterministic controlled harness and selected live broker runs when feasible. Preserve input/event traces, output projections, comparison results, seeds, failures and counterexamples; diagnose scheduler or nondeterministic policy issues. Corrections need controlled approval if affecting model.
- Write honest reflection: why design should satisfy or fail, what tested, untested, empirical evidence vs proof; report counterexamples. Avoid unconditional guarantees.

**Deliverables:** docs/formal/observational_determinism.md, tests/determinism/, comparison runner/projection, input/output traces, permutation evidence, counterexample report, reports/observational_determinism_report.md.

**Acceptance criteria**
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

**Tasks**
- Pin/lock dependencies with approved approach; validate installation in clean isolated environment, dependency consistency and supported Python/OS. Run all regression, actual broker integration, Ruff and coverage (if configured); inspect CI on declared supported matrix. Report platforms not tested.
- Run end-to-end demo and regenerate experiment analysis from preserved data; repeat selected experiments with configuration, acknowledging wall-clock results vary. Validate outputs and hashes for immutable artifacts.
- Audit requirements/traceability, model/code/docs consistency, evidence index, external sources and limitations. Review security (no secrets/public broker, input validation), shutdown, error handling, startup, README commands and license/visibility status.
- Publish final technical QA report with claim-to-evidence map and limitations; propose fixes if needed. Validate git diff/path/checksum handling and CI isolated environments.

**Deliverables:** reproducible environment, README installation/run/testing, troubleshooting, coverage/CI evidence, reports/scientific_integrity.md, reports/final_qa.md, claim-to-evidence matrix.

**Acceptance criteria**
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

**Deliverables and content**
1. **Academic research report** (suggested 15–20 pages, editable source + PDF): title/abstract, introduction, research questions, CPS/IoT/FSM/SR/actors/MQTT theory, related work with verified references, requirements, full formal approach, architecture, implementation, traceability/inspection, experimental method, actual metrics and staleness plots, determinism property/results, limitations, conclusions/future work, references and appendices. Link claims to evidence; include exact configuration, n and units, uncertainty and failure conditions.
2. **Standalone formal specification package:** approved diagram, states, guards/transitions/invariants, timing, faults/recovery, model-to-code matrix, compliance report and determinism definition/inspection limitations. Preserve the authoritative source and its revision.
3. **Presentation** (suggested 18 slides, 15–20 minutes; adapt to course): title; problem; objectives; CPS background; scenario; architecture; FSM; states/guards/invariants; SR slot; actors; MQTT; REST integration; faults; traceability; experimental methodology; actual results; observational determinism; conclusion/limitations/future work. Editable PPTX + PDF, speaker notes for all slides, speaking script and timing. Prioritize diagrams/plots; inspect exports for clipping, legibility, correct labels and consistent numbers. Do not use unverified sample values as results.
4. **English study guide:** foundational concepts in accessible language, theory-to-project mappings, examples and limitations.
5. **Persian study guide:** simple conceptual explanations aligned with English terms and code, including FSM, SR, actor model, CPS, MQTT, REST, determinism, metrics and fault cases.
6. **Bilingual oral exam question bank** (suggested 80 questions: IoT/CPS 10, FSM/formal 15, SR 10, asyncio/actors 10, MQTT/REST 10, faults 10, determinism/hyperproperties 10, results/limitations 5). Each has short English oral answer, detailed English answer, simple Persian explanation, project example and follow-up. Include tricky questions on missing slots, guard policy, timing, traceability, evidence vs proof, why actor queues, duplicate delivery, clocks, error/recovery, and whether research claims generalize. Questions are practice recommendations, not guaranteed professor questions.
7. **Code walkthrough:** file/class/function responsibilities, traceability from approved formal transitions to exact code, how to start/run/debug, actor message and lifecycle example.
8. **Live demonstration guide:** startup, normal output, single miss, two consecutive misses/DEGRADED, restore/recovery, arrival order experiment, API queries, expected behaviour vs what actual demo verified, troubleshooting and backup recorded outputs. Include scripts to reproduce.
9. **Evidence and slide/source mapping:** major claims to precise tests/experimental records/reference, bibliography, asset manifest/checksums. Provide compact submission checklist.

**Acceptance criteria**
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

**Tasks**
- Verify accepted code revision, clean worktree, artifact hashes, grade/submission constraints, license/rights and sensitive-data audit. Prepare changelog, release notes, README, reproducible archive and artifact manifest (software, academic report, slide PDF/PPTX, formal specification/traceability, measurement and determinism evidence, study guides, Q&A and demonstration as approved).
- Ask explicit approval to commit release prep, push exact branch, create annotated v1.0.0 tag, publish release and adjust visibility (separate actions as needed). No assumption public release required; private release/local archive if requested or access limited.
- Verify actual remote branch, tag target, release state and downloadable artifact hashes. Record local/remote discrepancies and hosted CI. Do not mark accepted until evidence or explicitly approved limitation.
- Prepare portfolio case study for CodeMitRad: problem, formal design, actor and SR diagrams, demo screenshots/recordings, observed metrics with context, evidence, limitations, reproducibility and repo/release links only if verified and approved for audience. Distinguish academic simulation from industrial product. No automatic portfolio publication.

**Deliverables:** CHANGELOG.md, release notes, approved v1.0.0 tag/release or documented private package, exact SHA-256 manifest, final release verification report, portfolio case study.

**Acceptance criteria**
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

END OF MASTER PROMPT 02
