"""FSM v1.0 reactions. The async actor is the sole caller once ownership is claimed."""

import asyncio
import math
import re
import threading
import time
from collections import Counter, OrderedDict, deque
from collections.abc import Callable, Mapping
from uuid import uuid4

from smart_city.actors.messages import (
    HEARTBEAT_TIMEOUT,
    ComponentHealth,
    Diagnostic,
    HealthObservation,
    Reason,
    ValidatedReading,
)
from smart_city.experiments.capture import Capture
from smart_city.sensors.protocol import TOPICS, Reading, decode

from .messages import (
    Candidate,
    CanonicalReading,
    Event,
    Freshness,
    FrozenInput,
    Inspection,
    Kind,
    Metrics,
    Observation,
    OperationKey,
    Outcome,
    PublishOffer,
    Receipt,
    SensorDiagnostic,
    SessionInfo,
    SlotResult,
    Snapshot,
    State,
    Transition,
)
from .policy import SENSORS

_CONFLICT = object()


class CoordinatorCore:
    """Synchronous owner reactions; direct use is a trusted deterministic test interface.

    EVAL_OK is an internal trusted-worker outcome, not a network/public request.
    The worker executes the approved policy once; this boundary checks correlation,
    candidate shape and the exact frozen inputs, not a second invocation of F.
    """

    def __init__(
        self,
        *,
        clock: Callable[[], float] = time.monotonic,
        delta: float = 1,
        window: float = 0.8,
        epoch: str | None = None,
        readiness_sources: Mapping[str, int] | None = None,
        health_required: bool = False,
        capture=None,
    ):
        if capture is not None and type(capture) is not Capture:
            raise TypeError("Capture must be the fixed bounded recorder")
        if not all(type(x) in (int, float) and math.isfinite(x) for x in (delta, window)):
            raise ValueError("Finite timing required")
        if not 0 < window < delta:
            raise ValueError("Require 0 < window < delta")
        bootstrap_epoch = uuid4().hex if epoch is None else epoch
        if not isinstance(bootstrap_epoch, str) or not re.fullmatch(
            r"[0-9a-f]{32}", bootstrap_epoch
        ):
            raise ValueError("Invalid epoch")
        self._clock, self._delta, self._window = clock, delta, window
        self._bootstrap_epoch = bootstrap_epoch
        self._sources = dict(
            {"test-control": 1} if readiness_sources is None else readiness_sources
        )
        if any(type(s) is not str or type(g) is not int or g < 1 for s, g in self._sources.items()):
            raise ValueError("Invalid readiness provenance configuration")
        self._thread = threading.get_ident()
        self._task = None
        self._last_time = -math.inf
        self._state = State.INITIALISING
        self._session = None
        self._attempt, self._init_pending = 0, True
        self._ready, self._open, self._recovery = False, False, False
        self._slot, self._next = None, 0
        self._values = dict.fromkeys(SENSORS)
        self._misses = dict.fromkeys(SENSORS, 0)
        self._last = {}
        self._frozen = ()
        self._diagnostics = ()
        self._sealed_slot = None
        self._quality = "UNKNOWN"
        self._results: OrderedDict[int, SlotResult] = OrderedDict()
        self._receipts = {}
        self._evaluation = self._publication = None
        self._snapshot = None
        self._revision = self._commits = 0
        self._failure_reason = None
        self._transitions: deque[Transition] = deque(maxlen=256)
        self._counters = Counter()
        self._rejections = Counter()
        self._overflows = dict.fromkeys(SENSORS, 0)
        self._boot_time = None
        self._health_required = health_required
        self._health_deadline = None
        self._health_sequence = 0
        self._health_observed_at = -math.inf
        self._health_generations = {}
        self._health_times = {}
        self._health_floor_revision = 0
        self._health_floor_time = -math.inf
        self._capture = capture

    def claim(self):
        self._assert_owner()
        self._task = asyncio.current_task()
        if self._task is None:
            raise RuntimeError("Actor ownership requires a running task")

    def _assert_owner(self):
        if threading.get_ident() != self._thread:
            raise RuntimeError("Coordinator belongs to its owner thread")
        if self._task is not None and asyncio.current_task() is not self._task:
            raise RuntimeError("Use owner mailboxes, not direct coordinator access")

    def _now(self):
        value = self._clock()
        if not math.isfinite(value) or value < self._last_time:
            raise ValueError("Clock must be finite and monotonic")
        self._last_time = value
        if self._boot_time is None:
            self._boot_time = value
        return value

    def _start(self, slot):
        return self._session.origin + slot * self._delta

    def _end(self):
        return self._start(self._slot + 1)  # E_k and next OPEN use identical arithmetic.

    def _log(self, tid, event, source, now, reason="", scheduled=None):
        if tid == "T04":
            self._counters["slots_opened"] += 1
        self._revision += 1
        transition = Transition(
            tid,
            event,
            source,
            self._state,
            self._session.epoch if self._session else None,
            self._slot,
            now,
            scheduled,
            reason,
        )
        self._transitions.append(transition)
        if tid in ("T13", "T14", "T16", "T17"):
            self._health_floor_revision = self._revision
            self._health_floor_time = now
        if self._capture is not None:
            self._capture.transition(
                transition,
                self._session,
                self._frozen,
                self._diagnostics,
                tuple(self._misses.values()),
                self._results.get(self._slot),
                self._snapshot,
                self._revision,
                self._ready,
                self._recovery,
            )
        return transition

    def _reject(self, event, now, reason):
        self._rejections[reason] += 1
        return self._log("T90", event, self._state, now, reason)

    def _degrade(self, reason):
        self._state = State.DEGRADED
        self._recovery = True
        self._failure_reason = reason

    def next_deadline(self):
        due = self._calendar_deadline()
        deadlines = [x for x in (due, self._health_deadline) if x is not None]
        return min(deadlines) if deadlines else None

    def _calendar_deadline(self):
        self._assert_owner()
        if self._session is None:
            return None
        if self._open:
            return self._start(self._slot) + self._window
        if self._state in (State.COMPUTING, State.PUBLISHING):
            return self._end()
        return self._start(self._next)

    def advance(self, limit: int | None = None):
        """Calendar before external events; bounded batches may yield without skipping slots."""
        self._assert_owner()
        now = self._now()
        done = self._advance(now, limit)
        if done:
            self._expire_health(now)
        return done

    def _advance(self, now, limit=None):
        reactions = 0
        while (due := self._calendar_deadline()) is not None and due <= now:
            if limit is not None and reactions >= limit:
                return False
            if self._open:
                self._cutoff(now, due)
            elif self._state in (State.COMPUTING, State.PUBLISHING):
                self._expire(now, due)
            else:
                self._open_slot(now, due)
            reactions += 1
        return True

    def _expire_health(self, now):
        if self._health_deadline is not None and now >= self._health_deadline:
            self._health_deadline = None
            if self._ready:
                self._ready = False
                if self._failure_reason is None:
                    self._failure_reason = "HEALTH_TIMEOUT"
                self._log("T18", "READINESS", self._state, now, "HEALTH_TIMEOUT")
            return True
        return False

    def _health_value(self, value, now):
        """Validate evidence and compute readiness here, never in the watchdog."""
        required = {*SENSORS, "rest-publisher", "sr-coordinator"}
        if (
            type(value) is not HealthObservation
            or type(value.sequence) is not int
            or value.sequence <= self._health_sequence
            or type(value.observed_at) not in (int, float)
            or not math.isfinite(value.observed_at)
            or value.observed_at < self._health_observed_at
            or not 0 <= now - value.observed_at < HEARTBEAT_TIMEOUT
            or type(value.owner_revision) is not int
            or not 0 <= value.owner_revision <= self._revision
            or type(value.components) is not tuple
            or len(value.components) != len(required)
        ):
            raise ValueError("Invalid/outdated health observation")
        found = {}
        for component in value.components:
            if (
                type(component) is not ComponentHealth
                or type(component.component) is not str
                or component.component not in required
                or component.component in found
                or type(component.generation) is not int
                or component.generation < 1
                or component.generation < self._health_generations.get(component.component, 0)
                or type(component.healthy) is not bool
                or type(component.observed_at) not in (int, float)
                or not math.isfinite(component.observed_at)
                or component.observed_at > value.observed_at
                or component.observed_at < self._health_times.get(component.component, -math.inf)
            ):
                raise ValueError("Invalid component evidence")
            found[component.component] = component
        self._health_sequence = value.sequence
        self._health_observed_at = value.observed_at
        self._health_generations = {key: item.generation for key, item in found.items()}
        self._health_times = {key: item.observed_at for key, item in found.items()}
        self._health_deadline = (
            min(value.observed_at, *(c.observed_at for c in found.values())) + HEARTBEAT_TIMEOUT
        )
        return (
            all(
                item.healthy and now - item.observed_at < HEARTBEAT_TIMEOUT
                for item in found.values()
            )
            and value.owner_revision >= self._health_floor_revision
            and found["rest-publisher"].observed_at >= self._health_floor_time
        )

    def _open_slot(self, now, due):
        source = self._state
        self._slot = self._next  # T04 establishes current k; it need not preexist.
        self._next += 1
        self._values = dict.fromkeys(SENSORS)
        self._frozen = ()
        self._open = True
        self._log("T04", "OPEN", source, now, scheduled=due)

    def _seal(self, cutoff):
        frozen, diagnostics = [], []
        for sensor in SENSORS:
            value = self._values[sensor]
            freshness = (
                Freshness.CONFLICT
                if value is _CONFLICT
                else Freshness.MISSING
                if value is None
                else Freshness.FRESH
            )
            fresh = freshness == Freshness.FRESH
            canonical = value if fresh else None
            self._misses[sensor] = 0 if fresh else self._misses[sensor] + 1
            if fresh:
                self._last[sensor] = self._slot, canonical
            previous = self._last.get(sensor)
            diagnostics.append(
                SensorDiagnostic(
                    sensor,
                    freshness,
                    "FRESH" if fresh else "STALE" if previous else "UNKNOWN",
                    previous[1] if previous else None,
                    previous[0] if previous else None,
                    self._slot - previous[0] if previous else None,
                    cutoff - self._start(previous[0]) if previous else None,
                )
            )
            frozen.append(FrozenInput(sensor, freshness, canonical))
        self._open = False
        self._frozen, self._diagnostics = tuple(frozen), tuple(diagnostics)
        self._sealed_slot = self._slot
        self._quality = (
            "COMPLETE" if all(x.freshness == Freshness.FRESH for x in frozen) else "INCOMPLETE"
        )

    def _resolve(self, evaluation, reason, candidate=None, eligible=False):
        if self._slot in self._results:
            raise RuntimeError("A resolved SlotResult cannot be replaced")
        self._counters["results_resolved"] += 1
        self._results[self._slot] = SlotResult(
            self._session.epoch,
            self._slot,
            self._start(self._slot) + self._window,
            self._frozen,
            self._diagnostics,
            tuple(self._misses.values()),
            self._quality,
            evaluation,
            reason,
            candidate,
            eligible,
        )
        if not eligible:
            self._receipt(Outcome.SUPPRESSED)
        if len(self._results) > 64:
            slot, _result = self._results.popitem(last=False)
            self._receipts.pop(slot, None)

    def _receipt(self, outcome, operation=None):
        counter = {
            Outcome.SUPPRESSED: "suppressed_results",
            Outcome.FAILED: "publication_failures",
            Outcome.UNCONFIRMED: "unconfirmed_outcomes",
        }.get(outcome)
        if counter:
            self._counters[counter] += 1
        self._receipts[self._slot] = Receipt(self._session.epoch, self._slot, operation, outcome)

    def _cutoff(self, now, due):
        source = self._state
        self._seal(due)
        if self._quality == "INCOMPLETE":
            tid = (
                "T10"
                if source == State.DEGRADED
                else "T07"
                if max(self._misses.values()) >= 2
                else "T06"
            )
            self._resolve("NOT_RUN", "INCOMPLETE")
            if tid != "T06":
                self._degrade("INCOMPLETE")
        elif not self._ready:
            tid = "T09"
            self._resolve("NOT_RUN", "NOT_READY")
            self._degrade("NOT_READY")
        else:
            tid = "T08"
            self._state = State.COMPUTING
            self._evaluation = OperationKey(self._session.epoch, self._slot, "EVALUATION")
        self._log(tid, "CUTOFF", source, now, scheduled=due)

    def _expire(self, now, due):
        source = self._state
        if source == State.COMPUTING:
            tid, reason = "T14", "COMPUTE_DEADLINE"
            self._resolve("ERROR", reason)
            self._evaluation = None
        else:
            tid, reason = "T17", "UNCONFIRMED"
            self._receipt(Outcome.UNCONFIRMED, self._publication)
            self._publication = None
        self._ready = False
        self._degrade(reason)
        self._log(tid, "EXPIRE", source, now, reason, due)

    def consider(self, message):
        """An event/reading is considered now, never at its producer/queue timestamp."""
        self._assert_owner()
        now = self._now()
        self._advance(now)
        self._expire_health(now)
        if isinstance(message, ValidatedReading):
            if type(message.generation) is not int or message.generation < 1:
                return self._reject("READING", now, "MALFORMED")
            message = message.reading
        if isinstance(message, Reading):
            transition = self._reading(message, now)
            if self._capture is not None:
                self._capture.admission(message, now, transition)
            return transition
        if not isinstance(message, Event) or not isinstance(message.kind, Kind):
            return self._reject("UNSUPPORTED", now, "MALFORMED_EVENT")
        event, source = message, self._state
        kind = event.kind
        if kind in (Kind.INIT_OK, Kind.INIT_FAIL):
            if (
                source != State.INITIALISING
                or not self._init_pending
                or type(event.attempt) is not int
                or event.attempt != self._attempt
            ):
                return self._reject(kind, now, "STARTUP_CORRELATION")
            self._init_pending = False
            if kind == Kind.INIT_OK:
                self._ready = True
                self._session = SessionInfo(
                    self._bootstrap_epoch, now + self._delta, self._delta, self._window
                )
                self._state = State.COLLECTING
                self._failure_reason = None
                if self._health_required:
                    self._health_deadline = now + HEARTBEAT_TIMEOUT
                return self._log("T01", kind, source, now)
            self._ready = False
            self._failure_reason = "STARTUP_FAILED"
            return self._log("T02", kind, source, now, self._failure_reason)
        if kind == Kind.RETRY:
            if source != State.INITIALISING or self._init_pending:
                return self._reject(kind, now, "NO_RETRY_ENABLED")
            self._attempt += 1
            self._init_pending = True
            return self._log("T03", kind, source, now)
        if kind == Kind.READINESS:
            if (
                self._session is None
                or event.epoch != self._session.epoch
                or type(event.source) is not str
                or self._sources.get(event.source) != event.generation
                or type(event.generation) is not int
            ):
                return self._reject(kind, now, "READINESS_PROVENANCE")
            try:
                ready = (
                    self._health_value(event.value, now) if self._health_required else event.value
                )
                if type(ready) is not bool:
                    raise ValueError("Boolean readiness required")
            except ValueError:
                return self._reject(kind, now, "READINESS_EVIDENCE")
            self._ready = ready
            if ready and self._failure_reason == "HEALTH_TIMEOUT":
                self._failure_reason = None
            return self._log("T18", kind, source, now)
        # Timer events can only be emitted by advance(), never replayed externally.
        if kind in (Kind.OPEN, Kind.CUTOFF, Kind.EXPIRE):
            return self._reject(kind, now, "UNMATCHED_TIMER")
        if (
            self._session is None
            or event.epoch != self._session.epoch
            or type(event.slot) is not int
            or event.slot != self._slot
        ):
            return self._reject(kind, now, "WRONG_CONTEXT")
        if kind in (Kind.EVAL_OK, Kind.EVAL_FAIL):
            if (
                source != State.COMPUTING
                or not self._matches(event.operation, self._evaluation)
                or event.operation is None
                or event.source != "evaluation"
            ):
                return self._reject(kind, now, "EVALUATION_CORRELATION")
            self._evaluation = None
            if kind == Kind.EVAL_FAIL:
                self._ready = False
                self._resolve("ERROR", "COMPUTE_ERROR")
                self._degrade("COMPUTE_ERROR")
                return self._log("T13", kind, source, now, "COMPUTE_ERROR")
            if not self._valid_candidate(event.value):
                self._evaluation = event.operation
                return self._reject(kind, now, "INVALID_EVALUATION")
            if not self._ready:
                self._resolve("READY", "NOT_READY", event.value)
                self._degrade("NOT_READY")
                return self._log("T12", kind, source, now, "NOT_READY")
            self._resolve("READY", "ELIGIBLE", event.value, True)
            self._publication = OperationKey(self._session.epoch, self._slot, "PUBLICATION")
            self._receipt(Outcome.PENDING, self._publication)
            self._state = State.PUBLISHING
            return self._log("T11", kind, source, now)
        if kind in (Kind.PUB_OK, Kind.PUB_FAIL, Kind.CANCEL):
            if (
                source != State.PUBLISHING
                or self._publication is None
                or not self._matches(event.operation, self._publication)
                or self._receipts[self._slot].outcome != Outcome.PENDING
            ):
                return self._reject(kind, now, "PUBLICATION_CORRELATION")
            if kind in (Kind.PUB_FAIL, Kind.CANCEL):
                self._receipt(Outcome.FAILED, self._publication)
                self._publication = None
                self._ready = False
                reason = "CANCELLED" if kind == Kind.CANCEL else "PUBLICATION_FAILED"
                self._degrade(reason)
                return self._log("T16", "PUB_FAIL", source, now, reason)
            result = self._results[self._slot]
            if (
                not self._ready
                or not result.eligible
                or not all(x.freshness == Freshness.FRESH for x in result.inputs)
            ):
                return self._reject(kind, now, "COMMIT_NOT_READY")
            # Last guard/linearization point. No await/callback/clock access until install ends.
            final = self._now()
            if final >= self._end():
                self._advance(final)
                return self._reject(kind, final, "COMMIT_EXPIRED")
            if self._expire_health(final):
                return self._reject(kind, final, "COMMIT_NOT_READY")
            self._snapshot = Snapshot(self._session.epoch, self._slot, result.candidate, final)
            self._receipt(Outcome.SUCCEEDED, self._publication)
            self._publication = None
            self._state = State.COLLECTING
            self._recovery = False
            self._failure_reason = None
            self._commits += 1
            return self._log("T15", kind, source, final)
        return self._reject(kind, now, "UNSUPPORTED_EVENT")

    def _reading(self, reading, now):
        try:
            normalized = decode(TOPICS[reading.sensor_id], reading.encode())
        except (ValueError, KeyError, TypeError, OverflowError):
            return self._reject("READING", now, "MALFORMED_READING")
        if (
            self._session is None
            or normalized.epoch != self._session.epoch
            or self._state not in (State.COLLECTING, State.DEGRADED)
            or not self._open
            or normalized.slot_id != self._slot
        ):
            return self._reject("READING", now, "READING_WINDOW_OR_CONTEXT")
        value = CanonicalReading(normalized.sensor_id, normalized.value, normalized.unit)
        previous = self._values[normalized.sensor_id]
        if previous is None:
            self._values[normalized.sensor_id] = value
        elif previous != value:
            self._values[normalized.sensor_id] = _CONFLICT
        return self._log("T05", "READING", self._state, now)

    def _valid_candidate(self, value):
        return (
            type(value) is Candidate
            and value.policy_id == "demo-threshold-v1"
            and value.city_condition in ("NORMAL", "ALERT")
            and type(value.readings) is tuple
            and value.readings == tuple(x.value for x in self._frozen)
            and all(type(x) is CanonicalReading for x in value.readings)
        )

    @staticmethod
    def _matches(operation, expected):
        return (
            type(operation) is OperationKey
            and type(operation.slot) is int
            and type(operation.ordinal) is int
            and operation == expected
        )

    def evaluation_request(self):
        self._assert_owner()
        return (
            (self._evaluation, tuple(x.value for x in self._frozen)) if self._evaluation else None
        )

    def publication_offer(self):
        self._assert_owner()
        if self._publication is None:
            return None
        return PublishOffer(self._publication, self._results[self._slot].candidate, self._end())

    def commit_status(self, operation):
        self._assert_owner()
        self.advance()
        receipt = (
            self._receipts.get(operation.slot)
            if type(operation) is OperationKey and type(operation.slot) is int
            else None
        )
        return (
            receipt.outcome
            if receipt and self._matches(operation, receipt.operation)
            else Outcome.NOT_RETAINED
        )

    def record_diagnostic(self, diagnostic):
        """Owner-serialized transport accounting, never a miss counter/FSM write."""
        self._assert_owner()
        if (
            type(diagnostic) is not Diagnostic
            or diagnostic.component not in SENSORS
            or type(diagnostic.count) is not int
            or diagnostic.count <= 0
            or not isinstance(diagnostic.reason, Reason)
        ):
            raise ValueError("Invalid transport diagnostic")
        if diagnostic.reason == Reason.BRIDGE_OVERFLOW:
            self._overflows[diagnostic.component] += diagnostic.count
        self._rejections[diagnostic.reason.value] += diagnostic.count
        self._revision += 1

    def view(self):
        self._assert_owner()
        now = self._now()
        self._advance(now)
        self._expire_health(now)
        health = (
            "STARTING"
            if self._state == State.INITIALISING
            else "DEGRADED"
            if self._state == State.DEGRADED
            else "UNAVAILABLE"
            if not self._ready
            else "RECOVERING"
            if self._recovery
            else "WARNING"
            if self._quality == "INCOMPLETE"
            else "OK"
        )
        age = (
            self._slot - self._snapshot.slot if self._snapshot and self._slot is not None else None
        )
        return Observation(
            self._revision,
            self._session,
            self._state,
            self._slot,
            self._open,
            self._ready,
            self._recovery,
            health,
            "PENDING" if self._open else self._quality,
            self._sealed_slot,
            self._diagnostics,
            tuple(self._misses.values()),
            next(reversed(self._results), None),
            self._snapshot,
            age == 0 if age is not None else False,
            age,
            now - self._start(self._snapshot.slot) if self._snapshot else None,
            now,
            self._attempt,
            self._init_pending,
            self._failure_reason,
            Metrics(
                self._counters["slots_opened"],
                self._counters["results_resolved"],
                self._commits,
                self._counters["suppressed_results"],
                self._counters["publication_failures"],
                self._counters["unconfirmed_outcomes"],
                tuple(sorted(self._rejections.items())),
                tuple(self._overflows.items()),
                now - self._boot_time,
            ),
            next(reversed(self._results.values())).data_quality if self._results else None,
        )

    def inspect(self):
        """Trusted test inspection, not the normal snapshot/REST projection."""
        observation = self.view()
        return Inspection(
            observation,
            self._frozen,
            tuple(self._results.values()),
            tuple(self._receipts.values()),
            self._evaluation,
            self._publication,
            tuple(self._transitions),
            self._commits,
        )
