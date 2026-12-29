"""Pure JSON projections of one immutable owner observation; no snapshot cache."""

from dataclasses import asdict

from smart_city.coordinator.messages import Observation
from smart_city.coordinator.policy import SENSORS
from smart_city.sensors.protocol import UNITS


def envelope(view: Observation):
    snapshot = view.snapshot
    reasons = {x.reason.value for x in view.sensors if x.reason != "FRESH"}
    if not view.ready:
        reasons.add("NOT_READY")
    if view.recovery_pending:
        reasons.add("RECOVERY_INCOMPLETE")
    if view.failure_reason:
        reasons.add(view.failure_reason)
    return {
        "schema_version": "1.0",
        "owner_revision": view.revision,
        "epoch": view.session.epoch if view.session else None,
        "observed_slot": view.slot,
        "last_resolved_slot": view.last_resolved_slot,
        "fsm_state": view.state.value,
        "ready": view.ready,
        "recovery_pending": view.recovery_pending,
        "health": view.health,
        "current_data_quality": view.current_quality,
        "last_result_data_quality": view.last_result_data_quality,
        "reasons": sorted(reasons),
        "snapshot": {
            "epoch": snapshot.epoch,
            "slot": snapshot.slot,
            **asdict(snapshot.candidate),
        }
        if snapshot
        else None,
        "snapshot_is_current": view.snapshot_is_current,
        "snapshot_age_slots": view.snapshot_age_slots,
        "snapshot_age_seconds": view.snapshot_age_seconds,
    }


def sensors(view: Observation):
    sealed = {x.sensor_id: x for x in view.sensors}
    result = []
    for sensor, misses in zip(SENSORS, view.misses, strict=True):
        diagnostic = sealed.get(sensor)
        source = diagnostic.source_slot if diagnostic else None
        # A previous sealed FRESH value is never fresh for a new unsealed slot.
        current = view.sealed_slot == view.slot and view.slot is not None
        result.append(
            {
                "sensor_id": sensor,
                "unit": UNITS[sensor],
                "sealed_slot": view.sealed_slot,
                "freshness": diagnostic.status
                if diagnostic and current
                else "PENDING"
                if view.open
                else "UNKNOWN",
                "sealed_freshness": diagnostic.status if diagnostic else "UNKNOWN",
                "reason": diagnostic.reason.value if diagnostic else "MISSING",
                "misses_through_sealed_slot": misses,
                "last_valid_value": diagnostic.last_value.value
                if diagnostic and diagnostic.last_value
                else None,
                "source_slot": source,
                "age_slots": view.slot - source if source is not None else None,
                "age_seconds": view.observed_at
                - (view.session.origin + source * view.session.delta)
                if source is not None
                else None,
            }
        )
    return result


def project(view: Observation, kind: str, sensor_id: str | None = None):
    body = envelope(view)
    status = 200
    if kind == "city":
        status = 200 if view.snapshot else 503
    elif kind == "health":
        status = 200 if view.ready and view.health in ("OK", "WARNING") else 503
    elif kind == "sensors":
        body["sensors"] = sensors(view)
    elif kind == "sensor":
        body["sensor"] = next((x for x in sensors(view) if x["sensor_id"] == sensor_id), None)
        if body["sensor"] is None:
            status, body["error"] = 404, "UNKNOWN_SENSOR"
    elif kind == "metrics":
        metrics = asdict(view.metrics)
        for field in ("rejections_by_reason", "bridge_overflows_by_sensor"):
            metrics[field] = dict(metrics[field])
        body["metrics"] = metrics
    else:
        raise ValueError("Unknown internal read kind")
    return status, body


def unavailable(reason="SERVICE_UNAVAILABLE"):
    """No fabricated owner observation when a mailbox round trip is unavailable."""
    return {
        "schema_version": "1.0",
        "owner_revision": None,
        "epoch": None,
        "observed_slot": None,
        "last_resolved_slot": None,
        "fsm_state": None,
        "ready": None,
        "recovery_pending": None,
        "health": "UNAVAILABLE",
        "current_data_quality": "UNKNOWN",
        "last_result_data_quality": None,
        "reasons": [reason],
        "snapshot": None,
        "snapshot_is_current": False,
        "snapshot_age_slots": None,
        "snapshot_age_seconds": None,
    }
