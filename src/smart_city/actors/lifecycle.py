"""Standard TaskGroup supervision and bounded ingress interfaces for future roles."""

import asyncio
from collections.abc import Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from typing import Protocol

from .messages import HealthMessage, ValidatedReading


class CriticalDeliveryError(RuntimeError):
    pass


async def send_critical[T](queue: asyncio.Queue[T], message: T, budget: float = 0.1):
    """Never silently drop control/status. Propagate failure to structured supervision."""
    if queue.maxsize <= 0 or not 0 < budget <= 0.1:
        raise ValueError("Critical queues must be bounded; budget must be in (0, 0.1]")
    try:
        async with asyncio.timeout(budget):
            await queue.put(message)
    except (TimeoutError, asyncio.QueueShutDown) as error:
        raise CriticalDeliveryError("Critical mailbox delivery failed") from error


@dataclass(frozen=True)
class IngressPorts:
    """Queue-only future coordinator/watchdog interfaces; neither role is implemented."""

    readings: asyncio.Queue[ValidatedReading] = field(
        default_factory=lambda: asyncio.Queue(maxsize=256)
    )
    health: asyncio.Queue[HealthMessage] = field(default_factory=lambda: asyncio.Queue(maxsize=32))

    def __post_init__(self):
        if self.readings.maxsize <= 0 or self.health.maxsize <= 0:
            raise ValueError("Ingress outputs must be bounded")


class Actor(Protocol):
    name: str

    async def run(self) -> None: ...


@asynccontextmanager
async def supervise(actors: Sequence[Actor]):
    """One fixed task per actor; child failure cancels siblings and the context body."""
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(actor.run(), name=actor.name) for actor in actors]
        try:
            yield
        finally:
            for task in tasks:
                task.cancel()
