# Loopback REST API and integrated demonstration

Phase 06 implementation of [Architecture v1.0 sections 4–7](architecture/system_architecture.md)
and [FSM v1.0](formal/fsm_specification.md). This is a read API, not outbound HTTP
pushes. Coordinator state, immutable results, receipts and the confirmed snapshot
have one owner. No database, snapshot cache, multi-worker mode or public deployment.

## Install and execute

Use CPython 3.13 and the [README setup](../README.md). Install the complete locked
development environment with `--only-binary=:all: --require-hashes`, then install
the project using `--no-build-isolation --no-deps`. Runtime-only installations
can use `requirements-runtime.lock` with the same hash flags; building the project
still needs its declared build tools.

Start the existing local broker in one terminal:

```text
mosquitto -c infrastructure/mosquitto.conf
```

Run the application in another terminal (Windows environment path shown):

```powershell
.\.venv\Scripts\python.exe -m smart_city.api --slots 20 --seed 42 --scenario normal
curl.exe -i http://127.0.0.1:8000/city/status
curl.exe -i http://127.0.0.1:8000/health
curl.exe -i http://127.0.0.1:8000/sensors
curl.exe -i http://127.0.0.1:8000/sensors/air_quality
curl.exe -i http://127.0.0.1:8000/metrics
```

Linux uses `.venv/bin/python` and `curl`. The installed `smart-city-demo` command
is equivalent. `--broker-port` and `--http-port` select private local ports; both
hosts are fixed to 127.0.0.1. Do not stop a pre-existing broker or change system
services/security settings. For a different broker port use a private copy of the
configuration with the matching listener. One Uvicorn worker, asyncio/h11, no
WebSockets/reload/proxy headers; no authentication/public exposure is implied.

`--scenario silence` suppresses air-quality slots 1 and 2; `delay` delays its
slot 1 by 0.65 seconds. The existing [sensor guide](sensor_simulation.md) defines
generation/distributions, explicit delay versus scheduler overrun and synthetic
units. Sensors share the owner's immutable SessionInfo, including epoch and
origin: t0=t_ready+Delta, Delta=1 second, W=0.8 seconds and release S_k+W/4.
Draws remain seeded independently even during silence. These are synthetic data
and arbitrary demonstration thresholds, not urban measurements or standards.

The sensor run is finite. HTTP/owner scheduling intentionally continues afterward;
later empty slots suppress publication and eventually degrade. Ctrl+C shuts down
the application; stop only your foreground broker separately. A startup barrier
failure stays INITIALISING with STARTUP_FAILED, not automatic retry: correct the
broker and restart the demo, creating a new epoch.

## HTTP contract

All five GET routes use bounded request/reply through the REST actor. Responses
carry `Cache-Control: no-store`; no pending candidate is a confirmed snapshot.

| Route | Successful/diagnostic behavior |
|---|---|
| `/city/status` | 200 with a confirmed snapshot, including historical snapshots; 503 with snapshot=null before the first confirmation |
| `/health` | 200 only when ready, outside INITIALISING/DEGRADED, with recovery_pending=false; first-miss WARNING may be 200. RECOVERING remains 503 through COMPUTING/PUBLISHING until T15 |
| `/sensors` | 200, all three sensor projections from the last sealed slot, never provisional inputs |
| `/sensors/{sensor_id}` | 200 for traffic, air_quality or noise; 404 with sensor=null and UNKNOWN_SENSOR otherwise |
| `/metrics` | 200, one owner-coherent counter/uptime projection; unavailable measurements null |

All routes return 503 for unavailable owner/publisher, saturation or the total
0.25-second application query deadline. This covers enqueue, owner round trip and
JSON preparation, not arbitrary client/network transmission time or hard real-time
service. Unexpected defects return 500 with INTERNAL_ERROR, without traceback or
payload disclosure. These GET contracts have no supported query/body parameters:
query parameters or a declared nonempty/chunked body return 422 UNSUPPORTED_INPUT.
Unknown paths are 404; POST and other unapproved methods are 405. No endpoint
mutates readiness, publication, epoch or sensor membership. Framework documentation
and OpenAPI routes are disabled; the five approved routes are the public API.

Every owner-backed response includes `schema_version="1.0"`, `owner_revision`,
`epoch`, `observed_slot`, `last_resolved_slot`, `fsm_state`, `ready`,
`recovery_pending`, `health`, `current_data_quality`, `last_result_data_quality`,
bounded typed `reasons`, `snapshot`, `snapshot_is_current`,
`snapshot_age_slots` and `snapshot_age_seconds`. Before a session/slot/history the
corresponding fields are null. A failed mailbox round trip has null revision,
FSM, readiness and recovery fields: it does not invent an owner observation.

`snapshot` is null or `{epoch, slot, policy_id, city_condition, readings}`; readings
are canonical `{sensor_id,value,unit}` triples from the successful fresh-only
candidate. No internal pending candidate or attempt is serialized as status.
`city_condition` is NORMAL/ALERT, separate from health and data quality. The
envelope's current quality is UNKNOWN/PENDING/COMPLETE/INCOMPLETE; last-result
quality is separately visible while a new slot collects. Health priority follows
the approved STARTING/DEGRADED/UNAVAILABLE/RECOVERING/WARNING/OK projection.

Sensor objects include sensor_id/unit, sealed_slot, freshness, sealed_freshness,
reason (the last sealed input's FRESH/MISSING/CONFLICT classification),
misses_through_sealed_slot, last_valid_value, source_slot and age_slots/seconds.
During a new open slot `freshness=PENDING` even if `sealed_freshness=FRESH` for an
earlier slot. Missing sensors are STALE with prior history or UNKNOWN without it;
never zero-filled or silently removed. Ages use the source-slot origin and owner
observation time, not packet timestamps. Sensor and snapshot observations in a
response come from a single owner revision, though successive HTTP requests may
observe different revisions or slots.

Metrics: slots_opened (T04), results_resolved (unique SlotResult), normal_commits
(T15), suppressed_results (SUPPRESSED), publication_failures (FAILED),
unconfirmed_outcomes (UNCONFIRMED), rejections_by_reason (T90 and observed transport
diagnostic counts), bridge_overflows_by_sensor (BRIDGE_OVERFLOW only), uptime_seconds
(monotonic elapsed since the first owner clock observation), last_round_latency_ms
(null). Counters persist across the bounded 64-slot diagnostic ring, for this
process/session only. They are operational counts, not a Phase 09 measurement
dataset. Final latency origins/sample definitions and DEC-11 remain open.

## Actors, readiness, fencing and shutdown

Six independent long-lived tasks: three existing subscribers, SR owner, REST
publisher and the **operational lifecycle/watchdog actor** extended in Phase 07.
The observer consumes status, diagnostic and correlated heartbeat messages, polls
every 0.25 seconds and uses the approved 1-second heartbeat expiry. The owner
validates current-epoch, generation, sequence/time and post-failure evidence, then
computes T18 readiness. New runtime queues scope evidence to one lifecycle. The
watchdog never writes FSM state, miss counters or snapshots. See
[resilience behavior and actual traces](resilience.md). No instantaneous physical
fault detection or hard real-time guarantee is claimed.

FastAPI lifespan starts the actors with TaskGroup and yields once local tasks are
alive. HTTP can report STARTING while the 5-second broker/SUBACK barrier is pending.
INIT_OK requires all three subscriptions, the REST publisher, validated policy and
the lifecycle observer. A failed barrier has no automatic RETRY. Connection changes
after startup yield ordered readiness evidence; T18(true) cannot clear recovery.
After preparation failure, a subsequent successful mailbox/preparation probe can
supply new publisher-health evidence. The owner also requires evidence after its
failure fence; restoration cannot clear recovery or retry a consumed attempt.
There is no HTTP repair/control endpoint and no new publication attempt for an
already resolved slot. Persistent preparation failures prevent successful recovery.

The REST priority inbox is 64; outstanding HTTP requests and active read waiters
are each capped at 32. One offer/commit helper is live at a time; it is serviced
independently of blocked reads. Owner queries remain 32, controls 32, readings 256;
health evidence 32. Query overflow rejects interest with 503. Critical delivery
uses the existing 0.1-second budget and propagates component failure to TaskGroup;
normal admission closes and actors terminate rather than relying on stale readiness.
The existing bounded Paho bridge and reconnect/SUBACK contracts are reused.

For PublishOffer the REST actor prepares JSON and sends the exact operation key.
The owner T15 fence rechecks identity, fresh result, readiness and final
monotonic expiry, then installs snapshot/receipt/state atomically without await.
This remains the linearization point. Precommit preparation failure is PUB_FAIL/T16;
lifecycle cancellation is existing CANCEL/T16, expiry wins T17, postcommit/unmatched
cancellation is T90. After a submitted request, lost replies use CommitStatusQuery,
never an independent commit, retry or forged PUB_FAIL. Read cancellation only drops
reply interest, including after a known T15; serialization/network delivery failure
cannot undo it. There is no exactly-once HTTP/MQTT or durable in-memory commit claim.

Shutdown closes admission, stops watchdog probes before sealing peer mailboxes,
cancels and joins bounded Paho producer calls off-loop,
stops the REST actor while the owner can still fence pending attempts, requests
subscriber stops with the approved 2-second grace, then cancels/joins remaining
actors/helpers. TaskGroup failure follows the approved fail-stop contract. The
CLI never owns/terminates an external broker. Tests own and terminate only their
temporary loopback brokers and verify closed HTTP/broker sockets and joined Paho
threads.

## Dependency/API compatibility references

Checked 2026-12-30 against official sources and actual CPython 3.13 installation:
[FastAPI 0.170.1 metadata](https://pypi.org/pypi/fastapi/0.170.1/json),
[Uvicorn 0.58.0 metadata](https://pypi.org/pypi/uvicorn/0.58.0/json),
[FastAPI lifespan](https://fastapi.tiangolo.com/advanced/lifespan/),
[Uvicorn programmatic deployment](https://uvicorn.dev/deployment/) and
[Uvicorn lifespan](https://uvicorn.dev/concepts/lifespan/).
The minimal Uvicorn install uses h11/click, without standard extras. FastAPI's
required transitives include Starlette, Pydantic/core, AnyIO, typing helpers and
OpenTelemetry API (required package, no telemetry exporter/backend configured).
Existing runtime/tool pins are preserved. Exact versions and non-yanked official
wheel SHA-256 values are in the runtime lock; the development lock includes it.
Successful Windows installation is not cross-platform verification or a security
certification. Hosted Phase 06 Windows/Ubuntu execution awaits publication approval.
