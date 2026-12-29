"""Actual loopback Mosquitto exchange. A missing broker is a failure, never a mock PASS."""

import asyncio
import json
import os
import queue
import shutil
import socket
import subprocess
import sys
import threading
import time
from contextlib import ExitStack
from pathlib import Path
from uuid import uuid4

import paho.mqtt.client as mqtt
import pytest

from smart_city.sensors.__main__ import run
from smart_city.sensors.mqtt import Publisher
from smart_city.sensors.protocol import TOPICS, Reading, decode
from smart_city.sensors.simulation import Scenario, Session

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def broker(tmp_path):
    executable = os.environ.get("MOSQUITTO_BIN") or shutil.which("mosquitto")
    if not executable:
        pytest.fail("Actual Mosquitto required: set MOSQUITTO_BIN; no broker test was executed")
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]
    config = (ROOT / "infrastructure/mosquitto.conf").read_text(encoding="utf-8")
    path = tmp_path / "mosquitto.conf"
    path.write_text(config.replace("listener 1883 ", f"listener {port} "), encoding="utf-8")
    with (tmp_path / "broker.log").open("w") as log:
        process = subprocess.Popen(
            [executable, "-c", str(path)],
            stdout=log,
            stderr=log,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        try:
            deadline = time.monotonic() + 5
            while True:
                if process.poll() is not None:
                    pytest.fail("Owned broker exited before readiness")
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                        break
                except OSError:
                    if time.monotonic() >= deadline:
                        pytest.fail("Owned broker startup deadline exceeded")
                    time.sleep(0.02)
            yield port, process
        finally:
            if process.poll() is None:
                process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2)
            assert process.poll() is not None
            with socket.socket() as probe:
                probe.settimeout(0.5)
                assert probe.connect_ex(("127.0.0.1", port)) != 0


class Probe:
    """Test-only bounded subscriber; not the Phase 04 asyncio subscriber actors."""

    def __init__(self, port):
        self.port = port
        self.ready, self.failed = threading.Event(), threading.Event()
        self.first_message = threading.Event()
        self.messages = queue.Queue(maxsize=64)
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id="scc-probe-" + uuid4().hex[:8],
            protocol=mqtt.MQTTv311,
            clean_session=True,
        )
        self.client.connect_timeout = 1
        self.client.on_connect = self.connect
        self.client.on_subscribe = self.subscribe
        self.client.on_message = self.message

    def connect(self, client, userdata, flags, reason, properties):
        if reason.is_failure:
            self.failed.set()
        else:
            rc, _mid = client.subscribe([(topic, 1) for topic in TOPICS.values()])
            if rc != mqtt.MQTT_ERR_SUCCESS:
                self.failed.set()

    def subscribe(self, client, userdata, mid, reasons, properties):
        if len(reasons) == 3 and all(x.value == 1 for x in reasons):
            self.ready.set()
        else:
            self.failed.set()

    def message(self, client, userdata, message):
        try:
            self.messages.put_nowait(
                (
                    message.topic,
                    bytes(message.payload),
                    message.qos,
                    message.retain,
                    time.monotonic(),
                )
            )
            self.first_message.set()
        except queue.Full:
            self.failed.set()

    def __enter__(self):
        try:
            self.client.connect_async("127.0.0.1", self.port, 30)
            self.client.loop_start()
            assert self.ready.wait(3) and not self.failed.is_set(), "SUBACK not confirmed"
            return self
        except BaseException:
            self.client.disconnect()
            self.client.loop_stop()
            raise

    def __exit__(self, *_exc):
        self.client.disconnect()
        self.client.loop_stop()

    def received(self):
        result = {}
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            try:
                topic, payload, qos, retained, observed = self.messages.get(timeout=0.15)
            except queue.Empty:
                break
            assert qos == 1 and not retained
            reading = decode(topic, payload, retained=retained)
            key = reading.sensor_id, reading.slot_id
            if key in result:
                assert result[key][0] == reading  # QoS 1 duplicates are permitted.
            result[key] = reading, observed
        else:
            pytest.fail("Probe receive deadline exceeded")
        assert not self.failed.is_set()
        return result


@pytest.mark.parametrize("kind", ["normal", "silence", "delay"])
def test_three_sensors_through_actual_broker(broker, kind):
    port, _process = broker
    session = Session(uuid4().hex, slots=4, delta=0.2, window=0.12)
    scenario = {
        "normal": Scenario(),
        "silence": Scenario.preset("silence"),
        "delay": Scenario(delays=(("air_quality", 1, 0.11),)),
    }[kind]
    before = set(threading.enumerate())
    with Probe(port) as probe, ExitStack() as stack:
        publishers = {s: stack.enter_context(Publisher(s, port)) for s in TOPICS}
        events = asyncio.run(run(session, scenario, publishers))
        actual = probe.received()
        expected = {
            (e["reading"].sensor_id, e["reading"].slot_id): e["reading"]
            for e in events
            if e["outcome"] == "PUBLISHED"
        }
        assert all(e["outcome"] != "SCHEDULER_LATE" for e in events)
        assert len(expected) == (10 if kind == "silence" else 12)
        assert {k: v[0] for k, v in actual.items()} == expected
        if kind == "delay":
            delayed = next(
                e
                for e in events
                if (e["reading"].sensor_id, e["reading"].slot_id) == ("air_quality", 1)
            )
            assert delayed["injected_delay"] == 0.11
            assert delayed["release_offset"] >= session.delta + session.window / 4 + 0.11
        # A late subscription receives no retained historical sensor messages.
        with Probe(port) as late_probe:
            assert late_probe.received() == {}
    assert not [t for t in threading.enumerate() if t not in before and t.is_alive()]


def test_broker_unavailable_is_bounded_and_threads_close():
    with socket.socket() as reserved:
        reserved.bind(("127.0.0.1", 0))
        port = reserved.getsockname()[1]
        before = set(threading.enumerate())
        started = time.monotonic()
        with pytest.raises(TimeoutError), Publisher("traffic", port, timeout=0.3):
            pytest.fail("Unavailable broker was incorrectly reported ready")
        assert time.monotonic() - started < 3
    assert not [t for t in threading.enumerate() if t not in before and t.is_alive()]


def test_installed_cli_exchanges_messages_and_exits(broker):
    port, _process = broker
    with Probe(port) as probe:
        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "smart_city.sensors",
                "--port",
                str(port),
                "--slots",
                "2",
                "--delta",
                "0.4",
                "--window",
                "0.3",
            ],
            cwd=Path(sys.prefix),
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert completed.returncode == 0, completed.stderr
        events = [json.loads(line) for line in completed.stdout.splitlines()]
        assert len(events) == 6 and all(e["outcome"] == "PUBLISHED" for e in events)
        assert len(probe.received()) == 6


def test_broker_loss_is_reported_and_publisher_closes(broker):
    port, process = broker
    before = set(threading.enumerate())
    with Publisher("traffic", port, timeout=0.5) as publisher:
        process.terminate()
        process.wait(timeout=3)
        deadline = time.monotonic() + 2
        while publisher.connected.is_set() and time.monotonic() < deadline:
            time.sleep(0.01)
        assert not publisher.connected.is_set()
        with pytest.raises(ConnectionError):
            publisher.publish(Reading(uuid4().hex, 0, "traffic", 0, 12, "vehicles/slot"))
    assert not [t for t in threading.enumerate() if t not in before and t.is_alive()]


def test_cancel_active_sensor_run_joins_inflight_transport_and_clients(broker):
    port, _process = broker
    before = set(threading.enumerate())
    with Probe(port) as probe, ExitStack() as stack:
        publishers = {s: stack.enter_context(Publisher(s, port)) for s in TOPICS}

        async def cancel_after_first_packet():
            task = asyncio.create_task(
                run(Session(uuid4().hex, slots=100, delta=0.4, window=0.3), Scenario(), publishers)
            )
            try:
                assert await asyncio.to_thread(probe.first_message.wait, 3)
            finally:
                task.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await task

        started = time.monotonic()
        asyncio.run(cancel_after_first_packet())
        assert time.monotonic() - started < 6
        actual = probe.received()
        assert actual and all(slot == 0 for _sensor, slot in actual)
    assert not [t for t in threading.enumerate() if t not in before and t.is_alive()]
