# Sensor Simulation and Local MQTT Guide

Phase 03 only. [Architecture v1.0](architecture/system_architecture.md) and the
[unchanged wire schema](protocols/sensor_reading.schema.json) remain authoritative.
There is no coordinator, subscriber actor framework, watchdog or REST service here.

## Environment and broker

Use Python 3.13 and the hash-locked installation in the repository README. The
runtime-only installation is `python -m pip install --only-binary=:all:
--require-hashes -r requirements-runtime.lock`, followed by the same local package
installation with `--no-build-isolation --no-deps`. Development/testing additionally
requires `requirements-dev.lock`. The approved schema is installed as wheel data
under the environment's share directory; no copied second schema or editable
source-tree fallback is used. Reinstall the local package after changing source.

Use a previously available regular-user Mosquitto executable, or obtain it from
the [official project](https://mosquitto.org/download/). Do not install a system
service, request administrator access or change firewall/security settings for this
project. A missing broker is a setup requirement, not a passing mocked integration.
The tested local binary is 2.1.2. Architecture candidate 2.1.4 is the configured
Windows CI download and is not claimed tested locally.

From the repository root, keep this foreground process in its own terminal:

```text
mosquitto -c infrastructure/mosquitto.conf
```

The configuration binds only `127.0.0.1:1883`, permits anonymous local access,
disables persistence and limits MQTT packets to 2048 bytes. No TLS/authentication
or public deployment is claimed. If port 1883 is occupied, do not stop the other
process: copy the configuration, change only its listener port, start your copy
and pass the matching `--port` to the simulators. Use Ctrl+C to stop your foreground
broker; never kill arbitrary broker processes by name.

## Wire contract and synthetic values

| Sensor | Topic | Unit | Seed / synthetic distribution |
|---|---|---|---|
| traffic | smartcity/sensors/traffic/readings | vehicles/slot | base+0; uniform integer 0..30 |
| air_quality | smartcity/sensors/air_quality/readings | ug/m3 | base+1; uniform PM2.5 0..60, rounded to one decimal |
| noise | smartcity/sensors/noise/readings | dB | base+2; uniform 40..90, rounded to one decimal |

Default base seed is 42. Each module owns a separate Random instance. Every
logical slot consumes one value, including suppressed/expired slots, so silence,
delay and scheduling overruns cannot shift later random draws. Repeated logical
readings are compared with the same epoch/configuration; wall elapsed observations
and random client IDs are intentionally not deterministic wire measurements.

Each publisher uses Paho callback API v2, MQTT 3.1.1, clean sessions, QoS 1,
retain=false, keepalive 30s and reconnect backoff 1..8s. Outgoing queue/inflight
limits are 16/4; each sensor waits for one PUBACK before continuing. Connection
and PUBACK waits are bounded (default 2s per operation). PUBLISHED in the CLI log
means the PUBACK was confirmed, not proof of subscriber application consumption,
exactly-once delivery or a formal city-status commit. A failed/ambiguous publish
aborts the run with nonzero exit; it is not silently retried by application code.
Transport retransmission remains possible and does not change payload identity.

Strict decoding enforces <=1024 UTF-8 bytes, object structure, no duplicate keys,
NaN/Infinity, extra/missing fields, booleans as numbers or topic/identity mismatch.
The installed Draft 2020-12 schema supplies all value/unit/identity/ID bounds.
Integral traffic values normalize to integers; strings are not coerced. Retained
messages are rejected. Current epoch/slot admission and conflict resolution belong
to the future coordinator; this decoder does not implement those semantics.

## Normal, silence and delay runs

After installation, either `smart-city-sensors` or `python -m smart_city.sensors`
runs all three independent finite sensor tasks. No broker is started implicitly.
For repeatable payloads specify the same epoch as well as seed:

```text
python -m smart_city.sensors --epoch 0123456789abcdef0123456789abcdef --slots 4 --scenario normal
python -m smart_city.sensors --epoch 0123456789abcdef0123456789abcdef --slots 4 --scenario silence
python -m smart_city.sensors --epoch 0123456789abcdef0123456789abcdef --slots 4 --scenario delay
```

Normal emits all three readings per slot. Silence suppresses PM2.5 slots 1 and 2.
Delay adds 0.65s to PM2.5 slot 1, intentionally placing its original slot-ID packet
after the default cutoff. Custom faults are repeatable options:

```text
python -m smart_city.sensors --slots 5 --silent noise:1 --silent noise:2 --delay air_quality:1:0.65
```

Session defaults are Delta=1s, W=0.8s, four slots. For this standalone Phase 03
runner, one shared monotonic origin is chosen one Delta after publisher startup;
it is not a fabricated FSM INIT_OK. Future integration must use the authoritative
owner-supplied SessionInfo origin instead. Slot k's absolute release is
`t0 + k*Delta + W/4`, plus its explicitly configured injection delay. Sleep is
computed against that absolute target, never accumulated as repeated Delta sleeps.

Without injection, a slot already at/past its cutoff is recorded SCHEDULER_LATE
and not replayed. An injected packet keeps its original epoch/slot/sequence even
when intentionally late; scheduling lateness beyond that packet's shifted cutoff
also suppresses it. A long injected delay or slow PUBACK can cause later ordinary
slots to expire; their values are still generated and recorded, never catch-up
published after expiry. Silence takes precedence over a delay on the same key.
The future owner will reject late packets under FSM v1.0; this phase does not
pretend that an intentionally late packet is fresh or that recovery occurred.

JSON-lines output includes the synthetic reading, outcome, injected delay and
actual monotonic release offset. These are demonstration observations, not the
Phase 09 latency/staleness experiment. Timing offsets naturally vary by run.
Finite runs disconnect and join client threads. Ctrl+C cancels sensor tasks and
joins bounded in-flight publishing work before closing clients (exit 130).

## Tests and CI limits

```text
python -m pytest tests/unit/test_sensors.py
python -m pytest tests/integration/test_sensor_mqtt.py
python -m pytest
```

Integration fixtures launch their own subprocess from MOSQUITTO_BIN or PATH,
using a unique free loopback port and temporary copy of the approved configuration.
They require CONNACK/SUBACK, inspect all three real topics, validate QoS/schema,
check no retained replay, exercise normal/silence/late-slot runs, installed CLI,
broker loss and unavailable startup. Each owned broker is terminated/waited,
its port checked closed and new client threads checked stopped. Existing brokers
are not touched. On the local host, pytest uses a fresh process-local
PYTEST_DEBUG_TEMPROOT because the pre-existing default temporary root is restricted.

CI keeps the complete suite and existing quality/privacy/clean-checkout gates.
Ubuntu downloads/extracts distribution broker packages without installing services;
Windows extracts the official versioned installer with runner-provided 7zip and
never executes the installer. Both export MOSQUITTO_BIN and print actual versions.
Ubuntu packages depend on runner repository availability; the Windows HTTPS binary
download could not be completed from the local network (connection reset/timeout).
These new setup paths are statically checked, not hosted-verified. No Phase 03
push/hosted run is authorized yet. A missing broker fails the suite, never skips it.

References inspected 2026-12-29: [Paho client API](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html),
[Paho 2.1.0](https://pypi.org/project/paho-mqtt/2.1.0/),
[jsonschema 4.26.0 validation](https://python-jsonschema.readthedocs.io/en/v4.26.0/validate/),
[Mosquitto configuration](https://mosquitto.org/man/mosquitto-conf-5.html),
[Ubuntu broker dependencies](https://packages.ubuntu.com/noble/mosquitto).
Do not rerun the historical Phase 00 lock generator against new runtime inputs:
its original evidence-output path belongs to the preserved Phase 00 snapshot.
Dependency updates require reviewing pins, official wheel hashes and compatibility;
ordinary installations always use the reviewed locks.
