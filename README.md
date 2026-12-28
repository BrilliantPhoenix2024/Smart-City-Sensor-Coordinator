# Smart City Sensor Coordinator

**Author:** Atefeh Mohammadi Dinani  
**Stage:** Phase 00 ACCEPTED at `c410191bab0a4e93269bb77729699e08e562598d`; Phase 01 not started.

A local academic simulation investigating a formally specified five-state,
synchronous-reactive sensor coordinator. Planned inputs are traffic, air quality
and noise messages over MQTT; planned output is a unified REST city status.
No sensor, FSM, MQTT application, coordinator or API behaviour is implemented yet.

## Requirements and governance

[Research baseline](docs/research_proposal.md) preserves the user-confirmed working
requirements and all six mandatory deliverables. It is not an independently
authenticated or verbatim university proposal.

- [Fourteen-phase roadmap](docs/project_roadmap.md)
- [Acceptance criteria](docs/acceptance_criteria.md)
- [Phase tracker](docs/progress/phase_status.md)
- [Decision log and unresolved specifications](docs/decisions/README.md)
- [Phase 00 report](reports/phases/phase_00_report.md)
- [Evidence index](docs/verification/evidence_index.md)
- [Approved evidence publication policy](docs/verification/evidence_publication_policy.md)
- [Contribution and approval rules](CONTRIBUTING.md)

## Phase 00 environment

Target Python: **CPython 3.13.x** (`>=3.13,<3.14`). Local verification uses
3.13.16 on Windows x64. Other interpreters and platforms remain unverified until
actual executions are recorded. No global Python packages need to be changed.
Runtime dependencies are intentionally empty. Development and build dependencies,
including transitive packages and pip, are pinned with distribution hashes in
`requirements-dev.lock`. See [environment details](docs/environment.md).

From the repository root in PowerShell, with Python 3.13 on PATH:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: --require-hashes -r requirements-dev.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps .
.\.venv\Scripts\python.exe scripts/verify_phase00.py --output evidence/local/phase00
```

The verification runner executes the complete current pytest suite, Ruff lint and
format checks, dependency consistency and repository text/documentation checks.
It records command output and exit codes. A nonzero exit means review is needed.
Individual checks:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pip check
```

For Linux CI, replace the executable path with `.venv/bin/python`. This is a
configured CI target, not a verified Linux execution. Initial installation needs
PyPI network access. No broker or application run command exists in Phase 00.

## Repository layout

`src/smart_city/` contains only an importable package marker. `tests/smoke/`
checks the installed distribution outside the source tree. `docs/` holds research,
governance and future specification locations; `experiments/`, `academic/` and
`infrastructure/` reserve future output locations without implemented features.
`scripts/` contains infrastructure verification tools. `evidence/phase00/` stores
reviewable records, and `reports/phases/` stores phase reports.

## Scientific and publication limits

Publication on incomplete slots, timeout/recovery rules and protocol choices
remain open. No measurements, determinism results or correctness proof exist yet.
The existing GitHub repository is public; visibility must remain unchanged.
No license has been selected. Do not infer a reuse license from public access.
Staging, committing, pushing, releases and the next phase require separate,
explicit authorization.
