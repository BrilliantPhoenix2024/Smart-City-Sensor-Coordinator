# Project roadmap

All fourteen phases are sequential and individually approval-gated. Phase 00 is
ACCEPTED at `c410191bab0a4e93269bb77729699e08e562598d`; Phase 01 is not authorized.
Future deliverables and checks remain PLANNED. The Lean v2.0 Master Prompt 02 at
the existing canonical path is the authoritative detailed roadmap.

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
Respect user changes. One phase authorization covers ordinary in-scope fixes and
bounded retries. Evaluate the original criteria, run the existing regression suite
and applicable quality/privacy checks, and write one concise English phase report
with actual results and evidence links plus a Persian summary. Obtain explicit
authorization for staging/commit/push, verify actual staged content and exact-SHA
hosted CI after approved publication. Next-phase execution, tags, release and
visibility changes require explicit authorization. Preserve dated history rather
than restarting accepted work or producing a separate report for every correction.
No mandatory scientific failure can be hidden behind a conditional waiver.

## Academic and release planning

Phase 12 plans an editable report plus PDF, formal package, presentation/PPTX/PDF
with notes, English/Persian study guides, bilingual examination bank, walkthrough
and demonstration. Suggested sizes (15-20 report pages, 18 slides, 80 questions)
must be reconciled with course constraints. Phase 13 requires explicit license,
rights, visibility and action approvals; public release is not automatic.

See [canonical detailed roadmap](governance/Smart_City_Master_Prompt_02_Phased_Roadmap.md)
and [acceptance criteria](acceptance_criteria.md).
