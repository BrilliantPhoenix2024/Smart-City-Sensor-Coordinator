# Observational determinism specification and reflection

Version **1.0 — APPROVED DEC-12**, 2026-12-31 (Asia/Tehran). The user approved
v0.1 and explicitly authorized Phase 10B implementation/local evaluation. The
approved Phase 01 premise and FSM/architecture semantics are preserved. Baseline: `9a82d11c55081ab98aae6acdcf7de6c76fc4ff01`.
Phase 09 is ACCEPTED; its 257-case hosted regressions are compatibility evidence,
not evidence that this proposed cross-run property has been tested.

**RQ3:** Under what input-equivalence and timing assumptions are logical output
traces independent of within-slot arrival ordering? This proposal defines a bounded
claim for DEL-06 and AC10-01–06 using [FSM v1.0](fsm_specification.md),
[Architecture v1.0](../architecture/system_architecture.md) and the existing
[traceability inspection](../coordinator_implementation.md). No model, policy,
membership, five-state vocabulary or academic requirement is amended.

## 1. Approved claim and input equivalence

For two separately initialized executions r and r', the proposed property is:
**I(r) = I(r') implies P(r) = P(r')**, for the declared finite scenarios and
service assumptions below. I is a canonical *input/environment* description;
P is the logical output projection. Both definitions are fixed before comparison.
This is a relational claim about executions, not a single-trace invariant.
It is an implication, not a biconditional: different input signatures need not
always produce different outputs. Negative fixtures below deliberately choose
changes with an independently specified observable consequence.

Equal I requires all of the following:

| Component | Required equality |
|---|---|
| Initial context | Same initial state/history, fixed traffic/air_quality/noise membership, miss counters, startup-attempt script, policy/version/thresholds, schema, Delta/W and comparison horizon. Fresh sessions start empty; retained-history fixtures must match explicitly. |
| Sensor input | Same per-epoch/slot/sensor multiset of message occurrences, validated canonical values/units, multiplicities and validity classes. Generate seeded values before silence/delay injection; equal seeds alone are insufficient. Validate first: malformed sequence/unit/value is not normalized into a valid reading. |
| Control/environment | Same ordered startup, readiness, component-health/provenance, failure, cancellation, reconnection/generation and termination scripts, when present. Preserve operation correlation and control-lane pending/FIFO relationships at arbitration barriers. |
| Timing | Same scheduled calendar and reference eligibility/guard classes: before OPEN, inside [S,C), exactly C, after C; before/exactly/after E; and relevant health-lease/observation-age boundaries. Preserve timer-first ties and final commit-fence deadline class, not merely request-enqueue time. |
| Permitted difference | Only reassignment of reading occurrences to permitted positions inside the same declared reading-permutation block. No crossing a relevant calendar/control/failure barrier or changing validity, boundary class or message multiplicity. |

Canonical descriptions use equality, so equivalence does not depend on a chosen
reference execution. Epoch UUIDs may be bijectively renamed while preserving
current/old/wrong-epoch relationships. Map operation/query identities by their
creation role; retain slot, operation kind/ordinal and live/stale/cancelled
relationships. Health generations, sequence ordering, freshness, and observation
references relative to the owner's failure floor must preserve the guard-relevant
relationships. Never erase a correlation or provenance distinction as metadata.

I must **not** contain computed city values, admission decisions, SlotResults,
actual evaluation success, commit success or recovery. Worker failure/latency and
publisher outcomes mean predeclared *injected service conditions*, not an assumption
that the implementation produced the desired outcome. A timely valid input rejected
by a faulty implementation is a conformance failure/counterexample, not a reason
to declare the input different. Classify input eligibility independently from the
fixture/schema/reference timing contract, not from T05/T90 or final outputs.

## 2. Timing, readiness and admissible shuffles

Use the approved calendar S=t0+k*Delta, C=S+W, E=S(next), with Delta=1 s/W=0.8 s
for proposed fixtures. Use the same calendar arithmetic as existing boundary tests.
Due timers precede external events; EXPIRE precedes next OPEN at a tie. A reading
at C is late and a commit at E is expired. No early seal, future buffering, late
repair, extra state or membership removal is introduced.

Controlled fixtures supply a predeclared monotonic fake-clock script, including
the possible final fence sample; ordinary successful readings can occupy
S+0.15/S+0.30/S+0.45. Fix the non-reading script and successful completion budget
before E. An unexpected missing/extra worker result or violated priority is a
failure, not an automatic premise exclusion. Identical pending readiness/cancel
controls must precede commit arbitration as required by Architecture section 5.
Cancellation before commit, expiry, and cancellation after confirmed T15 remain
different cases; no rollback or exactly-once transport claim.

For operational health, keep the 0.25 s watchdog interval and 1 s heartbeat timeout.
Account for supplied observation ages, generations and failure-floor references;
do not equate runs merely because their last reported ready flag matches. Readiness
alone cannot clear recovery_pending; only complete fresh work and T15 can recover.
Fault detection follows owner observation, not an instantaneous physical-fault oracle.

The six complete-slot orders are **T-A-N, T-N-A, A-T-N, A-N-T, N-T-A, N-A-T**,
where T=traffic, A=air_quality, N=noise. Each uses the identical payload assignment
to sensor keys. F still receives canonical T-A-N values. Duplicate/conflict
extensions preserve the multiset and absorbing conflict semantics; reverse the
order of conflicting values deliberately. For incomplete blocks, enumerate only
distinct legal orders of available occurrences; do not call repeated identical
orders six distinct cases. Reordering controls, moving a reading across C or moving
a cancellation across commit is not an allowed positive shuffle.
Duplicate positives permute the same duplicate-containing multiset; inserting or
removing occurrences is outside this diagnostic-sensitive relation. Existing
single-run duplicate-idempotence obligations remain unchanged.

## 3. Logical observable projection P

Align by epoch role, slot and semantic event/barrier, not by wall-clock polling index.
Compare at post-startup/OPEN, cutoff, result resolution, receipt changes, expiry
and readiness/control reactions. Observe immutable owner data; any inspection or
mailbox query that can advance timers must itself occupy a declared clock position.

Retain:

- Ordered non-reading formal transitions: T01–T18 except T05, with source/destination,
  logical event/key and reason. Retain T18 refresh/reaction occurrences as well as
  changes; no unconstrained stutter removal. Preserve COMPUTING/PUBLISHING and
  recovery paths, not just end-of-slot states.
- Canonical frozen inputs, FRESH/MISSING/CONFLICT, absent values, per-sensor misses,
  last usable values/source slots and logical age in slots; input/evaluation quality,
  reasons, eligibility and candidate policy/value/readings. Include readings even
  if a changed value leaves the city category unchanged.
- Immutable SlotResult separately from attempt/receipt history: SUPPRESSED, PENDING,
  FAILED, UNCONFIRMED and SUCCEEDED are distinct. Retain normal-commit presence/count,
  confirmed snapshot contents/source slot, historical/current/unavailable status,
  ready, recovery_pending, health and failure reasons at matched barriers.
- T05 and T90 diagnostics as per-block multisets/counts keyed by logical event,
  sensor/operation, observation slot and rejection reason. Their independent arrival
  log order may vary; missing/extra/wrong-key rejections cannot disappear. Compare
  logical counters at matched barriers. Preserve all raw ordering in the source trace.

Exclude literal UUIDs, packet IDs/DUP flags, JSON key order, raw owner revisions,
UTC/absolute monotonic times, policy/round latency, uptime, polling counts and
client-observed elapsed age. These vary without logical changes. Keep identity
relationships used by guards, boundary classes, snapshot source-slot age and all
material state/diagnostic events instead. Exclusions do not waive single-run timing,
readiness, rejection or fencing obligations. No missing value becomes zero.

HTTP checks, where used, align an owner-confirmed snapshot/barrier and preserve
logical status/health/freshness fields. A missed poll or timed-out query is missing
observation evidence, not proof that no commit occurred. Fail-stop/termination is
recorded as an execution outcome outside the five-state FSM, never a sixth state.

## 4. Approved bounded comparison cases

Reuse existing fake clocks, CoordinatorCore/actor fixtures, approved policy,
immutable messages, Capture and real broker/HTTP fixtures. Prefer standard-library
permutations/JSON; no new model checker, framework, dependency or performance campaign.

| Family | Proposed cases |
|---|---|
| Complete-slot permutations | All six orders, both NORMAL and ALERT value profiles; repeated multi-slot histories, not just an isolated call of F. |
| Missingness/recovery | First miss; two consecutive and continued misses; independent resets; alternating/multiple-sensor silence; full-slot restoration followed by T15. Include no previous snapshot and historical snapshot cases. |
| Duplicates/conflicts | Equal duplicates before C; same conflicting pair in both orders, with repeated values after conflict; continued conflict triggering two misses and fresh recovery. |
| Readiness/control | True/false at cutoff and before commit, stale health/provenance, lease expiry, true without recovery, computation failure/expiry, publication failure/expiry, cancellation/stale attempts. Reuse existing priority-race fixtures. |
| Cutoff/context | Same-side pairs at C-epsilon, C and C+epsilon; commit expiry boundaries, late/future/wrong-epoch messages and malformed inputs. Cross-boundary pairs are negative controls, not positive permutations. |

Proposed practical budget after approval: base seeds 10400/10500/10600 (sensor
offsets +0/+1/+2), eight-slot controlled histories. Run all six complete-slot orders
per seed/profile; use reference/reverse and other distinct relevant orders for fault
families. Repeat a reference execution to check ordinary repeatability. Compare
each variant to a separate canonical reference; do not count self-comparison as
cross-run evidence. Planned cases/expected outcomes are recorded before execution;
slots within a trace are not independent replicates or powered statistical samples.
Use the same predeclared end reaction, including expiry/next-OPEN tie handling;
retain boundary continuation and never score a truncated prefix as complete.

Layer A controls the formal core using the existing abstract readiness test port;
it makes no operational watchdog claim. Layer B reuses actor priority/health fixtures.
Propose at most two selected live pairs (normal and silence/recovery) using the
existing loopback broker/HTTP application, retaining the actual health/control and
owner-consideration timing evidence. Live delivery targets do not establish I.
If equivalent control/timing evidence cannot be established, report that explicitly
rather than weakening I. Phase 09 results are not retroactively matched-pair evidence.

## 5. Controls, comparison and counterexamples

Positive controls: separate identical-script replay and permitted reading shuffles
with identical canonical input, control and timing signatures.

Negative controls: change traffic 19 to 20 with other values below thresholds;
change 12 to 13 while both city categories remain NORMAL (readings must still differ);
remove a required input; move one from C-epsilon to C; change readiness or publication
service outcome; move cancellation from before commit to after T15. These establish
changed input, not a counterexample to the positive property. Also mutate a copied,
explicitly synthetic comparison fixture by deleting a commit/changing a miss count:
the comparator must detect it. Preserve originals and never present fixture mutation
as an actual application failure or experimental measurement.

Future trace metadata: source/model/projection versions, seed/configuration,
case/run/reference IDs, declared scripts/horizon, actual timing/provenance,
raw observations, eligibility rationale and comparison status. Reuse JSON/traces;
no duplicate evidence pipeline. Readiness/transport evidence not currently captured
by a fixture requires minimal later capture or an UNKNOWN result, not inference.

Classify every planned pair: **MATCH**, **COUNTEREXAMPLE** (equivalent inputs,
different P), **CHANGED_INPUT** (intentional negative), **PREMISE_VIOLATION**
(independently evidenced external timing/control difference), or **UNKNOWN/FAILED**
(incomplete evidence/run). Expected negative differences must be observed; an
undetected synthetic projection mutation fails the comparator. A single-run FSM or
priority violation is always a finding, even when pair eligibility is unknown.
Never relabel an implementation-caused admission/worker/commit defect as changed input.
Record single-run conformance separately: two identical wrong outputs may MATCH
relationally but cannot establish a correct implementation or overall acceptance.
Check each fixture's expected policy, safety and progress outcomes independently.

For a mismatch retain both full traces, signatures, first divergent logical record
and source/test identity; inspect against the authoritative guards and fencing.
Preserve any reduced explanatory case beside the originals. Report eligible and
ineligible/failed pair counts with reasons. Material discrepancies block PASS and
require correction within the model or explicit scientific amendment; never tune
the projection after seeing an unfavorable result to hide it.

## 6. Scientific boundary and acceptance path

Finite comparisons and inspection support only the declared equivalence classes,
seeds, horizons and implementations. Real scheduling/health observations may change
eligibility. Delays crossing deadlines are different inputs; bounded queue/fair
servicing and successful work are conditional progress assumptions. No universal
hyperproperty proof, exhaustive interleaving coverage, real-city/scalability or
exactly-once MQTT/HTTP conclusion follows. DEL-06 must explain this cross-run scope,
the exclusions and any counterexamples alongside eventual measured results.

| Criterion | Phase 10A state / later evidence needed |
|---|---|
| AC10-01 | I/P and timing assumptions APPROVED; final implementation consistency pending. |
| AC10-02 | Six orders specified; NOT EXECUTED, actual traces required. |
| AC10-03 | Multi-slot/fault/control families and negatives proposed; NOT EXECUTED. |
| AC10-04 | Trace alignment/versioning/status rules proposed; no comparator or results yet. |
| AC10-05 | Mismatch/unknown handling specified; empirical investigation NOT EXECUTED. |
| AC10-06 | Proposed bounded reflection; eventual evidence-based DEL-06 remains pending. |

**Approved DEC-12 scope:** the strict input relation including environment and
timing; the logical projection/exclusions; admissible shuffles and controls; bounded
layered comparison plan; honest mismatch/unknown handling and scientific limits.
Phase 10B evaluation is explicitly authorized. Stop at **Phase 10 REVIEW PENDING**
after results/local verification; no staging, commit, push or Phase 11 is authorized.

## 7. Executed bounded evaluation and DEL-06 reflection

Phase 10B local results, 2026-12-31. Sections 1-6 above retain the approved
pre-execution specification, including the historical Phase 10A pending-evidence
table. The frozen full specification SHA-256 is
`95bfa7bd24320a3fcdad8d9b534c29d61ac71c97db63acf0f71e83824145b80b`;
the exact preceding bytes remain recoverable as the prefix before this section.
The [case plan](../../experiments/scenarios/phase10_cases.json),
[ledger](../../experiments/results/phase10_publication/ledger.json) and
[evaluator](../../experiments/scripts/evaluate_determinism.py) freeze the actual
case roster, script, source identity and expected outcomes before acquisition.
No FSM, actor, API or dependency was changed for this evaluation.

### Evidence and observed outcomes

The accepted source baseline is `9a82d11c55081ab98aae6acdcf7de6c76fc4ff01`.
The instrumented evaluation identity (runner, case plan and all application Python
sources, relative names plus exact bytes) is
`7b8dd1b866823a29d137eb30a206c6434cea8903c18d3e2bcd59647048a44143`.
Three fixed seeds (10400/10500/10600), eight slots per core history and one
controlled contention slot per actor history were executed once per planned ID.
All 179 runs completed; all attempts and 12,970 captured events are retained.

| Layer/control | Executed evidence | Result |
|---|---|---|
| Core | 145 histories; NORMAL and ALERT each use all six orders for every seed; missing/continued/multiple-silence, recovery, duplicates, conflicts, readiness, evaluation/publication failures and expiry, cancellation, stale controls, invalid and cutoff boundaries | 84 equivalent-input comparisons MATCH; all 145 independent fixture conformance checks PASS |
| Actor | 30 histories; pending unhealthy observation, cancellation, FIFO health changes, duplicate observation sequence, exact lease expiry; TAN/NAT for each seed | 15 comparisons MATCH; all 30 independent priority/result/receipt checks PASS |
| Changed-input negatives | Seven declared pairs, including 12 vs 13 with unchanged NORMAL category | All CHANGED_INPUT and P differs; these are not counterexamples |
| Comparator sensitivity | Copied projection with a deleted T15 or changed miss count | Both synthetic changes detected; originals retained, not actual implementation failures |
| Live MQTT/HTTP | Exactly four runs: normal and air silence in slots 2/3, each TAN/NAT | Both pairs UNKNOWN; four visible safety checks PASS, full health-input conformance UNKNOWN |

See the complete [comparison table](../../experiments/results/phase10_publication/comparisons.csv)
and [summary](../../experiments/results/phase10_publication/summary.json). Zero actual
counterexamples were observed among the **99 eligible controlled pairs**. No
PREMISE_VIOLATION or failed acquisition was hidden or removed. Test-development
failures are documented in the phase report separately from campaign results.

The independent core oracle uses the planned canonical input sets, thresholds,
miss/source-history rules, result/receipt semantics, rejected-input reasons and
settled readiness/recovery states. It does not infer expectations from admitted
values or committed outputs. Actor oracles check control reactions, FIFO/priority,
expected policy and confirmed/unconfirmed outcomes. Equal relational traces with
failed single-run conformance cannot pass. Application-source behavior was reused;
the oracle and comparator remain ordinary inspected/tested evaluation code, not
an independently machine-checked formal model.

Live normal runs each committed eight slots. Silence/recovery runs each committed
six, suppressed slots 2/3, entered DEGRADED at T07 in slot 3, and recovered only
at T15 in fresh slot 4; T18 observations during recovery did not clear it.
Each run retained 88 HTTP responses and zero capture loss. The first intended
TAN normal slot was actually admitted N-T-A; remaining normal slots and the
silence run's complete slots followed their intended schedules. Raw ordering is
retained. Real scheduling is not forced into the requested order after the fact.
Both live projections differ (including T18 occurrence counts). Existing Capture
omits full HealthObservation ages/generations/failure-floor references, so neither
I-equivalence nor a relational counterexample can be established. This is
insufficient evidence, not proof of determinism or nondeterminism, and no retry
was used to obtain a favorable result.

### Reproduction, interpretation and limitations

`python experiments/scripts/evaluate_determinism.py --phase compare` recomputes
comparisons and synthetic controls from retained JSON without running the system.
All 175 controlled projections were independently rebuilt from their saved raw
events, barrier observations and diagnostic counts without differences; comparison
CSV, summary JSON and synthetic controls reproduced byte-identically. The ledger
source identity matches every run and the final evaluation source. The original dataset contains 183 files, 278,651,908 bytes (largest 2,007,468
bytes); repeated barrier observations favor inspectability over storage economy.
Under the distribution revision approved on 2027-01-02, all originals are retained
unchanged locally and in a byte-verified 4,656,880-byte ZIP, excluded from Git.
[Distribution and reproduction](../../experiments/results/phase10_publication/README.md)
records the archive checksum, full inventory and Phase 13 release-asset task.
Only lightweight results/provenance are published in Git. No scientific result,
input relation, projection or acquired trace changed.

RQ3 concerns a relation between executions, rather than a predicate of one run.
A passing freshness/fencing check alone cannot establish that relation. Conversely,
two identical wrong traces would satisfy equality but fail independent conformance.
The controlled results support order independence only for the declared reading
blocks, fixed control scripts, canonical value multisets and boundary classes.
Changing a value within the same policy category still changes the observable
readings; crossing cutoff or moving cancellation across commit changes the input
premise. Diagnostic multiplicities are intentionally observable.

Controlled abstract readiness is not the operational watchdog. Actor histories
cover selected provenance/lease/priority cases, not all concurrent schedules or
all malformed operation identities. Health references use fixed scripted roles;
raw provenance remains available for inspection. Live timing/control eligibility
remains unestablished. Tests use synthetic readings on one Windows 10 host,
Python 3.13.16 and Mosquitto 2.1.2. No universal mathematical proof, exhaustive
model checking, cross-platform evaluation, real-city validity, production scaling
or exactly-once MQTT/HTTP conclusion follows. No Phase 09 run or analysis was repeated.

The [Phase 10 report](../../reports/phases/phase_10_report.md) records the current
AC10-01-06 review matrix and final local quality results. Phase 10 remains
REVIEW PENDING; publication and Phase 11 require separate authorization.
