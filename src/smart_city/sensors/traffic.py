"""Synthetic traffic counts, not calibrated urban measurements."""

from random import Random


def readings(seed: int):
    """Draw one independent integer per logical slot, including silent slots."""
    rng = Random(seed)
    while True:
        yield rng.randint(0, 30)
