"""Market Breadth — regime classification from 24h price changes.

Computes breadth (up/down counts) and classifies regime as
RISK_ON, RISK_OFF, or RECOVERY.
"""
from typing import Dict, Optional
from math import floor

from ..models.market import MarketBreadth, RegimeClassification


def compute_breadth(
    symbols_24h_change: Dict[str, float],
    min_change_threshold: float = 0.001,
) -> MarketBreadth:
    """Compute market breadth from 24h price changes.

    Args:
        symbols_24h_change: {symbol: price_change_pct} map
        min_change_threshold: minimum abs change to count as up/down
    """
    up = 0
    total = len(symbols_24h_change)
    for change in symbols_24h_change.values():
        if change > min_change_threshold:
            up += 1
    down = total - up
    if total == 0:
        total = 1
    return MarketBreadth(
        up_count=up,
        down_count=down,
        total_count=total,
        up_pct=round(up / total, 4),
        down_pct=round(down / total, 4),
    )


def classify_regime(
    breadth: MarketBreadth,
    threshold: int = 7,
    down_peak: int = 0,
) -> RegimeClassification:
    """Classify market regime based on breadth and historical peak.

    Args:
        breadth: computed market breadth
        threshold: down_count threshold for RISK_ON classification
        down_peak: highest down_count seen (for RECOVERY detection)
    """
    down = breadth.down_count
    total = breadth.total_count

    # Track peak
    if down > down_peak:
        down_peak = down

    recovery_pct = 0.0
    if down_peak > 0:
        recovery_pct = round(1 - (down / down_peak), 4)

    if down <= threshold:
        regime = "RISK_ON"
    elif down_peak > 0 and down < down_peak * 0.5:
        regime = "RECOVERY"
    else:
        regime = "RISK_OFF"

    return RegimeClassification(
        regime=regime,
        breadth=breadth,
        down_peak=down_peak,
        recovery_pct=recovery_pct,
    )
