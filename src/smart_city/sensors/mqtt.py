"""Bounded local publisher transport; no application subscriber actor or callback bridge."""

import threading
from uuid import uuid4

import paho.mqtt.client as mqtt

from .protocol import TOPICS, Reading


class Publisher:
    """One clean-session MQTT 3.1.1 client, used by one synthetic sensor."""

    def __init__(self, sensor: str, port: int = 1883, timeout: float = 2):
        if sensor not in TOPICS or not 1 <= port <= 65535 or not 0 < timeout <= 5:
            raise ValueError("Invalid local publisher configuration")
        self.sensor, self.port, self.timeout = sensor, port, timeout
        self.connected = threading.Event()
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"scc-pub-{sensor}-{uuid4().hex[:8]}",
            clean_session=True,
            protocol=mqtt.MQTTv311,
        )
        self.client.connect_timeout = timeout
        self.client.reconnect_delay_set(1, 8)
        self.client.max_queued_messages_set(16)
        self.client.max_inflight_messages_set(4)
        self.client.on_connect = self._connect
        self.client.on_disconnect = self._disconnect

    def _connect(self, client, userdata, flags, reason, properties):
        if not reason.is_failure:
            self.connected.set()

    def _disconnect(self, client, userdata, flags, reason, properties):
        self.connected.clear()

    def __enter__(self):
        try:
            self.client.connect_async("127.0.0.1", self.port, keepalive=30)
            self.client.loop_start()
            if not self.connected.wait(self.timeout):
                raise TimeoutError("Local broker connection timeout")
            return self
        except BaseException:
            self.close()
            raise

    def publish(self, reading: Reading):
        if reading.sensor_id != self.sensor or not self.connected.is_set():
            raise ConnectionError("Publisher identity mismatch or broker unavailable")
        info = self.client.publish(TOPICS[self.sensor], reading.encode(), qos=1, retain=False)
        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            raise ConnectionError("MQTT enqueue failed")
        info.wait_for_publish(timeout=self.timeout)
        if not info.is_published():
            raise TimeoutError("MQTT PUBACK timeout; delivery outcome not established")

    def close(self):
        try:
            self.client.disconnect()
        finally:
            self.client.loop_stop()
            self.connected.clear()

    def __exit__(self, *_exc):
        self.close()
