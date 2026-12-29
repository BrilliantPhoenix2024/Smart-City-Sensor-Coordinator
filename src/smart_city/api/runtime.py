"""Six actors and bounded lifecycle helpers, not the Phase 07 operational watchdog."""

import asyncio
from contextlib import asynccontextmanager
from dataclasses import dataclass, field

from smart_city.actors.lifecycle import IngressPorts
from smart_city.actors.messages import Diagnostic, PublisherStatus, SubscriberStatus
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
    """Queue-only startup/SUBACK/readiness aggregation; no polling/miss ownership."""

    name = "health-lifecycle-observer"

    def __init__(self, owner, inbox, session, *, startup_timeout=5):
        self.owner, self.inbox, self.session = owner, inbox, session
        self.started = asyncio.Event()
        self.startup_timeout = startup_timeout

    async def run(self):
        statuses = {}
        publisher_ready = False
        bootstrapped, startup_failed = False, False
        last_ready = None
        loop = asyncio.get_running_loop()
        deadline = loop.time() + self.startup_timeout
        self.started.set()
        while True:
            try:
                async with asyncio.timeout_at(deadline if not bootstrapped else None):
                    message = await self.inbox.get()
            except TimeoutError:
                await self.owner.send(Event(Kind.INIT_FAIL, attempt=0, source="lifecycle"))
                bootstrapped, startup_failed = True, True
                continue  # No automatic RETRY or session from late SUBACKs.
            try:
                if isinstance(message, Diagnostic):
                    await self.owner.record_diagnostic(message)
                elif isinstance(message, PublisherStatus):
                    if message.component != "rest-publisher" or message.generation != 1:
                        raise ValueError("Invalid publisher provenance")
                    publisher_ready = message.ready and message.alive
                elif isinstance(message, SubscriberStatus) and message.component in SENSORS:
                    previous = statuses.get(message.component)
                    if previous is not None and message.generation < previous.generation:
                        continue
                    statuses[message.component] = message
                else:
                    raise ValueError("Invalid critical lifecycle evidence")
                ready = publisher_ready and all(
                    s in statuses
                    and statuses[s].alive
                    and statuses[s].connected
                    and statuses[s].subscribed
                    for s in SENSORS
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
                elif bootstrapped and not startup_failed and ready != last_ready:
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
        await task
        raise


class Runtime:
    """References and lifecycle only; no independently mutable snapshot/FSM state."""

    def __init__(self, config: Config, *, publication_gate=None):
        self.config = config
        self.ports = IngressPorts()
        self.owner = Coordinator(
            self.ports,
            delta=config.delta,
            window=config.window,
            readiness_sources={"lifecycle": 1},
        )
        self.publisher = RestPublisher(
            self.owner, self.ports.health, publication_gate=publication_gate
        )
        self.subscribers = tuple(
            Subscriber(sensor, self.ports, port=config.broker_port) for sensor in SENSORS
        )
        self.session = asyncio.get_running_loop().create_future()
        self.observer = LifecycleObserver(self.owner, self.ports.health, self.session)
        self.producers_done = asyncio.Event()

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
                        await _blocking(lambda: client.publish(reading))

                    await simulate(sensor, session, self.config.scenario, publish, info.origin)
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
