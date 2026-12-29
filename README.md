# Smart City Sensor Coordinator

**Author:** Atefeh Mohammadi Dinani  
**Stage:** Phases 00–03 accepted; Phase 04 conditionally approved; acceptance gated on hosted CI.

A local academic simulation of three synthetic urban sensors, with an approved
[five-state FSM v1.0](docs/formal/fsm_specification.md) and
[architecture v1.0](docs/architecture/system_architecture.md). Traffic, PM2.5 and
noise simulators exchange validated JSON through local Mosquitto. Three independent
subscriber actors now route validated readings through bounded internal queues.
The SR coordinator, complete six-actor application, watchdog and REST API remain
unimplemented. See [actor lifecycle and ownership](docs/actor_lifecycle.md).

## Setup and run

Use CPython **3.13.x** and an isolated environment. Runtime dependencies are Paho
MQTT 2.1.0 and jsonschema 4.26.0; complete transitive hashes are in
`requirements-runtime.lock`, included by `requirements-dev.lock`. Existing tool
pins are preserved. No FastAPI or later-phase dependency is installed.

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

Then run a finite demonstration:

```powershell
.\.venv\Scripts\python.exe -m smart_city.sensors --slots 4 --scenario normal
```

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
passed Windows (Mosquitto 2.1.4) and Ubuntu (2.0.22). Phase 04 local checks use
Windows/Mosquitto 2.1.2; its hosted execution remains pending explicit publication
authorization. See the [Phase 04 report](reports/phases/phase_04_report.md).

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
no reuse license has been selected. Git publication and Phase 05 require separate
explicit authorization.
