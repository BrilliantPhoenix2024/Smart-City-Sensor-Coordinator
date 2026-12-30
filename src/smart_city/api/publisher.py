"""Independent bounded REST actor; only the coordinator can commit a snapshot."""

import asyncio
import json
from dataclasses import asdict, dataclass
from itertools import count

from smart_city.actors.lifecycle import CriticalDeliveryError, send_critical
from smart_city.actors.messages import HealthProbe, Heartbeat, PublisherStatus
from smart_city.coordinator.messages import Event, Kind, Outcome, PublishOffer

from .projections import project, unavailable


@dataclass(frozen=True)
class ApiRequest:
    kind: str
    sensor_id: str | None
    deadline: float
    reply: asyncio.Future


@dataclass(frozen=True)
class ApiReply:
    status: int
    content: bytes


def reply(status, body):
    return ApiReply(status, json.dumps(body, allow_nan=False, separators=(",", ":")).encode())


class RestPublisher:
    name = "rest-publisher"

    def __init__(self, owner, health, *, publication_gate=None, clock=None):
        self.owner, self.health = owner, health
        self.inbox = asyncio.PriorityQueue(maxsize=64)
        self.started, self.stopped = asyncio.Event(), asyncio.Event()
        self._serial = count()
        self._outstanding = 0
        self._workers = set()
        self._publication = None
        self._gate = publication_gate  # Cooperative preparation delay/failure injection only.
        self._clock = clock or asyncio.get_running_loop().time
        self._accepting = False

    def close_admission(self):
        self._accepting = False

    async def probe(self, message: HealthProbe):
        await send_critical(self.inbox, (0, next(self._serial), message))

    async def request(self, kind, sensor_id=None):
        loop = asyncio.get_running_loop()
        if not self._accepting or self._outstanding >= 32:
            return reply(503, unavailable("QUERY_UNAVAILABLE"))
        self._outstanding += 1
        future = loop.create_future()
        request = ApiRequest(kind, sensor_id, loop.time() + 0.25, future)
        try:
            async with asyncio.timeout_at(request.deadline):
                self.inbox.put_nowait((10, next(self._serial), request))
                return await future
        except (TimeoutError, asyncio.QueueFull, asyncio.QueueShutDown):
            return reply(503, unavailable("QUERY_UNAVAILABLE"))
        finally:
            future.cancel()  # Read interest only, never CancelAttempt.
            self._outstanding -= 1

    async def _read(self, request):
        try:
            if request.reply.done():
                return
            async with asyncio.timeout_at(request.deadline):
                try:
                    view = await self.owner.view()
                except (RuntimeError, asyncio.QueueShutDown):
                    response = reply(503, unavailable("QUERY_UNAVAILABLE"))
                else:
                    try:
                        response = reply(*project(view, request.kind, request.sensor_id))
                    except Exception:
                        response = reply(500, {"error": "INTERNAL_ERROR"})
        except TimeoutError:
            response = reply(503, unavailable("QUERY_UNAVAILABLE"))
        except Exception:
            response = reply(500, {"error": "INTERNAL_ERROR"})
        if not request.reply.done():
            request.reply.set_result(response)

    async def _offers(self):
        while True:
            offer = await self.owner.offers.get()
            try:
                await send_critical(self.inbox, (0, next(self._serial), offer))
            finally:
                self.owner.offers.task_done()

    async def _publish(self, offer):
        key = offer.operation
        submitted = False
        try:
            async with asyncio.timeout(max(0, offer.expires_at - self._clock())):
                if self._gate:
                    await self._gate(offer)
                # Prepare/validate JSON before requesting the owner's atomic fence.
                json.dumps(asdict(offer.candidate), allow_nan=False)
                submitted = True
                await self.owner.send(Event(Kind.PUB_OK, key.epoch, key.slot, key))
                # A reply is evidence, not an independent installation or retry.
                outcome = await self.owner.commit_status(key)
                if outcome not in (Outcome.SUCCEEDED, Outcome.PENDING):
                    await send_critical(self.health, PublisherStatus(False, "COMMIT_REJECTED"))
        except asyncio.CancelledError:
            # Existing CANCEL maps to T16/T17/T90; a confirmed T15 is never rolled back.
            if not self.owner.stopped.is_set():
                await self.owner.send(Event(Kind.CANCEL, key.epoch, key.slot, key))
            raise
        except CriticalDeliveryError:
            raise  # Supervisor fail-stop, never reduce lost control to an ordinary failure.
        except TimeoutError:
            # After submitting, a lost reply must never forge a PUB_FAIL or retry.
            if not submitted:
                await self.owner.send(Event(Kind.CANCEL, key.epoch, key.slot, key))
            elif await self._confirmed(key):
                return
            await send_critical(self.health, PublisherStatus(False, "PUBLICATION_DEADLINE"))
        except Exception:
            if not submitted:
                await self.owner.send(Event(Kind.PUB_FAIL, key.epoch, key.slot, key))
            elif await self._confirmed(key):
                return
            await send_critical(self.health, PublisherStatus(False, "PUBLICATION_FAILED"))

    async def _confirmed(self, key):
        try:
            async with asyncio.timeout(0.25):
                return await self.owner.commit_status(key) == Outcome.SUCCEEDED
        except (TimeoutError, RuntimeError, asyncio.QueueShutDown):
            return False

    async def run(self):
        if self.started.is_set():
            raise RuntimeError("REST publisher has one lifecycle")
        self._accepting = True
        self.started.set()
        try:
            await send_critical(self.health, PublisherStatus(True, "STARTED"))
            async with asyncio.TaskGroup() as group:
                forwarder = group.create_task(self._offers())
                try:
                    while True:
                        _priority, _serial, message = await self.inbox.get()
                        try:
                            if isinstance(message, HealthProbe):
                                # A new successful local preparation check is evidence of repair,
                                # not a publication retry or an independent snapshot commit.
                                json.dumps({"schema_version": "1.0"}, allow_nan=False)
                                await send_critical(
                                    self.health,
                                    Heartbeat(
                                        message.epoch,
                                        self.name,
                                        1,
                                        message.sequence,
                                        asyncio.get_running_loop().time(),
                                        self._accepting,
                                    ),
                                )
                            elif isinstance(message, PublishOffer):
                                if self._publication and not self._publication.done():
                                    self._publication.cancel()
                                    await asyncio.gather(self._publication, return_exceptions=True)
                                self._publication = group.create_task(self._publish(message))
                            elif not message.reply.done():
                                # Includes timed-out work until the worker actually terminates.
                                if len(self._workers) >= 32:
                                    message.reply.set_result(reply(503, unavailable()))
                                else:
                                    task = group.create_task(self._read(message))
                                    self._workers.add(task)
                                    task.add_done_callback(self._workers.discard)
                        finally:
                            self.inbox.task_done()
                finally:
                    self._accepting = False
                    forwarder.cancel()
                    if self._publication:
                        self._publication.cancel()
                    for task in self._workers:
                        task.cancel()
        finally:
            self._accepting = False
            while not self.inbox.empty():
                _priority, _serial, message = self.inbox.get_nowait()
                if isinstance(message, ApiRequest) and not message.reply.done():
                    message.reply.set_result(reply(503, unavailable()))
                self.inbox.task_done()
            self.inbox.shutdown()
            self.stopped.set()
