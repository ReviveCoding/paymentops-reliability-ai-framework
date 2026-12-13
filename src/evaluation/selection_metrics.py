"""Selection inputs are bounded measurements. Zero is a valid measurement."""
from __future__ import annotations

import math
from numbers import Real


def valid_rate(value: object) -> bool:
    return (isinstance(value, Real) and not isinstance(value, bool)
            and 0.0 <= value <= 1.0 and math.isfinite(value))


def rate_or(value: object, fallback: float) -> float:
    return float(value) if valid_rate(value) else fallback


def meets_baseline(candidate: dict, baseline: dict, key: str, *,
                   lower: bool = False, fraction: float = 1.0) -> bool:
    """Do not let an absent baseline or candidate satisfy a constraint."""
    actual, reference = candidate.get(key), baseline.get(key)
    if not valid_rate(actual) or not valid_rate(reference):
        return False
    return bool(actual <= reference if lower else actual >= reference * fraction)
