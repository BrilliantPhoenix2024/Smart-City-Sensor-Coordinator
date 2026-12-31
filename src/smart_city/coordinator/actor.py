"""One owner task, bounded ingress/read queues and correlated publication controls."""

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from itertools import count

from smart_city.actors.lifecycle import CriticalDeliveryError, IngressPorts, send_critical
from smart_city.actors.messages import HealthProbe, Heartbeat, ValidatedReading

from .core import CoordinatorCore
from .messages import Event, Kind, OperationKey, PublishOffer
from .policy import demo_policy


@dataclass(frozen=True)
class _Request:
    value: object
    reply: asyncio.Future | None


class Coordinator:
    """Queue-only owner; adapters supply lifecycle evidence and publication requests.

    An optional cooperative evaluation_gate injects only delay/failure before the
    fixed approved policy. It never replaces successful policy semantics.
    """

    name = "sr-coordinator"

    def __init__(
        self,
        ingress: IngressPorts,
        *,
        clock=None,
        delta=1,
        window=0.8,
        epoch=None,
        readiness_sources=None,
        health_required=False,
        capture=None,
        evaluation_gate: Callable[[OperationKey], Awaitable[None]] | None = None,
    ):
        loop = asyncio.get_running_loop()
        self._core = CoordinatorCore(
            clock=clock or loop.time,
            delta=delta,
            window=window,
            epoch=epoch,
            readiness_sources=readiness_sources,
            health_required=health_required,
            capture=capture,
        )
        self._clock = clock or loop.time
        self._ingress = ingress
        self._controls = asyncio.PriorityQueue(maxsize=32)
        self._queries = asyncio.Queue(maxsize=32)
        self.offers: asyncio.Queue[PublishOffer] = asyncio.Queue(maxsize=64)
        self.started, self.stopped = asyncio.Event(), asyncio.Event()
        self._failure = loop.create_future()
        self._serial = count()
        self._gate = evaluation_gate
        self._evaluation_task = None
        self._evaluation_key = None
        self._offered = None
        self._used = False
        self._capture = capture

    async def _enqueue(self, queue, value):
        if self.stopped.is_set():
            raise RuntimeError("Coordinator stopped")
        try:
            await send_critical(queue, value)
        except CriticalDeliveryError:
            if not self._failure.done():
                self._failure.set_result("Owner mailbox delivery failed")
            raise

    async def send(self, event: Event):
        """Trusted control/test port. Reply cancellation never undoes an accepted commit."""
        if isinstance(event, Event) and event.kind in (Kind.EVAL_OK, Kind.EVAL_FAIL):
            raise ValueError("Evaluation outcomes belong to the private policy worker")
        future = asyncio.get_running_loop().create_future()
        priority = (
            10 if isinstance(event, Event) and event.kind in (Kind.PUB_OK, Kind.PUB_FAIL) else 0
        )
        await self._enqueue(self._controls, (priority, next(self._serial), _Request(event, future)))
        async with asyncio.timeout(1):
            return await future

    async def probe(self, message: HealthProbe):
        await self._enqueue(self._controls, (0, next(self._serial), _Request(message, None)))

    async def _query(self, kind, value=None):
        future = asyncio.get_running_loop().create_future()
        if self.stopped.is_set():
            raise RuntimeError("Coordinator stopped")
        # A saturated read lane rejects interest; it is not lost critical control.
        async with asyncio.timeout(0.1):
            await self._queries.put(_Request((kind, value), future))
        async with asyncio.timeout(1):
            return await future

    async def view(self):
        return await self._query("view")

    async def inspect(self):
        """Trusted test inspection only; production readers must use view()."""
        return await self._query("inspect")

    async def commit_status(self, operation):
        return await self._query("status", operation)

    async def record_diagnostic(self, diagnostic):
        return await self._query("diagnostic", diagnostic)

    async def _evaluate(self, operation, readings):
        try:
            if self._gate:
                await self._gate(operation)
            if self._capture is not None:
                self._capture.phase("F_START", operation, self._clock())
            try:
                candidate = demo_policy(readings)  # Sole policy invocation for this request.
            except Exception:
                if self._capture is not None:
                    self._capture.phase("F_ERROR", operation, self._clock())
                raise
            if self._capture is not None:
                self._capture.phase("F_END", operation, self._clock())
            event = Event(
                Kind.EVAL_OK,
                operation.epoch,
                operation.slot,
                operation,
                value=candidate,
                source="evaluation",
            )
        except asyncio.CancelledError:
            raise
        except Exception:
            event = Event(
                Kind.EVAL_FAIL, operation.epoch, operation.slot, operation, source="evaluation"
            )
        await self._enqueue(self._controls, (10, next(self._serial), _Request(event, None)))

    async def _sync_work(self):
        request = self._core.evaluation_request()
        key = request[0] if request else None
        if key != self._evaluation_key:
            if self._evaluation_task is not None:
                self._evaluation_task.cancel()
                await asyncio.gather(self._evaluation_task, return_exceptions=True)
            self._evaluation_key = key
            self._evaluation_task = (
                asyncio.create_task(self._evaluate(*request)) if request else None
            )
        offer = self._core.publication_offer()
        if offer is not None and offer.operation != self._offered:
            self._offered = offer.operation
            try:
                self.offers.put_nowait(offer)
            except asyncio.QueueFull:
                event = Event(
                    Kind.PUB_FAIL, offer.operation.epoch, offer.operation.slot, offer.operation
                )
                await self._enqueue(self._controls, (10, next(self._serial), _Request(event, None)))

    @staticmethod
    def _reply(request, value):
        if request.reply is not None and not request.reply.done():
            request.reply.set_result(value)

    async def run(self):
        if self._used:
            raise RuntimeError("Coordinator has one lifecycle")
        self._used = True
        self._core.claim()
        queues = (self._controls, self._ingress.readings, self._queries)
        getters = [asyncio.create_task(queue.get()) for queue in queues]
        self.started.set()
        try:
            while True:
                if self._failure.done():
                    raise CriticalDeliveryError(self._failure.result())
                if not self._core.advance(limit=32):
                    await asyncio.sleep(0)
                    continue
                await self._sync_work()
                due = self._core.next_deadline()
                timeout = max(0, due - self._clock()) if due is not None else None
                await asyncio.wait(
                    [*getters, self._failure], timeout=timeout, return_when=asyncio.FIRST_COMPLETED
                )
                if self._failure.done():
                    raise CriticalDeliveryError(self._failure.result())
                if not self._core.advance(limit=32):
                    continue
                # Merge one prefetched control with the live priority queue before
                # each reaction, including after an awaited heartbeat reply. Never
                # freeze a commit ahead of newly pending readiness/cancellation.
                for _ in range(32):
                    if not getters[0].done():
                        break
                    item = getters[0].result()
                    try:
                        queued = self._controls.get_nowait()
                    except asyncio.QueueEmpty:
                        getters[0] = asyncio.create_task(self._controls.get())
                    else:
                        if queued < item:
                            item = queued  # Keep the original prefetched item for the next turn.
                        else:
                            retained = asyncio.get_running_loop().create_future()
                            retained.set_result(queued)
                            getters[0] = retained
                    _priority, _serial, request = item
                    try:
                        if isinstance(request.value, HealthProbe):
                            view = self._core.view()
                            await send_critical(
                                self._ingress.health,
                                Heartbeat(
                                    view.session.epoch if view.session else None,
                                    self.name,
                                    1,
                                    request.value.sequence,
                                    self._clock(),
                                    True,
                                    view.revision,
                                ),
                            )
                        else:
                            self._reply(request, self._core.consider(request.value))
                    finally:
                        self._controls.task_done()
                await self._sync_work()
                if getters[1].done():
                    try:
                        value = getters[1].result()
                        self._core.consider(value if isinstance(value, ValidatedReading) else None)
                    finally:
                        self._ingress.readings.task_done()
                    getters[1] = asyncio.create_task(self._ingress.readings.get())
                if getters[2].done():
                    request = getters[2].result()
                    try:
                        kind, value = request.value
                        result = (
                            self._core.inspect()
                            if kind == "inspect"
                            else self._core.commit_status(value)
                            if kind == "status"
                            else self._core.record_diagnostic(value)
                            if kind == "diagnostic"
                            else self._core.view()
                        )
                        self._reply(request, result)
                    finally:
                        self._queries.task_done()
                    getters[2] = asyncio.create_task(self._queries.get())
                await asyncio.sleep(0)
        finally:
            if self._evaluation_task is not None:
                self._evaluation_task.cancel()
                await asyncio.gather(self._evaluation_task, return_exceptions=True)
            for getter, queue in zip(getters, queues, strict=True):
                if getter.done() and not getter.cancelled() and getter.exception() is None:
                    item = getter.result()
                    queue.task_done()
                    request = item[2] if queue is self._controls else item
                    if (
                        isinstance(request, _Request)
                        and request.reply is not None
                        and not request.reply.done()
                    ):
                        request.reply.set_exception(RuntimeError("Coordinator stopped"))
                else:
                    getter.cancel()
            await asyncio.gather(*getters, return_exceptions=True)
            for queue in (self._controls, self._queries):
                while not queue.empty():
                    item = queue.get_nowait()
                    request = item[2] if queue is self._controls else item
                    if request.reply is not None and not request.reply.done():
                        request.reply.set_exception(RuntimeError("Coordinator stopped"))
                    queue.task_done()
                queue.shutdown()
            self.stopped.set()
