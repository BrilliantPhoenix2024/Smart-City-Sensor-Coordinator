"""Deterministic evidence expiry/provenance and readiness refinement of T18."""

import asyncio
import threading
from dataclasses import replace

import pytest

from smart_city.actors.messages import (
    ComponentHealth,
    HealthObservation,
    Heartbeat,
    Reason,
    SubscriberStatus,
)
from smart_city.api.runtime import LifecycleObserver, _blocking
from smart_city.coordinator.core import CoordinatorCore
from smart_city.coordinator.messages import Event, Kind
from smart_city.coordinator.policy import SENSORS, demo_policy
from smart_city.sensors.protocol import UNITS, Reading
from smart_city.sensors.simulation import GENERATORS, Scenario, Session, simulate

EPOCH = "0123456789abcdef0123456789abcdef"
COMPONENTS = (*SENSORS, "rest-publisher", "sr-coordinator")


class Clock:
    value = 0
    samples = ()

    def __call__(self):
        if self.samples:
            value, *rest = self.samples
            self.samples = tuple(rest)
            return value
        return self.value


def setup():
    clock = Clock()
    core = CoordinatorCore(
        clock=clock, epoch=EPOCH, health_required=True, readiness_sources={"lifecycle": 1}
    )
    assert core.consider(Event(Kind.INIT_OK, attempt=0)).id == "T01"
    return clock, core


def observation(core, now, seq, *, healthy=True):
    return HealthObservation(
        seq,
        now,
        tuple(ComponentHealth(s, 1, now, healthy) for s in COMPONENTS),
        core.view().revision,
    )


def send(core, value, **changes):
    return core.consider(
        replace(Event(Kind.READINESS, EPOCH, value=value, source="lifecycle"), **changes)
    )


@pytest.mark.parametrize(
    "change",
    [
        {"epoch": "f" * 32},
        {"source": "foreign"},
        {"generation": 2},
    ],
)
def test_current_session_source_generation_required(change):
    clock, core = setup()
    before = core.view()
    assert send(core, observation(core, clock.value, 1), **change).id == "T90"
    assert core.view().ready == before.ready


@pytest.mark.parametrize(
    "change",
    [
        {"sequence": 0},
        {"observed_at": -1},
        {"observed_at": 0.1},
        {"owner_revision": 100000},
        {"components": ()},
        {"sequence": True},
    ],
)
def test_invalid_or_expired_health_observations_cannot_restore(change):
    clock, core = setup()
    value = observation(core, clock.value, 1)
    assert send(core, replace(value, **change)).id == "T90"


def test_heartbeat_timeout_boundary_and_watchdog_silence_are_owner_observed():
    clock, core = setup()
    assert send(core, observation(core, 0, 1)).id == "T18"
    clock.value = 0.999999
    assert core.view().ready
    clock.value = 1
    before_misses = core.view().misses
    assert not core.view().ready
    assert core.inspect().transitions[-1].id == "T18"
    assert core.view().state == "COLLECTING" and core.view().misses == before_misses == (0, 0, 0)
    assert send(core, observation(core, 1, 2)).id == "T18"
    assert core.view().ready
    assert send(core, observation(core, 1, 2)).id == "T90"  # Replayed sequence.


@pytest.mark.parametrize("component", [[], 42])
def test_malformed_component_identity_is_rejected_without_owner_failure(component):
    clock, core = setup()
    value = observation(core, clock.value, 1)
    malformed = replace(value.components[0], component=component)
    before = core.view()
    assert send(core, replace(value, components=(malformed, *value.components[1:]))).id == "T90"
    after = core.view()
    assert after.ready == before.ready and after.misses == before.misses
    assert send(core, value).id == "T18"  # Rejection did not consume valid evidence.


def test_component_expiry_generation_and_boolean_bypass():
    clock, core = setup()
    clock.value = 1
    core.advance()
    value = observation(core, 1, 1)
    expired = replace(value.components[0], observed_at=0)
    assert send(core, replace(value, components=(expired, *value.components[1:]))).id == "T18"
    assert not core.view().ready
    assert send(core, True).id == "T90"  # Production cannot bypass the evidence contract.
    newer = replace(value.components[0], generation=2)
    assert (
        send(core, replace(value, sequence=2, components=(newer, *value.components[1:]))).id
        == "T18"
    )
    assert core.view().ready
    assert send(core, replace(value, sequence=3)).id == "T90"


def test_outdated_health_times_cannot_restore_even_with_a_new_sequence():
    clock, core = setup()
    clock.value = 0.5
    assert send(core, observation(core, 0.5, 1, healthy=False)).id == "T18"
    assert not core.view().ready
    assert send(core, observation(core, 0.4, 2)).id == "T90"
    older_components = observation(core, 0.4, 2).components
    assert send(core, replace(observation(core, 0.5, 2), components=older_components)).id == "T90"
    assert not core.view().ready
    clock.value = 0.6
    assert send(core, observation(core, 0.6, 2)).id == "T18"
    assert core.view().ready


def pending(clock, core, *, stamp=None):
    clock.value = 1
    core.advance()
    value = observation(core, 1, 1)
    if stamp is not None:
        value = replace(
            value, components=tuple(replace(c, observed_at=stamp) for c in value.components)
        )
    send(core, value)
    for sensor in SENSORS:
        core.consider(Reading(EPOCH, 0, sensor, 0, 12, UNITS[sensor]))
    clock.value = 1.8
    core.advance()
    key, readings = core.evaluation_request()
    core.consider(
        Event(Kind.EVAL_OK, EPOCH, 0, key, value=demo_policy(readings), source="evaluation")
    )
    return core.publication_offer().operation


def test_old_pre_failure_evidence_cannot_restore_and_recovery_requires_t15():
    clock, core = setup()
    key = pending(clock, core)
    old = observation(core, 1.8, 2)
    clock.value = 1.81
    assert core.consider(Event(Kind.PUB_FAIL, EPOCH, 0, key)).id == "T16"
    assert send(core, replace(old, observed_at=1.81)).id == "T18"
    assert not core.view().ready
    assert send(core, observation(core, 1.81, 3)).id == "T18"
    assert core.view().ready and core.view().recovery_pending
    assert core.consider(Event(Kind.PUB_OK, EPOCH, 0, key)).id == "T90"
    assert core.view().snapshot is None
    clock.value = 2
    core.advance()
    send(core, observation(core, 2, 4))
    for sensor in SENSORS:
        core.consider(Reading(EPOCH, 1, sensor, 1, 12, UNITS[sensor]))
    clock.value = 2.8
    core.advance()
    evaluation, readings = core.evaluation_request()
    core.consider(
        Event(Kind.EVAL_OK, EPOCH, 1, evaluation, value=demo_policy(readings), source="evaluation")
    )
    assert core.view().health == "RECOVERING"
    assert (
        core.consider(Event(Kind.PUB_OK, EPOCH, 1, core.publication_offer().operation)).id == "T15"
    )
    assert core.view().health == "OK" and not core.view().recovery_pending


def test_health_expiry_at_final_commit_sample_is_fenced():
    clock, core = setup()
    key = pending(clock, core, stamp=0.95)
    # A peer's evidence expires inside this slot before E=2, despite a live watchdog.
    clock.value = 1.96
    clock.samples = (1.94, 1.96)
    assert core.consider(Event(Kind.PUB_OK, EPOCH, 0, key)).id == "T90"
    assert core.view().snapshot is None and not core.view().ready


@pytest.mark.parametrize(
    "change",
    [
        {"epoch": "f" * 32},
        {"sequence": 9},
        {"generation": 1},
        {"observed_at": 0},
        {"observed_at": 3},
        {"healthy": 1},
    ],
)
def test_watchdog_rejects_stale_or_uncorrelated_heartbeat(change):
    async def case():
        observer = LifecycleObserver(
            None, asyncio.Queue(32), None, probers={"traffic": None}, clock=lambda: 2
        )
        observer._epoch = EPOCH
        observer._pending["traffic"] = (10, 1.5)
        statuses = {"traffic": SubscriberStatus("traffic", 2, True, True, True, Reason.SUBSCRIBED)}
        value = Heartbeat(EPOCH, "traffic", 2, 10, 1.9, True)
        assert not observer._accept_heartbeat(replace(value, **change), 2, statuses)
        assert observer.rejected_heartbeats == 1 and not observer._heartbeats
        assert observer._accept_heartbeat(value, 2, statuses)
        assert not observer._accept_heartbeat(value, 2, statuses)  # Consumed probe.

    asyncio.run(case())


def test_watchdog_component_expiry_is_exact_and_polling_is_bounded():
    async def case():
        sent = []

        async def probe(value):
            sent.append(value)

        observer = LifecycleObserver(
            None, asyncio.Queue(32), None, probers={"traffic": probe}, clock=lambda: 2
        )
        observer._epoch = EPOCH
        statuses = {"traffic": SubscriberStatus("traffic", 1, True, True, True, Reason.SUBSCRIBED)}
        await observer._poll(0)
        await observer._poll(0.25)
        await observer._poll(0.5)
        assert len(sent) == 1  # At most one outstanding probe, even for an unresponsive actor.
        await observer._poll(1)
        assert len(sent) == 2
        observer._heartbeats["traffic"] = Heartbeat(EPOCH, "traffic", 1, 2, 1, True)
        assert observer._components(1.999999, statuses, True)[0].healthy
        assert not observer._components(2, statuses, True)[0].healthy

    asyncio.run(case())


@pytest.mark.parametrize(
    "missing",
    [
        [("air_quality",), ("noise",), ("air_quality",), ("noise",), ()],
        [("traffic", "air_quality"), ("air_quality", "noise"), ("traffic", "noise"), ()],
        [("air_quality",), (), ("air_quality",), ("air_quality",), ()],
    ],
)
def test_independent_counter_resets_alternating_and_multiple_faults(missing):
    clock = Clock()
    clock.value = -10
    core = CoordinatorCore(clock=clock, delta=10, window=8, epoch=EPOCH)
    core.consider(Event(Kind.INIT_OK, attempt=0))
    expected = dict.fromkeys(SENSORS, 0)
    degraded = False
    for slot, omitted in enumerate(missing):
        clock.value = slot * 10
        core.advance()
        for sensor in SENSORS:
            if sensor not in omitted:
                core.consider(Reading(EPOCH, slot, sensor, slot, 12, UNITS[sensor]))
            expected[sensor] = expected[sensor] + 1 if sensor in omitted else 0
        clock.value += 8
        core.advance()
        assert core.view().misses == tuple(expected.values())
        if omitted:
            degraded = degraded or max(expected.values()) >= 2
            assert core.view().state == ("DEGRADED" if degraded else "COLLECTING")
            assert core.inspect().results[-1].candidate is None
        else:
            key, readings = core.evaluation_request()
            core.consider(
                Event(
                    Kind.EVAL_OK, EPOCH, slot, key, value=demo_policy(readings), source="evaluation"
                )
            )
            assert core.view().recovery_pending == degraded
            key = core.publication_offer().operation
            core.consider(Event(Kind.PUB_OK, EPOCH, slot, key))
            assert not core.view().recovery_pending
            degraded = False


def test_transport_failure_is_recorded_without_shifting_rng_or_slots():
    async def case():
        clock = Clock()

        async def sleep(duration):
            clock.value += duration

        async def publish(reading):
            return reading.slot_id != 1

        events = await simulate(
            "traffic", Session(EPOCH, slots=3), Scenario(), publish, 0, now=clock, sleep=sleep
        )
        values = GENERATORS["traffic"](42)
        assert [x["reading"].value for x in events] == [next(values) for _ in range(3)]
        assert [x["outcome"] for x in events] == ["PUBLISHED", "PUBLISH_FAILED", "PUBLISHED"]
        assert [x["reading"].slot_id for x in events] == [0, 1, 2]

    asyncio.run(case())


@pytest.mark.parametrize("mode", ["failure", "repeated_cancel"])
def test_cancelled_transport_call_is_joined_and_cancellation_remains_authoritative(mode):
    async def case():
        started, release, finished = threading.Event(), threading.Event(), threading.Event()

        def transport():
            started.set()
            try:
                assert release.wait(2)
                if mode == "failure":
                    raise TimeoutError("Controlled transport failure during shutdown")
            finally:
                finished.set()

        task = asyncio.create_task(_blocking(transport))
        try:
            assert await asyncio.to_thread(started.wait, 1)
            task.cancel()
            await asyncio.sleep(0.01)
            if mode == "repeated_cancel":
                task.cancel()
                await asyncio.sleep(0.01)
                assert not task.done()  # The network call must still be joined.
            release.set()
            with pytest.raises(asyncio.CancelledError):
                await asyncio.wait_for(task, 1)
            assert finished.is_set()
        finally:
            release.set()
            await asyncio.gather(task, return_exceptions=True)
            assert await asyncio.to_thread(finished.wait, 1)

    asyncio.run(case())
