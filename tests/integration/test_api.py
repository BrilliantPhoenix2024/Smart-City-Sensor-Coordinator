"""Real loopback Mosquitto -> simulators -> subscriber actors -> SR -> Uvicorn HTTP."""

import asyncio
import http.client
import json
import socket
import threading
from contextlib import asynccontextmanager

import pytest
import uvicorn

from smart_city.api.app import create_app
from smart_city.api.runtime import Config
from smart_city.sensors.simulation import GENERATORS, Scenario


async def get(port, path, *, method="GET", body=None):
    def exchange():
        client = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
        try:
            client.request(method, path, body=body)
            response = client.getresponse()
            return response.status, json.loads(response.read()), dict(response.getheaders())
        finally:
            client.close()

    return await asyncio.to_thread(exchange)


async def until(port, path, predicate, *, budget=8):
    async with asyncio.timeout(budget):
        while True:
            response = await get(port, path)
            if predicate(response):
                return response
            await asyncio.sleep(0.02)


@asynccontextmanager
async def serving(config, **kwargs):
    app = create_app(config, **kwargs)
    before = {t.ident for t in threading.enumerate() if t.name.startswith("paho-mqtt-client-")}
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        server = uvicorn.Server(
            uvicorn.Config(
                app,
                host="127.0.0.1",
                port=port,
                log_level="critical",
                access_log=False,
                loop="asyncio",
                http="h11",
                ws="none",
                lifespan="on",
                proxy_headers=False,
                timeout_graceful_shutdown=2,
            )
        )
        task = asyncio.create_task(server.serve(sockets=[listener]))
        try:
            async with asyncio.timeout(5):
                while not server.started:
                    if task.done():
                        await task
                        pytest.fail("Actual HTTP server failed startup")
                    await asyncio.sleep(0.01)
            yield app.state.runtime, port
        finally:
            server.should_exit = True
            async with asyncio.timeout(8):
                await task
            assert app.state.runtime.owner.stopped.is_set()
            assert app.state.runtime.publisher.stopped.is_set()
            assert all(s.stopped.is_set() for s in app.state.runtime.subscribers)
    with socket.socket() as probe:
        assert probe.connect_ex(("127.0.0.1", port)) != 0
    assert not [
        t
        for t in threading.enumerate()
        if t.name.startswith("paho-mqtt-client-") and t.ident not in before
    ]


def test_real_normal_snapshots_contract_and_metrics(broker):
    async def case():
        async with serving(Config(broker_port=broker[0], slots=3)) as (runtime, port):
            status, body, headers = await get(port, "/city/status")
            assert status == 503 and body["snapshot"] is None
            assert headers["cache-control"] == "no-store"
            _, body, _ = await until(port, "/city/status", lambda r: r[0] == 200)
            assert body["snapshot"]["slot"] == 0
            expected = {s: next(GENERATORS[s](42 + i)) for i, s in enumerate(GENERATORS)}
            assert {x["sensor_id"]: x["value"] for x in body["snapshot"]["readings"]} == expected
            assert body["snapshot"]["policy_id"] == "demo-threshold-v1"
            assert body["snapshot"]["city_condition"] == (
                "ALERT"
                if expected["traffic"] >= 20
                or expected["air_quality"] >= 35
                or expected["noise"] >= 70
                else "NORMAL"
            )
            for path in ("/health", "/sensors", "/sensors/traffic", "/metrics"):
                code, payload, _ = await get(port, path)
                assert code == 200 and payload["owner_revision"] >= body["owner_revision"]
            metrics = (await get(port, "/metrics"))[1]["metrics"]
            assert metrics["results_resolved"] >= metrics["normal_commits"] >= 1
            assert metrics["slots_opened"] >= metrics["results_resolved"]
            assert metrics["last_round_latency_ms"] is None
            assert metrics["uptime_seconds"] > 0
            await until(port, "/city/status", lambda r: r[1]["snapshot"]["slot"] == 1)
            inspection = await runtime.owner.inspect()
            assert inspection.commits == 2
            assert len({r.slot for r in inspection.receipts if r.outcome == "SUCCEEDED"}) == 2

    asyncio.run(case())


@pytest.mark.parametrize("missing_slot", [0, 1])
def test_real_incomplete_and_historical_snapshots(broker, missing_slot):
    async def case():
        scenario = Scenario(frozenset({("air_quality", missing_slot)}))
        async with serving(
            Config(broker_port=broker[0], slots=3, scenario=scenario, delta=1.5)
        ) as (_, port):
            code, body, _ = await until(
                port,
                "/city/status",
                lambda r: (
                    r[1]["last_resolved_slot"] == missing_slot
                    and r[1]["current_data_quality"] == "INCOMPLETE"
                ),
            )
            assert code == (503 if missing_slot == 0 else 200)
            assert body["snapshot"] is None if missing_slot == 0 else body["snapshot"]["slot"] == 0
            assert not body["snapshot_is_current"]
            sensor = (await get(port, "/sensors/air_quality"))[1]["sensor"]
            assert sensor["freshness"] == ("UNKNOWN" if missing_slot == 0 else "STALE")
            assert sensor["reason"] == "MISSING" and sensor["misses_through_sealed_slot"] == 1
            assert (
                sensor["last_valid_value"] is None
                if missing_slot == 0
                else sensor["age_slots"] == 1
            )
            assert (await get(port, "/health"))[0] == 200  # First-miss WARNING, not recovery.
            _, pending, _ = await until(
                port,
                "/sensors",
                lambda r: (
                    r[1]["observed_slot"] == missing_slot + 1
                    and r[1]["current_data_quality"] == "PENDING"
                ),
            )
            assert all(s["freshness"] == "PENDING" for s in pending["sensors"])
            await until(
                port,
                "/city/status",
                lambda r: r[0] == 200 and r[1]["snapshot"]["slot"] == missing_slot + 1,
            )

    asyncio.run(case())


def test_real_pending_candidate_and_recovery_only_after_commit(broker):
    async def case():
        entered, release = asyncio.Event(), asyncio.Event()

        async def gate(offer):
            if offer.operation.slot == 2:
                entered.set()
                await release.wait()

        scenario = Scenario(frozenset({("air_quality", 0), ("air_quality", 1)}))
        async with serving(
            Config(broker_port=broker[0], slots=4, scenario=scenario, delta=1.5),
            publication_gate=gate,
        ) as (_, port):
            async with asyncio.timeout(6):
                await entered.wait()
            code, body, _ = await get(port, "/city/status")
            assert code == 503 and body["snapshot"] is None and body["fsm_state"] == "PUBLISHING"
            assert body["recovery_pending"] and body["health"] == "RECOVERING"
            assert "candidate" not in body and "city_condition" not in body
            assert (await get(port, "/health"))[0] == 503
            release.set()
            _, body, _ = await until(port, "/health", lambda r: r[0] == 200)
            assert body["snapshot"]["slot"] == 2 and not body["recovery_pending"]

    asyncio.run(case())


def test_real_precommit_publication_failure(broker):
    async def fail(_offer):
        raise ValueError("Controlled preparation failure")

    async def case():
        async with serving(Config(broker_port=broker[0], slots=2), publication_gate=fail) as (
            _,
            port,
        ):
            _, body, _ = await until(port, "/health", lambda r: r[1]["fsm_state"] == "DEGRADED")
            assert body["snapshot"] is None and "PUBLICATION_FAILED" in body["reasons"]
            assert (await get(port, "/city/status"))[0] == 503
            metrics = (await get(port, "/metrics"))[1]["metrics"]
            assert metrics["publication_failures"] == 1 and metrics["normal_commits"] == 0

    asyncio.run(case())


def test_real_http_errors_deadline_and_disconnect_preserve_commit(broker):
    async def case():
        async with serving(Config(broker_port=broker[0], slots=1)) as (runtime, port):
            await until(port, "/city/status", lambda r: r[0] == 200)
            for path, code in (
                ("/sensors/unknown", 404),
                ("/city/status?epoch=x", 422),
                ("/unknown", 404),
            ):
                status, _, headers = await get(port, path)
                assert status == code and headers["cache-control"] == "no-store"
            assert (await get(port, "/city/status", body="{}"))[0] == 422
            assert (await get(port, "/city/status", method="POST"))[0] == 405
            original = runtime.owner.view

            async def blocked():
                await asyncio.sleep(5)

            runtime.owner.view = blocked
            before = asyncio.get_running_loop().time()
            assert (await get(port, "/city/status"))[0] == 503
            assert asyncio.get_running_loop().time() - before < 1
            runtime.owner.view = original
            # A real client abandons a read after an already confirmed T15.
            reader, writer = await asyncio.open_connection("127.0.0.1", port)
            writer.write(b"GET /city/status HTTP/1.1\r\nHost: localhost\r\n\r\n")
            await writer.drain()
            writer.close()
            await writer.wait_closed()
            del reader
            _, body, _ = await get(port, "/city/status")
            assert body["snapshot"]["slot"] == 0
            assert (await runtime.owner.inspect()).commits == 1
            request = runtime.publisher.request

            async def broken(*_args):
                raise ValueError("Controlled response defect")

            runtime.publisher.request = broken
            assert (await get(port, "/city/status"))[0] == 500
            runtime.publisher.request = request

    asyncio.run(case())


def test_real_startup_failure_has_no_automatic_retry():
    async def case():
        with socket.socket() as unused:
            unused.bind(("127.0.0.1", 0))
            # Bound without listen: guaranteed private unavailable port while held.
            async with serving(Config(broker_port=unused.getsockname()[1], slots=1)) as (
                runtime,
                port,
            ):
                code, body, _ = await until(
                    port, "/health", lambda r: "STARTUP_FAILED" in r[1]["reasons"]
                )
                assert code == 503 and body["fsm_state"] == "INITIALISING"
                assert body["snapshot"] is None and body["epoch"] is None
                assert not runtime.session.done()

    asyncio.run(case())
