# Phase 09 measurement report — local synthetic MQTT/SR/HTTP evaluation

Date: 2026-12-31 (Asia/Tehran). Status: **REVIEW PENDING**.
DEC-11 protocol v1.0 is user-approved; DEC-12 remains OPEN. This report addresses
RQ2, REQ-12 and DEL-05 without changing their academic baseline.

## Design, execution and provenance

The frozen [approved protocol](../docs/experiments/phase_09_experimental_plan.md)
is the pre-acquisition authority for origins, units, NA rules, schedules, scoring,
retention and analysis. Its planned-evidence statuses describe approval time;
current acceptance results are in the [Phase 09 report](phases/phase_09_report.md).
Historical design baseline: `fa40d7222b5dd34533ee69ca5f0339ed2fd337e1`.
Accepted execution baseline: `915a704986430f614d88cc2414ff67f07a97f715`.
Local Git metadata is UNVERIFIED_OWNERSHIP; neither reference is asserted as a
newly verified local HEAD. Actual main instrumented source SHA-256:
`83bb39034a09ded919903e1637d09d99d57e764a65e464defc3ad3d63758ad2c`. It is an aggregate source identity, not a Git commit.

All 96 preplanned main runs completed serially on one host: 8 scenarios x 12 seed
blocks, base seed 4200+100*b with sensor offsets 0/1/2, block-order RNG 90211+b.
Each fresh process/broker/epoch contained 33 slots; warm-up 0-2 was retained and
excluded, slots 3-32 scored. Each run observed through E32+0.5 s, with actual end
times retained; the parent enforced a 60 s startup-through-cleanup deadline and
2 s quiet gap. No main run was repeated, replaced or selectively excluded.
Main acquisition: 08:37:58.619426-09:39:59.834948 UTC, **62.020 min**;
pilots plus main acquisition: **64.836 min**. These are actual durations, not the
protocol's earlier planning estimates. No optional stopping was used.

The [dataset and ledger](../experiments/results/phase09_v1/metadata.json) contain
98 run directories: two separate pilots P-N/P-L, excluded from all main analyses,
and 96 main runs. Main data cover 2,880 scored cutoffs and 8,640 sensor-cutoffs,
with **2,584 SUCCEEDED, 284 SUPPRESSED, 12 FAILED and 0 UNCONFIRMED** slot outcomes.
All 96 run statuses are COMPLETE; publication failure is distinct from run failure.
No capture overflow/telemetry loss, process-log traceback or run-deadline failure
was observed. All raw observations, warm-up, NA values and programmed failures remain.

The pilots exposed a result-merge bookkeeping defect: provisional RUNNING replaced
final COMPLETE and caused false pilot gate FAIL. Original result.json files were
preserved unchanged. Dated result_review.json files and a ledger erratum record
independent raw review, complete horizons, 30/23 scored commits, zero loss, matched
HTTP and L recovery T15 at slot 15 (0.8173962 s after restoration). Only the runner's
result merging/gating bookkeeping changed; the two source archives differ solely
in experiments/scripts/run_experiments.py. The main revision passed the targeted
regression. No timing, scientific protocol, application semantics or pilot rerun
was required. Both source archives/digests and the original failure attribution
remain in the dataset; the reviewed pilot status is explicit, never silent repair.

## Environment and instrumentation

Windows 10 build 19045 AMD64, CPython 3.13.16, Intel Core i5-8265U @ 1.60 GHz,
8 logical CPUs, 8,464,355,328 bytes physical RAM; existing power settings unchanged,
background load uncontrolled. Actual Mosquitto **2.1.2**, Paho 2.1.0,
jsonschema 4.26.0, FastAPI 0.170.1 and Uvicorn 0.58.0. MQTT 3.1.1/QoS 1,
non-retained, loopback-only broker/HTTP, one ASGI worker, fixed three-sensor
membership, Delta=1 s/W=0.8 s, watchdog 0.25 s/heartbeat timeout 1 s. Queue and
capture bounds are recorded in metadata and exact source snapshots.
Analysis uses separately isolated, hash-locked Matplotlib 3.10.8 plus its required
transitive dependencies; runtime/development pins were unchanged. All 11 downloaded
analysis wheels matched approved official wheel hashes; hash-enforced installation,
pip consistency and actual CPython 3.13 rendering passed. No Linux measurement or
cross-platform performance/reproducibility inference is made.

Opt-in bounded [capture](../src/smart_city/experiments/capture.py) records immutable
owner observations and existing T15 final timestamp, sensor outcomes, admissions
and F-call brackets, without I/O/await inside owner mutation/fencing. Serialization
occurs after capture. Default application capture is disabled. The coordinator
retains sole state/snapshot ownership. F is invoked once per request; its elapsed
bracket includes measurement operations (including the F_START record append),
not pure CPU cost. Instrumentation and polling perturb the measured system.

Application/collector timestamps use the same event-loop monotonic QPC clock,
resolution 1e-7 s, never cross-process wall-clock subtraction. Policy elapsed values
were above clock resolution (0 quantized observations). A single HTTP client targets
absolute 20 ms ticks with a 0.25 s deadline and skips missed ticks. Actual mean
poll-start intervals by run ranged **28.358-38.183 ms**, maximum observed gap
**124.643 ms**. There were 0 HTTP errors; initial 503 was observed in all 96 runs;
every scored committed snapshot was subsequently observed. REST first-seen time
includes polling, executor, server and parse delay and is an availability upper
bound, not an exact publication instant or a 20 ms detection guarantee.

## Estimation and results

Each primary latency is the **equally weighted mean of valid run-level means**.
Each condition contributes 12 runs, not 360 independent replicates. The same
estimand is used for paired seed-block differences and 2,000 whole-block percentile
bootstrap resamples, seed 9021109, linearly interpolated 2.5/97.5 percentiles.
All paired round comparisons have 12 usable pairs. Intervals are exploratory,
conditional on one host and available observations, not powered significance tests.
Undefined publication/REST latency remains NA, never zero. No post-hoc outlier or
unfavorable-outcome exclusions were applied. Median, nearest-rank p95, sample SD,
IQR, min/max, valid/NA counts for each run are preserved in
[run_statistics.csv](../experiments/results/phase09_v1/analysis/run_statistics.csv).
Full metric intervals/spread are in
[scenario_summary.csv](../experiments/results/phase09_v1/analysis/scenario_summary.csv).

| Scenario | Valid T15 slots / 360 | Round mean [95% CI], ms | REST first-seen mean [95% CI], ms | Publication / planned slots, % | Unusable / observed sensor-cutoffs, % |
|---|---|---|---|---|---|
| N | 360/360 | 808.265 [807.374, 809.141] | 828.096 [826.052, 830.199] | 100.00 | 0.00 |
| B | 328/360 | 808.660 [807.973, 809.323] | 830.325 [828.032, 832.751] | 91.11 | 2.96 |
| F | 348/360 | 808.625 [807.678, 809.511] | 830.184 [828.085, 832.236] | 96.67 | 1.11 |
| C | 336/360 | 809.387 [808.649, 810.110] | 830.706 [828.465, 833.072] | 93.33 | 2.22 |
| L | 276/360 | 808.831 [807.906, 809.779] | 830.054 [827.552, 832.566] | 76.67 | 7.78 |
| M | 276/360 | 809.718 [809.037, 810.507] | 829.906 [827.657, 832.496] | 76.67 | 11.11 |
| R | 300/360 | 808.969 [808.193, 809.598] | 829.815 [827.699, 832.147] | 83.33 | 4.44 |
| A | 360/360 | 809.147 [808.429, 809.808] | 830.363 [829.057, 831.626] | 100.00 | 0.00 |

N and A denote normal and arrival scheduling; B boundary/delay; F first miss; C consecutive
miss; L prolonged silence; M multiple silence; R impeded recovery. Each ratio's
scored-slot denominator is 30 per run; each condition has 360 planned slots and
1,080 observed sensor-cutoffs. For B, 8 runs had 27 commits and 4 had 28; the
primary mean still gives each run equal weight. Missingness counts sealed MISSING
or CONFLICT inputs; no conflict was injected. Ratio intervals may have zero width
under fixed synthetic schedules; this is not a universal reliability guarantee.

Component and age values below are equal-weight run means. Collection/round,
policy execution/stage and REST exposure have different eligibility populations;
they are **not an asserted additive decomposition**. R has 312 valid policy/stage
observations but only 300 successful publications, because slot 12 computation
succeeded before the 12 programmed publication-preparation failures.

| Scenario | Collection, ms | Policy elapsed, ms | Compute stage, ms | REST exposure, ms | Snapshot age at K, s | Sensor age at C, s |
|---|---|---|---|---|---|---|
| N | 805.372 | 0.02754 | 1.210 | 19.830 | 1.805 | 0.800 |
| B | 805.711 | 0.02656 | 1.216 | 21.664 | 1.972 | 0.856 |
| F | 805.477 | 0.02847 | 1.314 | 21.560 | 1.839 | 0.811 |
| C | 806.339 | 0.02768 | 1.268 | 21.320 | 1.906 | 0.833 |
| L | 805.880 | 0.02758 | 1.243 | 21.223 | 2.739 | 1.111 |
| M | 806.879 | 0.02848 | 1.258 | 20.188 | 2.740 | 1.044 |
| R | 805.825 | 0.02721 | 1.262 | 20.846 | 2.306 | 0.878 |
| A | 806.139 | 0.02750 | 1.262 | 21.216 | 1.806 | 0.800 |

Sensor ages use scheduled C minus source S; fresh age is therefore W=0.8 s.
Snapshot ages use actual K minus confirmed source S before the current commit.
They are not physical sample age or the same observation endpoint. Maximum observed
precommit snapshot age was **8.817 s** (M); L sensor maximum was **7.8 s**.
L and M both published 23/30 slots per run, but their sensor-age distributions
and missing sensor-cutoff counts differ; publication ratio alone omits this detail.

| Scenario | New degradation events / 12 | Degradation mean [95% CI], s | Recovery events / required runs | Recovery mean [95% CI], s | Episode duration mean, s | T07 breach lateness mean, ms |
|---|---|---|---|---|---|---|
| N | 0/12 | NA | 0/0 (N/A) | NA | NA | NA |
| B | 12/12 | 2.138 [1.888, 2.389] | 12/12 | 0.811 [0.808, 0.815] | 1.673 | 4.729 |
| F | 0/12 | NA | 0/0 (N/A) | NA | NA | NA |
| C | 12/12 | 1.805 [1.803, 1.809] | 12/12 | 0.810 [0.808, 0.813] | 1.005 | 5.476 |
| L | 12/12 | 1.804 [1.803, 1.806] | 12/12 | 0.810 [0.807, 0.812] | 6.005 | 4.426 |
| M | 12/12 | 1.808 [1.805, 1.810] | 12/12 | 0.808 [0.806, 0.811] | 6.000 | 7.566 |
| R | 12/12 | 1.806 [1.803, 1.808] | 12/12 | 0.809 [0.807, 0.812] | 4.003 | 5.673 |
| A | 0/12 | NA | 0/0 (N/A) | NA | NA | NA |

All **60/60** runs requiring recovery achieved successful T15 after their specified
restoration; none was administratively recovery-censored or failed/unknown. F never
entered DEGRADED: its 12 degradation observations are right-censored at normal
horizon completion, reliable follow-up **25.501-25.545 s** from fault onset, numeric
degradation latency NA; recovery is NOT_APPLICABLE. N/A have no injected fault.
No unavailable recovery/degradation latency was imputed as zero. Execution failure
would remain FAILURE and telemetry loss UNKNOWN, separate from administrative
censoring; those categories had zero main-run instances in this campaign.

| Scenario minus N | Mean paired run-mean difference, ms | Exploratory 95% CI, ms | Usable pairs / 12 |
|---|---|---|---|
| B | 0.395 | [-0.769, 1.579] | 12/12 |
| F | 0.360 | [-1.087, 1.932] | 12/12 |
| C | 1.122 | [0.036, 2.304] | 12/12 |
| L | 0.566 | [-0.664, 1.744] | 12/12 |
| M | 1.453 | [0.482, 2.489] | 12/12 |
| R | 0.704 | [0.189, 1.171] | 12/12 |
| A | 0.881 | [-0.387, 2.013] | 12/12 |

Small differences between surviving round means do not describe the cost of
suppressed/failed rounds or establish a significant/general performance effect.
The approximate 800 ms fixed wait dominates the observed 808-810 ms round means,
consistent with H1 for this workload. Silence reduces fresh publications and raises
historical age, consistent with H2/RQ2, rather than producing a defined slow normal
publication for incomplete slots. The strict fresh-only model explains this
interpretation; the data do not establish mathematical or universal correctness.

Boundary B: air slot 8 was admitted T05 in 4/12 runs and rejected T90 in 8/12;
slots 9/10 were rejected in all 12. C-10 ms is a release target, not guaranteed
network/owner admission. A's target noise-air-traffic order occurred in **355/360**
scored slots; all 360 had complete fresh inputs. This is measured operational
ordering only, not DEC-12 observational equivalence or an all-order theorem.
See per-run actual margins/order and poll diagnostics in
[run_accounting.csv](../experiments/results/phase09_v1/analysis/run_accounting.csv).
An actual R trace, B00-R, is T06@8 -> T07@9 -> T10@10/11 -> T08/T11/T16@12 ->
T08/T11/T15@13. Raw events preserve recorded times, epochs, sensor/operation identities and outcomes.

## Figures and reproduction

![Run-level latency and exploratory intervals](../experiments/results/phase09_v1/analysis/latency.png)

![Publication and unusable-input ratios](../experiments/results/phase09_v1/analysis/ratios.png)

![Age and health timelines](../experiments/results/phase09_v1/analysis/ages_health.png)

Age panels select the first complete, loss-free run in each condition's recorded
order, not a favorable trace. Sensor C and snapshot K observations share a continuous
time-since-t0 axis; red owner DEGRADED/recovery intervals end only on the recorded
transition. The lower band is separately HTTP-observed health; absent measurements
leave gaps. Editable SVG counterparts are retained beside each PNG.

![Observed recovery and censor accounting](../experiments/results/phase09_v1/analysis/recovery.png)

From the repository root, an isolated CPython 3.13 analysis environment installs with
`python -m pip install --only-binary=:all: --require-hashes -r requirements-analysis.lock`.
Run `python experiments/scripts/analyze_experiments.py --dataset experiments/results/phase09_v1`.
The script validates slot/sensor formulas, summary/censor rules, unique/fresh commits,
negative timing, planned seed/block accounting and archive/source identities before
aggregation. All 96 runs passed with 0 check failures. All **14** analysis artifacts
(CSV/JSON/PNG/SVG) regenerated byte-identically on the same environment; raw hashes
were unchanged. Dataset-only hashes and analysis/source identity are in
[summary.json](../experiments/results/phase09_v1/analysis/summary.json), not a new
whole-repository evidence system.

The actual acquisition command was `python experiments/scripts/run_experiments.py
--phase main --dataset experiments/results/phase09_v1 --mosquitto <MOSQUITTO_BIN>`;
the pilots used `--phase pilots`. Do not repeat this completed campaign. A separately
authorized reproduction uses a fresh workspace, approved baseline plus retained
source overlay, hash-locked runtime/dev environment and local broker; retained run
IDs/logs are never overwritten. The existing ledger skips completed/failed attempts.

## Limits and scientific boundary

These are synthetic local-loopback observations on one Windows host, not real-city
measurements, production scalability or zero-overhead performance. Seed blocks share
hardware/background conditions; 12 blocks and coarse per-run p95 cannot guarantee
IID assumptions, interval coverage or precise tails. No formal proof, exhaustive
model checking, exactly-once MQTT/HTTP delivery or Phase 10 conclusion is claimed.
No protocol violation requiring exclusion/amendment was found; the all-run and
valid-protocol sets coincide. The retained pilot bookkeeping defect is explicitly
separate from scientific data loss or a change to the protocol.

HTTP/actor cleanup completed and owned broker waits returned before raw export;
98 private process logs contain no traceback. Windows owned brokers are stopped via
Popen.terminate with bounded wait/kill fallback. The secondary broker-kill fallback
was not separately instrumented; no claim of graceful broker protocol shutdown or
unobserved fault immunity is made. Local Git/index/diff gates remain blocked by
ownership protection; no bypass, staging, commit, push or hosted CI for this
unpublished source was performed. Final acceptance and publication require user review.
