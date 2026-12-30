"""Immutable sensor-ingress contracts; no formal state transition events are generated."""

from dataclasses import dataclass
from enum import StrEnum

from smart_city.sensors.protocol import Reading

WATCHDOG_INTERVAL = 0.25
HEARTBEAT_TIMEOUT = 1.0


class Reason(StrEnum):
    CONNECTING = "CONNECTING"
    CONNECTED = "CONNECTED"
    SUBSCRIBED = "SUBSCRIBED"
    CONNECT_FAILED = "CONNECT_FAILED"
    SUBSCRIBE_FAILED = "SUBSCRIBE_FAILED"
    DISCONNECTED = "DISCONNECTED"
    STOPPED = "STOPPED"
    BRIDGE_OVERFLOW = "BRIDGE_OVERFLOW"
    MAILBOX_OVERFLOW = "MAILBOX_OVERFLOW"
    OUTPUT_OVERFLOW = "OUTPUT_OVERFLOW"
    INVALID_PAYLOAD = "INVALID_PAYLOAD"
    INVALID_QOS = "INVALID_QOS"
    TOPIC_MISMATCH = "TOPIC_MISMATCH"
    OVERSIZE = "OVERSIZE"
    STALE_CALLBACK = "STALE_CALLBACK"
    NOT_READY = "NOT_READY"
    SHUTDOWN_DISCARD = "SHUTDOWN_DISCARD"
    PUBLISH_FAILED = "PUBLISH_FAILED"


@dataclass(frozen=True)
class RawEnvelope:
    generation: int
    topic: str
    payload: bytes
    retained: bool
    qos: int


@dataclass(frozen=True)
class ConnectionEvent:
    generation: int
    reason: Reason


@dataclass(frozen=True)
class DropCounts:
    counts: tuple[tuple[Reason, int], ...]


@dataclass(frozen=True)
class Stop:
    """Local transport stop, not an FSM control transition."""


@dataclass(frozen=True)
class ValidatedReading:
    reading: Reading
    generation: int


@dataclass(frozen=True)
class SubscriberStatus:
    component: str
    generation: int
    connected: bool
    subscribed: bool
    alive: bool
    reason: Reason


@dataclass(frozen=True)
class Diagnostic:
    component: str
    generation: int
    reason: Reason
    count: int = 1


@dataclass(frozen=True)
class PublisherStatus:
    ready: bool
    reason: str
    component: str = "rest-publisher"
    generation: int = 1
    alive: bool = True


@dataclass(frozen=True)
class HealthProbe:
    epoch: str | None
    sequence: int


@dataclass(frozen=True)
class Heartbeat:
    epoch: str | None
    component: str
    generation: int
    sequence: int
    observed_at: float
    healthy: bool
    owner_revision: int = 0


@dataclass(frozen=True)
class ComponentHealth:
    component: str
    generation: int
    observed_at: float
    healthy: bool


@dataclass(frozen=True)
class HealthObservation:
    sequence: int
    observed_at: float
    components: tuple[ComponentHealth, ...]
    owner_revision: int


type Control = ConnectionEvent | DropCounts | Stop | HealthProbe
type HealthMessage = SubscriberStatus | PublisherStatus | Diagnostic | Heartbeat
