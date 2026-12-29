# Asyncio Ingress Actors — Phase 04

Status: conditionally approved for publication; acceptance requires hosted CI. [Architecture v1.0](architecture/system_architecture.md)
and [FSM v1.0](formal/fsm_specification.md) remain unchanged. This library supplies
MQTT ingress infrastructure only; no FSM execution, city policy, REST production
service or watchdog/degraded-recovery logic is implemented.

## Interfaces and ownership

| Role/resource | Implemented interface / owner | Boundary |
|---|---|---|
| Traffic, PM2.5, noise subscribers | Three separate Subscriber instances, each with its own task, Paho client, bridge, mailboxes and connection generation | Validate only their exact approved topic; do not select slot winners or mutate coordinator state |
| Future coordinator | IngressPorts.readings, bounded 256; immutable ValidatedReading wrapping the existing Reading plus transport generation | No coordinator task, clock, FSM context or snapshot exists here |
| Future watchdog | IngressPorts.health, bounded 32; SubscriberStatus and Diagnostic values | Test/application observer must consume this queue; no health policy or authoritative miss counter |
| Future REST publisher | Common Actor protocol (name and async run lifecycle); its later mailbox/commit contract remains in Architecture v1.0 | No dummy REST task or unused commit implementation; 64-slot REST inbox deferred until needed |
| Supervision | Standard TaskGroup through supervise / mqtt_ingress | One task per actual actor, fixed cleanup workers; no task per packet or distributed framework |

Construct ports/subscribers inside their event loop. Each actor has a single-use
lifecycle; create new actors and fresh IngressPorts for a new runtime/session.
Generation is connection provenance, not an FSM epoch. Payload epoch/slot/sequence
remain in the immutable Reading. A future owner must still check its own session,
slot, deadlines, duplicate/conflict rules and consideration time. A validated
reading does not imply fresh eligibility or permission to publish a city snapshot.

Subscribers own loop-side readiness/generation and validation state. Network
callbacks own only lock-protected transport correlation fields. Foreign threads
never set actor readiness, complete a Future or touch asyncio.Queue directly.
Queue handles and synchronization resources are transport, not shared mutable
coordinator application state. Common constants/schema are reused from Phase 03.

## Bounded transport and failure behavior

Each actor has data/control mailboxes 64/8 and a thread-safe bridge buffer 64 plus
8 reserved control entries. Drains transfer at most 16 data and 8 control messages
per callback; the pending flag coalesces cross-thread wakeups. If buffered work
remains, one call_soon continuation is scheduled even without new packets. Empty
checks and flag changes share the bridge lock. The actor checks control before
data and yields after at most 16 handled messages to avoid a perpetual ready-loop.
No network call or await occurs under a bridge lock.

RawEnvelope copies only generation/topic/bounded bytes/retain/QoS. After exact-topic,
QoS 1, generation/readiness checks, the existing installed-schema decoder enforces
all approved wire rules. Invalid or retained inputs never enter the future owner
queue. MQTT retransmissions are not deduplicated here; semantic conflict/duplicate
handling belongs to the owner, not a first-arrival transport rule.

Bridge, actor-mailbox and downstream-reading saturation drop incoming data with
explicit BRIDGE_OVERFLOW, MAILBOX_OVERFLOW or OUTPUT_OVERFLOW counts. Counters may
aggregate overload notifications, not connection/readiness transitions. Diagnostic
generation denotes the loop's observation context, not a reconstructed timestamp
or exact generation for each packet in an aggregate. These are not miss counters
or performance/staleness measurements.

Critical/control delivery has a <=0.1s enqueue budget. A full thread control buffer,
full reserved loop mailbox, callback exception or downstream health delivery failure
ends the component through CriticalDeliveryError and existing TaskGroup supervision.
The bridge failure Future is completed on the loop outside the saturated mailbox;
no second unbounded notification stream is created. Callbacks return scheduling
acceptance, not proof of message delivery. With a closed/unavailable event loop,
new transfers are rejected; timely owner observation cannot be guaranteed.

Connection observations are processed in loop order. CONNECTED alone is not ready:
only a matching SUBACK granting QoS 1 sets readiness, after its status is enqueued.
Paho MQTT 2.1.0 uses callback API v2, MQTT 3.1.1, clean sessions, exact subscriptions,
keepalive 30s and reconnect backoff 1..8s. Each successful reconnect advances the
transport generation and resubscribes. Old-generation queued data, wrong client
callbacks and unmatched subscription IDs are rejected. Disconnect observations
clear readiness when processed. No instantaneous physical-fault detection or
full-system recovery is claimed; only the future owner may apply formal readiness.

## Stop and cancellation

Normal context exit requests Stop and allows 2s for graceful completion. Repeated
request_stop calls are idempotent; wait for stopped to confirm resource completion,
not merely command enqueue. Stop
closes bridge admission, reports discarded not-yet-admitted bridge data, seals loop
mailboxes with Queue.shutdown(), drains accepted backlog, calls task_done/join and
joins the Paho network thread off the event loop. The stopped event/status follow
resource cleanup. Earlier queued readings can be forwarded while draining; this
is not an owner commit. Future application shutdown must stop normal publication
under its approved owner contract before ingress teardown.

A missed graceful deadline is an observable timeout; structured supervision then
cancels/joins unfinished actors. Failure or cancellation uses immediate mailbox
shutdown with explicit discard diagnostics when the health channel is available.
If critical status delivery itself fails, the supervisor exception is the fail-stop
signal; no healthy continuation is promised. Forced discard is not reported as
successful processing. Cancellation does not abandon the off-loop client-join worker;
callback references and the single-use client are released after join. Shutdown
wall time depends on Python scheduling/OS/Paho bounded network work and may exceed
the graceful budget during final reclamation; no hard real-time guarantee or safe
way to forcibly kill arbitrary Python threads is claimed.

Local Stop/cancellation events are lifecycle controls, not FSM PUB_FAIL or a new
control state. There is no publication attempt to cancel in Phase 04.

## Install, exercise and review

Use the existing hash-locked Python 3.13 environment and regular-user local broker
setup in the [sensor guide](sensor_simulation.md). Reinstall the local package after
source changes (`python -m pip install --no-build-isolation --no-deps .`). No new
dependency or lock change is required. The runnable real-network examples are:

```text
python -m pytest tests/integration/test_actor_mqtt.py
python -m pytest tests/unit/test_actors.py
python -m pytest
```

Tests run the existing three simulators through real Mosquitto, separate subscriber
clients and internal queues; they also reconnect a private broker, reject bad wire
inputs, saturate bounded outputs, cancel a live ingress scope and verify task/thread
cleanup. The shared broker fixture owns only temporary loopback subprocesses.
The original seven sensor integration cases and all 71 prior tests are preserved.
Unit callback/scheduler probes complement actual networking; they do not replace it.

For library use, mqtt_ingress(ports) yields three ready subscribers; consume
ports.readings with get/task_done and service ports.health concurrently with a
clearly identified diagnostic observer. No production watchdog is supplied. An
unconsumed health queue intentionally fails closed rather than silently dropping
critical status. See the [Phase 04 report](../reports/phases/phase_04_report.md)
for exact local results and pending hosted verification.

Official API references inspected 2026-12-29:
[Python 3.13 queues](https://docs.python.org/3.13/library/asyncio-queue.html),
[structured tasks/cancellation](https://docs.python.org/3.13/library/asyncio-task.html),
[thread-safe loop entry](https://docs.python.org/3.13/library/asyncio-eventloop.html#asyncio.loop.call_soon_threadsafe),
[Paho callbacks/reconnect/thread join](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html).
Inspection and finite tests are bounded evidence, not proof of all thread schedules,
all network failures or coordinator correctness. No Phase 04 hosted success is
claimed before actual execution. Publication is now authorized; finalize acceptance
only after mandatory gates pass, then stop before Phase 05.
