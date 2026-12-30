"""Three independently instantiated subscriber actors, with loop-owned validation/state."""

import asyncio
import threading
from contextlib import asynccontextmanager
from uuid import uuid4

import paho.mqtt.client as mqtt

from smart_city.sensors.protocol import TOPICS, decode

from .bridge import ThreadBridge
from .lifecycle import CriticalDeliveryError, IngressPorts, send_critical, supervise
from .messages import (
    ConnectionEvent,
    Control,
    Diagnostic,
    DropCounts,
    HealthProbe,
    Heartbeat,
    RawEnvelope,
    Reason,
    Stop,
    SubscriberStatus,
    ValidatedReading,
)


class Subscriber:
    _CALLBACKS = ("on_connect", "on_connect_fail", "on_disconnect", "on_subscribe", "on_message")

    def __init__(self, sensor: str, ports: IngressPorts, *, port: int = 1883):
        if sensor not in TOPICS or not 1 <= port <= 65535:
            raise ValueError("Invalid loopback subscriber configuration")
        self.sensor, self.ports, self.port = sensor, ports, port
        self.name = f"subscriber-{sensor}"
        self.data: asyncio.Queue[RawEnvelope] = asyncio.Queue(maxsize=64)
        self.control: asyncio.Queue[Control] = asyncio.Queue(maxsize=8)
        self._wake = asyncio.Event()
        self.ready, self.stopped = asyncio.Event(), asyncio.Event()
        self.bridge = ThreadBridge(self.data, self.control, self._wake)
        self.generation = 0
        self.connected = False
        self._used = False
        self._stop_requested = False
        # These fields belong only to the synchronized transport, never to the FSM.
        self._transport_lock = threading.Lock()
        self._network_generation = 0
        self._network_active = False
        self._subscription: tuple[int, int] | None = None
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"scc-sub-{sensor}-{uuid4().hex[:8]}",
            protocol=mqtt.MQTTv311,
            clean_session=True,
        )
        self.client.connect_timeout = 1
        self.client.reconnect_delay_set(1, 8)
        self.client.max_queued_messages_set(16)
        self.client.max_inflight_messages_set(4)
        for name in self._CALLBACKS:
            setattr(self.client, name, self._guard(getattr(self, "_" + name)))

    def _guard(self, callback):
        def guarded(client, *args):
            if self.bridge.closed:
                return
            if client is not self.client:
                self.bridge.drop(Reason.STALE_CALLBACK)
                return
            try:
                callback(client, *args)
            except Exception:
                self.bridge.fail("Paho callback failed")

        return guarded

    def _on_connect(self, client, userdata, flags, reason, properties):
        if reason.is_failure:
            self.bridge.control_event(
                ConnectionEvent(self._network_generation, Reason.CONNECT_FAILED)
            )
            return
        with self._transport_lock:
            self._network_generation += 1
            generation = self._network_generation
            self._network_active = True
        self.bridge.control_event(ConnectionEvent(generation, Reason.CONNECTED))
        rc, mid = client.subscribe(TOPICS[self.sensor], qos=1)
        if rc != mqtt.MQTT_ERR_SUCCESS:
            self.bridge.control_event(ConnectionEvent(generation, Reason.SUBSCRIBE_FAILED))
        else:
            with self._transport_lock:
                self._subscription = generation, mid

    def _on_connect_fail(self, client, userdata):
        with self._transport_lock:
            generation = self._network_generation
        self.bridge.control_event(ConnectionEvent(generation, Reason.CONNECT_FAILED))

    def _on_disconnect(self, client, userdata, flags, reason, properties):
        with self._transport_lock:
            self._network_active = False
            self._subscription = None
            generation = self._network_generation
        self.bridge.control_event(ConnectionEvent(generation, Reason.DISCONNECTED))

    def _on_subscribe(self, client, userdata, mid, reasons, properties):
        with self._transport_lock:
            pending = self._subscription
            if pending is None or pending != (self._network_generation, mid):
                self.bridge.drop(Reason.STALE_CALLBACK)
                return
            self._subscription = None
        accepted = len(reasons) == 1 and reasons[0].value == 1
        self.bridge.control_event(
            ConnectionEvent(pending[0], Reason.SUBSCRIBED if accepted else Reason.SUBSCRIBE_FAILED)
        )

    def _on_message(self, client, userdata, message):
        with self._transport_lock:
            generation, active = self._network_generation, self._network_active
        if not active:
            self.bridge.drop(Reason.STALE_CALLBACK)
        elif len(message.payload) > 1024:
            self.bridge.drop(Reason.OVERSIZE)
        elif len(message.topic) > 128:
            self.bridge.drop(Reason.TOPIC_MISMATCH)
        else:
            self.bridge.offer(
                RawEnvelope(
                    generation,
                    message.topic,
                    bytes(message.payload),
                    bool(message.retain),
                    message.qos,
                )
            )

    async def _status(self, reason, *, alive=True):
        await send_critical(
            self.ports.health,
            SubscriberStatus(
                self.sensor, self.generation, self.connected, self.ready.is_set(), alive, reason
            ),
        )

    async def _diagnostic(self, reason, count=1):
        await send_critical(
            self.ports.health, Diagnostic(self.sensor, self.generation, reason, count)
        )

    async def request_stop(self):
        if self._stop_requested or self.stopped.is_set():
            return
        try:
            await send_critical(self.control, Stop())
        except CriticalDeliveryError:
            # A concurrent accepted stop may have sealed the queue while this put waited.
            if self._stop_requested or self.stopped.is_set():
                return
            raise
        self._stop_requested = True
        self._wake.set()

    async def probe(self, message: HealthProbe):
        await send_critical(self.control, message)
        self._wake.set()

    async def _handle_control(self, message):
        if isinstance(message, HealthProbe):
            await send_critical(
                self.ports.health,
                Heartbeat(
                    message.epoch,
                    self.sensor,
                    self.generation,
                    message.sequence,
                    asyncio.get_running_loop().time(),
                    self.ready.is_set() and self.connected and not self._stop_requested,
                ),
            )
            return True
        if isinstance(message, Stop):
            return False
        if isinstance(message, DropCounts):
            for reason, count in message.counts:
                await self._diagnostic(reason, count)
            return True
        if message.generation < self.generation:
            await self._diagnostic(Reason.STALE_CALLBACK)
            return True
        if message.reason == Reason.SUBSCRIBED:
            if message.generation != self.generation or not self.connected:
                await self._diagnostic(Reason.STALE_CALLBACK)
                return True
            # Send the critical observation before advertising lifecycle readiness.
            await send_critical(
                self.ports.health,
                SubscriberStatus(self.sensor, self.generation, True, True, True, Reason.SUBSCRIBED),
            )
            self.ready.set()
        else:
            was_connected = self.connected and message.generation == self.generation
            self.generation = message.generation
            self.ready.clear()
            self.connected = message.reason == Reason.CONNECTED or (
                message.reason == Reason.SUBSCRIBE_FAILED and was_connected
            )
            await self._status(message.reason)
        return True

    async def _handle_data(self, message):
        if message.generation != self.generation:
            await self._diagnostic(Reason.STALE_CALLBACK)
        elif not self.ready.is_set():
            await self._diagnostic(Reason.NOT_READY)
        elif message.topic != TOPICS[self.sensor]:
            await self._diagnostic(Reason.TOPIC_MISMATCH)
        elif message.qos != 1:
            await self._diagnostic(Reason.INVALID_QOS)
        else:
            try:
                reading = decode(message.topic, message.payload, retained=message.retained)
            except ValueError:
                await self._diagnostic(Reason.INVALID_PAYLOAD)
                return
            try:
                self.ports.readings.put_nowait(ValidatedReading(reading, message.generation))
            except asyncio.QueueFull:
                await self._diagnostic(Reason.OUTPUT_OVERFLOW)

    def _close_client(self):
        try:
            self.client.disconnect()
        finally:
            self.client.loop_stop()
            for name in self._CALLBACKS:
                setattr(self.client, name, None)

    async def _drain_mailboxes(self):
        """Stop admission, then finish the finite loop-owned backlog on normal stop."""
        discarded = self.bridge.close()
        self.control.shutdown()
        self.data.shutdown()
        async with asyncio.timeout(2):
            while not self.control.empty():
                message = self.control.get_nowait()
                try:
                    await self._handle_control(message)
                finally:
                    self.control.task_done()
            while not self.data.empty():
                message = self.data.get_nowait()
                try:
                    await self._handle_data(message)
                finally:
                    self.data.task_done()
            await self.control.join()
            await self.data.join()
        return discarded

    async def run(self):
        if self._used:
            raise RuntimeError("Subscriber instances have one lifecycle; create a new instance")
        self._used = True
        discarded = 0
        try:
            await self._status(Reason.CONNECTING)
            self.client.connect_async("127.0.0.1", self.port, keepalive=30)
            if self.client.loop_start() != mqtt.MQTT_ERR_SUCCESS:
                raise RuntimeError("Paho network loop did not start")
            handled = 0
            while True:
                await self._wake.wait()
                if self.bridge.failure.done():
                    raise CriticalDeliveryError(self.bridge.failure.result())
                try:
                    message = self.control.get_nowait()
                except asyncio.QueueEmpty:
                    try:
                        message = self.data.get_nowait()
                    except asyncio.QueueEmpty:
                        # No await between empty checks and clear: no lost loop-side wakeup.
                        self._wake.clear()
                        continue
                    try:
                        await self._handle_data(message)
                    finally:
                        self.data.task_done()
                else:
                    try:
                        if not await self._handle_control(message):
                            self._stop_requested = True
                            # Account for Stop before join; no producer can grow sealed queues.
                            self.control.task_done()
                            message = None
                            discarded = await self._drain_mailboxes()
                            break
                    finally:
                        if message is not None:
                            self.control.task_done()
                handled += 1
                if handled % 16 == 0:
                    await asyncio.sleep(0)
        finally:
            discarded += self.bridge.close() + self.data.qsize()
            self.data.shutdown(immediate=True)
            self.control.shutdown(immediate=True)
            self.ready.clear()
            self.connected = False
            cleanup = asyncio.create_task(asyncio.to_thread(self._close_client))
            cancelled = False
            try:
                while not cleanup.done():
                    try:
                        await asyncio.shield(cleanup)
                    except asyncio.CancelledError:
                        cancelled = True
                cleanup.result()
                # Break callback cycles and release the joined single-use client now,
                # rather than leaving its socketpair lifetime to cyclic collection.
                self.client = None
                if discarded:
                    await self._diagnostic(Reason.SHUTDOWN_DISCARD, discarded)
                await self._status(Reason.STOPPED, alive=False)
            finally:
                self.stopped.set()
            if cancelled:
                raise asyncio.CancelledError


@asynccontextmanager
async def mqtt_ingress(ports: IngressPorts, *, port=1883, startup_timeout=5):
    """Supervise only three subscribers; future service roles are queue interfaces."""
    actors = tuple(Subscriber(sensor, ports, port=port) for sensor in TOPICS)
    async with supervise(actors):
        async with asyncio.timeout(startup_timeout):
            await asyncio.gather(*(actor.ready.wait() for actor in actors))
        try:
            yield actors
        except BaseException:
            # Failure/cancellation propagates to TaskGroup for fail-stop teardown.
            raise
        else:
            # A missed graceful deadline is observable; TaskGroup then cancels/joins.
            async with asyncio.timeout(2):
                for actor in actors:
                    if not actor.stopped.is_set():
                        await actor.request_stop()
                await asyncio.gather(*(actor.stopped.wait() for actor in actors))
