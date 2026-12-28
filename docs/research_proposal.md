# Research plan and working requirements baseline

**Project:** Formally Modelled Smart City Sensor Coordinator: FSM Specification,
Python Simulation, and SR Coordination  
**Author:** Atefeh Mohammadi Dinani  
**Status:** Phase 00 draft for review; no scientific results yet.

## Provenance and authority

On 2026-12-21 (Asia/Tehran), the user explicitly confirmed Section 2 of
Master Prompt 01 as reflecting the supplied academic description and mandatory
deliverables, and authorized its use as the working requirements baseline.
It is **not independently authenticated and is not claimed to be a verbatim
university proposal**. No separate university original has been inspected.
See [authorization record](progress/phase_00_authorization.md) and the preserved
[governance source](governance/Smart_City_Master_Prompt_01_Governance.md).

Master Prompt 01 governs scientific engineering; Master Prompt 02 defines the
phase roadmap. Neither grants blanket execution permission. Conflicts with the
working brief or approved specification require controlled resolution.

## Problem and intended contribution

Urban sensor coordination combines asynchronous message arrival with a logically
synchronous decision. This study will investigate whether an accessible explicit
FSM can guide an auditable Python implementation, and characterize its behaviour
under controlled missing data and arrival-order changes. The contribution sought
is a reproducible educational case study with traceable evidence, not a new
formal verification theorem or an industrial deployment.

## Preserved requirements

| ID | Working requirement | Planned evidence |
|---|---|---|
| REQ-01 | Three simulated urban nodes: traffic counter, air quality sensor, noise monitor; fixed-interval MQTT readings | Topic/schema package, seeded scenarios, real-broker traces |
| REQ-02 | Coordinator behaviour formally specified before application implementation | Versioned approved textual FSM and diagram |
| REQ-03 | Exactly INITIALISING, COLLECTING, COMPUTING, PUBLISHING and DEGRADED; explicit entry/exit conditions and invariants | State/transition/guard catalogue and inspection |
| REQ-04 | Cannot enter PUBLISHING while an active sensor lacks a current-slot reading | Approved guard and negative-path tests |
| REQ-05 | Any sensor missing two consecutive slots triggers DEGRADED | Approved timing/reset rules and fault traces |
| REQ-06 | Each logical slot collects synchronously, evaluates inputs together and resolves output; absent inputs explicitly stale | Slot semantics and trace evidence; publication interpretation OPEN |
| REQ-07 | One independent asyncio actor per MQTT subscriber, plus SR coordinator, REST publisher and watchdog; queue communication, no shared mutable application state | Ownership/interface design and lifecycle tests |
| REQ-08 | Python with Paho MQTT and Flask or FastAPI; unified REST city-status interface | Approved REST direction and actual MQTT-to-HTTP integration |
| REQ-09 | Model is reference; every Python state transition maps to documented FSM transition | Bidirectional model-to-code traceability |
| REQ-10 | Accessible formal work: structured text, diagram and code inspection; UPPAAL/model checking not required | Formal compliance report with verification limits |
| REQ-11 | Investigate equivalent observable output for identical eligible inputs across within-slot arrival orders | Equivalence definition, cross-run traces, bounded reflection |
| REQ-12 | Measure coordination round latency and staleness during simulated node silence | Defined metrics, raw data, scripts and report |

## Six mandatory deliverables

| ID | Deliverable | Planned phases |
|---|---|---|
| DEL-01 | FSM specification document | 01, consolidated in 12 |
| DEL-02 | Python asyncio actor-based coordinator using Paho MQTT and Flask or FastAPI | 03-07 |
| DEL-03 | MQTT topic schema for the three sensor nodes | 02-03 |
| DEL-04 | Model-to-code traceability table | Preliminary 05; full verification 08 |
| DEL-05 | Short report on coordination round latency and staleness during simulated node silence | 09 |
| DEL-06 | Brief observational determinism reflection with assumptions and justification | 10 |

Additional roadmap outputs: professional research report; presentation with
speaker notes; English/Persian study guides and bilingual examination bank;
code walkthrough; reproducible live demonstration; evidence package; authorized
release and truthful portfolio case study. Suggested academic sizes remain subject
to course constraints. They supplement all six deliverables above.

## Research questions and evidence strategy

- **RQ1:** How faithfully can an explicit five-state FSM guide a Python asyncio
  SR coordinator? Inspect both model-to-code and code-to-model mappings, guard
  cases and invariant obligations. Coverage and tests support bounded compliance,
  not mathematical proof. Planned phases: 01, 05, 08.
- **RQ2:** How does controlled sensor delay/silence affect coordination latency,
  staleness and recovery? Use normal, first-miss, consecutive-miss, continued
  silence and recovery scenarios with real broker/API runs, repeated seeds and
  explicit unavailable observations. Planned phases: 07, 09.
- **RQ3:** Under what input-equivalence and timing assumptions are logical output
  traces independent of within-slot arrival ordering? Define eligible input and
  observable equivalence first; compare all six complete-slot permutations and
  seeded multi-slot/fault cases, including negative controls. Phase 10.

These are the Phase 00 proposed research questions, pending phase review.
Maintain REQ -> state/transition/invariant -> implementation -> test/experiment
-> recorded evidence -> bounded claim. No formal IDs or implementation links are
fabricated at this stage.

## Scope, exclusions and limitations

Local software simulation, Python/asyncio, local Mosquitto, Paho MQTT,
Flask/FastAPI, pytest, Ruff, Git and GitHub Actions are the planned stack.
Phase 00 installs only development/build tools. No hardware, cloud credentials,
paid service, database, ML or elaborate frontend is required. Extensions need
separate approval. Simulated traffic counts, PM2.5 and noise values and thresholds
are demonstration policies, not calibrated measurements or regulatory standards.

There are no experimental observations, latency measurements, validated formal
transitions or determinism findings yet. OS/scheduler/broker behaviour, bounded
test space and simulation fidelity will limit claims. Observational determinism
is cross-execution; finite successful comparisons cannot prove it universally.

## Open specification and measurement planning

See [decision register](decisions/README.md). In particular, one logical result
per slot, explicit stale inputs and the fresh-only publication guard must be
reconciled by explicit Phase 01 approval. The recommended strict policy is a
proposal, not an accepted interpretation. Do not remove silent sensors implicitly.

Before Phase 09 trials, approve metric origins/units/denominators, NA rules,
repetition/sample-size rationale, seeds, warm-up, exclusions, hardware/OS/Python/
broker metadata, monotonic timing and analysis scripts. Preserve raw and failed
runs; no hidden outlier removal or zero-valued unavailable publication latency.
Separate logical projection from transport/wall-clock metadata with justification.

Sources and exact supported claims are maintained in [source register](sources.md).
