"""Immutable sensor-ingress contracts; no formal state transition events are generated."""

from dataclasses import dataclass
from enum import StrEnum

from smart_city.sensors.protocol import Reading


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


type Control = ConnectionEvent | DropCounts | Stop
type HealthMessage = SubscriberStatus | PublisherStatus | Diagnostic
