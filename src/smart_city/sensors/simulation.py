"""Absolute logical release scheduling for three independent synthetic generators."""

import asyncio
import math
import re
from dataclasses import dataclass

from . import air_quality, noise, traffic
from .protocol import UNITS, Reading

GENERATORS = {
    "traffic": traffic.readings,
    "air_quality": air_quality.readings,
    "noise": noise.readings,
}


@dataclass(frozen=True)
class Session:
    epoch: str
    slots: int = 4
    delta: float = 1.0
    window: float = 0.8
    seed: int = 42

    def __post_init__(self):
        if not re.fullmatch(r"[0-9a-f]{32}", self.epoch):
            raise ValueError("Epoch must be 32 lowercase hexadecimal characters")
        if type(self.slots) is not int or not 1 <= self.slots <= 9007199254740991:
            raise ValueError("Invalid logical slot count")
        if type(self.seed) is not int:
            raise ValueError("Seed must be an integer")
        if not all(type(x) in (int, float) and math.isfinite(x) for x in (self.delta, self.window)):
            raise ValueError("Non-finite timing")
        if not 0 < self.window < self.delta:
            raise ValueError("Require 0 < window < delta")


@dataclass(frozen=True)
class Scenario:
    silent: frozenset[tuple[str, int]] = frozenset()
    delays: tuple[tuple[str, int, float], ...] = ()

    def __post_init__(self):
        keys = set()
        for sensor, slot in self.silent:
            if sensor not in UNITS or type(slot) is not int or slot < 0:
                raise ValueError("Invalid silence key")
        for sensor, slot, delay in self.delays:
            if sensor not in UNITS or type(slot) is not int or slot < 0:
                raise ValueError("Invalid delay key")
            if (
                type(delay) not in (int, float)
                or not math.isfinite(delay)
                or delay < 0
                or (sensor, slot) in keys
            ):
                raise ValueError("Invalid or repeated delay")
            keys.add((sensor, slot))

    @classmethod
    def preset(cls, name: str):
        return {
            "normal": cls(),
            "silence": cls(frozenset({("air_quality", 1), ("air_quality", 2)})),
            "delay": cls(delays=(("air_quality", 1, 0.65),)),
        }[name]

    def delay(self, sensor: str, slot: int) -> float:
        return next((d for s, k, d in self.delays if (s, k) == (sensor, slot)), 0.0)


async def simulate(
    sensor, session, scenario, publish, origin, *, now=None, sleep=asyncio.sleep, capture=None
):
    """Draw even on silence/overrun. Delays retain original keys, never repair slots.

    A sensor is serial: a long injected delay/slow PUBACK can cause subsequent
    normal releases to expire. Those slots are recorded and skipped, not replayed.
    """
    now = now or asyncio.get_running_loop().time
    values = GENERATORS[sensor](session.seed + tuple(GENERATORS).index(sensor))
    events = []
    for slot in range(session.slots):
        reading = Reading(session.epoch, slot, sensor, slot, next(values), UNITS[sensor])
        # Silence takes precedence; an unused injected delay must not hold later slots.
        silent = (sensor, slot) in scenario.silent
        delay = 0.0 if silent else scenario.delay(sensor, slot)
        target = origin + slot * session.delta + session.window / 4 + delay
        await sleep(max(0, target - now()))
        observed = now()
        if silent:
            outcome = "SILENT"
        elif observed >= origin + slot * session.delta + session.window + delay:
            outcome = "SCHEDULER_LATE"
        else:
            accepted = await publish(reading)
            outcome = "PUBLISH_FAILED" if accepted is False else "PUBLISHED"
        events.append(
            {
                "reading": reading,
                "outcome": outcome,
                "injected_delay": delay,
                "release_offset": observed - origin,
            }
        )
        if capture is not None:
            capture.sensor(events[-1])
    return events
