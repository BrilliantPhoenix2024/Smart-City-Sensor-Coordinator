"""Synthetic noise in dB, not calibrated acoustic measurements."""

from random import Random


def readings(seed: int):
    """Yield independent uniform 40..90 values rounded to one decimal."""
    rng = Random(seed)
    while True:
        yield round(rng.uniform(40, 90), 1)
