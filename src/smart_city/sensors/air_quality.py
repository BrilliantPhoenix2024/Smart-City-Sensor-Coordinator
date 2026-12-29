"""Synthetic PM2.5 in ug/m3, not calibrated air-quality measurements."""

from random import Random


def readings(seed: int):
    """Yield independent uniform 0..60 values rounded to one decimal."""
    rng = Random(seed)
    while True:
        yield round(rng.uniform(0, 60), 1)
