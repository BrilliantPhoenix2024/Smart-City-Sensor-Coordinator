"""Bounded in-memory capture of immutable observations; serialization is post-run."""

from dataclasses import asdict


class Capture:
    def __init__(self, event_limit=8192, http_limit=4096):
        if event_limit < 1 or http_limit < 1:
            raise ValueError("Capture bounds must be positive")
        self.events = []
        self.http = []
        self.event_limit, self.http_limit = event_limit, http_limit
        self.lost = 0

    def event(self, kind, value):
        if len(self.events) >= self.event_limit:
            self.lost += 1
        else:
            self.events.append((kind, value))

    def transition(
        self,
        transition,
        session,
        frozen,
        diagnostics,
        misses,
        result,
        snapshot,
        revision,
        ready,
        recovery_pending,
    ):
        # All values are immutable; no clock, I/O, callback delegation or owner mutation.
        self.event(
            "transition",
            (
                transition,
                session,
                frozen,
                diagnostics,
                misses,
                result,
                snapshot,
                revision,
                ready,
                recovery_pending,
            ),
        )

    def phase(self, kind, key, time):
        self.event(kind, (key, time))

    def sensor(self, value):
        self.event(
            "sensor",
            (value["reading"], value["outcome"], value["injected_delay"], value["release_offset"]),
        )

    def admission(self, reading, time, transition):
        self.event("admission", (reading, time, transition.id, transition.reason))

    def response(self, row):
        if len(self.http) >= self.http_limit:
            self.lost += 1
        else:
            self.http.append(row)

    def serialize(self):
        result = []
        for kind, value in self.events:
            if kind == "transition":
                (
                    t,
                    session,
                    frozen,
                    diagnostics,
                    misses,
                    slot_result,
                    snapshot,
                    revision,
                    ready,
                    recovery_pending,
                ) = value
                result.append(
                    {
                        "kind": kind,
                        "transition": asdict(t),
                        "session": asdict(session) if session else None,
                        "frozen": [asdict(x) for x in frozen],
                        "sensors": [asdict(x) for x in diagnostics],
                        "misses": misses,
                        "result": asdict(slot_result) if slot_result else None,
                        "snapshot": asdict(snapshot) if snapshot else None,
                        "owner_revision": revision,
                        "ready": ready,
                        "recovery_pending": recovery_pending,
                    }
                )
            elif kind == "sensor":
                reading, outcome, delay, offset = value
                result.append(
                    {
                        "kind": kind,
                        "reading": asdict(reading),
                        "outcome": outcome,
                        "injected_delay": delay,
                        "release_offset": offset,
                    }
                )
            elif kind == "admission":
                reading, time, tid, reason = value
                result.append(
                    {
                        "kind": kind,
                        "reading": asdict(reading),
                        "time": time,
                        "transition_id": tid,
                        "reason": reason,
                    }
                )
            else:
                key, time = value
                result.append({"kind": kind, "operation": asdict(key), "time": time})
        return result
