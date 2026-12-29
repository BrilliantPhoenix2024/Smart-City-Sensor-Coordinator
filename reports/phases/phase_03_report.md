# Phase 03 — MQTT Infrastructure and Sensor Simulation

**Status: CONDITIONALLY APPROVED; publication verification pending.** Starting
main baseline: `6c50780962495848ea2beb91591dc385c17792db`, independently reconfirmed
before publication. The user accepts AC03-01–06 within the reported Windows scope
and authorizes staged checks, the specified sensor commit, origin/main push and
exact-SHA Windows/Ubuntu hosted verification. Routine scoped CI setup corrections
and a necessary separate corrective commit are authorized; history is preserved.
Local Mosquitto 2.1.2 is accepted; candidate 2.1.4 is not mandatory. Phase 04 is not
authorized. Postcommit SHA/hosted results are reported in the completion summary,
not asserted in advance here. The earlier local-review evidence below is retained.

## Implementation and scope

Three modules (`traffic.py`, `air_quality.py`, `noise.py`) own independent seeded
Random generators for the approved synthetic distributions. Shared sensor-only
helpers implement immutable readings, strict installed-schema validation, bounded
Paho publisher lifecycle and absolute slot releases. The finite CLI offers normal,
silence and delay presets plus per-sensor/per-slot overrides. Silent/expired slots
still consume values. Injected late packets retain original keys; uncontrolled
expired releases are recorded/skipped rather than catch-up published. Silence
wins over an unused delay on the same slot. No city policy or FSM transition is run.

[Run instructions and scenarios](../../docs/sensor_simulation.md),
[loopback broker configuration](../../infrastructure/mosquitto.conf),
[unit tests](../../tests/unit/test_sensors.py) and
[real-broker tests](../../tests/integration/test_sensor_mqtt.py) are the practical
deliverables. README and existing environment/decision/phase records reflect this
scope. FSM v1.0, Architecture v1.0, schema, 14 phases/88 original criteria, six
academic deliverables, RQs and historical evidence are preserved.

## Acceptance matrix

PASS below records the locally verified scope accepted by the user; conditional
closure still requires successful staged and hosted verification. The application subscriber actors/coordinator/API do not exist yet.

| Criterion | Exact requirement | Status / actual evidence |
|---|---|---|
| AC03-01 | Three node identities publish on the approved distinct topics using actual broker. | PASS: normal real-broker test observes 12 readings across three exact topics, QoS 1, non-retained; late subscriber receives no retained history |
| AC03-02 | Payloads match schemas and correct logical slot/unit semantics. | PASS: installed authoritative Draft 2020-12 schema; all received packets decoded; type/domain/unit/key/encoding/duplicate-key and missing-field negatives tested |
| AC03-03 | Fixed intervals/configurations and seed reproduce logical readings; metadata qualifications stated. | PASS: separate base+0/1/2 generators; 200-value reproducibility/range/independence checks per generator; fake-clock absolute scheduling, silence/overrun preservation; elapsed metadata explicitly variable |
| AC03-04 | Controlled silence and delay settings function and are recorded. | PASS: real-broker silence run observes 10 messages (PM2.5 slots 1/2 suppressed); normal/delay observe 12, delayed original slot recorded after its unshifted cutoff; long-delay/overrun negatives tested |
| AC03-05 | Unit and actual broker integration tests pass; unavailable broker cannot be reported PASS. | PASS locally: 71 tests passed, including 7 real-network/lifecycle integration cases; missing executable is a failure, unavailable startup is a tested bounded failure, not mocked delivery |
| AC03-06 | Broker and simulators shut down reliably; instructions independently exercised. | PASS locally: installed CLI exchange/exit, cancellation after first real packet, broker loss/startup failure, joined client threads, owned broker wait/port closure; no unrelated process stopped |

## Environment, dependencies and installation

Actual host: Windows 10 build 19045 AMD64, CPython 3.13.16. Existing local
Mosquitto **2.1.2** was reused without modifying its installation/service. Every
integration fixture launches only its own loopback subprocess on a fresh free port.
No security/ACL/global environment change or administrator privilege was used.

A fresh `.venv-phase03-review` was explicitly absent before creation at
2026-12-29 07:02:47 UTC; `python -m venv .venv-phase03-review` exited 0.
The existing draft environment and earlier Phase 00 environments were preserved.
New isolated installation commands (both exit 0):

```text
python -m pip install --no-index --find-links .cache/phase03-wheels --find-links .cache/lock-wheels --only-binary=:all: --require-hashes -r requirements-dev.lock
python -m pip install --no-index --no-build-isolation --no-deps .
```

The first command installed 16 pinned runtime/development distributions. Direct
runtime pins: Paho MQTT 2.1.0 and jsonschema 4.26.0. Transitives: attrs 26.1.0,
jsonschema-specifications 2025.9.1, referencing 0.37.0, rpds-py 2026.12.2. The
runtime `.in`/lock are included by development inputs/lock; existing tool pins and
wheel hashes remain unchanged. No FastAPI or later-phase dependency was added.
jsonschema is justified by validating the original installed schema instead of
maintaining duplicate handwritten schema constraints.

Official non-yanked PyPI wheel metadata was compared to every runtime lock hash:
103 hashes for rpds-py and one each for the other five distributions, all matching.
All six cached wheels also matched SHA-256 before hash-enforced installation.
Initial restricted-network metadata access failed with WinError 10013; read-only
sandbox network access then succeeded (no OS administrative elevation). Metadata
minimum-Python claims alone are not compatibility evidence; the fresh installation
and tests provide actual evidence for this Windows/Python combination only.

## Actual verification

Final code cycle began 2026-12-29 07:08:09 UTC. `python` below is the fresh isolated
interpreter. Pytest received a unique process-local PYTEST_DEBUG_TEMPROOT and the
existing MOSQUITTO_BIN; no pre-existing temporary tree was modified.

| Command/check | Result |
|---|---|
| `python -m pytest -q` | Exit 0: 71 passed in 12.47s; 0 failed, errors or skipped; includes 11 prior infrastructure tests |
| `python -m ruff check .` | Exit 0: All checks passed! |
| `python -m ruff format --check .` | Exit 0: 61 files already formatted |
| `python -m pip check` | Exit 0: No broken requirements found. |
| `.cache/tools/actionlint.exe -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | Exit 0, no output; shellcheck/pyflakes subchecks not run |
| `git -c core.fsmonitor=false --git-dir=.git --work-tree=. --no-optional-locks diff --check` | Exit 0, no output |
| `python scripts/verify_clean_checkout.py --output evidence/local/phase03-clean-checkout.json` | Exit 0: byte-verified fresh source export, 71 passed in 12.64s; 0 failures/errors/skips; includes all 7 integration cases |
| `python scripts/check_repository.py` | Exit 0: 342 reviewable files, zero text/local-link errors |
| `python scripts/evidence_privacy.py --validate-formats` | Exit 0: 342 files, findings empty; bounded screen plus contextual review |
| Baseline, lock and scope inspection | PASS: main/HEAD unchanged, index empty; protected formal/architecture/schema/academic/history bytes unchanged; all six AC03 requirements verbatim; original tool lock pins/hashes unchanged |

An earlier full run passed 70 tests in 12.77s; the additional actual-network
cancellation cleanup case justifies the final 71-test run. Initial draft lint
found four line-length errors; formatting corrected them before the passing cycle.
The existing clean-checkout gate reused the installed isolated interpreter/tools
with a byte-identical fresh source export, not another clean interpreter install.
Its current local outputs remain Git-ignored. Documentation/privacy/whitespace and
static CI checks were repeated only after their final documentation/configuration
updates; no historical manifest was regenerated. Git scope at local review: 23 files,
including 8 sensor package modules; all were unstaged at that checkpoint.

## Authorized hosted setup correction — 2026-12-29

The original sensor commit `fb398dbf8d39e3ab59a630027e7b0b53d4ec5c24` and
[first hosted run](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52471809038)
remain preserved. Windows passed with Mosquitto 2.1.4/Python 3.13.17: clean-checkout
71 passed (11.82s), ordinary regression 71 passed (12.27s), zero failures/errors/
skips, all Ruff/dependency/documentation/privacy gates successful. Ubuntu setup
failed with exit 100 before tests: the extra hardcoded libev4 package had no
candidate in the runner's Ubuntu resolute repository; downstream tests were skipped
by job failure and are NOT counted as successful. The official
[Ubuntu Mosquitto distribution dependencies](https://packages.ubuntu.com/resolute/mosquitto)
identify the available 2.0.22-5build1 broker and its actual library dependencies.

The narrow corrective change removes only that unneeded package request, keeping
APT-declared broker libraries, and preserves the existing LD_LIBRARY_PATH when
adding the extracted libraries so the Python runtime's library path is retained.
No system/service installation, dependency pin, sensor code, test, loopback setting
or required gate is changed. The accepted local 71-test cycle is not repeated for
this CI-only correction. Static workflow, documentation, working/staged privacy
and whitespace checks are required again before the separately authorized
corrective commit. Exact corrected SHA and actual two-platform results must be
verified after push and reported in the completion summary; no future success is
asserted here. The earlier prepublication limitations below retain their scope.

## CI and material limitations at the original prepublication checkpoint

The existing two-platform workflow retains complete regression, clean-checkout,
Ruff, dependency, documentation and privacy/structured checks. Minimal setup now
extracts Ubuntu broker packages into runner temporary storage and Windows official
2.1.4 installer files with runner 7zip; neither installs a service or executes an
installer/uses sudo. Actual versions/download hashes are printed. Broker absence
fails tests; no new mock or skip bypass is introduced.

**Hosted Phase 03 CI: NOT VERIFIED at this precommit checkpoint.** Publication
is now authorized; actual results must be independently checked after push.
The local network could not download the Windows 2.1.4 installer (connection reset,
then a bounded connection-timeout retry); the installed 2.1.2 broker was tested
successfully. New Windows extraction and Ubuntu package paths are static-validated
but require actual hosted execution after approved publication. Package repositories
and official download availability remain external prerequisites. No Linux or
cross-platform runtime reproducibility is claimed from the Windows environment.

No FSM/coordinator correctness, observational determinism proof, exactly-once
application delivery, calibrated city data or performance experiment is claimed.
PUBLISHED means confirmed broker PUBACK, not an authoritative city-status commit.
Integration tests check received packets separately and permit identical QoS 1
duplicates. Later actor callback bridges, recovery, watchdog and HTTP work remain
outside this phase. Complete the authorized staged/publication/hosted checks,
then stop for explicit Phase 04 authorization. No prior local cycle is repeated
for documentation-only authorization/status updates.
