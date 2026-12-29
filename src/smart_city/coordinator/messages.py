"""Immutable owner values and correlated control contracts, not transport guarantees."""

from dataclasses import dataclass
from enum import StrEnum


class State(StrEnum):
    INITIALISING = "INITIALISING"
    COLLECTING = "COLLECTING"
    COMPUTING = "COMPUTING"
    PUBLISHING = "PUBLISHING"
    DEGRADED = "DEGRADED"


class Kind(StrEnum):
    INIT_OK = "INIT_OK"
    INIT_FAIL = "INIT_FAIL"
    RETRY = "RETRY"
    OPEN = "OPEN"
    CUTOFF = "CUTOFF"
    EXPIRE = "EXPIRE"
    READINESS = "READINESS"
    EVAL_OK = "EVAL_OK"
    EVAL_FAIL = "EVAL_FAIL"
    PUB_OK = "PUB_OK"
    PUB_FAIL = "PUB_FAIL"
    CANCEL = "CANCEL"


class Freshness(StrEnum):
    FRESH = "FRESH"
    MISSING = "MISSING"
    CONFLICT = "CONFLICT"


class Outcome(StrEnum):
    SUPPRESSED = "SUPPRESSED"
    PENDING = "PENDING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    UNCONFIRMED = "UNCONFIRMED"
    NOT_RETAINED = "NOT_RETAINED"  # Observational reply, never stored as a receipt.


@dataclass(frozen=True)
class OperationKey:
    epoch: str
    slot: int
    kind: str
    ordinal: int = 1


@dataclass(frozen=True)
class Event:
    kind: Kind
    epoch: str | None = None
    slot: int | None = None
    operation: OperationKey | None = None
    attempt: int | None = None
    value: object = None
    source: str = "test-control"
    generation: int = 1


@dataclass(frozen=True)
class CanonicalReading:
    sensor_id: str
    value: int | float
    unit: str


@dataclass(frozen=True)
class FrozenInput:
    sensor_id: str
    freshness: Freshness
    value: CanonicalReading | None


@dataclass(frozen=True)
class SensorDiagnostic:
    sensor_id: str
    reason: Freshness
    status: str
    last_value: CanonicalReading | None
    source_slot: int | None
    age_slots: int | None
    elapsed_at_cutoff: float | None


@dataclass(frozen=True)
class Candidate:
    policy_id: str
    city_condition: str
    readings: tuple[CanonicalReading, ...]


@dataclass(frozen=True)
class SlotResult:
    epoch: str
    slot: int
    cutoff: float
    inputs: tuple[FrozenInput, ...]
    diagnostics: tuple[SensorDiagnostic, ...]
    misses: tuple[int, ...]
    data_quality: str
    evaluation: str
    reason: str
    candidate: Candidate | None
    eligible: bool


@dataclass(frozen=True)
class Receipt:
    epoch: str
    slot: int
    operation: OperationKey | None
    outcome: Outcome


@dataclass(frozen=True)
class Snapshot:
    epoch: str
    slot: int
    candidate: Candidate
    committed_at: float


@dataclass(frozen=True)
class SessionInfo:
    epoch: str
    origin: float
    delta: float
    window: float
    protocol_version: str = "1.0"


@dataclass(frozen=True)
class PublishOffer:
    operation: OperationKey
    candidate: Candidate
    expires_at: float


@dataclass(frozen=True)
class Transition:
    id: str
    event: str
    source: State
    destination: State
    epoch: str | None
    slot: int | None
    observed_at: float
    scheduled_at: float | None
    reason: str


@dataclass(frozen=True)
class Metrics:
    slots_opened: int
    results_resolved: int
    normal_commits: int
    suppressed_results: int
    publication_failures: int
    unconfirmed_outcomes: int
    rejections_by_reason: tuple[tuple[str, int], ...]
    bridge_overflows_by_sensor: tuple[tuple[str, int], ...]
    uptime_seconds: float
    last_round_latency_ms: float | None = None


@dataclass(frozen=True)
class Observation:
    revision: int
    session: SessionInfo | None
    state: State
    slot: int | None
    open: bool
    ready: bool
    recovery_pending: bool
    health: str
    current_quality: str
    sealed_slot: int | None
    sensors: tuple[SensorDiagnostic, ...]
    misses: tuple[int, ...]
    last_resolved_slot: int | None
    snapshot: Snapshot | None
    snapshot_is_current: bool
    snapshot_age_slots: int | None
    snapshot_age_seconds: float | None
    observed_at: float
    startup_attempt: int
    init_pending: bool
    failure_reason: str | None
    metrics: Metrics | None = None
    last_result_data_quality: str | None = None


@dataclass(frozen=True)
class Inspection:
    """Owner/test-only formal inspection; never a normal REST/read projection."""

    observation: Observation
    frozen: tuple[FrozenInput, ...]
    results: tuple[SlotResult, ...]
    receipts: tuple[Receipt, ...]
    evaluation: OperationKey | None
    publication: OperationKey | None
    transitions: tuple[Transition, ...]
    commits: int
