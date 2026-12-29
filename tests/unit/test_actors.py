"""Bounded bridge/lifecycle/validation tests; network behavior is tested separately."""

import asyncio
import threading
from dataclasses import FrozenInstanceError
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from smart_city.actors.bridge import ThreadBridge
from smart_city.actors.lifecycle import (
    CriticalDeliveryError,
    IngressPorts,
    send_critical,
    supervise,
)
from smart_city.actors.messages import (
    ConnectionEvent,
    DropCounts,
    RawEnvelope,
    Reason,
    Stop,
    ValidatedReading,
)
from smart_city.actors.subscriber import Subscriber
from smart_city.sensors.protocol import TOPICS, Reading

EPOCH = "0123456789abcdef0123456789abcdef"
PAYLOAD = Reading(EPOCH, 0, "traffic", 0, 12, "vehicles/slot").encode()


def raw(generation=1, **changes):
    return RawEnvelope(
        **{
            **dict(
                generation=generation,
                topic=TOPICS["traffic"],
                payload=PAYLOAD,
                retained=False,
                qos=1,
            ),
            **changes,
        }
    )


def on_thread(function):
    worker = threading.Thread(target=function)
    worker.start()
    worker.join(timeout=1)
    assert not worker.is_alive()


async def turns(count=10):
    for _ in range(count):
        await asyncio.sleep(0)


def test_bridge_partial_batches_continue_without_new_packets_and_only_one_wakeup():
    async def check():
        loop = asyncio.get_running_loop()
        owner = threading.get_ident()

        class LoopQueue(asyncio.Queue):
            def put_nowait(self, value):
                assert threading.get_ident() == owner
                super().put_nowait(value)

        data, control = LoopQueue(64), LoopQueue(8)
        bridge = ThreadBridge(data, control, asyncio.Event(), batch=16)
        with patch.object(
            loop, "call_soon_threadsafe", wraps=loop.call_soon_threadsafe
        ) as schedule:
            on_thread(lambda: [bridge.offer(raw(i)) for i in range(50)])
            async with asyncio.timeout(1):
                received = [await data.get() for _ in range(50)]
            await turns()
            assert schedule.call_count == 1
        assert [x.generation for x in received] == list(range(50))
        assert not bridge.failure.done() and not bridge._pending
        bridge.close()

    asyncio.run(check())


def test_bridge_repeated_empty_arrival_boundaries_have_no_stranded_message():
    async def check():
        data, control = asyncio.Queue(64), asyncio.Queue(8)
        bridge = ThreadBridge(data, control, asyncio.Event())
        async with asyncio.timeout(3):
            for i in range(100):
                await asyncio.to_thread(bridge.offer, raw(i))
                assert (await data.get()).generation == i
                await asyncio.sleep(0)
        assert not bridge.failure.done()
        bridge.close()

    asyncio.run(check())


def test_arrival_during_active_drain_is_continued_without_another_external_wakeup():
    async def check():
        class DuringDrain(asyncio.Queue):
            def put_nowait(self, value):
                super().put_nowait(value)
                if value.generation == 1:
                    # The pending flag is still true; a new arrival must not be stranded.
                    on_thread(lambda: bridge.offer(raw(2)))

        data = DuringDrain(64)
        bridge = ThreadBridge(data, asyncio.Queue(8), asyncio.Event(), batch=1)
        loop = asyncio.get_running_loop()
        with patch.object(loop, "call_soon_threadsafe", wraps=loop.call_soon_threadsafe) as wake:
            on_thread(lambda: bridge.offer(raw(1)))
            async with asyncio.timeout(1):
                assert [(await data.get()).generation for _ in range(2)] == [1, 2]
            await turns()
            assert wake.call_count == 1 and not bridge._pending
        bridge.close()

    asyncio.run(check())


def test_bridge_and_actor_mailbox_overflow_are_bounded_and_counted():
    async def check():
        data, control = asyncio.Queue(1), asyncio.Queue(8)
        bridge = ThreadBridge(data, control, asyncio.Event())
        on_thread(lambda: [bridge.offer(raw(i)) for i in range(100)])
        await turns()
        counts = {}
        while not control.empty():
            message = control.get_nowait()
            assert isinstance(message, DropCounts)
            for reason, count in message.counts:
                counts[reason] = counts.get(reason, 0) + count
        assert data.qsize() == 1
        assert counts == {Reason.BRIDGE_OVERFLOW: 36, Reason.MAILBOX_OVERFLOW: 63}
        assert not bridge.failure.done()
        bridge.close()

    asyncio.run(check())


@pytest.mark.parametrize("where", ["thread", "loop"])
def test_critical_overflow_uses_failure_signal_outside_the_saturated_mailbox(where):
    async def check():
        data, control = asyncio.Queue(64), asyncio.Queue(1)
        bridge = ThreadBridge(data, control, asyncio.Event())
        if where == "loop":
            control.put_nowait(Stop())
            on_thread(lambda: bridge.control_event(ConnectionEvent(1, Reason.CONNECTED)))
        else:
            on_thread(
                lambda: [
                    bridge.control_event(ConnectionEvent(i, Reason.CONNECTED)) for i in range(9)
                ]
            )
        async with asyncio.timeout(1):
            failure = await bridge.failure
        assert "Critical" in failure or "critical" in failure
        assert bridge.closed
        assert not bridge.offer(raw())

    asyncio.run(check())


def test_bridge_close_rejects_pending_and_future_callbacks():
    async def check():
        data, control = asyncio.Queue(64), asyncio.Queue(8)
        bridge = ThreadBridge(data, control, asyncio.Event())
        on_thread(lambda: bridge.offer(raw()))
        assert bridge.close() == 1
        assert not bridge.offer(raw())
        assert not bridge.control_event(ConnectionEvent(1, Reason.CONNECTED))
        await turns()
        assert data.empty() and control.empty()

    asyncio.run(check())


def test_closed_loop_scheduling_is_not_reported_as_delivery():
    async def check():
        bridge = ThreadBridge(asyncio.Queue(64), asyncio.Queue(8), asyncio.Event())
        with patch.object(bridge.loop, "call_soon_threadsafe", side_effect=RuntimeError("closed")):
            assert not bridge.offer(raw())
        assert bridge.closed
        bridge.close()

    asyncio.run(check())


def test_immutable_contracts_and_bounded_ports():
    reading = ValidatedReading(Reading(EPOCH, 0, "traffic", 0, 12, "vehicles/slot"), 1)
    with pytest.raises(FrozenInstanceError):
        reading.generation = 2

    async def check():
        ports = IngressPorts()
        assert (ports.readings.maxsize, ports.health.maxsize) == (256, 32)
        with pytest.raises(ValueError):
            IngressPorts(readings=asyncio.Queue())
        for capacities in [(0, 8), (64, 0)]:
            with pytest.raises(ValueError):
                ThreadBridge(
                    asyncio.Queue(capacities[0]), asyncio.Queue(capacities[1]), asyncio.Event()
                )

    asyncio.run(check())


def test_critical_delivery_timeout_and_shutdown_are_failures_not_drops():
    async def check():
        queue = asyncio.Queue(1)
        queue.put_nowait(Stop())
        with pytest.raises(CriticalDeliveryError):
            await send_critical(queue, Stop(), budget=0.01)
        assert queue.qsize() == 1
        queue.shutdown(immediate=True)
        with pytest.raises(CriticalDeliveryError):
            await send_critical(queue, Stop())

    asyncio.run(check())


def test_supervision_cancels_and_joins_siblings_on_child_failure():
    async def check():
        started, stopped = asyncio.Event(), asyncio.Event()

        class Idle:
            name = "future-role-test-stub"

            async def run(self):
                started.set()
                try:
                    await asyncio.Event().wait()
                finally:
                    stopped.set()

        class Fail:
            name = "failing-test-stub"

            async def run(self):
                await started.wait()
                raise CriticalDeliveryError("controlled failure")

        with pytest.raises(ExceptionGroup):
            async with supervise([Idle(), Fail()]):
                await asyncio.Event().wait()
        assert stopped.is_set()

    asyncio.run(check())


@pytest.mark.parametrize(
    "changes,ready,reason",
    [
        ({"generation": 0}, True, Reason.STALE_CALLBACK),
        ({}, False, Reason.NOT_READY),
        ({"topic": TOPICS["noise"]}, True, Reason.TOPIC_MISMATCH),
        ({"qos": 0}, True, Reason.INVALID_QOS),
        ({"payload": b"{}"}, True, Reason.INVALID_PAYLOAD),
        ({"retained": True}, True, Reason.INVALID_PAYLOAD),
    ],
)
def test_subscriber_rejection_never_routes_invalid_or_stale_data(changes, ready, reason):
    async def check():
        ports = IngressPorts()
        actor = Subscriber("traffic", ports)
        actor.generation = 1
        if ready:
            actor.ready.set()
        await actor._handle_data(raw(**changes))
        assert ports.readings.empty()
        assert (await ports.health.get()).reason == reason
        actor.bridge.close()

    asyncio.run(check())


def test_reading_backpressure_is_an_explicit_drop_not_unbounded_wait():
    async def check():
        ports = IngressPorts(readings=asyncio.Queue(1))
        actor = Subscriber("traffic", ports)
        actor.generation = 1
        actor.ready.set()
        await actor._handle_data(raw())
        await actor._handle_data(raw())
        assert ports.readings.qsize() == 1
        assert (await ports.health.get()).reason == Reason.OUTPUT_OVERFLOW
        actor.bridge.close()

    asyncio.run(check())


def test_normal_mailbox_drain_routes_queued_data_and_completes_join():
    async def check():
        actor = Subscriber("traffic", IngressPorts())
        actor.generation = 1
        actor.connected = True
        actor.ready.set()
        actor.data.put_nowait(raw())
        assert await actor._drain_mailboxes() == 0
        assert (await actor.ports.readings.get()).reading.sensor_id == "traffic"
        async with asyncio.timeout(0.1):
            await actor.data.join()
            await actor.control.join()
        with pytest.raises(asyncio.QueueShutDown):
            actor.data.put_nowait(raw())

    asyncio.run(check())


def test_repeated_stop_is_idempotent_including_while_mailboxes_are_sealed():
    async def check():
        actor = Subscriber("traffic", IngressPorts())
        await actor.request_stop()
        await actor.request_stop()
        assert actor.control.qsize() == 1
        assert isinstance(actor.control.get_nowait(), Stop)
        actor.control.task_done()
        actor.control.shutdown()
        assert not actor.stopped.is_set()  # Reproduce the cleanup-before-stopped interval.
        await actor.request_stop()
        actor.bridge.close()

    asyncio.run(check())


def test_suback_correlation_failure_and_old_client_callbacks():
    async def check():
        actor = Subscriber("traffic", IngressPorts())
        actor.generation = 2
        actor.connected = True
        actor._network_generation = 2
        actor._subscription = (2, 7)
        actor.client.on_subscribe(actor.client, None, 6, [SimpleNamespace(value=1)], None)
        actor.client.on_message(object(), None, SimpleNamespace())
        await turns()
        assert actor._subscription == (2, 7)
        actor.client.on_subscribe(actor.client, None, 7, [SimpleNamespace(value=0)], None)
        await turns()
        message = actor.control.get_nowait()
        if isinstance(message, DropCounts):
            message = actor.control.get_nowait()
        await actor._handle_control(message)
        assert not actor.ready.is_set() and actor.connected
        status = actor.ports.health.get_nowait()
        assert status.reason == Reason.SUBSCRIBE_FAILED
        await actor._handle_control(ConnectionEvent(1, Reason.SUBSCRIBED))
        assert not actor.ready.is_set()
        actor.bridge.close()

    asyncio.run(check())
