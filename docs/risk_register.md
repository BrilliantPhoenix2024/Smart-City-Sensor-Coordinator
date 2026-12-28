# Research and engineering risk register

Status at Phase 00: identified; mitigations below are planned unless evidence says
otherwise. User is approval authority; implementer maintains evidence.

| ID | Risk / consequence | Severity | Mitigation and verification gate | State |
|---|---|---|---|---|
| R-01 | Publication/stale requirements conflict; model may be invalid | High | DEC-01 explicit resolution before Phase 01 approval | OPEN |
| R-02 | Boundary/admission ambiguity undermines SR and determinism | High | Specify monotonic deadlines, cutoff and conflict policy; fake-clock tests | OPEN, 01/05 |
| R-03 | Incorrect miss/reset/recovery path or silent membership change | High | Per-sensor catalogue, traces and multi-sensor fault tests | OPEN, 01/07 |
| R-04 | Shared mutable state or unsafe Paho callback thread crossing | High | Single owner, queues, documented supported bridge and lifecycle tests | OPEN, 02/04 |
| R-05 | QoS mistaken for application exactly-once publication | Medium | Separate logical uniqueness, duplicates and transport retries | OPEN, 02/06 |
| R-06 | In-memory tests mistaken for MQTT/HTTP integration | High | Record real broker/API runs separately; unavailable is not PASS | OPEN, 03/06 |
| R-07 | Scheduler/measurement bias, missing latency treated as zero | High | Pre-trial metric plan, monotonic clocks, NA, raw failed runs and variability | OPEN, 09 |
| R-08 | Finite determinism tests described as proof | High | Precise equivalence/projection, counterexamples and bounded language | OPEN, 10 |
| R-09 | Dependency drift or inaccessible network prevents reproduction | Medium | Hashed pins, clean venv tests, documented offline wheelhouse option | Mitigation exercised in 00; artifact availability remains external |
| R-10 | Hosted CI/OS availability differs from local Windows | Medium | CI matrix configured; inspect actual hosted results after authorized push | NOT VERIFIED |
| R-11 | User edits/baseline drift overwritten | High | Reconfirm HEAD, branch, status and remote; stop on discrepancy | Baseline verified before 00 |
| R-12 | Public repository exposes private evidence or unlicensed assets | High | Visibility unchanged; inspect intended files; no publishing without permission | OPEN license/retention decisions |
| R-13 | Working brief misrepresented as authenticated original | High | Explicit provenance throughout research documents | Documented in 00 |
| R-14 | Unbounded actor queues, shutdown/reconnect failures | Medium | Queue/error ownership and cancellation contracts; resilience tests | OPEN, 02/04/07 |
| R-15 | Academic numbers/slides drift from accepted evidence | High | Claim-to-evidence mapping and render/open verification | OPEN, 12 |
| R-16 | Later scope expansion bypasses approval gates | High | Per-phase tracker, A-I reports, distinct commit/push/release authorization | Process established in 00 |
