# Smart City Sensor Coordinator

**Author:** Atefeh Mohammadi Dinani  
**Stage:** Phases 00-08 accepted; Phase 09A experimental proposal REVIEW PENDING.
See the [active checkpoint](docs/progress/phase_status.md#active-execution-checkpoint)
for acceptance evidence and current authorization. DEC-11/DEC-12 remain OPEN;
the documentation migration does not authorize experimental execution.

A local academic simulation of three synthetic urban sensors, with an approved
[five-state FSM v1.0](docs/formal/fsm_specification.md) and
[architecture v1.0](docs/architecture/system_architecture.md). Traffic, PM2.5 and
noise simulators exchange validated JSON through local Mosquitto. Three independent
subscriber actors route validated readings through bounded internal queues. The
coordinator now implements the five-state SR model and owner-side logical commit
fence. Phase 06 adds an independent REST publisher and a loopback FastAPI service
with actual MQTT-to-SR-to-HTTP tests. Phase 07 completes the same lifecycle actor's
operational watchdog, with owner-computed readiness and real fault/recovery tests.
See [resilience and executed traces](docs/resilience.md), [API/run instructions](docs/rest_api.md),
[coordinator implementation/traceability](docs/coordinator_implementation.md) and
[actor lifecycle/ownership](docs/actor_lifecycle.md).

Phase 08 consolidates bidirectional requirements/FSM/architecture/code/test
traceability in the existing coordinator document, with a focused correction to
control priority after awaited heartbeat delivery. See the
[Phase 08 review report](reports/phases/phase_08_report.md). This is inspection and
finite testing; performance and hyperproperty studies remain later-phase work.

## Setup and run

Use CPython **3.13.x** and an isolated environment. Runtime dependencies are Paho
MQTT 2.1.0, jsonschema 4.26.0, FastAPI 0.170.1 and Uvicorn 0.58.0; transitive hashes are in
`requirements-runtime.lock`, included by `requirements-dev.lock`. Existing tool
pins are preserved. Only required ASGI transitive dependencies are added.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: --require-hashes -r requirements-dev.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps .
```

Start an available Mosquitto executable in a separate terminal, without installing
or changing a system service:

```text
mosquitto -c infrastructure/mosquitto.conf
```

Then run the integrated demonstration in another terminal:

```powershell
.\.venv\Scripts\python.exe -m smart_city.api --slots 20 --scenario normal
```

Read `http://127.0.0.1:8000/city/status`, `/health`, `/sensors`,
`/sensors/traffic` and `/metrics`. Initial city status is 503 until the first
owner-confirmed snapshot. After the finite sensor run the HTTP service stays up;
subsequent empty slots expose missingness and eventually DEGRADED. Stop it with
Ctrl+C. For sensor-only transport exercises use `python -m smart_city.sensors`.

Stop the foreground broker with Ctrl+C. Do not stop an unrelated broker if port
1883 is occupied; use a private configuration copy and matching `--port` instead.
[Sensor setup, fault scenarios, tests and shutdown](docs/sensor_simulation.md)
explains the three scenarios, exact units/topics, delay semantics and limitations.
Linux uses `.venv/bin/python` in place of the Windows executable path.

## Verification

An actual loopback Mosquitto binary on PATH (or process-local MOSQUITTO_BIN) is
required by integration tests. A missing broker fails rather than silently skipping.

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/check_repository.py
.\.venv\Scripts\python.exe scripts/evidence_privacy.py --validate-formats
```

Accepted [Phase 03 hosted CI](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52472227057)
passed Windows (Mosquitto 2.1.4) and Ubuntu (2.0.22). Accepted [Phase 04 CI](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52523253219)
also passed both OS jobs with all 100 then-existing tests. Phase 05 is locally
verified only; hosted execution awaits publication approval. See the
[Phase 05 report](reports/phases/phase_05_report.md).

## Requirements and governance

The [research baseline](docs/research_proposal.md) preserves the user-confirmed
working academic requirements and all six mandatory deliverables; it is not an
independently authenticated or verbatim university proposal.

- [Fourteen-phase roadmap](docs/project_roadmap.md) and [88 acceptance criteria](docs/acceptance_criteria.md)
- [Phase tracker](docs/progress/phase_status.md) and [decision register](docs/decisions/README.md)
- [Lean governance](docs/governance/Smart_City_Master_Prompt_01_Governance.md)
- [Evidence publication policy](docs/verification/evidence_publication_policy.md)
- [Contribution rules](CONTRIBUTING.md) and [historical environment evidence](docs/environment.md)

Readings are synthetic, not calibrated city measurements. No coordinator
correctness, universal determinism proof, exactly-once transport or industrial
safety is claimed. Historical evidence remains preserved. The repository is public;
no reuse license has been selected. Git publication and Phase 06 require separate
explicit authorization.
