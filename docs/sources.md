# External source register

## Phase 02 official API/protocol references — inspected 2026-12-29

These are design references, not successful installation/integration evidence.
Phase 02 architecture/protocol selections are approved; candidate software versions
remain subject to actual installation and compatibility checks. Dependencies and
locks are unchanged. The architecture document distinguishes source facts from
project choices and retains its own concise linked reference summary.

| ID | Version/source | Official reference | Bounded use |
|---|---|---|---|
| SRC-10 | Python 3.13 queue API | https://docs.python.org/3.13/library/asyncio-queue.html | Bounded Queue/PriorityQueue, no thread safety, shutdown/QueueShutDown introduced in 3.13 |
| SRC-11 | Python 3.13 event loop/tasks | https://docs.python.org/3.13/library/asyncio-dev.html ; https://docs.python.org/3.13/library/asyncio-eventloop.html ; https://docs.python.org/3.13/library/asyncio-task.html | Cross-thread scheduling, cooperative task ordering, monotonic loop clock, TaskGroup/cancellation; not hard real-time proof |
| SRC-12 | Paho 2.x and release 2.1.0 | https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html ; https://eclipse.dev/paho/files/paho.mqtt.python/html/migrations.html ; https://pypi.org/pypi/paho-mqtt/2.1.0/json | Callback API v2, network loop/reconnect/outgoing bounds; published >=3.7 metadata is not actual 3.13 test evidence |
| SRC-13 | OASIS MQTT 3.1.1; Mosquitto 2.1.4 candidate | https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html ; https://mosquitto.org/man/mosquitto-conf-5.html ; https://mosquitto.org/download/ | QoS/session/retain semantics; listener and packet controls; official source/Windows release availability, not installed broker validation |
| SRC-14 | FastAPI 0.170.1; Uvicorn 0.58.0 candidates | https://fastapi.tiangolo.com/advanced/lifespan/ ; https://fastapi.tiangolo.com/tutorial/response-model/ ; https://pypi.org/project/fastapi/0.170.1/ ; https://pypi.org/project/uvicorn/0.58.0/ | Lifespan context-manager and response contract APIs; package metadata supports a candidate, not full dependency compatibility |
| SRC-15 | JSON Schema Draft 2020-12 | https://json-schema.org/draft/2020-12/json-schema-validation | Structural value/type/branch validation; strict decoding, byte size and admission checks remain separate |

The pre-existing Phase 00 source register below is retained as historical context.

Inspected on 2026-12-21 (Asia/Tehran). These are verified engineering references,
not an invented literature review. Versioned/release metadata is retained where
choices depend on versions. A literature review may be developed later using
real, inspected papers; none is claimed completed in Phase 00.

| ID | Author / source and version | URL | Precise use / bounded claim |
|---|---|---|---|
| SRC-01 | Python Software Foundation, Python 3.13 venv documentation | https://docs.python.org/3.13/library/venv.html | Creation, isolation and nonportable/disposable nature of virtual environments |
| SRC-02 | Python Packaging Authority, Writing your pyproject.toml | https://packaging.python.org/en/latest/guides/writing-pyproject-toml/ | Project/build-system metadata, Python requirement and src package setup |
| SRC-03 | pip maintainers / PyPA, Repeatable Installs | https://pip.pypa.io/en/stable/topics/repeatable-installs/ | Exact pins and hashes as installation reproducibility controls |
| SRC-04 | pytest development team, Configuration | https://docs.pytest.org/en/stable/reference/customize.html | pyproject pytest settings and strict configuration |
| SRC-05 | Astral, Ruff installation and configuration | https://docs.astral.sh/ruff/installation/ ; https://docs.astral.sh/ruff/configuration/ | Package installation, lint/format commands and pyproject configuration |
| SRC-06 | GitHub, actions/checkout v6 | https://github.com/actions/checkout/blob/v6/README.md | Checkout configuration and runner requirements; inspected ref pinned to commit in workflow |
| SRC-07 | GitHub, actions/setup-python v6 | https://github.com/actions/setup-python/blob/v6/README.md | Python 3.13 setup on hosted runners; setup alone does not provide project venv isolation |
| SRC-08 | rhysd/actionlint, release v1.7.12 and installation documentation | https://github.com/rhysd/actionlint/releases/tag/v1.7.12 ; https://github.com/rhysd/actionlint/blob/main/docs/install.md | Local GitHub Actions static validation; not proof of hosted runtime success |
| SRC-09 | Python Package Index / package maintainers, exact release metadata | evidence/phase00/dependency_sources.json (repository-relative record) | Exact per-package URLs, versions, Requires-Python/Requires-Dist and official wheel hashes; downloaded wheels matched |

The dependency source JSON contains all actual metadata used by the lock. PyPI
latest-version queries selected candidates; actual isolated installs and pip check
determine compatibility. No claim is made that later application APIs were already
researched or that current development-tool versions are immutable upstream tags.

GitHub connector observations of repository visibility, remote commit, action
commit refs and baseline workflow runs are summarized separately in baseline
evidence. Only minimal repository metadata is retained; account profile/email
payloads are not copied into the project.
