"""Range Midline Reversion — range detection and zone entry signals.

Detects ranging markets via ADX filter, then identifies zone entries
for mean-reversion trades.
"""
from typing import List, Optional

from ..ta.indicators import adx as compute_adx
from ..models.levels import RangeZones
from ..models.signals import RangeSignal


def detect_range(
    highs: List[float],
    lows: List[float],
    closes: List[float],
    range_bars: int = 50,
    adx_max: float = 35.0,
) -> Optional[RangeZones]:
    """Detect ranging market: ADX <= adx_max over range_bars.

    Returns RangeZones if ranging, None if trending.
    """
    if len(closes) < range_bars:
        return None

    rh = highs[-range_bars:]
    rl = lows[-range_bars:]
    rc = closes[-range_bars:]

    range_high = max(rh)
    range_low = min(rl)
    if range_high <= range_low:
        return None

    adx_vals = compute_adx(rh, rl, rc)
    recent_adx = [v for v in adx_vals if v is not None]
    if not recent_adx:
        return None
    avg_adx = sum(recent_adx[-5:]) / len(recent_adx[-5:])
    if avg_adx > adx_max:
        return None

    range_height = range_high - range_low
    midline = (range_high + range_low) / 2
    lower_zone = range_low + range_height * 0.25
    upper_zone = range_high - range_height * 0.25

    return RangeZones(
        range_high=range_high,
        range_low=range_low,
        midline=midline,
        lower_zone=lower_zone,
        upper_zone=upper_zone,
        range_height=range_height,
        adx_value=avg_adx,
    )


def detect_zone_entry(
    closes: List[float],
    zones: RangeZones,
) -> Optional[RangeSignal]:
    """Detect if current price entered upper or lower zone from outside.

    Requires at least 2 closes to detect the transition.
    """
    if len(closes) < 2:
        return None

    current = closes[-1]
    prev = closes[-2]

    # BUY: price enters lower zone from above
    if current <= zones.lower_zone and prev > zones.lower_zone:
        return RangeSignal(direction="LONG", zone="LOWER_ZONE", zones=zones)

    # SELL: price enters upper zone from below
    if current >= zones.upper_zone and prev < zones.upper_zone:
        return RangeSignal(direction="SHORT", zone="UPPER_ZONE", zones=zones)

    return None
