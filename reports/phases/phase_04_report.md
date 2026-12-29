# Phase 04 — Asyncio Actor Framework Review

**Status: CONDITIONALLY APPROVED; final acceptance authorized on successful hosted verification.**
Starting main baseline: `f7d20c72037e3e31f6cc8af0261ffaedb257b271`, independently
reconfirmed before publication. The user's latest approval authorizes scoped staged
checks, the specified actor commit, origin/main push and exact-SHA Windows/Ubuntu
CI. Once all AC04 criteria and mandatory hosted gates pass, Phase 04 becomes
ACCEPTED under that approval; actual SHA/CI evidence is reported in the completion
summary, never invented in advance here. Phase 05 remains unauthorized. FSM v1.0
and Architecture v1.0 remain normative and byte-unchanged. Earlier local checkpoints
below preserve their historical scope.

## Deliverables and ownership

[Subscribers](../../src/smart_city/actors/subscriber.py),
[immutable messages](../../src/smart_city/actors/messages.py),
[bounded bridge](../../src/smart_city/actors/bridge.py) and
[TaskGroup/ports](../../src/smart_city/actors/lifecycle.py) implement three independent
instances for traffic, air_quality and noise. [Lifecycle/ownership guide](../../docs/actor_lifecycle.md) defines readiness,
backpressure, reconnect, shutdown and future interfaces. [Unit tests](../../tests/unit/test_actors.py) cover the bridge/control boundaries;
[broker integration](../../tests/integration/test_actor_mqtt.py) covers real delivery/lifecycle. The original sensor
broker fixture moved unchanged at AST level to shared integration conftest; all
original test/class ASTs and other existing tests are preserved.

The three actors have independent tasks/clients and 64/8 data/control mailboxes.
Network callbacks only copy bounded immutable envelopes to locked queue.Queue
buffers. One coalesced wake/continuation drains at most 16 data messages; remaining
work progresses without another packet. Loop validation reuses the installed
Phase 03 schema/decoder. Future coordinator/watchdog receive immutable queue
messages; the common Actor protocol is the future REST lifecycle interface, not
an implemented REST actor. No speculative dummy services or custom framework.

Normal stop seals admission and drains accepted loop mailboxes with shutdown,
task_done/join under a 2s grace budget. Cancellation/failure discards explicitly,
then joins/releases client resources off-loop. A missed graceful deadline is an
error; the supervisor cancels/joins remaining work. The accepted architecture's
owner-observation and fail-stop boundaries are preserved; no FSM transition or
publication cancellation is executed here.

## Acceptance matrix

PASS means implemented and locally inspected/tested Phase 04 scope; user acceptance
and eventual hosted verification remain separate. Future production roles are not
counted as implemented actors.

| Criterion | Exact requirement | Status / evidence |
|---|---|---|
| AC04-01 | Required actor interfaces and ownership map agree with architecture. | PASS: guide role table; three real subscribers, common Actor lifecycle protocol, typed coordinator/watchdog ports and explicitly deferred REST mailbox/commit behavior |
| AC04-02 | Three subscriber actors receive and route validated messages independently over queues. | PASS: actual three-simulator/broker test observes 9 expected immutable readings through distinct clients/mailboxes; stopping traffic leaves other routes working |
| AC04-03 | MQTT bridge uses supported thread-safe mechanism; tests cover delivery and invalid data. | PASS: locked bounded queue.Queue and call_soon_threadsafe; 50-message partial drain, 100 empty/arrival boundaries, controlled arrival during active drain, counted overload; real invalid/retained/QoS/oversize packets rejected |
| AC04-04 | Lifecycle, backpressure, cancellation/error handling validated; no orphaned tasks in tested shutdown scenarios. | PASS: normal drain/join, real reconnect/resubscribe, stale generation and SUBACK correlation, output overload, unavailable startup, critical status failure and active cancellation; tasks/threads/client release checked |
| AC04-05 | No shared mutable coordinator state; stubs explicitly marked and no next-phase claims. | PASS by inspection: queue handles are transport, messages frozen; no coordinator state/clock/city policy, production REST or watchdog/degraded logic; future roles explicitly interfaces only |
| AC04-06 | Targeted and prior regression tests pass. | PASS: targeted 26-test development run, complete 100-test cycle including all original 71 cases; no failures/errors/skips |

## Actual verification

Reused the isolated Phase 03 environment: CPython 3.13.16, Windows 10 build 19045
AMD64, Paho MQTT 2.1.0/jsonschema 4.26.0, existing Mosquitto 2.1.2 executable.
No dependency/lock, broker installation/service or system security change. Local
package reinstall (`python -m pip install --no-index --no-build-isolation --no-deps .`)
exited 0. No fresh-environment or cross-platform reproduction is claimed.
Pytest alone received a unique process-local PYTEST_DEBUG_TEMPROOT plus the existing
MOSQUITTO_BIN; no existing temporary tree, persistent environment or ACL was changed.

Final full cycle after the stop-idempotency correction began
**2026-12-29 12:32:29 UTC**:

| Command/check | Actual result |
|---|---|
| `python -m pytest tests/unit/test_actors.py tests/integration/test_actor_mqtt.py -q` | Exit 0: 26 passed in 9.97s during development, before two focused race/cancellation tests were added |
| `python -m pytest -q` | Exit 0: 100 passed in 23.29s; 0 failed/errors/skips; 71 preserved regressions + 29 new cases, including 8 new real-network/lifecycle cases |
| `python -m ruff check .` | Exit 0: All checks passed! |
| `python -m ruff format --check .` | Exit 0: 72 files already formatted |
| `python -m pip check` | Exit 0: No broken requirements found. |
| `.cache/tools/actionlint.exe -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | Exit 0, no output; shellcheck/pyflakes subchecks not run |
| `git -c core.fsmonitor=false --git-dir=.git --work-tree=. --no-optional-locks diff --check` | Exit 0, no output |
| `python scripts/verify_clean_checkout.py --output evidence/local/phase04-clean-checkout-final.json` | Exit 0: 100 passed in 22.04s; 0 failures/errors/skips; byte-verified fresh source export using the installed isolated interpreter/tools |
| `python scripts/check_repository.py` | Exit 0: 352 reviewable files, zero text/local-link errors |
| `python scripts/evidence_privacy.py --validate-formats` | Exit 0: 352 files, findings empty; bounded automated screen plus contextual review |
| Scope/retention inspection | PASS: original tests/class ASTs preserved and shared broker fixture AST identical; formal/architecture/schema/academic/history, sensors, dependencies and CI unchanged; index empty |

An earlier complete cycle passed 99 tests (22.36s), and its clean export passed
99 (21.84s). Inspection then found a repeated-Stop race during sealed-mailbox
cleanup. Stop is now idempotent, including this interval; its focused unit test
and the final 100-test cycle validate the correction. Those earlier results are
retained as development history, not relabeled final. The test broker restart also
has a bounded terminate/wait/kill fallback for its owned subprocess only.
The final clean-checkout export includes all 100 current tests (15 network/lifecycle
cases), reusing the installed interpreter and tools; this is not a new environment
installation. Only report results were appended afterward, followed by final
text/link/privacy/whitespace checks. At the local review checkpoint there were 14 scoped files, all unstaged.
No new evidence tooling, routine manifest, dependency or workflow was introduced.

## Limits and review boundary

Real tests use only temporary loopback brokers and synthetic sensors. Unit callback/
scheduler probes supplement actual networking rather than substitute for it.
Connection readiness is not full-system health/recovery. Queue overflow can change
eligible inputs; it is explicit transport loss, not an authoritative sensor miss.
The future owner still decides epoch/slot/deadline/conflict admission and snapshot
commit fencing. No timing experiment, determinism proof, exactly-once delivery,
real urban measurements or coordinator correctness is claimed.

Shutdown assumes cooperative loop scheduling and bounded Paho/OS network work.
Final thread reclamation may exceed the grace budget; arbitrary Python threads
cannot safely be force-killed. Closed-loop failure cannot promise timely owner
observation. Finite race tests do not establish all possible thread schedules.

**Hosted Phase 04 CI: NOT VERIFIED at this precommit checkpoint.** The unchanged
two-OS workflow will run the complete suite after the now-authorized publication; the accepted Phase 03
[run 52472227057](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52472227057)
is historical evidence, not this candidate's CI. All 14 phases, 88 original
criteria, six academic deliverables, RQs and later unresolved decisions remain
preserved. Complete authorized publication verification, finalize ACCEPTED only
after all mandatory gates succeed, then stop for explicit Phase 05 authorization.
