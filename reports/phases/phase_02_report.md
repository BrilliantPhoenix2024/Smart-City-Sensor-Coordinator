# Phase 02 — Architecture and Communication Protocol Closure

**Design accepted by the user; v1.0 finalized, 2026-12-29.** Starting main baseline:
`4c7c1918d64c814b090dd700bb660dac14f0ef29`, independently matched to origin/main
before finalization. Publication is authorized after passing local/staged gates;
exact postcommit SHA and hosted results are reported in the completion summary.
No future hosted success is asserted in this precommit record. Phase 03 is not authorized.

## Deliverables and approved scope

[Architecture v1.0](../../docs/architecture/system_architecture.md) contains the
six actor ownership/lifecycle/mailbox contracts, two editable Mermaid diagrams,
typed internal messages, bounded bridge/queues, MQTT/REST contracts, decisions,
official references and IT-01–09 integration plan. The reviewed
[three-sensor JSON Schema](../../docs/protocols/sensor_reading.schema.json) is
byte-identical to the accepted candidate. Schema title/description retain their
review-draft provenance; validation constraints are unchanged.

DEC-07, DEC-08 and DEC-09 are approved within Phase 02 scope; only the Phase 02
subset of DEC-10 is approved. Candidate package versions remain subject to actual
installation/compatibility verification in implementation phases. Later experiment,
full equivalence, academic and release decisions remain open in the
[decision register](../../docs/decisions/README.md).

The four closure clarifications are integrated, without changing FSM v1.0:

- Health retains owner-only recovery_pending through T08/T11 and reports incomplete
  recovery until successful T15. RECOVERING is a diagnostic, not a control state.
- A partially drained bridge keeps its wake flag and schedules one continuation
  even without new packets; empty checks/arrivals are synchronized, callbacks bounded.
- CancelAttempt before commit/expiry maps to PUB_FAIL/T16 (FAILED, fenced); expiry
  wins as T17/UNCONFIRMED; completed/unmatched cancellation uses T90 without rollback.
- Critical delivery failure invokes existing TaskGroup supervision and fail-stop
  through a path independent of the saturated mailbox. Owner-observation ordering,
  cooperative cancellation and already-linearized commits remain explicit; no
  instantaneous physical-fault detection or continued service on stale readiness.

The coordinator remains sole authoritative snapshot/FSM owner. The independent
REST publisher requests commits/reads through mailboxes. The final monotonic clock
sample linearizes the non-awaiting guarded T15 transaction, installed before yield.
SlotResult, attempt, receipt, logical snapshot commit and delivery remain distinct.

## Acceptance matrix

PASS below means completed, approved architecture/design obligations verified by
inspection and schema probes; it does not mean implemented application correctness.

| Criterion | Exact requirement | Status and evidence |
|---|---|---|
| AC02-01 | Every required actor has a distinct responsibility, mailbox and state ownership. | PASS: architecture sections 1/2/4, six independent actors and sole snapshot owner |
| AC02-02 | All message contracts, MQTT schema/topic/QoS/reconnect policies documented and traceable. | PASS: sections 3/4, unchanged three-branch schema, IT-01/02 |
| AC02-03 | REST semantics preserve formal publishing guard and distinguish health/data quality/city status. | PASS: sections 2/6/7; recovery only confirmed at T15, explicit stale/unavailable status |
| AC02-04 | Slot clock, actor lifecycle, message priority/admission, queue/cancellation and callback bridge designed consistently with model. | PASS: sections 2/4/5, explicit T16/T17/T90 cancellation mapping, continued bounded drain and critical-delivery fail-stop |
| AC02-05 | Architecture/diagrams/ADR agree with approved FSM, no unapproved semantic change. | PASS by inspection: sections 5/6/9, INV-02/06/09/10 and diagram mappings; FSM bytes unchanged |
| AC02-06 | Dependency choices and integration test plan reproducible and sources verified. | PASS at design level: named version candidates, official API/metadata sources, IT-01–09; actual installation/compatibility NOT VERIFIED |

## Verification and retained review history

The original v0.1 review recorded 11 passed tests in 0.53s, Ruff/pip/static CI,
documentation and working privacy checks passing. An initial cross-reference probe
requested an explicit T04 label; the existing OPEN rule was annotated and the probe
passed without changing semantics. Review drafts are retained outside public Git.
This finalization uses one further proportionate full cycle, not a historical re-audit.

Final cycle started **2026-12-29 00:04:19 UTC**, Windows 10 build 19045 AMD64,
isolated CPython 3.13.16, pytest 9.2.0. Commands below use the existing Phase 00
C00-02 environment. Pytest received a fresh process-local PYTEST_DEBUG_TEMPROOT;
no persistent environment, ACL or existing temporary directory was modified.

| Command/check | Actual final result |
|---|---|
| `python -m pytest` | Exit 0: 11 collected, 11 passed, 0 failed/errors/skips; 0.63s |
| `python -m ruff check .` | Exit 0: All checks passed! |
| `python -m ruff format --check .` | Exit 0: 50 files already formatted |
| `python -m pip check` | Exit 0: No broken requirements found. |
| `.cache/tools/actionlint.exe -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | Exit 0, no output; shellcheck/pyflakes subchecks not run |
| `python scripts/check_repository.py` | Exit 0: 327 files, zero text/local-link errors |
| `python scripts/evidence_privacy.py --validate-formats` | Exit 0: 327 files, findings empty; bounded screen plus contextual review |
| `git -c core.fsmonitor=false --git-dir=.git --work-tree=. --no-optional-locks diff --check` | Exit 0, no output |
| Draft 2020-12 schema and example probes | Exit 0: valid meta-schema; 9 valid examples accepted, 18 invalid rejected, documented payload valid |
| Scope/consistency inspection | PASS: two Mermaid sources; IT-01–09 and critical invariants/transition links; 14 phases/88 original AC IDs and wording; all six deliverables and RQs preserved |

Schema probes used pre-existing host jsonschema 4.26.0, not a project dependency
or locked CI tool. Mermaid source/text/transition agreement was inspected; no
renderer execution, mathematical proof or executable model verification is claimed.
After this report update, documentation/privacy and actual staged whitespace/privacy
are required before commit; these final results are reported in the completion summary.

## Git, limitations and next action

Only six Phase 02 artifacts change: architecture, schema, this report and existing
decision, phase and source registers. Approved FSM, source/tests, academic criteria,
locks, CI and historical public evidence remain unchanged. No application logic,
dependency or new auxiliary verification framework was introduced.

IT-01–09 are planned and NOT RUN. The eleven regression tests cover infrastructure
only. Runtime MQTT/HTTP integration, actual bridge/queue races, package compatibility,
scheduling latency and executable FSM correctness require their implementation phases.
Single-loop/one-worker fencing is an in-memory design, not durable storage or an
exactly-once MQTT/HTTP guarantee. Demonstration thresholds are not regulatory values.

Proceed with the authorized scoped commit/push and independently verify its exact
remote SHA and actual Windows/Ubuntu hosted jobs. Stop after publication verification;
Phase 03 requires explicit authorization. The phase tracker distinguishes accepted
design from this subsequent technical-publication checkpoint.
