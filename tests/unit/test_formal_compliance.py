"""Focused inspection gaps: valid reachable contexts, not a model-checking framework."""

import asyncio
from dataclasses import replace

import pytest

from smart_city.actors.lifecycle import IngressPorts, supervise
from smart_city.actors.messages import HealthProbe
from smart_city.coordinator.actor import Coordinator, _Request
from smart_city.coordinator.messages import Event, Kind, State
from smart_city.sensors.protocol import UNITS, Reading

from .test_coordinator import evaluate, initialized, inputs, semantic
from .test_coordinator_actor import EPOCH, Clock, publishing, setup
from .test_rest_publisher import running
from .test_watchdog import observation, send
from .test_watchdog import setup as health_setup


@pytest.mark.parametrize("control", [Kind.READINESS, Kind.CANCEL])
def test_control_arriving_during_blocked_heartbeat_precedes_pending_commit(control):
    async def case():
        blocked = asyncio.Event()

        class HealthQueue(asyncio.Queue):
            async def put(self, value):
                if self.full():
                    blocked.set()
                await super().put(value)

        health = HealthQueue(maxsize=32)
        ports, clock = IngressPorts(health=health), Clock()
        actor = Coordinator(ports, clock=clock, delta=10, window=8, epoch=EPOCH)
        async with supervise([actor]):
            await setup(actor, clock)
            offer = await publishing(actor, clock, ports)
            for _ in range(32):
                health.put_nowait(None)
            loop = asyncio.get_running_loop()
            commit_reply, control_reply = loop.create_future(), loop.create_future()
            actor._controls.put_nowait(
                (0, next(actor._serial), _Request(HealthProbe(EPOCH, 1), None))
            )
            actor._controls.put_nowait(
                (
                    10,
                    next(actor._serial),
                    _Request(Event(Kind.PUB_OK, EPOCH, 0, offer.operation), commit_reply),
                )
            )
            async with asyncio.timeout(1):
                await blocked.wait()
                actor._controls.put_nowait(
                    (
                        0,
                        next(actor._serial),
                        _Request(
                            Event(control, EPOCH, 0, offer.operation, value=False), control_reply
                        ),
                    )
                )
                health.get_nowait()
                health.task_done()
                commit, change = await asyncio.gather(commit_reply, control_reply)
            assert change.id == ("T18" if control == Kind.READINESS else "T16")
            assert commit.id == "T90" and (await actor.view()).snapshot is None
            assert [t.id for t in (await actor.inspect()).transitions[-2:]] == [change.id, "T90"]
            while not health.empty():
                health.get_nowait()
                health.task_done()

    asyncio.run(case())


def test_equal_priority_control_order_remains_fifo_before_commit():
    async def case():
        ports, clock = IngressPorts(), Clock()
        actor = Coordinator(ports, clock=clock, delta=10, window=8, epoch=EPOCH)
        async with supervise([actor]):
            await setup(actor, clock)
            offer = await publishing(actor, clock, ports)
            replies = []
            for value in (False, True):
                reply = asyncio.get_running_loop().create_future()
                replies.append(reply)
                actor._controls.put_nowait(
                    (
                        0,
                        next(actor._serial),
                        _Request(Event(Kind.READINESS, EPOCH, value=value), reply),
                    )
                )
            commit = asyncio.create_task(actor.send(Event(Kind.PUB_OK, EPOCH, 0, offer.operation)))
            async with asyncio.timeout(1):
                assert [t.id for t in await asyncio.gather(*replies, commit)] == [
                    "T18",
                    "T18",
                    "T15",
                ]
            assert (await actor.view()).snapshot.slot == 0

    asyncio.run(case())


@pytest.mark.parametrize("state", list(State))
def test_disabled_event_families_preserve_each_reachable_state(state):
    if state == State.INITIALISING:
        clock = Clock()
        from smart_city.coordinator.core import CoordinatorCore

        core = CoordinatorCore(clock=clock, delta=10, window=8, epoch=EPOCH)
    else:
        clock, core = initialized()
        if state in (State.COMPUTING, State.PUBLISHING):
            inputs(core)
            clock.value = 8
            core.advance()
            if state == State.PUBLISHING:
                evaluate(core)
        elif state == State.DEGRADED:
            clock.value = 18
            core.advance()  # Two genuinely opened incomplete slots, not a private state write.
    assert core.view().state == state
    disabled = {
        State.INITIALISING: (
            Kind.READINESS,
            Kind.EVAL_OK,
            Kind.EVAL_FAIL,
            Kind.PUB_OK,
            Kind.PUB_FAIL,
            Kind.CANCEL,
        ),
        State.COLLECTING: (
            Kind.INIT_OK,
            Kind.INIT_FAIL,
            Kind.RETRY,
            Kind.EVAL_OK,
            Kind.EVAL_FAIL,
            Kind.PUB_OK,
            Kind.PUB_FAIL,
            Kind.CANCEL,
        ),
        State.COMPUTING: (
            Kind.INIT_OK,
            Kind.INIT_FAIL,
            Kind.RETRY,
            Kind.PUB_OK,
            Kind.PUB_FAIL,
            Kind.CANCEL,
        ),
        State.PUBLISHING: (Kind.INIT_OK, Kind.INIT_FAIL, Kind.RETRY, Kind.EVAL_OK, Kind.EVAL_FAIL),
        State.DEGRADED: (
            Kind.INIT_OK,
            Kind.INIT_FAIL,
            Kind.RETRY,
            Kind.EVAL_OK,
            Kind.EVAL_FAIL,
            Kind.PUB_OK,
            Kind.PUB_FAIL,
            Kind.CANCEL,
        ),
    }
    for kind in (*disabled[state], Kind.OPEN, Kind.CUTOFF, Kind.EXPIRE):
        before = semantic(core)
        assert (
            core.consider(Event(kind, EPOCH, core.view().slot, attempt=0, value=True)).id == "T90"
        )
        assert semantic(core) == before
    view = core.view()
    if not view.open:
        slot = view.slot if view.slot is not None else 0
        before = semantic(core)
        assert (
            core.consider(Reading(EPOCH, slot, "traffic", slot, 12, UNITS["traffic"])).id == "T90"
        )
        assert semantic(core) == before


@pytest.mark.parametrize(
    "case", ["nan_time", "infinite_peer", "duplicate_peer", "boolean_generation", "future_peer"]
)
def test_structurally_invalid_health_evidence_is_rejected_without_consumption(case):
    clock, core = health_setup()
    value = observation(core, clock.value, 1)
    if case == "nan_time":
        invalid = replace(value, observed_at=float("nan"))
    elif case == "duplicate_peer":
        invalid = replace(value, components=(value.components[1], *value.components[1:]))
    else:
        change = (
            {"observed_at": float("inf")}
            if case == "infinite_peer"
            else ({"generation": True} if case == "boolean_generation" else {"observed_at": 0.1})
        )
        invalid = replace(
            value, components=(replace(value.components[0], **change), *value.components[1:])
        )
    before = semantic(core)
    assert send(core, invalid).id == "T90" and semantic(core) == before
    assert send(core, value).id == "T18"  # Invalid evidence did not consume the sequence.


@pytest.mark.parametrize("origin,status", [("owner", 503), ("projection", 500)])
@pytest.mark.parametrize("error", [RuntimeError, TimeoutError])
def test_unavailable_owner_and_unexpected_projection_defect_are_distinct(
    monkeypatch, origin, status, error
):
    import smart_city.api.publisher as module

    async def case():
        async with running() as (_clock, _ports, owner, publisher):
            before = await owner.inspect()

            if origin == "owner":

                async def unavailable():
                    raise error("Controlled owner unavailability")

                monkeypatch.setattr(owner, "view", unavailable)
            else:

                def broken(*_args):
                    raise error("Controlled internal projection defect")

                monkeypatch.setattr(module, "project", broken)

            assert (await publisher.request("city")).status == status
            after = await owner.inspect()
            assert before.receipts == after.receipts and before.commits == after.commits

    asyncio.run(case())
