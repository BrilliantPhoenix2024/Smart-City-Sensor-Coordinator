"""Synthetic generation and strict approved wire-contract checks, not FSM tests."""

import asyncio
import json
from itertools import islice
from random import Random

import pytest

from smart_city.sensors import air_quality, noise, traffic
from smart_city.sensors.protocol import TOPICS, UNITS, Reading, decode, validator
from smart_city.sensors.simulation import Scenario, Session, simulate

EPOCH = "0123456789abcdef0123456789abcdef"


@pytest.mark.parametrize(
    ("module", "low", "high", "seed"),
    [(traffic, 0, 30, 42), (air_quality, 0, 60, 43), (noise, 40, 90, 44)],
)
def test_independent_reproducible_generators(module, low, high, seed):
    actual = list(islice(module.readings(seed), 200))
    assert actual == list(islice(module.readings(seed), 200))
    assert actual != list(islice(module.readings(seed + 1), 200))
    rng = Random(seed)
    expected = [
        rng.randint(0, 30) if module is traffic else round(rng.uniform(low, high), 1)
        for _ in range(200)
    ]
    assert actual == expected
    assert all(low <= x <= high and round(x, 1) == x for x in actual)
    other = noise.readings(123)
    interleaved = module.readings(seed)
    for value in actual:
        next(other)
        assert next(interleaved) == value


@pytest.mark.parametrize("sensor", UNITS)
def test_round_trip_uses_installed_authoritative_schema(sensor):
    reading = Reading(EPOCH, 0, sensor, 0, 12, UNITS[sensor])
    assert decode(TOPICS[sensor], reading.encode()) == reading
    validator().validate(json.loads(reading.encode()))
    assert validator().schema["$id"] == "urn:smart-city:sensor-reading:1.0"


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("epoch", "A" * 32),
        ("epoch", "0" * 31 + "\n"),
        ("epoch", "0" * 31),
        ("slot_id", -1),
        ("slot_id", True),
        ("slot_id", 9007199254740992),
        ("sequence", 0.1),
        ("sensor_id", "unknown"),
        ("schema_version", "2.0"),
        ("value", True),
        ("value", "12"),
        ("value", -1),
        ("value", 100001),
        ("value", 1.5),
        ("unit", "dB"),
        ("extra", 1),
    ],
)
def test_invalid_fields_rejected(key, value):
    data = json.loads(Reading(EPOCH, 0, "traffic", 0, 12, "vehicles/slot").encode())
    data[key] = value
    with pytest.raises(ValueError):
        decode(TOPICS["traffic"], json.dumps(data).encode())


@pytest.mark.parametrize(
    "payload",
    [
        b"\xff",
        b"{}",
        b"[]",
        b"null",
        b"x",
        b" " * 1025,
        b'{"value":1,"value":2}',
        b'{"value":NaN}',
        b'{"value":Infinity}',
        b'{"value":1e9999}',
    ],
)
def test_invalid_encoding_and_json_rejected(payload):
    with pytest.raises(ValueError):
        decode(TOPICS["traffic"], payload)


def test_integral_traffic_normalization_and_contextual_rejections():
    reading = Reading(EPOCH, 5, "traffic", 5, 12.0, "vehicles/slot")
    result = decode(TOPICS["traffic"], reading.encode())
    assert result.value == 12 and type(result.value) is int
    for topic, retained in [(TOPICS["noise"], False), (TOPICS["traffic"], True)]:
        with pytest.raises(ValueError):
            decode(topic, reading.encode(), retained=retained)


@pytest.mark.parametrize(
    "sensor,unit,low,high",
    [
        ("traffic", "vehicles/slot", 0, 100000),
        ("air_quality", "ug/m3", 0, 5000),
        ("noise", "dB", 0, 200),
    ],
)
def test_schema_domain_boundaries_and_missing_required_fields(sensor, unit, low, high):
    for value in (low, high):
        assert (
            decode(TOPICS[sensor], Reading(EPOCH, 0, sensor, 0, value, unit).encode()).value
            == value
        )
    for value in (low - 1, high + 1):
        with pytest.raises(ValueError):
            Reading(EPOCH, 0, sensor, 0, value, unit).encode()
    payload = json.loads(Reading(EPOCH, 0, sensor, 0, low, unit).encode())
    for field in payload:
        with pytest.raises(ValueError):
            decode(
                TOPICS[sensor],
                json.dumps({k: v for k, v in payload.items() if k != field}).encode(),
            )


class Clock:
    def __init__(self):
        self.value = 0.0

    def now(self):
        return self.value

    async def sleep(self, duration):
        self.value += duration
        await asyncio.sleep(0)


def execute(scenario, *, transport_delay=0):
    clock, sent = Clock(), []

    async def publish(reading):
        sent.append(reading)
        clock.value += transport_delay

    events = asyncio.run(
        simulate(
            "air_quality", Session(EPOCH), scenario, publish, 0, now=clock.now, sleep=clock.sleep
        )
    )
    return events, sent


def test_silence_preserves_generation_and_absolute_slots():
    normal, _ = execute(Scenario())
    silent, sent = execute(Scenario.preset("silence"))
    assert [x["reading"] for x in normal] == [x["reading"] for x in silent]
    assert [x.slot_id for x in sent] == [0, 3]
    assert [x["release_offset"] for x in normal] == pytest.approx([0.2, 1.2, 2.2, 3.2])
    assert [x["outcome"] for x in silent] == ["PUBLISHED", "SILENT", "SILENT", "PUBLISHED"]


def test_delayed_old_slot_is_explicit_and_uncontrolled_old_slots_are_not_replayed():
    events, sent = execute(Scenario(delays=(("air_quality", 0, 2.2),)))
    assert events[0]["injected_delay"] == 2.2
    assert events[0]["release_offset"] == pytest.approx(2.4)
    assert [x.slot_id for x in sent] == [0, 2, 3]
    assert events[1]["outcome"] == "SCHEDULER_LATE"
    normal, _ = execute(Scenario())
    assert [x["reading"] for x in events] == [x["reading"] for x in normal]


def test_transport_overrun_skips_expired_slots_without_rng_shift():
    events, sent = execute(Scenario(), transport_delay=2)
    assert [x.slot_id for x in sent] == [0, 2]
    assert [x["outcome"] for x in events] == [
        "PUBLISHED",
        "SCHEDULER_LATE",
        "PUBLISHED",
        "SCHEDULER_LATE",
    ]


def test_silence_overrides_an_unused_delay_without_blocking_next_slot():
    normal, _ = execute(Scenario())
    events, sent = execute(Scenario(frozenset({("air_quality", 0)}), (("air_quality", 0, 100),)))
    assert [r.slot_id for r in sent] == [1, 2, 3]
    assert events[0]["outcome"] == "SILENT"
    assert [e["reading"] for e in events] == [e["reading"] for e in normal]
    assert [e["release_offset"] for e in events] == pytest.approx([0.2, 1.2, 2.2, 3.2])


@pytest.mark.parametrize(
    "kwargs",
    [
        {"delta": 0},
        {"window": 1},
        {"delta": float("inf")},
        {"slots": 0},
        {"slots": True},
        {"epoch": "bad"},
        {"delta": True},
        {"seed": True},
        {"seed": "42"},
    ],
)
def test_invalid_session_rejected(kwargs):
    with pytest.raises(ValueError):
        Session(**{"epoch": EPOCH, **kwargs})


@pytest.mark.parametrize(
    "scenario",
    [
        lambda: Scenario(frozenset({("missing", 0)})),
        lambda: Scenario(delays=(("noise", 0, -1),)),
        lambda: Scenario(delays=(("noise", 0, float("nan")),)),
    ],
)
def test_invalid_fault_configuration_rejected(scenario):
    with pytest.raises(ValueError):
        scenario()


def test_cancellation_during_sleep_does_not_publish():
    sent = []

    async def check():
        ready = asyncio.Event()

        async def sleep(_duration):
            ready.set()
            await asyncio.Event().wait()

        async def publish(reading):
            sent.append(reading)

        task = asyncio.create_task(
            simulate("traffic", Session(EPOCH), Scenario(), publish, 0, now=lambda: 0, sleep=sleep)
        )
        await ready.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(check())
    assert sent == []
