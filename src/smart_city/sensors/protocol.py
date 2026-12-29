"""Strict wire decoding; slot admission and conflict selection belong to the future owner."""

import json
import math
import sys
from dataclasses import asdict, dataclass
from functools import cache
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

UNITS = {"traffic": "vehicles/slot", "air_quality": "ug/m3", "noise": "dB"}
TOPICS = {sensor: f"smartcity/sensors/{sensor}/readings" for sensor in UNITS}


@cache
def validator():
    """Load the unchanged approved document installed as wheel data (no second schema)."""
    path = Path(sys.prefix) / "share/smart-city-sensor-coordinator/sensor_reading.schema.json"
    schema = json.loads(path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


@dataclass(frozen=True)
class Reading:
    epoch: str
    slot_id: int
    sensor_id: str
    sequence: int
    value: int | float
    unit: str
    schema_version: str = "1.0"

    def encode(self) -> bytes:
        payload = json.dumps(asdict(self), allow_nan=False, separators=(",", ":")).encode()
        decode(TOPICS[self.sensor_id], payload)
        return payload


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _constant(_value):
    raise ValueError("Non-finite JSON constant")


def decode(topic: str, payload: bytes, *, retained: bool = False) -> Reading:
    """Validate byte/JSON/schema/topic rules without asserting current-epoch admission."""
    if retained or not isinstance(payload, bytes) or len(payload) > 1024:
        raise ValueError("Retained or oversized/non-byte payload")
    try:
        data = json.loads(
            payload.decode("utf-8"), object_pairs_hook=_object, parse_constant=_constant
        )
        validator().validate(data)
        if topic != TOPICS[data["sensor_id"]]:
            raise ValueError("Topic/identity mismatch")
        if not math.isfinite(data["value"]):
            raise ValueError("Non-finite value")
        data["slot_id"] = int(data["slot_id"])
        data["sequence"] = int(data["sequence"])
        if data["sensor_id"] == "traffic":
            data["value"] = int(data["value"])
        return Reading(**data)
    except (UnicodeError, ValueError, ValidationError, RecursionError, OverflowError) as error:
        raise ValueError("Invalid sensor reading") from error
