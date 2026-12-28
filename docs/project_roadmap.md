# Project roadmap

All fourteen phases are sequential and individually approval-gated. Only Phase 00
implementation is authorized. All future deliverables and checks remain PLANNED.
The preserved Master Prompt 02 is the authoritative detailed roadmap.

| Phase | Title | Objective |
|---|---|---|
| 00 | Project Setup & Research Planning | Establish a reproducible research foundation without application implementation. |
| 01 | Formal FSM Specification | Establish the formal reference before application code exists. |
| 02 | System Architecture & Communication Protocol | Translate formal requirements into implementable interfaces and actor architecture. |
| 03 | MQTT Infrastructure & Sensor Simulation | Create three reproducible virtual sensor nodes and an actual MQTT test environment. |
| 04 | Asyncio Actor Framework | Create concurrent, queue-based infrastructure independent of coordinator business logic. |
| 05 | Synchronous-Reactive Coordinator | Implement five-state FSM and core SR logical coordination according to specification. |
| 06 | REST API & End-to-End Integration | Demonstrate MQTT-to-SR-to-REST integration with valid snapshots. |
| 07 | Fault Tolerance, Staleness & Recovery | Demonstrate integrated watchdog and robust, explicit failure/recovery behaviour. |
| 08 | Model-to-Code Traceability & Verification | Inspect the complete system against the approved FSM and SR/protocol requirements. |
| 09 | Performance Measurement & Experimental Evaluation | Measure coordination latency and staleness under controlled scenarios, including node silence. |
| 10 | Observational Determinism & Hyperproperty Analysis | Establish bounded evidence about equivalence of logical output traces across executions. |
| 11 | Reproducibility & Final Quality Assurance | Independently reproduce, audit and quality-check the full software and research outputs. |
| 12 | Final Academic Deliverables, Presentation & Examination Preparation | Produce academic-grade materials and ensure the author can explain and defend the work. |
| 13 | Official Release & Portfolio Preparation | Package and verify a reproducible academic release; prepare a truthful CodeMitRad case study. |

## Common phase closure

Reconfirm branch, HEAD, worktree/index, remotes and prior approvals before work.
Stop on unexpected drift. Evaluate all criteria with exact evidence and run the
existing regression suite plus applicable checks. Write the mandatory English A-I
report and Persian summary, then stop for review before staging. Commit/push/CI
closure, next-phase execution, tags and release require explicit authorization.
No mandatory scientific failure can be hidden behind a conditional waiver.

## Academic and release planning

Phase 12 plans an editable report plus PDF, formal package, presentation/PPTX/PDF
with notes, English/Persian study guides, bilingual examination bank, walkthrough
and demonstration. Suggested sizes (15-20 report pages, 18 slides, 80 questions)
must be reconciled with course constraints. Phase 13 requires explicit license,
rights, visibility and action approvals; public release is not automatic.

See [canonical detailed roadmap](governance/Smart_City_Master_Prompt_02_Phased_Roadmap.md)
and [acceptance criteria](acceptance_criteria.md).
