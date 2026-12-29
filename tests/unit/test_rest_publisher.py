"""Bounded request/reply, cancellation and ownership tests; not network substitutes."""

import asyncio
import json
from contextlib import asynccontextmanager

import pytest

from smart_city.actors.lifecycle import CriticalDeliveryError, IngressPorts, supervise
from smart_city.actors.messages import Diagnostic, PublisherStatus, Reason, ValidatedReading
from smart_city.api.publisher import RestPublisher
from smart_city.api.runtime import Config, LifecycleObserver
from smart_city.coordinator.actor import Coordinator
from smart_city.coordinator.messages import Event, Kind, Outcome
from smart_city.sensors.protocol import UNITS, Reading

EPOCH = "0123456789abcdef0123456789abcdef"


class Clock:
    value = -10

    def __call__(self):
        return self.value


@asynccontextmanager
async def running(gate=None):
    clock, ports = Clock(), IngressPorts()
    owner = Coordinator(ports, clock=clock, delta=10, window=8, epoch=EPOCH)
    publisher = RestPublisher(owner, ports.health, publication_gate=gate, clock=clock)
    async with supervise([owner]):
        await owner.started.wait()
        await owner.send(Event(Kind.INIT_OK, attempt=0))
        clock.value = 0
        await owner.view()
        task = asyncio.create_task(publisher.run())
        await publisher.started.wait()
        try:
            yield clock, ports, owner, publisher
        finally:
            task.cancel()
            result = (await asyncio.gather(task, return_exceptions=True))[0]
            if isinstance(result, Exception):
                raise result


async def inputs(ports):
    for sensor in UNITS:
        await ports.readings.put(
            ValidatedReading(Reading(EPOCH, 0, sensor, 0, 12, UNITS[sensor]), 1)
        )
    async with asyncio.timeout(1):
        await ports.readings.join()


async def wait_for(owner, predicate):
    async with asyncio.timeout(1):
        while True:
            view = await owner.inspect()
            if predicate(view):
                return view
            await asyncio.sleep(0)


def test_read_cancellation_and_saturation_do_not_cancel_normal_commit():
    async def case():
        entered, release = asyncio.Event(), asyncio.Event()

        async def gate(_offer):
            entered.set()
            await release.wait()

        async with running(gate) as (clock, ports, owner, publisher):
            await inputs(ports)
            clock.value = 8
            await owner.view()
            await asyncio.wait_for(entered.wait(), 1)
            assert json.loads((await publisher.request("city")).content)["snapshot"] is None
            original = owner.view
            blocked = asyncio.Event()

            async def waiting():
                await blocked.wait()
                return await original()

            owner.view = waiting
            tasks = [asyncio.create_task(publisher.request("city")) for _ in range(32)]
            await asyncio.sleep(0.01)
            assert (await publisher.request("city")).status == 503
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            release.set()  # Publication dispatch remains independent of all blocked reads.
            view = await wait_for(owner, lambda s: s.commits == 1)
            assert view.observation.snapshot.slot == 0
            blocked.set()
            owner.view = original
            await asyncio.gather(*publisher._workers)
            assert (await publisher.request("city")).status == 200
            assert (await owner.inspect()).commits == 1

    asyncio.run(case())


@pytest.mark.parametrize("action", ["cancel", "expire", "failure", "shutdown"])
def test_precommit_attempt_fencing(action):
    async def case():
        entered, release = asyncio.Event(), asyncio.Event()

        async def gate(_offer):
            entered.set()
            await release.wait()
            if action == "failure":
                raise ValueError("Controlled preparation failure")

        async with running(gate) as (clock, ports, owner, publisher):
            await inputs(ports)
            clock.value = 8
            await owner.view()
            await asyncio.wait_for(entered.wait(), 1)
            key = (await owner.inspect()).publication
            if action == "cancel":
                assert (await owner.send(Event(Kind.CANCEL, EPOCH, 0, key))).id == "T16"
            elif action == "expire":
                clock.value = 10
                await owner.view()
            elif action == "shutdown":
                publisher._publication.cancel()
                await asyncio.gather(publisher._publication, return_exceptions=True)
            release.set()
            expected = Outcome.UNCONFIRMED if action == "expire" else Outcome.FAILED
            await wait_for(owner, lambda s: s.receipts[0].outcome == expected)
            await asyncio.sleep(0.01)
            assert (await owner.view()).snapshot is None
            assert (await owner.inspect()).commits == 0

    asyncio.run(case())


def test_lost_commit_reply_never_forges_failure_or_second_commit():
    async def case():
        async with running() as (clock, ports, owner, publisher):
            original = owner.send

            async def lost(event):
                result = await original(event)
                if event.kind == Kind.PUB_OK:
                    raise TimeoutError("Controlled loss after owner commit")
                return result

            owner.send = lost
            await inputs(ports)
            clock.value = 8
            await owner.view()
            view = await wait_for(owner, lambda s: s.commits == 1)
            key = view.receipts[0].operation
            await asyncio.sleep(0.01)
            assert await owner.commit_status(key) == Outcome.SUCCEEDED
            assert (await publisher.request("city")).status == 200
            assert (await owner.inspect()).commits == 1
            assert not any(t.id == "T16" for t in (await owner.inspect()).transitions)

    asyncio.run(case())


def test_owner_query_saturation_rejects_read_interest_without_failing_owner():
    async def case():
        ports = IngressPorts()
        owner = Coordinator(ports)
        for _ in range(owner._queries.maxsize):
            owner._queries.put_nowait(None)
        with pytest.raises(TimeoutError):
            await owner.view()
        assert not owner._failure.done()
        while not owner._queries.empty():
            owner._queries.get_nowait()
            owner._queries.task_done()

    asyncio.run(case())


def test_critical_publisher_status_failure_closes_admission():
    async def case():
        ports = IngressPorts()
        for _ in range(ports.health.maxsize):
            ports.health.put_nowait(PublisherStatus(True, "TEST_FULL"))
        owner = Coordinator(ports)
        publisher = RestPublisher(owner, ports.health)
        with pytest.raises(CriticalDeliveryError):
            await publisher.run()
        assert publisher.stopped.is_set()
        response = await publisher.request("city")
        body = json.loads(response.content)
        assert response.status == 503
        assert body["owner_revision"] is None and body["fsm_state"] is None
        assert body["ready"] is None and body["snapshot"] is None

    asyncio.run(case())


def test_projection_defect_is_500_and_never_a_publication_failure():
    async def case():
        async with running() as (_clock, _ports, owner, publisher):
            before = await owner.inspect()
            assert (await publisher.request("unsupported-internal-kind")).status == 500
            after = await owner.inspect()
            assert before.receipts == after.receipts
            assert before.commits == after.commits == 0
            assert after.observation.metrics.publication_failures == 0

    asyncio.run(case())


def test_owner_transport_metrics_are_coherent_and_do_not_change_misses():
    async def case():
        async with running() as (_clock, _ports, owner, publisher):
            before = await owner.view()
            await owner.record_diagnostic(Diagnostic("traffic", 1, Reason.BRIDGE_OVERFLOW, 3))
            response = json.loads((await publisher.request("metrics")).content)
            assert response["owner_revision"] == before.revision + 1
            assert response["metrics"]["bridge_overflows_by_sensor"]["traffic"] == 3
            assert response["metrics"]["rejections_by_reason"]["BRIDGE_OVERFLOW"] == 3
            assert (await owner.view()).misses == before.misses == (0, 0, 0)

    asyncio.run(case())


def test_lifecycle_rejects_stale_subscriber_evidence_and_does_not_retry_failed_init():
    from smart_city.actors.messages import SubscriberStatus

    async def case():
        ports = IngressPorts()
        owner = Coordinator(ports, readiness_sources={"lifecycle": 1})
        session = asyncio.get_running_loop().create_future()
        observer = LifecycleObserver(owner, ports.health, session, startup_timeout=0.1)
        async with supervise([owner, observer]):
            await owner.started.wait()
            await ports.health.put(PublisherStatus(True, "STARTED"))
            for sensor in UNITS:
                await ports.health.put(
                    SubscriberStatus(sensor, 2, False, False, True, Reason.DISCONNECTED)
                )
                await ports.health.put(
                    SubscriberStatus(sensor, 1, True, True, True, Reason.SUBSCRIBED)
                )
            await asyncio.sleep(0.15)
            view = await owner.view()
            assert view.state == "INITIALISING" and not view.init_pending
            for sensor in UNITS:
                await ports.health.put(
                    SubscriberStatus(sensor, 3, True, True, True, Reason.SUBSCRIBED)
                )
            await ports.health.join()
            assert not session.done() and (await owner.view()).state == "INITIALISING"

    asyncio.run(case())


@pytest.mark.parametrize("change", [{"broker_port": 0}, {"window": 1}, {"slots": 0}])
def test_runtime_configuration_rejects_invalid_values(change):
    with pytest.raises(ValueError):
        Config(**change)
