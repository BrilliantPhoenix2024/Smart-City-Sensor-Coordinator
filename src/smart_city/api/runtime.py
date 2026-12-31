"""Six actors with queue-based operational health monitoring and controlled lifecycle."""

import asyncio
import math
from contextlib import asynccontextmanager
from dataclasses import dataclass, field

from smart_city.actors.lifecycle import IngressPorts, send_critical
from smart_city.actors.messages import (
    HEARTBEAT_TIMEOUT,
    WATCHDOG_INTERVAL,
    ComponentHealth,
    Diagnostic,
    HealthObservation,
    HealthProbe,
    Heartbeat,
    PublisherStatus,
    Reason,
    SubscriberStatus,
)
from smart_city.actors.subscriber import Subscriber
from smart_city.coordinator.actor import Coordinator
from smart_city.coordinator.messages import Event, Kind
from smart_city.coordinator.policy import SENSORS
from smart_city.sensors.mqtt import Publisher
from smart_city.sensors.simulation import Scenario, Session, simulate

from .publisher import RestPublisher


@dataclass(frozen=True)
class Config:
    broker_port: int = 1883
    slots: int = 20
    seed: int = 42
    delta: float = 1
    window: float = 0.8
    scenario: Scenario = field(default_factory=Scenario)
    simulate_sensors: bool = True

    def __post_init__(self):
        if type(self.broker_port) is not int or not 1 <= self.broker_port <= 65535:
            raise ValueError("Invalid loopback broker port")
        Session("0" * 32, self.slots, self.delta, self.window, self.seed)


class LifecycleObserver:
    """The existing sixth actor: heartbeat evidence, never FSM/miss ownership.

    Probers are queue-only methods. No target state or callback-thread resource
    is inspected. Optional omission preserves the isolated lifecycle test interface.
    """

    name = "health-lifecycle-observer"

    def __init__(self, owner, inbox, session, *, startup_timeout=5, probers=None, clock=None):
        self.owner, self.inbox, self.session = owner, inbox, session
        self.started = asyncio.Event()
        self.startup_timeout = startup_timeout
        self._probers = dict(probers or {})
        self._clock = clock or asyncio.get_running_loop().time
        self._heartbeats = {}
        self._pending = {}
        self._probe_sequence = self._observation_sequence = 0
        self._epoch = None
        self.rejected_heartbeats = 0

    def _accept_heartbeat(self, message, now, statuses):
        pending = self._pending.get(message.component)
        generation = statuses.get(message.component)
        minimum = generation.generation if generation else 1
        if (
            message.component not in self._probers
            or pending is None
            or message.epoch != self._epoch
            or type(message.sequence) is not int
            or message.sequence != pending[0]
            or type(message.generation) is not int
            or message.generation < minimum
            or (message.component not in SENSORS and message.generation != 1)
            or type(message.observed_at) not in (int, float)
            or not math.isfinite(message.observed_at)
            or not pending[1] <= message.observed_at <= now
            or now - message.observed_at >= HEARTBEAT_TIMEOUT
            or type(message.healthy) is not bool
            or type(message.owner_revision) is not int
            or message.owner_revision < 0
        ):
            self.rejected_heartbeats += 1
            return False
        self._pending.pop(message.component)
        self._heartbeats[message.component] = message
        return True

    async def _poll(self, now):
        for component, probe in self._probers.items():
            pending = self._pending.get(component)
            if pending is None or now - pending[1] >= HEARTBEAT_TIMEOUT:
                self._probe_sequence += 1
                self._pending[component] = self._probe_sequence, now
                await probe(HealthProbe(self._epoch, self._probe_sequence))

    def _components(self, now, statuses, publisher_ready):
        result = []
        for component in self._probers:
            hb = self._heartbeats.get(component)
            status = statuses.get(component)
            healthy = hb is not None and hb.healthy and now - hb.observed_at < HEARTBEAT_TIMEOUT
            if component in SENSORS:
                healthy = (
                    healthy
                    and status is not None
                    and status.alive
                    and status.connected
                    and status.subscribed
                    and hb.generation == status.generation
                )
            elif component == "rest-publisher":
                healthy = healthy and publisher_ready
            result.append(
                ComponentHealth(
                    component,
                    hb.generation if hb else max(1, status.generation) if status else 1,
                    hb.observed_at if hb else now - HEARTBEAT_TIMEOUT,
                    bool(healthy),
                )
            )
        return tuple(result)

    async def _observe(self, now, statuses, publisher_ready):
        self._observation_sequence += 1
        owner_hb = self._heartbeats.get("sr-coordinator")
        evidence = HealthObservation(
            self._observation_sequence,
            now,
            self._components(now, statuses, publisher_ready),
            owner_hb.owner_revision if owner_hb else 0,
        )
        await self.owner.send(
            Event(
                Kind.READINESS,
                self._epoch,
                value=evidence,
                source="lifecycle",
                generation=1,
            )
        )

    async def run(self):
        statuses = {}
        publisher_ready = False
        bootstrapped, startup_failed = False, False
        last_ready = None
        deadline = self._clock() + self.startup_timeout
        next_check = self._clock()
        publisher_failure_at = -math.inf
        self.started.set()
        while True:
            now = self._clock()
            if self._probers and now >= next_check:
                next_check = now + WATCHDOG_INTERVAL
                await self._poll(now)
                if bootstrapped and not startup_failed:
                    await self._observe(self._clock(), statuses, publisher_ready)
            if not bootstrapped and now >= deadline:
                await self.owner.send(Event(Kind.INIT_FAIL, attempt=0, source="lifecycle"))
                bootstrapped, startup_failed = True, True
            wake = (
                min(next_check, deadline)
                if self._probers and not bootstrapped
                else next_check
                if self._probers
                else deadline
                if not bootstrapped
                else None
            )
            try:
                # Relative budget also permits a deterministic injected monotonic clock.
                async with asyncio.timeout(None if wake is None else max(0, wake - self._clock())):
                    message = await self.inbox.get()
            except TimeoutError:
                continue
            try:
                now = self._clock()
                if isinstance(message, Diagnostic):
                    await self.owner.record_diagnostic(message)
                elif isinstance(message, Heartbeat):
                    if not self._accept_heartbeat(message, now, statuses):
                        continue
                    if (
                        message.component == "rest-publisher"
                        and message.observed_at >= publisher_failure_at
                    ):
                        publisher_ready = message.healthy
                elif isinstance(message, PublisherStatus):
                    if message.component != "rest-publisher" or message.generation != 1:
                        raise ValueError("Invalid publisher provenance")
                    publisher_ready = message.ready and message.alive
                    if not publisher_ready:
                        publisher_failure_at = now
                elif isinstance(message, SubscriberStatus) and message.component in SENSORS:
                    previous = statuses.get(message.component)
                    if previous is not None and message.generation < previous.generation:
                        continue
                    statuses[message.component] = message
                    if self._probers:
                        # Re-probe a changed transport state; a pre-SUBACK reply is
                        # not startup readiness. The superseded response is fenced.
                        self._pending.pop(message.component, None)
                        next_check = now
                else:
                    raise ValueError("Invalid critical lifecycle evidence")
                ready = publisher_ready and all(
                    s in statuses
                    and statuses[s].alive
                    and statuses[s].connected
                    and statuses[s].subscribed
                    for s in SENSORS
                )
                if self._probers:
                    ready = ready and all(
                        c.healthy for c in self._components(now, statuses, publisher_ready)
                    )
                if not bootstrapped and ready:
                    # The policy/config and all local actor tasks are already initialized.
                    transition = await self.owner.send(
                        Event(Kind.INIT_OK, attempt=0, source="lifecycle")
                    )
                    if transition.id != "T01":
                        raise RuntimeError("Startup barrier rejected")
                    view = await self.owner.view()
                    self.session.set_result(view.session)
                    bootstrapped, last_ready = True, True
                    if self._probers:
                        self._epoch = view.session.epoch
                        self._heartbeats.clear()
                        self._pending.clear()
                        next_check = now  # New-epoch probes, not reused bootstrap evidence.
                elif (
                    self._probers
                    and bootstrapped
                    and not startup_failed
                    and isinstance(message, (SubscriberStatus, PublisherStatus))
                ):
                    await self._observe(now, statuses, publisher_ready)
                elif bootstrapped and not startup_failed and ready != last_ready:
                    if self._probers:
                        continue  # Operational evidence is computed by the owner above/on tick.
                    await self.owner.send(
                        Event(
                            Kind.READINESS,
                            self.session.result().epoch,
                            value=ready,
                            source="lifecycle",
                            generation=1,
                        )
                    )
                    last_ready = ready
            finally:
                self.inbox.task_done()


async def _blocking(call):
    """Join bounded Paho calls on cancellation; never orphan an entering client."""
    task = asyncio.create_task(asyncio.to_thread(call))
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        while not task.done():
            try:
                await asyncio.shield(task)
            except asyncio.CancelledError:
                continue  # Repeated cancellation cannot orphan the bounded network call.
            except Exception:
                break
        if not task.cancelled():
            task.exception()  # Consume transport failure; the original cancellation wins.
        raise


class Runtime:
    """References and lifecycle only; no independently mutable snapshot/FSM state."""

    def __init__(self, config: Config, *, publication_gate=None, capture=None):
        self.config = config
        self.ports = IngressPorts()
        self.owner = Coordinator(
            self.ports,
            delta=config.delta,
            window=config.window,
            readiness_sources={"lifecycle": 1},
            health_required=True,
            capture=capture,
        )
        self.publisher = RestPublisher(
            self.owner, self.ports.health, publication_gate=publication_gate
        )
        self.subscribers = tuple(
            Subscriber(sensor, self.ports, port=config.broker_port) for sensor in SENSORS
        )
        self.session = asyncio.get_running_loop().create_future()
        probers = {s.sensor: s.probe for s in self.subscribers}
        probers.update(
            {self.owner.name: self.owner.probe, self.publisher.name: self.publisher.probe}
        )
        self.observer = LifecycleObserver(
            self.owner,
            self.ports.health,
            self.session,
            probers=probers,
        )
        self.producers_done = asyncio.Event()
        self._capture = capture

    async def _sensors(self):
        try:
            info = await asyncio.shield(self.session)
            session = Session(
                info.epoch, self.config.slots, info.delta, info.window, self.config.seed
            )

            async def node(sensor):
                client = Publisher(sensor, port=self.config.broker_port)
                try:
                    await _blocking(client.__enter__)

                    async def publish(reading):
                        try:
                            await _blocking(lambda: client.publish(reading))
                        except (ConnectionError, TimeoutError):
                            await send_critical(
                                self.ports.health,
                                Diagnostic(
                                    sensor,
                                    0,
                                    Reason.PUBLISH_FAILED,
                                ),
                            )
                            return False
                        return True

                    await simulate(
                        sensor,
                        session,
                        self.config.scenario,
                        publish,
                        info.origin,
                        capture=self._capture,
                    )
                finally:
                    await _blocking(client.close)

            async with asyncio.TaskGroup() as group:
                for sensor in SENSORS:
                    group.create_task(node(sensor), name=f"simulator-{sensor}")
        finally:
            self.producers_done.set()

    @asynccontextmanager
    async def run(self):
        async with asyncio.TaskGroup() as group:
            owner_task = group.create_task(self.owner.run(), name=self.owner.name)
            await self.owner.started.wait()
            pub_task = group.create_task(self.publisher.run(), name=self.publisher.name)
            observer_task = group.create_task(self.observer.run(), name=self.observer.name)
            sub_tasks = [group.create_task(s.run(), name=s.name) for s in self.subscribers]
            producer = group.create_task(self._sensors()) if self.config.simulate_sensors else None
            try:
                await self.publisher.started.wait()
                await self.observer.started.wait()
                yield self  # HTTP can report STARTING before the broker/SUBACK barrier.
            finally:
                self.publisher.close_admission()
                observer_task.cancel()
                await asyncio.gather(observer_task, return_exceptions=True)
                if producer:
                    producer.cancel()
                    await asyncio.gather(producer, return_exceptions=True)
                # Keep the owner available while the publisher cancels its pending attempt.
                pub_task.cancel()
                await asyncio.gather(pub_task, return_exceptions=True)
                for subscriber in self.subscribers:
                    await subscriber.request_stop()
                try:
                    async with asyncio.timeout(2):
                        await asyncio.gather(*sub_tasks)
                finally:
                    for task in sub_tasks:
                        task.cancel()
                    observer_task.cancel()
                    owner_task.cancel()
                    await asyncio.gather(
                        *sub_tasks, observer_task, owner_task, return_exceptions=True
                    )
