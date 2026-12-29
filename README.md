# Smart City Sensor Coordinator

**Author:** Atefeh Mohammadi Dinani  
**Stage:** Phases 00–02 accepted; Phase 03 conditionally approved; publication verification pending.

A local academic simulation of three synthetic urban sensors, with an approved
[five-state FSM v1.0](docs/formal/fsm_specification.md) and
[architecture v1.0](docs/architecture/system_architecture.md). Traffic, PM2.5 and
noise simulators now exchange validated JSON messages through local Mosquitto.
The SR coordinator, six-actor application, watchdog and REST API are not implemented.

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

Local Phase 03 evidence covers Windows and the existing Mosquitto 2.1.2 binary.
Hosted CI is configured to exercise real brokers on Windows and Ubuntu, but no
Phase 03 hosted execution is claimed at the prepublication checkpoint; exact hosted results follow the authorized push.
See the [Phase 03 report](reports/phases/phase_03_report.md) for actual results.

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
no reuse license has been selected. Git publication and Phase 04 require separate
explicit authorization.
