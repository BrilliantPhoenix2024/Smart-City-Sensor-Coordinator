"""Selected actual Mosquitto/HTTP fault runs; internal faults are explicitly labelled."""

import asyncio
import json
import os
import subprocess
import sys
from contextlib import asynccontextmanager

from smart_city.api.runtime import Config
from smart_city.coordinator.messages import Event, Kind
from smart_city.sensors.mqtt import Publisher
from smart_city.sensors.protocol import TOPICS, UNITS, Reading

from .test_api import get, serving, until


@asynccontextmanager
async def publishers(port):
    clients = {s: Publisher(s, port=port) for s in UNITS}
    try:
        await asyncio.gather(*(asyncio.to_thread(c.__enter__) for c in clients.values()))
        yield clients
    finally:
        await asyncio.gather(*(asyncio.to_thread(c.close) for c in clients.values()))


async def release(runtime, slot):
    session = await asyncio.shield(runtime.session)
    await asyncio.sleep(
        max(0, session.origin + slot * session.delta + 0.1 - asyncio.get_running_loop().time())
    )
    return session


async def publish(clients, session, slot, *, omit=(), duplicate=False, conflict=False):
    for sensor in reversed(tuple(UNITS)):  # Deliberately noncanonical network arrival order.
        if sensor in omit:
            continue
        reading = Reading(session.epoch, slot, sensor, slot, 12, UNITS[sensor])
        await asyncio.to_thread(clients[sensor].publish, reading)
        if duplicate:
            await asyncio.to_thread(clients[sensor].publish, reading)
        if conflict and sensor == "noise":
            await asyncio.to_thread(
                clients[sensor].publish,
                Reading(session.epoch, slot, sensor, slot + 1, 13, UNITS[sensor]),
            )


async def checkpoint(runtime, port, slot):
    _, body, _ = await until(
        port,
        "/health",
        lambda r: (
            r[1]["last_resolved_slot"] == slot
            and r[1]["fsm_state"] not in ("COMPUTING", "PUBLISHING")
        ),
    )
    sensors = (await get(port, "/sensors"))[1]["sensors"]
    return {
        "slot": slot,
        "fsm": body["fsm_state"],
        "health": body["health"],
        "quality": body["last_result_data_quality"],
        "snapshot_slot": body["snapshot"]["slot"] if body["snapshot"] else None,
        "misses": [s["misses_through_sealed_slot"] for s in sensors],
    }


async def trace(runtime, name, rows):
    view = await runtime.owner.inspect()
    record = {
        "scenario": name,
        "checkpoints": rows,
        "transitions": [
            {"slot": t.slot, "id": t.id, "reason": t.reason}
            for t in view.transitions
            if t.id not in ("T04", "T05", "T18")
        ],
    }
    print("PHASE07_TRACE " + json.dumps(record, separators=(",", ":")))
    # Optional local capture for concise documentation, never a new evidence system.
    if directory := os.environ.get("SMART_CITY_TRACE_DIR"):
        from pathlib import Path

        path = Path(directory) / f"{name}.json"
        with path.open("x", encoding="utf-8", newline="\n") as output:
            json.dump(record, output, indent=2)
            output.write("\n")


def test_actual_silence_conflict_malformed_delay_and_recovery(broker):
    async def case():
        async with serving(Config(broker_port=broker[0], simulate_sensors=False, delta=1.5)) as (
            runtime,
            port,
        ):
            async with publishers(broker[0]) as clients:
                rows = []
                for slot in range(6):
                    session = await release(runtime, slot)
                    await publish(
                        clients,
                        session,
                        slot,
                        omit=("air_quality",) if slot in (1, 2, 3) else (),
                        duplicate=slot == 5,
                        conflict=slot == 4,
                    )
                    if slot == 2:

                        def malformed():
                            info = clients["air_quality"].client.publish(
                                TOPICS["air_quality"], b'{"value":NaN}', qos=1, retain=False
                            )
                            info.wait_for_publish(2)
                            assert info.is_published()

                        await asyncio.to_thread(malformed)
                    if slot == 3:
                        # Intentional delayed old-slot packet crosses cutoff; never repairs it.
                        await asyncio.sleep(
                            max(
                                0,
                                session.origin
                                + slot * session.delta
                                + 1
                                - asyncio.get_running_loop().time(),
                            )
                        )
                        await asyncio.to_thread(
                            clients["air_quality"].publish,
                            Reading(
                                session.epoch, slot, "air_quality", slot, 12, UNITS["air_quality"]
                            ),
                        )
                    if slot == 4:
                        await asyncio.to_thread(
                            clients["traffic"].publish,
                            Reading(
                                session.epoch, slot + 1, "traffic", slot + 1, 12, UNITS["traffic"]
                            ),
                        )
                    rows.append(await checkpoint(runtime, port, slot))
                assert [r["health"] for r in rows] == [
                    "OK",
                    "WARNING",
                    "DEGRADED",
                    "DEGRADED",
                    "DEGRADED",
                    "OK",
                ]
                assert [r["snapshot_slot"] for r in rows] == [0, 0, 0, 0, 0, 5]
                assert rows[3]["misses"] == [0, 3, 0]
                assert rows[4]["misses"] == [0, 0, 1]
                metrics = (await get(port, "/metrics"))[1]["metrics"]
                assert metrics["rejections_by_reason"]["INVALID_PAYLOAD"] >= 1
                assert metrics["normal_commits"] == 2
                await trace(runtime, "silence_conflict_recovery", rows)

    asyncio.run(case())


def test_actual_publication_failure_unsuccessful_recovery_and_stale_attempt(broker):
    async def case():
        entered, resume = asyncio.Event(), asyncio.Event()

        async def gate(offer):
            if offer.operation.slot == 1:
                raise ValueError("Controlled preparation failure")
            if offer.operation.slot == 2:
                entered.set()
                await resume.wait()
                raise ValueError("Controlled unsuccessful recovery")

        async with serving(
            Config(broker_port=broker[0], simulate_sensors=False, delta=1.5), publication_gate=gate
        ) as (runtime, port):
            async with publishers(broker[0]) as clients:
                rows = []
                old_key = None
                for slot in range(4):
                    session = await release(runtime, slot)
                    await publish(clients, session, slot)
                    if slot == 2:
                        await asyncio.wait_for(entered.wait(), 2)
                        assert (await get(port, "/health"))[0] == 503
                        assert (await get(port, "/city/status"))[1]["snapshot"]["slot"] == 0
                        assert (
                            await runtime.owner.send(Event(Kind.PUB_OK, session.epoch, 1, old_key))
                        ).id == "T90"
                        resume.set()
                    rows.append(await checkpoint(runtime, port, slot))
                    if slot == 1:
                        old_key = (await runtime.owner.inspect()).receipts[-1].operation
                assert [r["snapshot_slot"] for r in rows] == [0, 0, 0, 3]
                assert [r["health"] for r in rows] == ["OK", "DEGRADED", "DEGRADED", "OK"]
                metrics = (await get(port, "/metrics"))[1]["metrics"]
                assert metrics["publication_failures"] == 2 and metrics["normal_commits"] == 2
                await trace(runtime, "publication_recovery", rows)

    asyncio.run(case())


def test_actual_broker_disconnect_reconnect_keeps_epoch_and_historical_snapshot(broker, tmp_path):
    async def case():
        original = broker[1]
        replacement = None
        async with serving(Config(broker_port=broker[0], simulate_sensors=False, delta=1.5)) as (
            runtime,
            port,
        ):
            try:
                async with publishers(broker[0]) as clients:
                    session = await release(runtime, 0)
                    await publish(clients, session, 0)
                    rows = [await checkpoint(runtime, port, 0)]
                    original.terminate()  # Only the test fixture's owned temporary broker.
                    await asyncio.to_thread(original.wait, 3)
                    await until(port, "/health", lambda r: r[0] == 503 and not r[1]["ready"])
                    _, down, _ = await until(
                        port, "/health", lambda r: r[1]["fsm_state"] == "DEGRADED"
                    )
                    assert down["snapshot"]["slot"] == 0 and not down["snapshot_is_current"]
                    rows.append(
                        {
                            "fault": "BROKER_DOWN",
                            "slot": down["observed_slot"],
                            "health": down["health"],
                            "snapshot_slot": 0,
                        }
                    )
                    with (tmp_path / "restart.log").open("w") as log:
                        replacement = subprocess.Popen(
                            original.args,
                            stdout=log,
                            stderr=log,
                            creationflags=subprocess.CREATE_NO_WINDOW
                            if sys.platform == "win32"
                            else 0,
                        )
                        await until(port, "/health", lambda r: r[1]["ready"], budget=12)
                        async with asyncio.timeout(5):
                            while not all(c.connected.is_set() for c in clients.values()):
                                await asyncio.sleep(0.02)
                        view = await runtime.owner.view()
                        assert view.session.epoch == session.epoch and view.recovery_pending
                        assert all(s.generation >= 2 for s in runtime.subscribers)
                        slot = view.slot + 1
                        await release(runtime, slot)
                        await publish(clients, session, slot)
                        rows.append(await checkpoint(runtime, port, slot))
                        assert rows[-1]["health"] == "OK" and rows[-1]["snapshot_slot"] == slot
                        await trace(runtime, "broker_reconnect", rows)
            finally:
                if replacement is not None:
                    replacement.terminate()
                    try:
                        await asyncio.to_thread(replacement.wait, 3)
                    except subprocess.TimeoutExpired:
                        replacement.kill()
                        await asyncio.to_thread(replacement.wait, 2)

    asyncio.run(case())


def test_actual_heartbeat_loss_and_restoration_do_not_fake_freshness(broker):
    async def case():
        async with serving(Config(broker_port=broker[0], slots=12, delta=1.5)) as (runtime, port):
            await until(port, "/city/status", lambda r: r[0] == 200)
            probe = runtime.observer._probers["traffic"]

            async def no_reply(_message):
                pass  # Controlled heartbeat loss only; real MQTT readings still arrive.

            runtime.observer._probers["traffic"] = no_reply
            _, expired, _ = await until(port, "/health", lambda r: not r[1]["ready"])
            _, degraded, _ = await until(port, "/health", lambda r: r[1]["fsm_state"] == "DEGRADED")
            assert degraded["snapshot"] is not None and degraded["recovery_pending"]
            assert all(m == 0 for m in (await runtime.owner.view()).misses)
            runtime.observer._probers["traffic"] = probe
            await until(port, "/health", lambda r: r[1]["ready"])
            _, recovered, _ = await until(port, "/health", lambda r: r[0] == 200)
            assert recovered["snapshot"]["slot"] > expired["snapshot"]["slot"]
            await trace(
                runtime,
                "heartbeat_recovery",
                [
                    {"fault": "HEARTBEAT_EXPIRED", "health": degraded["health"]},
                    {"health": recovered["health"], "snapshot_slot": recovered["snapshot"]["slot"]},
                ],
            )

    asyncio.run(case())


def test_actual_integrated_simulators_continue_after_broker_restart(broker, tmp_path):
    async def case():
        replacement = None
        async with serving(Config(broker_port=broker[0], slots=20, delta=1.5)) as (runtime, port):
            try:
                _, first, _ = await until(port, "/city/status", lambda r: r[0] == 200)
                broker[1].terminate()
                await asyncio.to_thread(broker[1].wait, 3)
                await until(port, "/health", lambda r: r[1]["fsm_state"] == "DEGRADED")
                metrics = (await get(port, "/metrics"))[1]["metrics"]
                assert metrics["rejections_by_reason"]["PUBLISH_FAILED"] >= 1
                with (tmp_path / "simulator-restart.log").open("w") as log:
                    replacement = subprocess.Popen(
                        broker[1].args,
                        stdout=log,
                        stderr=log,
                        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
                    )
                    _, recovered, _ = await until(port, "/health", lambda r: r[0] == 200, budget=12)
                    assert recovered["epoch"] == first["epoch"]
                    assert recovered["snapshot"]["slot"] > first["snapshot"]["slot"]
                    assert not runtime.producers_done.is_set()
                    await trace(
                        runtime,
                        "simulator_broker_recovery",
                        [
                            {"snapshot_slot": first["snapshot"]["slot"]},
                            {
                                "publication_drops_at_least": metrics["rejections_by_reason"][
                                    "PUBLISH_FAILED"
                                ]
                            },
                            {
                                "health": recovered["health"],
                                "snapshot_slot": recovered["snapshot"]["slot"],
                            },
                        ],
                    )
            finally:
                if replacement:
                    replacement.terminate()
                    try:
                        await asyncio.to_thread(replacement.wait, 3)
                    except subprocess.TimeoutExpired:
                        replacement.kill()
                        await asyncio.to_thread(replacement.wait, 2)

    asyncio.run(case())
