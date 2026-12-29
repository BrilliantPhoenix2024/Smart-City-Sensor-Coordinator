"""Approved demo-threshold-v1 policy; no calibrated/regulatory threshold claim."""

from .messages import Candidate, CanonicalReading

SENSORS = ("traffic", "air_quality", "noise")


def demo_policy(readings: tuple[CanonicalReading, ...]) -> Candidate:
    if tuple(r.sensor_id for r in readings) != SENSORS:
        raise ValueError("Policy requires the complete canonical sensor-ordered tuple")
    traffic, air, noise = readings
    alert = traffic.value >= 20 or air.value >= 35 or noise.value >= 70
    return Candidate("demo-threshold-v1", "ALERT" if alert else "NORMAL", readings)
