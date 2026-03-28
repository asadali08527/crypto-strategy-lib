"""CCI Divergence detection at pivot extremes.

Finds bullish/bearish CCI divergences for short-term reversal entries.
Pure computation: takes OHLCV arrays, returns detection dataclasses.
"""
from typing import List, Optional, Tuple

from ..ta.indicators import cci as compute_cci
from ..models.levels import PivotPoint
from ..models.signals import CCIDivergence


def find_pivot_lows(lows: List[float], lookback: int = 3) -> List[PivotPoint]:
    """Find local minima using windowed comparison."""
    pivots = []
    for i in range(lookback, len(lows) - lookback):
        window = lows[i - lookback: i + lookback + 1]
        if lows[i] == min(window):
            pivots.append(PivotPoint(index=i, price=lows[i]))
    return pivots


def find_pivot_highs(highs: List[float], lookback: int = 3) -> List[PivotPoint]:
    """Find local maxima using windowed comparison."""
    pivots = []
    for i in range(lookback, len(highs) - lookback):
        window = highs[i - lookback: i + lookback + 1]
        if highs[i] == max(window):
            pivots.append(PivotPoint(index=i, price=highs[i]))
    return pivots


def detect_cci_divergence(
    highs: List[float],
    lows: List[float],
    closes: List[float],
    cci_period: int = 20,
    pivot_lookback: int = 3,
    bullish_threshold: float = -50.0,
    bearish_threshold: float = 50.0,
) -> Optional[CCIDivergence]:
    """Detect CCI divergence at pivot extremes.

    Bullish: price makes lower-low, CCI makes higher-low (below threshold).
    Bearish: price makes higher-high, CCI makes lower-high (above threshold).
    """
    cci_vals = compute_cci(highs, lows, closes, cci_period)

    # Bullish divergence
    pivot_lows = find_pivot_lows(lows, pivot_lookback)
    if len(pivot_lows) >= 2:
        p1, p2 = pivot_lows[-2], pivot_lows[-1]
        p1_cci = cci_vals[p1.index] if p1.index < len(cci_vals) else None
        p2_cci = cci_vals[p2.index] if p2.index < len(cci_vals) else None
        if (p1_cci is not None and p2_cci is not None
                and p2.price < p1.price
                and p2_cci > p1_cci
                and p2_cci < bullish_threshold):
            return CCIDivergence(
                side="BUY",
                divergence_type="BULLISH",
                entry_idx=p2.index,
                ref_idx=p1.index,
                cci_at_entry=p2_cci,
                cci_at_ref=p1_cci,
            )

    # Bearish divergence
    pivot_highs = find_pivot_highs(highs, pivot_lookback)
    if len(pivot_highs) >= 2:
        p1, p2 = pivot_highs[-2], pivot_highs[-1]
        p1_cci = cci_vals[p1.index] if p1.index < len(cci_vals) else None
        p2_cci = cci_vals[p2.index] if p2.index < len(cci_vals) else None
        if (p1_cci is not None and p2_cci is not None
                and p2.price > p1.price
                and p2_cci < p1_cci
                and p2_cci > bearish_threshold):
            return CCIDivergence(
                side="SELL",
                divergence_type="BEARISH",
                entry_idx=p2.index,
                ref_idx=p1.index,
                cci_at_entry=p2_cci,
                cci_at_ref=p1_cci,
            )

    return None


def compute_sl_tp(
    side: str,
    entry_price: float,
    highs: List[float],
    lows: List[float],
    entry_idx: int,
    ref_idx: int,
    atr_value: float,
    sl_atr_mult: float = 0.12,
    tp_rr: float = 1.8,
) -> Tuple[float, float]:
    """Compute stop-loss and take-profit for a CCI divergence signal."""
    if side == "BUY":
        sl = min(lows[entry_idx], lows[ref_idx]) - atr_value * sl_atr_mult
        risk = entry_price - sl
        if risk <= 0:
            # Fallback: use ATR-based stop
            sl = entry_price - atr_value * sl_atr_mult
            risk = atr_value * sl_atr_mult
        tp = entry_price + risk * tp_rr
    else:
        sl = max(highs[entry_idx], highs[ref_idx]) + atr_value * sl_atr_mult
        risk = sl - entry_price
        if risk <= 0:
            # Fallback: use ATR-based stop
            sl = entry_price + atr_value * sl_atr_mult
            risk = atr_value * sl_atr_mult
        tp = entry_price - risk * tp_rr
        # Ensure TP stays positive
        if tp <= 0:
            tp = entry_price * 0.01  # minimal floor — caller should filter
    return sl, tp
