"""StopHunt Brackets — breakout detection and fade signal computation.

Detects S/R level breakouts and validates whether they should be faded
(counter-trend stop-hunt) with EMA trend filter.
"""
from typing import Optional

from ..models.levels import SRLevel
from ..models.signals import BreakoutDetection, FadeSignal


def detect_breakout(
    current_close: float,
    level: SRLevel,
    atr_value: float,
    confirm_threshold: float = 0.2,
) -> Optional[BreakoutDetection]:
    """Detect if price has broken an S/R level by ATR * threshold."""
    price_diff = current_close - level.price
    break_dist = abs(price_diff)

    if break_dist < atr_value * confirm_threshold:
        return None

    if level.is_resistance and price_diff > 0:
        direction = "ABOVE"
    elif not level.is_resistance and price_diff < 0:
        direction = "BELOW"
    else:
        return None

    return BreakoutDetection(
        level=level,
        break_direction=direction,
        break_distance_atr=break_dist / atr_value if atr_value > 0 else 0,
        current_price=current_close,
        atr_value=atr_value,
    )


def validate_fade(
    breakout: BreakoutDetection,
    ema_50: float,
) -> bool:
    """Validate whether a breakout should be faded (counter-trend only).

    Fade resistance breakouts only in downtrend (price < EMA).
    Fade support breakouts only in uptrend (price > EMA).
    """
    if breakout.break_direction == "ABOVE":
        # Broke resistance — fade only if downtrend
        return breakout.current_price < ema_50
    else:
        # Broke support — fade only if uptrend
        return breakout.current_price > ema_50


def compute_bracket_levels(
    breakout: BreakoutDetection,
    entry_offset_atr: float = 0.05,
    stop_atr: float = 0.3,
    rr_target: float = 4.0,
) -> Optional[FadeSignal]:
    """Compute entry, SL, TP for a stop-hunt fade.

    Stop loss is placed relative to the entry price (not current price)
    to keep risk proportional to ATR regardless of breakout distance.
    Returns None if computed TP would be non-positive.
    """
    level = breakout.level
    atr_val = breakout.atr_value

    if breakout.break_direction == "ABOVE":
        # Fade resistance breakout → SHORT
        direction = "SHORT"
        entry = level.price + atr_val * entry_offset_atr
        sl = entry + atr_val * stop_atr
        risk = atr_val * stop_atr
        tp = entry - risk * rr_target
    else:
        # Fade support breakout → LONG
        direction = "LONG"
        entry = level.price - atr_val * entry_offset_atr
        sl = entry - atr_val * stop_atr
        risk = atr_val * stop_atr
        tp = entry + risk * rr_target

    # Sanity: TP must be positive
    if tp <= 0 or entry <= 0:
        return None

    return FadeSignal(
        direction=direction,
        level=level,
        entry_price=entry,
        stop_loss=sl,
        take_profit=tp,
    )
