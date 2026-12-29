"""Owner-queue/control-order tests with a fake clock and a publication test consumer."""

import asyncio

import pytest

from smart_city.actors.lifecycle import IngressPorts, supervise
from smart_city.actors.messages import ValidatedReading
from smart_city.coordinator.actor import Coordinator
from smart_city.coordinator.messages import Event, Kind, Outcome, State
from smart_city.sensors.protocol import UNITS, Reading

EPOCH = "0123456789abcdef0123456789abcdef"


class Clock:
    value = -10

    def __call__(self):
        return self.value


async def setup(actor, clock):
    await actor.started.wait()
    assert (await actor.send(Event(Kind.INIT_OK, attempt=0))).id == "T01"
    clock.value = 0
    await actor.view()


async def put_inputs(ports):
    for sensor in UNITS:
        await ports.readings.put(
            ValidatedReading(Reading(EPOCH, 0, sensor, 0, 12, UNITS[sensor]), 1)
        )
    async with asyncio.timeout(1):
        await ports.readings.join()


async def publishing(actor, clock, ports):
    await put_inputs(ports)
    clock.value = 8
    async with asyncio.timeout(1):
        offer = await actor.offers.get()
        actor.offers.task_done()
    return offer


def test_owner_queues_reuse_ingress_and_commit_view_never_exposes_pending_candidate():
    async def check():
        ports, clock = IngressPorts(), Clock()
        actor = Coordinator(ports, clock=clock, delta=10, window=8, epoch=EPOCH)
        async with supervise([actor]):
            await setup(actor, clock)
            offer = await publishing(actor, clock, ports)
            assert (await actor.view()).snapshot is None
            assert (await actor.inspect()).results[0].candidate == offer.candidate
            # Other tasks cannot inspect or mutate owner storage directly.
            with pytest.raises(RuntimeError):
                actor._core.view()
            event = Event(Kind.PUB_OK, EPOCH, 0, offer.operation)
            assert (await actor.send(event)).id == "T15"
            assert (await actor.view()).snapshot.candidate == offer.candidate
            assert (await actor.send(event)).id == "T90"
            assert await actor.commit_status(offer.operation) == Outcome.SUCCEEDED
        assert actor.stopped.is_set()
        assert not [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

    asyncio.run(check())


@pytest.mark.parametrize("control", [Kind.READINESS, Kind.CANCEL])
def test_queued_readiness_or_cancellation_precedes_a_popped_commit(control):
    async def check():
        ports, clock = IngressPorts(), Clock()
        actor = Coordinator(ports, clock=clock, delta=10, window=8, epoch=EPOCH)
        async with supervise([actor]):
            await setup(actor, clock)
            offer = await publishing(actor, clock, ports)
            commit = asyncio.create_task(actor.send(Event(Kind.PUB_OK, EPOCH, 0, offer.operation)))
            change = asyncio.create_task(
                actor.send(Event(control, EPOCH, 0, offer.operation, value=False))
            )
            ack, changed = await asyncio.gather(commit, change)
            assert changed.id == ("T18" if control == Kind.READINESS else "T16")
            assert ack.id == "T90" and (await actor.view()).snapshot is None
            if control == Kind.READINESS:
                await actor.send(Event(Kind.READINESS, EPOCH, value=True))
                assert (await actor.send(Event(Kind.PUB_OK, EPOCH, 0, offer.operation))).id == "T15"
        assert not [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

    asyncio.run(check())


@pytest.mark.parametrize("failure", ["error", "expiry"])
def test_delayed_or_failed_fixed_policy_worker_is_correlated_and_reclaimed(failure):
    async def check():
        ports, clock = IngressPorts(), Clock()
        entered = asyncio.Event()
        stopped = asyncio.Event()
        calls = []

        async def gate(key):
            calls.append(key)
            entered.set()
            if failure == "error":
                raise RuntimeError("Injected evaluation failure")
            try:
                await asyncio.Event().wait()
            finally:
                stopped.set()

        actor = Coordinator(
            ports, clock=clock, delta=10, window=8, epoch=EPOCH, evaluation_gate=gate
        )
        async with supervise([actor]):
            await setup(actor, clock)
            await put_inputs(ports)
            clock.value = 8
            await actor.view()
            async with asyncio.timeout(1):
                await entered.wait()
            if failure == "expiry":
                clock.value = 10
            async with asyncio.timeout(1):
                while not (state := await actor.inspect()).results:
                    await asyncio.sleep(0)
            assert state.results[0].evaluation == "ERROR"
            assert len(calls) == 1 and actor.offers.empty()
            assert state.observation.state == State.DEGRADED
            if failure == "expiry":
                await asyncio.wait_for(stopped.wait(), 1)
        assert not [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

    asyncio.run(check())


def test_fake_clock_queued_reading_at_cutoff_cannot_be_backdated():
    async def check():
        ports, clock = IngressPorts(), Clock()
        actor = Coordinator(ports, clock=clock, delta=10, window=8, epoch=EPOCH)
        async with supervise([actor]):
            await setup(actor, clock)
            clock.value = 8
            await ports.readings.put(
                ValidatedReading(Reading(EPOCH, 0, "traffic", 0, 1, "vehicles/slot"), 1)
            )
            async with asyncio.timeout(1):
                await ports.readings.join()
            state = await actor.inspect()
            assert state.results[0].data_quality == "INCOMPLETE"
            assert state.observation.misses == (1, 1, 1)
            assert actor.offers.empty() and state.transitions[-1].id == "T90"
        assert not [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

    asyncio.run(check())


def test_external_evaluation_forgery_is_not_a_supported_control_interface():
    async def check():
        ports, clock = IngressPorts(), Clock()
        actor = Coordinator(ports, clock=clock, delta=10, window=8, epoch=EPOCH)
        async with supervise([actor]):
            await setup(actor, clock)
            with pytest.raises(ValueError):
                await actor.send(Event(Kind.EVAL_OK, EPOCH, 0))
            # A malformed object on the reading lane is not promoted to a control event.
            await ports.readings.put(Event(Kind.INIT_FAIL, attempt=0))
            async with asyncio.timeout(1):
                await ports.readings.join()
            assert (await actor.view()).state == State.COLLECTING

    asyncio.run(check())
