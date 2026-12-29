# Phase 06 — REST API and End-to-End Integration Review

**Status: CONDITIONALLY APPROVED; final acceptance authorized on hosted success.**
User-accepted starting main/HEAD: `703c48a3016f3748348a0258bc6f62643b7dd47b`,
reconfirmed locally and on origin/main before publication. The user reviewed this
report/API guide and authorized scoped staged checks, the specified API commit,
origin/main push and exact-SHA Windows/Ubuntu hosted verification. Phase 06 becomes
ACCEPTED only when all six criteria and mandatory hosted gates pass. Actual SHA/CI
evidence belongs in the completion summary, not a prediction in this precommit
checkpoint. No public deployment, release, visibility change or Phase 07.
Phase 05 remains accepted with its separate
[Windows/Ubuntu hosted evidence](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52580798715).
That run does not verify Phase 06. FSM v1.0, Architecture v1.0 and the sensor JSON
schema are unchanged.

## Implementation and evidence

[REST publisher](../../src/smart_city/api/publisher.py),
[FastAPI routes](../../src/smart_city/api/app.py),
[pure projections](../../src/smart_city/api/projections.py),
[runtime/lifecycle wiring](../../src/smart_city/api/runtime.py) and
[CLI](../../src/smart_city/api/__main__.py) integrate existing sensor generators,
Paho subscribers and the SR owner. [API/run guide](../../docs/rest_api.md) records
the five read contracts, bounds, readiness/startup, cancellation and ownership.
Only necessary immutable messages and owner-serialized operational metrics were
added to existing actor/coordinator files. The T15 guard/atomic installation and
five-state transition semantics are unchanged. Read saturation rejects interest;
critical control delivery failure still invokes fail-stop supervision.

The sixth independent actor is a limited queue-based lifecycle health observer,
not the complete Phase 07 operational watchdog. INIT_OK waits for all three exact
SUBACK-ready subscribers, REST readiness, validated policy/config and the observer.
Failed startup never automatically retries. Simulators use owner SessionInfo and
absolute logical release times. Normal commit requests contain only an attempt
key; the owner retains the candidate and installs the snapshot. No pending result
is exposed as confirmed status. HTTP reply cancellation and loss cannot undo T15.

## Acceptance matrix

PASS means local implementation/inspection and finite tests, not phase acceptance,
hosted cross-platform evidence, proof or a production service guarantee.

| Criterion | Exact requirement | Status / actual evidence |
|---|---|---|
| AC06-01 | Approved REST endpoints/contracts implemented and validated. | PASS: five routes, common coherent envelope, fresh/history/no-history sensor projection, metrics, 200/404/405/422/500/503 and no-store tests |
| AC06-02 | Actual broker sensor messages lead to expected SR normal result and retrievable REST status. | PASS: actual Mosquitto, three seeded simulator publishers/subscriber actors, SR and running Uvicorn; slot-0 readings/condition checked against approved generators/policy, subsequent normal commit retrieved |
| AC06-03 | No missing reading is represented as fresh; incomplete/no-previous conditions explicit. | PASS: real air-quality silence in slot 0 or 1, null initial snapshot versus historical snapshot, UNKNOWN/STALE/MISSING and next-slot PENDING; no zero-filled measurement |
| AC06-04 | REST snapshot/state ownership and one logical normal publication per slot preserved. | PASS: mailbox-only immutable observations, unchanged T15 fence; pending recovery candidate hidden, cancellation/expiry/precommit failure, read saturation/cancellation, lost commit reply and unique receipts tested |
| AC06-05 | End-to-end startup/shutdown reproducible, failure paths and API contract tests pass. | PASS: real HTTP/broker cases check startup failure, errors/deadline, publication failure and normal shutdown; HTTP sockets close, owned brokers terminate and Paho threads join; bounded critical delivery failure tested |
| AC06-06 | Documentation matches actual endpoint/publishing direction; no theoretical/transport guarantees overclaimed. | PASS by inspection: API guide/README match CLI, five GET routes and owner commit direction; limitations and later-phase boundaries explicit |

Tests: [7 real HTTP integration cases](../../tests/integration/test_api.py) (six use
real Mosquitto; one deliberately uses an unavailable private port),
[14 focused REST/lifecycle cases](../../tests/unit/test_rest_publisher.py), plus all
165 unchanged prior regression cases. Integration tests inject only internal
preparation/read defects where stated; no mocked broker/HTTP substitutes. Tests
demonstrate bounded examples, not exhaustive formal verification.

## Environment, dependencies and verification

Fresh isolated `.venv-phase06`: Windows 10 build 19045 AMD64, CPython 3.13.16,
Mosquitto 2.1.2, pytest 9.2.0, Ruff 0.17.8. Prior environments/evidence preserved.
FastAPI 0.170.1 and Uvicorn 0.58.0 installed successfully. Necessary new transitives:
Starlette 1.11.2, Pydantic 2.14.4/core 2.50.5, AnyIO 4.17.0, click 8.5.1, h11 0.16.0,
idna 3.22, annotated-doc 0.0.7, annotated-types 0.9.0, typing_extensions 4.16.0,
typing-inspection 0.4.5 and opentelemetry-api 1.46.2 (required by this FastAPI release;
no exporter/backend added). Existing runtime/build/tool pins remain.

Official PyPI non-yanked wheel metadata supplied all 14 new pins' SHA-256 hashes
(139 wheel hashes for pydantic-core, one each for the other 13). All 14 downloaded
new wheels matched official filename/digest pairs. No source distributions or
optional ASGI extras. The runtime lock was extended, not regenerated from old
Phase 00 tooling; the existing development lock already includes it.

Full suite began **2026-12-29 23:24:27 UTC** (2026-12-30 locally). Pytest used a new
process-local PYTEST_DEBUG_TEMPROOT and the existing MOSQUITTO_BIN; no ACL, service,
firewall or persistent environment setting changed.

| Command/check | Actual result |
|---|---|
| `python -m venv .venv-phase06` | Exit 0; new isolated environment, existing environments preserved |
| `python -m pip download --only-binary=:all: --dest .cache/phase06-wheels fastapi==0.170.1 uvicorn==0.58.0` | Initial sandbox network attempt blocked by WinError 10013; bounded network-enabled retry exited 0 from official PyPI |
| `python -m pip install --no-index --find-links .cache/phase06-wheels --find-links .cache/phase03-wheels --find-links .cache/lock-wheels --only-binary=:all: --require-hashes -r requirements-dev.lock` | Exit 0; full locked installation under hash enforcement |
| `python -m pip install --no-index --no-build-isolation --no-deps .` | Exit 0; installed project, not editable/source-path imports |
| `python -m pytest -q` | Exit 0: **186 passed, 0 failed/errors/skipped**, 73.20s; all 165 prior cases retained |
| `python -m ruff check .` | Exit 0: All checks passed |
| `python -m ruff format --check .` | Exit 0: 90 files already formatted |
| `python -m pip check` | Exit 0: No broken requirements found |
| `actionlint -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | Exit 0; unchanged Windows/Ubuntu workflow structurally valid; shellcheck/pyflakes disabled as in prior local validation |
| `python scripts/check_repository.py` | Exit 0: 371 reviewable files, UTF-8/LF and local links, 0 errors |
| `python scripts/evidence_privacy.py --validate-formats` | Exit 0: 371 working candidate files, no privacy/structured findings; contextual diff review also applied |
| `git diff --check` | Exit 0 for tracked changes; separate one-off byte inspection of all 10 new files found no trailing whitespace/blank EOF, exit 0, without staging |
| `python scripts/verify_clean_checkout.py --output evidence/local/phase06-clean-checkout.json` | Exit 0: byte-identical fresh source export, **186 passed, 0 failed/errors/skipped**, 70.92s; no pre-existing cache. Reuses installed project/interpreter/tools, not an independent installation/platform |
| Exact installed pins and CLI | One-off importlib.metadata comparison: all 30 locked dependency pins match, exit 0; isolated interpreter identity true. `python -m smart_city.api --help`: exit 0 |

Development checks caught and corrected an unawaited subscriber stop, assumptions
about several real HTTP requests fitting one slot, and a test reader racing the
intentional waiter bound. No tests were removed/skipped or model requirements
weakened. Current gates preserve existing controls; historical evidence/manifests
are snapshots, not regenerated for this source revision.
Only report results were filled after the export regression; source/tests remained
identical. Final document/privacy/whitespace checks cover the resulting report.

Local review scope: 21 intended changed/new files (11 modified, 10 new); the index
was empty at that checkpoint. Publication approval adds only status updates.
Environment/cache/local evidence paths are ignored. Canonical governance, formal
reference, architecture/schema, previous tests and historical public evidence are
unchanged. Existing CI configuration is unchanged; no requirement gate bypass.

## Limitations and next action

Phase 06 Windows/Ubuntu hosted CI is **NOT VERIFIED**; local Windows installation
and tests are not cross-platform reproducibility. The unchanged workflow will run
the full actual-network suite after the now-authorized publication. Actual staged
privacy/integrity/whitespace checks are mandatory before committing; the completion
summary records results and actual hosted outcomes for the published revision.

The limited lifecycle observer does not claim complete watchdog, automatic repair
of computation/publication failure or integrated resilience experiments. No public
service, real urban measurements, exactly-once transport, durable snapshots,
latency/performance results or universal observational determinism claim. The
nullable latency field preserves open DEC-11; later scientific/experimental decisions
remain open. Six original academic deliverables, RQs and all 88 acceptance criteria
are preserved. No additional governance/evidence infrastructure or CI redesign.

Local recommendation was READY FOR REVIEW; the user has now conditionally approved
publication. Final ACCEPTED status is gated on successful exact-SHA hosted checks.
Authorized
commit: `feat(api): integrate REST status publishing with the SR coordinator`.
Do not begin Phase 07.
