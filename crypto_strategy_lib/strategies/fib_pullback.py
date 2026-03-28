"""Fibonacci Pullback 1.618 — impulse leg detection and Fibonacci levels.

Detects impulse legs via ADX, computes Fibonacci retracement/extension levels,
and checks MACD confirmation for pullback entries.
"""
from typing import List, Optional

from ..ta.indicators import adx as compute_adx, macd as compute_macd
from ..models.signals import ImpulseLeg
from ..models.levels import FibLevels


def find_impulse_leg(
    highs: List[float],
    lows: List[float],
    closes: List[float],
    adx_values: List[Optional[float]],
    lookback: int = 60,
    min_adx: float = 25.0,
    min_move_pct: float = 0.03,
) -> Optional[ImpulseLeg]:
    """Find the most recent impulse leg with ADX confirmation."""
    if len(closes) < lookback:
        return None

    recent_adx = [v for v in adx_values[-lookback:] if v is not None]
    if not recent_adx:
        return None
    avg_adx = sum(recent_adx[-10:]) / len(recent_adx[-10:]) if recent_adx[-10:] else 0
    if avg_adx < min_adx:
        return None

    window_highs = highs[-lookback:]
    window_lows = lows[-lookback:]

    recent_high = max(window_highs)
    recent_low = min(window_lows)
    high_idx = len(window_highs) - 1 - window_highs[::-1].index(recent_high)
    low_idx = len(window_lows) - 1 - window_lows[::-1].index(recent_low)

    impulse_range = recent_high - recent_low
    mid_price = (recent_high + recent_low) / 2
    if mid_price == 0 or impulse_range / mid_price < min_move_pct:
        return None

    if high_idx > low_idx:
        return ImpulseLeg(
            direction="LONG",
            start_price=recent_low,
            end_price=recent_high,
            impulse_range=impulse_range,
            adx_value=avg_adx,
        )
    else:
        return ImpulseLeg(
            direction="SHORT",
            start_price=recent_high,
            end_price=recent_low,
            impulse_range=impulse_range,
            adx_value=avg_adx,
        )


def compute_fib_levels(impulse: ImpulseLeg) -> FibLevels:
    """Calculate Fibonacci retracement and extension levels from impulse leg."""
    r = impulse.impulse_range
    if impulse.direction == "LONG":
        end = impulse.end_price
        start = impulse.start_price
        return FibLevels(
            fib_236=end - r * 0.236,
            fib_382=end - r * 0.382,
            fib_500=end - r * 0.500,
            fib_618=end - r * 0.618,
            fib_786=end - r * 0.786,
            fib_1000=start,
            fib_1618=start + r * 1.618,
        )
    else:
        end = impulse.end_price
        start = impulse.start_price
        return FibLevels(
            fib_236=end + r * 0.236,
            fib_382=end + r * 0.382,
            fib_500=end + r * 0.500,
            fib_618=end + r * 0.618,
            fib_786=end + r * 0.786,
            fib_1000=start,
            fib_1618=start - r * 1.618,
        )


def check_macd_confirmation(
    closes: List[float],
    direction: str,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
    lookback_candles: int = 3,
) -> bool:
    """Check if MACD confirms the direction within recent candles."""
    if len(closes) < 30:
        return False
    macd_line, signal_line, _ = compute_macd(closes, fast, slow, signal)
    for i in range(-lookback_candles, 0):
        idx = len(macd_line) + i
        if idx < 1:
            continue
        m_now = macd_line[idx]
        m_prev = macd_line[idx - 1]
        s_now = signal_line[idx]
        s_prev = signal_line[idx - 1]
        if any(v is None for v in [m_now, m_prev, s_now, s_prev]):
            continue
        if direction == "LONG" and m_prev <= s_prev and m_now > s_now:
            return True
        if direction == "SHORT" and m_prev >= s_prev and m_now < s_now:
            return True
    return False


def is_at_fib_618(
    current_close: float,
    prior_close: float,
    fib_618: float,
    direction: str,
    tolerance: float = 0.002,
) -> bool:
    """Check if price has pulled back to the 0.618 level."""
    if direction == "LONG":
        return prior_close > fib_618 and current_close <= fib_618 * (1 + tolerance)
    else:
        return prior_close < fib_618 and current_close >= fib_618 * (1 - tolerance)
