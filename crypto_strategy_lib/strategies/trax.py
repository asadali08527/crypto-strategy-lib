"""TRAX — N-day rolling extreme detection.

Detects when price is at or near N-day highs/lows for mean-reversion entries.
Pure computation: takes OHLCV arrays, returns detection dataclasses.
"""
from typing import List, Optional

from ..ta.indicators import rolling_min, rolling_max
from ..models.signals import TRAXDetection


def compute_momentum(closes: List[float], period: int = 7) -> Optional[float]:
    """7-day price momentum ratio: (close_now / close_past) - 1."""
    if len(closes) < period + 1:
        return None
    past = closes[-(period + 1)]
    now = closes[-1]
    if past == 0:
        return None
    return (now / past) - 1


def detect_extremes(
    highs: List[float],
    lows: List[float],
    closes: List[float],
    lookback_days: int = 30,
    near_threshold: float = 0.005,
    symbol: str = "",
) -> List[TRAXDetection]:
    """Detect N-day rolling extremes.

    Returns all detections (LONG at N-day low, SHORT at N-day high).
    No confidence scoring — consumers add their own.
    """
    if len(closes) < lookback_days:
        return []

    r_min = rolling_min(lows, lookback_days)
    r_max = rolling_max(highs, lookback_days)
    momentum = compute_momentum(closes)
    if momentum is None:
        return []

    current = closes[-1]
    low_val = r_min[-1]
    high_val = r_max[-1]

    if low_val is None or high_val is None or current <= 0:
        return []

    detections: List[TRAXDetection] = []

    # At N-day low → LONG signal (mean-reversion buy-the-dip)
    if current <= low_val * (1 + near_threshold):
        detections.append(TRAXDetection(
            symbol=symbol,
            direction="LONG",
            extreme_type="N_DAY_LOW",
            anchor_price=low_val,
            current_price=current,
            momentum_7d=momentum,
            lookback_days=lookback_days,
        ))

    # At N-day high → SHORT signal (sell-the-rip)
    if current >= high_val * (1 - near_threshold):
        detections.append(TRAXDetection(
            symbol=symbol,
            direction="SHORT",
            extreme_type="N_DAY_HIGH",
            anchor_price=high_val,
            current_price=current,
            momentum_7d=momentum,
            lookback_days=lookback_days,
        ))

    return detections
