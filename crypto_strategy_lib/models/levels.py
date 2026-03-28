"""Price level dataclasses — S/R, pivots, ranges, Fibonacci."""
from dataclasses import dataclass


@dataclass
class SRLevel:
    """Support or resistance level from swing-point clustering."""
    price: float
    touches: int
    is_resistance: bool
    last_touch_idx: int = 0


@dataclass
class PivotPoint:
    """A local price extreme (swing high or low)."""
    index: int
    price: float


@dataclass
class RangeZones:
    """Detected price range with zone boundaries."""
    range_high: float
    range_low: float
    midline: float
    lower_zone: float
    upper_zone: float
    range_height: float
    adx_value: float


@dataclass
class FibLevels:
    """Fibonacci retracement and extension levels from an impulse leg."""
    fib_236: float
    fib_382: float
    fib_500: float
    fib_618: float
    fib_786: float
    fib_1000: float
    fib_1618: float
