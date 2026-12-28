# Phase 01 — Approved Formal Specification and Closure

Status: **APPROVED FORMAL REFERENCE v1.0**. Starting main revision:
`98606be576a5ce557fd08977a8ef8b64fb3cd346`. The user's closure authorization accepts
the reviewed model with three minor clarifications and permits the exact Phase 01
commit/push/hosted sequence only after all mandatory checks pass. Publication
results will be reported after execution; no future SHA/CI result is invented here.
Phase 02 execution remains unauthorized.

## Deliverables and approved scope

- [Authoritative FSM v1.0](../../docs/formal/fsm_specification.md), integrated
  transition/invariant tables, progress assumptions, representative traces and
  scoped decision record.
- [Editable Mermaid](../../docs/formal/fsm_diagram.mmd) and
  [rendered SVG](../../docs/formal/fsm_diagram.svg), with the same five states,
  19 transition rows and 13 grouped directed edges.
- [Decision register](../../docs/decisions/README.md) and
  [phase tracker](../../docs/progress/phase_status.md).

Six reviewed files: four new formal/report artifacts and two updated records.
DEC-01–06 are approved; only the Phase 01 formal-membership subset of DEC-07 and
input-equivalence premise of DEC-12 are approved. Protocol, architecture,
implementation, experiment and release details remain OPEN. Numeric timing examples
are not deployment defaults. The three v0.1 formal artifacts were retained outside
Git before promotion; no new manifest, framework or duplicate report was created.

Clarifications: epoch/slot/operation guards are event-specific; OPEN establishes
current k=j in T04. Immutable SlotResult, attempt, confirmed logical commit and
UNCONFIRMED external outcome remain distinct. Ownership-safe commit fencing is a
binding Phase 02 requirement, not an implemented service or exactly-once transport
claim. Full Phase 10 equivalence must account for relevant readiness, control and
failure events as well as admitted sensor values. No additional state/redesign.

## Final acceptance matrix

PASS means the approved formal document is complete and consistent by inspection,
not mathematical proof or validation of a future implementation.

| Criterion | Exact requirement | Evidence/result |
|---|---|---|
| AC01-01 | All five states and their entry/exit conditions explicitly documented. | PASS: all five states and explicit entry/resident/exit rules, specification section 5. |
| AC01-02 | Transition table contains source, event, guard, action, destination, unique ID, and documented priority/completeness for reachable events. | PASS: 19 unique rows, event-specific guards and explicit T04 assignment, section 6. |
| AC01-03 | Approved publication interpretation resolves contradiction; clear incomplete-slot, normal and degraded behaviour. | PASS: approved strict fresh-only DEC-01; incomplete results never take a normal publication path. |
| AC01-04 | Two consecutive missed slots trigger DEGRADED according to explicitly defined timing; reset/recovery rules and stale-age semantics defined. | PASS: approved cutoff count/reset, immediate second miss and complete-slot recovery; sections 3/4 and traces B/C. |
| AC01-05 | All logical timing and message admission rules, including boundary, duplicates/conflicts and non-current slot messages are unambiguous. | PASS: approved deadlines/ties, canonical duplicates/conflicts and rejection; section 3, T04/T90 and trace F. |
| AC01-06 | Invariants and conditional progress assumptions have IDs and example verification obligations. | PASS: INV-01–10 and LIVE-01–03 identify safety/progress assumptions and review obligations. |
| AC01-07 | Diagram, text and nominal/fault traces agree; inspection limitations stated. | PASS: unchanged five-state graph, 19 rows and 13 expanded edge groups; source/SVG/traces reconciled. |
| AC01-08 | User approval of formal reference recorded before any coordinator implementation. | PASS: explicit user closure approval of the reviewed model plus the three incorporated clarifications; no coordinator code exists. |

## Final verification

Final local cycle: isolated CPython 3.13.16 on Windows, with a unique process-local
PYTEST_DEBUG_TEMPROOT for pytest only. No user temp directory, ACL or persistent
environment change. Actual final commands/results:

| Command/check | Result |
|---|---|
| `python -m pytest` | Exit 0: 11 collected, 11 passed, 0 failed/errors/skips; 0.66s |
| `python -m ruff check .` | Exit 0: All checks passed! |
| `python -m ruff format --check .` | Exit 0: 48 files already formatted |
| `python -m pip check` | Exit 0: No broken requirements found. |
| `.cache/tools/actionlint.exe -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | Exit 0, stdout/stderr empty; shellcheck/pyflakes subchecks not run |
| `python scripts/check_repository.py` | Exit 0: 324 files, zero text/local-link errors |
| `python scripts/evidence_privacy.py --validate-formats` | Exit 0: 324 working files, findings [] |
| `git -c core.fsmonitor=false --git-dir=.git --work-tree=. --no-optional-locks diff --check` | Exit 0; stdout/stderr empty |

Document/SVG/Mermaid checks confirmed five states, 19 unique transition rows,
13 expanded edge groups, ten invariant IDs and three conditional progress IDs.
The reviewed graph is unchanged; only T04's correlation/assignment is clarified.
The approved event partitions, normal/fault examples and invariant obligations
were inspected, not executed or proved. All eight original criterion statements
match the canonical text. Protected source/requirements/dependency/CI files are
unchanged. Initial actual staged privacy/structure passed; the first cached
whitespace check exited 2 on generated SVG path-data trailing spaces. Canonical
whitespace was applied only inside path d attributes; XML structure, all other
attributes/text and every path token sequence were checked unchanged. This routine
serialization correction does not change model/geometry or require another full
regression. Documentation, privacy and actual staged whitespace are rechecked
before commit; the failed attempt remains recorded here.

Previous review history is retained: 11 tests passed in 0.49s; its initial SVG
CRLF documentation failure was corrected to LF and checks passed. Those earlier
results were not counted as this final cycle.

## Scientific limits and Git boundary

The model is inspection-based; representative traces are worked examples, not
measured executions or exhaustive reachability/model-checking evidence. Clock
progress, fair servicing and finite backlog/work condition liveness. The binding
publication fencing contract must be realized and verified in Phase 02; ambiguous
external effects remain UNCONFIRMED, never exactly-once transport evidence.
The eleven existing tests validate infrastructure, not an executable FSM.
No broker/API/experiment, coverage or application correctness is claimed.

Approved commit message:
`docs(formal): establish coordinator FSM and synchronous-reactive specification`.
After successful local and actual staged checks, use a separate normal origin/main
commit/push and independently verify exact-SHA push-triggered Windows/Ubuntu CI.
The completion summary provides the actual commit/run links without silently
rewriting committed evidence. Phase 00 and Lean v2.0 remain accepted; no Phase 02,
new dependency, application logic, tag/release or visibility change is authorized.
