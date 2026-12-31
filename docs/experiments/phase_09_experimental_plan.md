# Phase 09A — Experimental Plan and DEC-11 Proposal

**DEC-11: APPROVED protocol v1.0**, 2026-12-31 (Asia/Tehran), by explicit user
approval with the clarifications below. Phase 09B instrumentation, two pilots,
96 main runs, analysis and local verification are authorized. No Git publication
or Phase 10 is authorized. This protocol contains definitions, not measured results.
Historical v0.1 design baseline: `fa40d7222b5dd34533ee69ca5f0339ed2fd337e1`.
Current execution baseline: `915a704986430f614d88cc2414ff67f07a97f715` (accepted
remote main). Local Git metadata remains unverified because of ownership protection;
no bypass is permitted. Each run must record the actual instrumented source digest
and retained source identity separately from these historical Git references.

The target is **REQ-12 / RQ2 / DEL-05**: describe coordination latency, missingness,
staleness, degradation and recovery in the local synthetic system. Preserve
[FSM v1.0](../formal/fsm_specification.md),
[Architecture v1.0](../architecture/system_architecture.md), fixed membership,
owner-side commit fencing and [REST contracts](../rest_api.md).
DEC-12, full observational equivalence, all-order hyperproperty claims and Phase 10
are outside this proposal. Phase 08 verification is not repeated.

## 1. Questions, units and clock

Working hypotheses, **not findings**: H1, cutoff waiting contributes substantially
to successful round latency; H2, silence reduces normal publication and increases
historical ages. Recovery requiring a complete fresh slot and successful T15 is
an existing model obligation, not a new hypothesis or a repeat of Phase 08.
Return of one sensor or readiness alone is insufficient. Report counterexamples
and premise failures; no significance, real-city, regulatory or performance claim
is assumed. Arrival-order scheduling below measures operational timing, not DEC-12.

One experimental run is a fresh application process/session/epoch, owned private
Mosquitto process, three seeded simulators and running loopback Uvicorn service.
The collector/HTTP client runs alongside the application in the same process/event
loop, as in the existing integration fixtures. Slots and sensor-slot rows within
a run are correlated repeated observations; they are **not independent replicates**.
Separately initialized runs are the replication units, conditional on one host;
shared hardware/background drift does not become an IID or population guarantee.

Use the owner's existing `loop.time()` clock for all application, collector and
client timestamps. Capture HTTP start before dispatching its blocking client call
off-loop, and completion after the parsed response returns; executor/scheduler
delay is consequently included. Do not subtract broker-process timestamps or mix
wall-clock/perf-counter origins. UTC is metadata only. Store finite monotonic seconds
with round-trip float precision, preferably as offsets from session origin; retain
the clock implementation/resolution. Convert differences to ms only in analysis.

For slot k: `S_k=t0+k*Delta`, `C_k=S_k+W`, `E_k=S_(k+1)`. Let `O_k` be the T04
consideration time, `K_k` the CUTOFF reaction's consideration time, `F0/F1` samples
immediately around the fixed policy call, `V_k` the correlated EVAL_OK consideration
time, and `P_k=Snapshot.committed_at`, the existing successful T15 final clock sample.
These are owner/worker observations, never producer timestamps or PUBACK times.
No instrumentation may insert an await/I/O between the final fence and installation.

## 2. Metric definitions proposed for approval

Every summary reports planned, observed, valid and NA counts, with reasons and the
relevant run/slot/sensor denominators. A true measured zero is distinct from absence;
sub-resolution policy durations are flagged as quantized/below clock resolution,
not evidence of zero computation cost. No undefined latency is replaced with zero.

| Metric | Exact origin -> endpoint, unit | Eligibility / denominator and NA rule |
|---|---|---|
| Coordination round latency | `1000*(P_k-S_k)`, ms | Only one confirmed normal T15 per scored slot; includes fixed collection wait, scheduling, evaluation and publication preparation. SUPPRESSED, FAILED, UNCONFIRMED, unresolved or unknown outcome: NA, retained separately |
| Collection latency | `1000*(K_k-S_k)`, ms | Every scored slot with a recorded cutoff. This is time until owner cutoff consideration, not first-to-last arrival or seal CPU time. No cutoff: NA. Also report scheduled `1000*W`, cutoff lateness `1000*(K_k-C_k)` and open lateness `1000*(O_k-S_k)` separately |
| Computation execution latency | `1000*(F1-F0)`, ms, monotonic elapsed rather than CPU time | Primary summary: policy returned successfully with both samples. No evaluation, exception or cancellation without successful return: primary NA; a completed failed attempt's duration/outcome is retained separately |
| Computation stage latency | `1000*(V_k-K_k)`, ms | Correlated successful evaluation only; includes worker scheduling, policy and completion-mailbox wait. Rejected/failed/expired evaluation: NA. It is not interchangeable with execution latency |
| REST availability latency | `1000*(H_k-S_k)`, ms; H is completion of the first observed valid HTTP 200 response carrying confirmed snapshot `(epoch,k)` | Conditional on T15 and a matching observation before capture ends. A historical matching snapshot counts as retrievable, with currentness recorded. No commit or never observed: NA with distinct reasons; an unobserved committed snapshot is not declared unpublished |
| REST exposure lag | `1000*(H_k-P_k)`, ms | Same matched observations; includes polling, request/executor/RTT and parse delay. First-seen time is an observation upper bound, not an exact server-availability instant |
| Normal publication ratio | Unique scored-slot T15 count / 30 planned scored slots, dimensionless (also %) | Per run, intention-to-run operational denominator. Known startup failure/no session gives 0/30, with no fabricated SlotResult. Early termination leaves planned unexecuted slots in denominator. Telemetry loss making commits unknowable: NA, not zero. Also give commits / opened scored slots (NA if none), and commits / complete scored slots (NA if none) |
| Missingness | Unusable required sensor-cutoffs / `(3 * recorded scored cutoffs)`; per-sensor misses / recorded cutoffs | MISSING and CONFLICT count unusable; also report them separately. Only sealed inputs determine this rate. Planned-but-unobserved cutoffs are measurement loss, not inferred sensor misses. No observed cutoff: NA; report cutoff coverage / 30 alongside it |
| Sensor stale age | At cutoff k for last usable source slot j: slots `k-j`, seconds `C_k-S_j` | Per sensor-cutoff; FRESH, STALE and UNKNOWN reported separately. No prior usable reading: UNKNOWN, both ages NA. Elapsed age may be W for a fresh reading; it is not physical sample age |
| Snapshot stale age | At the cutoff reaction observation K: slots `k-j`, seconds `K_k-S_j`, for last confirmed snapshot j at that observation | Owner-coherent view sampled before evaluation/publication of k. No prior snapshot: NA, not zero. Use actual source slot; never substitute an eligible pending candidate. HTTP ages remain separately labelled client-observed diagnostics |
| Degradation time | `t_first_new_DEGRADED-S_f`, seconds; S_f is the scheduled start of the first injected-fault slot | One episode per fault run; record entering transition/cause. Already degraded at S_f, no degradation by horizon, no fault or missing evidence: separate NA/censor reasons, not zero. Also report actual T07 breach-response lateness `1000*(t_T07-C_breach)` when the first two-miss breach produces T07; other causes/previous degradation: NA |
| Recovery time | `t_first_successful_recovery_T15-S_r`, seconds; S_r is the predeclared start of the first slot free of that scenario's injections | Only runs degraded before restoration; require a later entire fresh slot, ready evaluation and T15 clearing recovery_pending. None by horizon: right-censored at capture end, numeric recovery latency NA. No preceding degradation: NOT_APPLICABLE. Also report degradation-episode duration `t_recovery-t_first_new_DEGRADED` and recovery-by-horizon count / runs requiring recovery |

Collection and round durations are different populations; the component metrics
are not an asserted additive decomposition. Failures are not compared as zero-latency
normal publications. Conditional latency summaries can favor survivors: show their
coverage and failure/censor counts beside every latency figure.
Snapshot ages at cutoff are precommit historical observations, including in normal
runs; do not aggregate them with sensor ages having a different stated endpoint.

## 3. Scenarios, repetitions and duration

Keep Delta=1 s, W=0.8 s, watchdog interval=0.25 s, heartbeat timeout=1 s,
existing queue bounds, MQTT 3.1.1/QoS 1/non-retained, policy `demo-threshold-v1`,
one ASGI worker and three required sensors. Reuse seeded generators and
`Scenario(silent,delays)`; base release is `S_k+0.2 s`. Targets below do not promise
actual admission at that time: record actual T05/T90 and scheduler/transport outcomes.

Each run schedules slots **0–32**: fixed warm-up 0–2, scored slots **3–32 (30)**.
Faults begin at slot 8, after five scored baseline slots. Capture through E_32 plus
0.5 s, then stop production/service; label any extra owner slots outside the scored
window. Warm-up is retained raw, never adaptively extended or restarted until healthy.

| ID | Controlled schedule (other readings normal) | Restoration slot r |
|---|---|---|
| N — normal | No injected faults; ordinary concurrent releases | Not applicable |
| B — cutoff/delay | Air extra delays: slot 8 = 0.59 s, 9 = 0.60 s, 10 = 0.61 s, targeting C-0.01/C/C+0.01 | 11 |
| F — first miss | Air silent at slot 8 only | 9 |
| C — consecutive miss | Air silent at slots 8–9 | 10 |
| L — continued silence | Air silent at slots 8–14 | 15 |
| M — multiple silence | Air silent 8–10, noise 9–12, traffic 12–14; counters reset independently on return | 15 |
| R — recovery impediment | Air silent 8–10; noise silent 11; existing preparation gate fails only publication slot 12 if reached; no injections from 13 | 13 |
| A — arrival schedule | Every scored slot: extra delays noise=0, air=0.02 s, traffic=0.04 s, targeting that order inside the window | Not applicable |

B measures behavior around a scheduled boundary, not a guarantee of exact-cutoff
network arrival. R retains absent gate invocation as an outcome, not a fabricated
publication failure. A records actual owner admission order and timing/publication
summaries; no cross-execution output-equivalence test, all-permutation campaign or
hyperproperty conclusion is authorized by this protocol.

Propose **12 replicate blocks**, one fresh run per scenario per block: **96 runs**,
360 planned scored slots per scenario, 2,880 overall; sensor-cutoffs are nested
observations, not an independent sample of 8,640. Block b=0..11 uses base seed
`4200+100*b`; sensor RNGs retain offsets +0/+1/+2. Conditions share a block's seed
for controlled comparisons; blocks use different seeds. Randomize scenario order
within each block using a separate `Random(90211+b)` and the listed N,B,F,C,L,M,R,A
starting order; save the realized order. Run serially on one host, with a fixed
2-second quiet gap and fresh application/broker/epoch, not 96 simultaneous clients.

Twelve blocks are a practical descriptive replication budget, allowing visible
between-run variability and paired baseline comparisons; **not a power calculation**
or proof of precise tails. No optional stopping when results look favorable.
After execution authorization, allow two retained engineering pilots (N and L,
base seed 4199), excluded by design from the 96 main runs. If pilots expose a
needed change to metrics/configuration, stop for a versioned DEC-11 amendment
before main collection; do not silently tune boundaries or discard bad pilots.

Planning arithmetic, not measured speed: about 34 s logical session plus roughly
10 s combined startup/cleanup/quiet allowance per main run gives about **70 minutes**.
Budget **75–100 minutes for acquisition**, including pilots, and another 15–30 minutes
for validation/analysis. Propose a 60-second run deadline including startup and
cleanup; overruns are retained failures, not retries. Broker readiness and application
startup each retain their existing 5-second budgets. Cleanup concerns only owned
processes, with bounded graceful stop then recorded forced termination if necessary.
Actual duration may exceed estimates; an interrupted campaign remains incomplete.

## 4. Minimal instrumentation and raw data

Under the explicit Phase 09B execution authorization, add only opt-in bounded timing capture around the existing owner reactions and
fixed F call, reusing immutable events and existing fault/HTTP fixtures. Use existing
T15 timestamp, not a substitute after-reply timestamp. Record compact events in
bounded memory; no disk/network work, extra await, policy recomputation or arbitrary
callback inside the commit fence. Flush after a run. Capture overflow is explicit
TELEMETRY_LOSS and prevents unsupported derived results. Do not rely solely on
the 256-transition/64-slot diagnostic rings or poll `inspect()` at high frequency.
Propose caps of 8,192 compact event records and 4,096 HTTP rows per run, without
changing application mailbox bounds or blocking normal work when capture is full.
Archive instrumentation source revision/diff and test it before trials; it must
preserve the approved model, actor ownership and API schemas.
Before acquisition, run the existing 237 regressions plus necessary
capture/formula/NA tests and applicable quality/privacy gates for that changed
instrumented revision. Instrumentation and polling perturb the system: comparisons
describe this fixed instrumented workload, not zero-overhead native performance.
Do not subtract an invented timing overhead or invoke F repeatedly to benchmark it.

One sequential HTTP collector polls `/city/status` on an absolute **20 ms** target
cadence, with the approved 0.25-second query deadline and at most one outstanding
request; skip overdue poll ticks, never burst catch-up. Keep this load identical
in all conditions. Record actual intervals/RTTs/timeouts: 20 ms is not a detection
error bound under load. Acquire health/sensor diagnostics through owner-coherent
recorded projections rather than extra high-rate GET streams. Before initial T15,
503/snapshot=null is expected and retained; later historical 200 is not fresh data.

Use ordinary CSV/JSON; no database, monitoring service or new evidence framework.
One dataset-level metadata.json holds shared environment/configuration and a
planned-run index with a status record for every attempt; other rows key to run ID:

| File | Minimal proposed fields / row unit |
|---|---|
| `metadata.json` | Protocol/approval/version; reviewed and instrumented source revision/diff identifier; dataset ID, block/scenario/seed/order; UTC start/end; sanitized CPU model/logical cores/RAM, OS/build/architecture, Python and exact package/lock versions, Mosquitto version, clock implementation/resolution, power/load notes, broker/HTTP/queue/policy/timing config, run status, reason and timeout; hashes of distributed raw dataset/analysis files only |
| `events.jsonl` | Run, epoch, event serial, kind/TID, slot/operation identity, monotonic time/offset, scheduled time, owner revision, source/generation, outcome/reason; F start/end and injection/actual release outcomes. Compact typed records, not payload/traceback dumps |
| `slots.csv` | Run/scenario/block, planned slot and warm-up/scored flag, epoch or null, opened/sealed/resolved status, S/C/E/O/K/F0/F1/V/P, quality/result/receipt, degradation/recovery flag, metric values and per-metric NA reason |
| `sensors.csv` | Run/epoch/slot/sensor, injection and actual release/admission outcome, sealed FRESH/MISSING/CONFLICT, consecutive misses, last valid source slot and ages; unobserved seal explicitly separate from missing sensor input |
| `http.csv` | Run, poll sequence, query start/end, status/timeout, response owner revision/epoch/observed slot, confirmed snapshot slot/currentness/age, validation outcome; no pending candidate treated as a snapshot |

JSON unavailable values are null; CSV unavailable cells are empty with a reason
column, never string/number zero. Planned slots that never opened are labelled
NOT_OPENED/NO_SESSION/ABORTED, without invented values, timestamps or SlotResults.
Retain late messages, drops, invalid data, compute/publication failures, unexpected
states and unconfirmed outcomes. No secrets, usernames, hostnames or personal paths
in the distributable dataset; protect private originals under the existing policy.

## 5. Retention, analysis and uncertainty

Approved clarification: the primary latency estimand is the equally weighted mean
of valid run-level latency means. Paired comparisons subtract those same run means
within a seed block; bootstrap intervals use that same estimand. Median/p95 remain
descriptive. Effective run and slot n and missing pairs accompany all estimates.
Normal observation-horizon completion without an applicable recovery/degradation
event is administrative right-censoring. Execution failure is FAILURE and telemetry
loss is UNKNOWN, not administrative censoring; retain only reliable follow-up.

All 96 planned run IDs stay in the campaign ledger, including startup failure,
timeout, interruption or telemetry loss; do not replace failed runs to obtain 12
successes. Outliers, late admissions and unfavorable outcomes are not exclusion
criteria. Only fixed warm-up/pilot rows and the predeclared scored window are
excluded from the primary estimand; invalid/unknown measurements are labelled NA
with visible effective n. Protocol violations remain retained and appear in the
all-run accounting plus a clearly labelled valid-protocol sensitivity analysis.
Any replacement campaign is separately versioned/approved, preserving the original.

Reproduce tables from raw files with standard-library csv/json/statistics and a
small analysis script, not a custom verification framework. Propose Matplotlib as
the sole analysis-only plotting dependency for the figures; its pin/hash/compatibility
are verified under the Phase 09B execution authorization, with no runtime additions.
Validate keys, unique commits, timestamp order, metric formulas, run/slot counts
and NA/censor rules before aggregation; retain discrepancies rather than repairing
raw observations. Save analysis version, parameters and machine-readable summaries.

Compute each run's valid-latency mean/median, sample SD (NA when n<2), IQR, min/max
and descriptive p95 (nearest-rank `ceil(0.95*n)`, with n stated); ratios and ages use
the exact denominators above. Tail estimates from at most 30 slots/run are coarse;
do not report p99, fit speculative distributions or call pooled slots independent.
Show the 12 run summaries individually, then equally weighted run-level summaries.
For paired comparisons, form one fault-minus-N summary difference per seed block;
these remain conditional on the metric being defined in both runs, with missing
pairs/failures displayed. Pooled slot/sensor ECDFs are descriptive only.

Report between-run spread and exploratory **95% percentile bootstrap intervals**
for the mean of run summaries/paired differences: 2,000 resamples of whole blocks,
seed 9021109, endpoints at empirical 2.5/97.5 percentiles using linear interpolation
at `(B-1)*p`. Never resample individual correlated slots as independent runs.
With fewer than six usable blocks show points/range and no interval; even at 12,
coverage is approximate and no powered hypothesis/significance claim is made.
Report recovery event counts and censored lower follow-up durations separately;
no fabricated mean recovery latency for unsuccessful runs or fitted survival model.

Planned figures: run-level latency dot plots with intervals/coverage; publication
and unusable-input ratios by condition; slot-aligned sensor/snapshot ages and
health timelines with UNKNOWN gaps; recovery times with censored runs visibly
marked. Use an objectively selected example timeline (first protocol-valid run
in recorded order), not the most favorable trace. Labels carry units, n and
synthetic/local-host qualifications. Tables and plots must regenerate from raw data.

## 6. Acceptance path and approval gate

| Original criterion | Planned evidence / current status |
|---|---|
| AC09-01 Measurement plan and all metric definitions/units/origins/NA rules documented before trials. | Protocol v1.0 APPROVED before collection; explicit user DEC-11 approval |
| AC09-02 Normal and silence/degraded/recovery scenarios actually executed through broker; sample sizes/repetitions/seeds recorded. | Proposed 96-run real-broker/HTTP campaign; NOT EXECUTED |
| AC09-03 Raw results preserve provenance and failed/omitted observations with reasons; no illustrative data as real. | Proposed raw records/retention rules; no results collected, NOT VERIFIED |
| AC09-04 Summary and figures reproducible from preserved data with analysis script. | Planned script/outputs and regeneration; NOT IMPLEMENTED/VERIFIED |
| AC09-05 Latency, staleness and recovery reported with proper units/denominators/variability; no comparison of undefined publication latency as zero. | Definitions/NA/clustered analysis proposed; empirical reporting NOT VERIFIED |
| AC09-06 Interpretations and limitations are bounded by measured configurations; regression checks pass. | Future instrumented-source regression and bounded measurement report; Phase 08 checks are not rerun or relabelled as experimental verification |

Consolidated **approved DEC-11**: the clock/metric/NA definitions, 8 schedules,
12 seed blocks and fixed warm-up, polling load, failure retention, clustered
analysis/uncertainty, minimal capture and estimated budget above. Hardware/OS strata
are not pooled: propose acquisition on the existing local Windows/Mosquitto host;
record actual versions at execution. Ubuntu measurements require a separately
declared stratum/authorization, not an inference from successful hosted tests.
Phase 09B execution is authorized by the subsequent explicit user instruction;
the Phase 09A gate is closed. Stop after execution/local verification at
**REVIEW PENDING**. DEC-12 remains OPEN; no Git publication or Phase 10.

Method references checked 2026-12-30: Python's
[event-loop clock](https://docs.python.org/3.13/library/asyncio-eventloop.html#asyncio.loop.time) and
[monotonic clock and clock metadata](https://docs.python.org/3.13/library/time.html#time.monotonic)
support elapsed-clock recording, not cross-clock subtraction; NIST's
[bootstrap overview](https://www.itl.nist.gov/div898/handbook/eda/section3/bootplot.htm)
describes resampling-based uncertainty. Choosing whole-run/seed-block resampling
here follows this design's clustered observations; neither reference guarantees
coverage for this small local campaign or establishes the project's findings.
