"""Strategy signal detectors — pure computation, no I/O."""

from .trax import detect_extremes, compute_momentum
from .cci_divergence import (
    find_pivot_lows, find_pivot_highs,
    detect_cci_divergence, compute_sl_tp,
)
from .fib_pullback import (
    find_impulse_leg, compute_fib_levels,
    check_macd_confirmation, is_at_fib_618,
)
from .range_midline import detect_range, detect_zone_entry
from .market_breadth import compute_breadth, classify_regime
from .stop_hunt import detect_breakout, validate_fade, compute_bracket_levels

__all__ = [
    "detect_extremes", "compute_momentum",
    "find_pivot_lows", "find_pivot_highs",
    "detect_cci_divergence", "compute_sl_tp",
    "find_impulse_leg", "compute_fib_levels",
    "check_macd_confirmation", "is_at_fib_618",
    "detect_range", "detect_zone_entry",
    "compute_breadth", "classify_regime",
    "detect_breakout", "validate_fade", "compute_bracket_levels",
]
