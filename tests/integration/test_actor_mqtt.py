"""Actual MQTT-to-actor-to-queue integration, including reconnect and fail-stop cleanup."""

import asyncio
import socket
import subprocess
import sys
import threading
import time
from contextlib import ExitStack
from uuid import uuid4

import pytest

from smart_city.actors.lifecycle import CriticalDeliveryError, IngressPorts
from smart_city.actors.messages import Diagnostic, RawEnvelope, Reason
from smart_city.actors.subscriber import mqtt_ingress
from smart_city.sensors.__main__ import run
from smart_city.sensors.mqtt import Publisher
from smart_city.sensors.protocol import TOPICS, UNITS, Reading
from smart_city.sensors.simulation import Scenario, Session


async def until(predicate, seconds=5):
    async with asyncio.timeout(seconds):
        while not predicate():
            await asyncio.sleep(0.01)


async def receive(ports, count):
    values = []
    async with asyncio.timeout(3):
        for _ in range(count):
            values.append(await ports.readings.get())
            ports.readings.task_done()
    return values


def drain(queue):
    values = []
    while not queue.empty():
        values.append(queue.get_nowait())
        queue.task_done()
    return values


def no_new_threads(before):
    assert not [t for t in threading.enumerate() if t not in before and t.is_alive()]


def test_simulators_deliver_to_three_independent_actor_mailboxes(broker):
    port, _process = broker
    before = set(threading.enumerate())
    with ExitStack() as stack:
        publishers = {s: stack.enter_context(Publisher(s, port)) for s in TOPICS}

        async def check():
            ports = IngressPorts()
            async with mqtt_ingress(ports, port=port) as actors:
                assert len({id(a.data) for a in actors}) == 3
                assert len({id(a.client) for a in actors}) == 3
                assert all(a.data.maxsize == 64 and a.control.maxsize == 8 for a in actors)
                events = await run(
                    Session(uuid4().hex, slots=3, delta=0.3, window=0.24), Scenario(), publishers
                )
                actual = await receive(ports, 9)
                expected = {e["reading"] for e in events if e["outcome"] == "PUBLISHED"}
                assert len(expected) == 9 and {v.reading for v in actual} == expected
                assert all(v.generation == 1 for v in actual)
            assert all(a.stopped.is_set() and not a.ready.is_set() for a in actors)
            assert all(a.client is None for a in actors)
            assert all(a.data.empty() and a.control.empty() for a in actors)
            assert not [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

        asyncio.run(check())
    no_new_threads(before)


def test_invalid_actual_packets_and_retained_replay_do_not_reach_owner_queue(broker):
    port, _process = broker
    before = set(threading.enumerate())
    reading = Reading(uuid4().hex, 0, "traffic", 0, 12, "vehicles/slot")
    with Publisher("traffic", port) as publisher:
        info = publisher.client.publish(TOPICS["traffic"], reading.encode(), qos=1, retain=True)
        info.wait_for_publish(timeout=2)
        assert info.is_published()

        async def check():
            ports = IngressPorts()
            async with mqtt_ingress(ports, port=port):
                wrong_identity = Reading(reading.epoch, 0, "noise", 0, 70, UNITS["noise"])
                for payload, qos in [
                    (b'{"value":NaN}', 1),
                    (wrong_identity.encode(), 1),
                    (reading.encode(), 0),
                    (b" " * 1025, 1),
                ]:
                    result = publisher.client.publish(TOPICS["traffic"], payload, qos=qos)
                    await asyncio.to_thread(result.wait_for_publish, 2)
                    assert result.is_published()
                counts = {Reason.INVALID_PAYLOAD: 0, Reason.INVALID_QOS: 0, Reason.OVERSIZE: 0}
                async with asyncio.timeout(3):
                    while (
                        counts[Reason.INVALID_PAYLOAD] < 3
                        or counts[Reason.INVALID_QOS] < 1
                        or counts[Reason.OVERSIZE] < 1
                    ):
                        message = await ports.health.get()
                        ports.health.task_done()
                        if isinstance(message, Diagnostic) and message.reason in counts:
                            counts[message.reason] += message.count
                assert ports.readings.empty()
                await asyncio.to_thread(publisher.publish, reading)
                assert (await receive(ports, 1))[0].reading == reading

        asyncio.run(check())
    no_new_threads(before)


def test_stopping_one_actor_preserves_other_independent_routes(broker):
    port, _process = broker
    before = set(threading.enumerate())
    with ExitStack() as stack:
        publishers = {s: stack.enter_context(Publisher(s, port)) for s in TOPICS}

        async def check():
            ports = IngressPorts()
            async with mqtt_ingress(ports, port=port) as actors:
                traffic = actors[0]
                await traffic.request_stop()
                async with asyncio.timeout(3):
                    await traffic.stopped.wait()
                assert not traffic.ready.is_set() and all(a.ready.is_set() for a in actors[1:])
                await run(
                    Session(uuid4().hex, slots=2, delta=0.3, window=0.24), Scenario(), publishers
                )
                actual = await receive(ports, 4)
                assert {m.reading.sensor_id for m in actual} == {"air_quality", "noise"}
                assert ports.readings.empty()
                assert any(
                    m.reason == Reason.STOPPED and m.component == "traffic"
                    for m in drain(ports.health)
                )

        asyncio.run(check())
    no_new_threads(before)


def test_reconnect_resubscribes_and_rejects_old_generation_callback(broker, tmp_path):
    port, process = broker
    executable = process.args[0]
    before = set(threading.enumerate())

    async def check():
        ports = IngressPorts()
        restart = None
        try:
            async with mqtt_ingress(ports, port=port) as actors:
                generations = [a.generation for a in actors]
                drain(ports.health)
                process.terminate()
                await asyncio.to_thread(process.wait, 3)
                await until(lambda: all(not a.ready.is_set() for a in actors))
                observations = drain(ports.health)
                assert any(m.reason == Reason.DISCONNECTED for m in observations)
                with (tmp_path / "restart.log").open("w") as log:
                    restart = subprocess.Popen(
                        [executable, "-c", str(tmp_path / "mosquitto.conf")],
                        stdout=log,
                        stderr=log,
                        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
                    )
                    await until(
                        lambda: all(
                            a.ready.is_set() and a.generation > old
                            for a, old in zip(actors, generations, strict=True)
                        ),
                        8,
                    )
                    await asyncio.to_thread(
                        actors[0].bridge.offer,
                        RawEnvelope(
                            generations[0],
                            TOPICS["traffic"],
                            Reading(uuid4().hex, 0, "traffic", 0, 12, "vehicles/slot").encode(),
                            False,
                            1,
                        ),
                    )
                    async with asyncio.timeout(2):
                        while True:
                            status = await ports.health.get()
                            ports.health.task_done()
                            if status.reason == Reason.STALE_CALLBACK:
                                break
                    assert ports.readings.empty()
                    publisher = Publisher("traffic", port)
                    await asyncio.to_thread(publisher.__enter__)
                    try:
                        reading = Reading(uuid4().hex, 1, "traffic", 1, 13, "vehicles/slot")
                        await asyncio.to_thread(publisher.publish, reading)
                        received = (await receive(ports, 1))[0]
                        assert received.reading == reading and received.generation > generations[0]
                    finally:
                        await asyncio.to_thread(publisher.close)
        finally:
            if restart is not None:
                if restart.poll() is None:
                    restart.terminate()
                try:
                    await asyncio.to_thread(restart.wait, 3)
                except subprocess.TimeoutExpired:
                    restart.kill()
                    await asyncio.to_thread(restart.wait, 2)

    asyncio.run(check())
    no_new_threads(before)


def test_unavailable_broker_fails_startup_and_joins_subscriber_threads():
    before = set(threading.enumerate())
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]

        async def check():
            started = time.monotonic()
            with pytest.raises(ExceptionGroup) as failure:
                async with mqtt_ingress(IngressPorts(), port=port, startup_timeout=0.35):
                    pytest.fail("Unavailable broker was incorrectly announced ready")
            assert failure.value.subgroup(TimeoutError) is not None
            assert time.monotonic() - started < 4
            assert not [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

        asyncio.run(check())
    no_new_threads(before)


def test_critical_status_delivery_failure_stops_all_real_subscribers(broker):
    port, _process = broker
    before = set(threading.enumerate())
    with Publisher("traffic", port) as publisher:

        async def check():
            ports = IngressPorts()
            actors = ()
            with pytest.raises(ExceptionGroup) as failure:
                async with mqtt_ingress(ports, port=port) as actors:
                    # Fill the reserved downstream observer queue deliberately.
                    while not ports.health.full():
                        ports.health.put_nowait(Diagnostic("test", 0, Reason.CONNECTING))
                    info = publisher.client.publish(TOPICS["traffic"], b"{}", qos=1)
                    await asyncio.to_thread(info.wait_for_publish, 2)
                    async with asyncio.timeout(5):
                        await asyncio.Event().wait()
            assert failure.value.subgroup(CriticalDeliveryError) is not None
            assert actors and all(a.stopped.is_set() and not a.ready.is_set() for a in actors)
            assert all(a.client is None for a in actors)
            assert ports.readings.empty()
            assert not [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

        asyncio.run(check())
    no_new_threads(before)


def test_cancelling_active_ingress_joins_all_subscribers_and_network_threads(broker):
    port, _process = broker
    before = set(threading.enumerate())

    async def check():
        started = asyncio.Event()
        captured = []

        async def service():
            async with mqtt_ingress(IngressPorts(), port=port) as actors:
                captured.extend(actors)
                started.set()
                await asyncio.Event().wait()

        task = asyncio.create_task(service())
        try:
            async with asyncio.timeout(5):
                await started.wait()
        finally:
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
        assert captured and all(a.stopped.is_set() and a.client is None for a in captured)
        assert all(not a.ready.is_set() for a in captured)
        assert not [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

    asyncio.run(check())
    no_new_threads(before)


def test_actual_reading_overload_is_bounded_and_exposes_drop_counts(broker):
    port, _process = broker
    before = set(threading.enumerate())
    with Publisher("traffic", port) as publisher:

        async def check():
            ports = IngressPorts(readings=asyncio.Queue(1))
            async with mqtt_ingress(ports, port=port) as actors:
                epoch = uuid4().hex
                for slot in range(3):
                    await asyncio.to_thread(
                        publisher.publish,
                        Reading(epoch, slot, "traffic", slot, 12, "vehicles/slot"),
                    )
                lost = 0
                async with asyncio.timeout(3):
                    while lost < 2:
                        message = await ports.health.get()
                        ports.health.task_done()
                        if (
                            isinstance(message, Diagnostic)
                            and message.reason == Reason.OUTPUT_OVERFLOW
                        ):
                            lost += message.count
                assert lost == 2 and ports.readings.qsize() == 1
                assert (await receive(ports, 1))[0].reading.slot_id == 0
                assert all(a.ready.is_set() for a in actors)

        asyncio.run(check())
    no_new_threads(before)
