"""Strategy signal detection result dataclasses.

These represent raw detections — no confidence scoring (consumers add their own).
"""
from dataclasses import dataclass
from typing import Optional

from .levels import SRLevel


@dataclass
class TRAXDetection:
    """N-day rolling extreme detection result."""
    symbol: str
    direction: str          # "LONG" or "SHORT"
    extreme_type: str       # "N_DAY_LOW" or "N_DAY_HIGH"
    anchor_price: float
    current_price: float
    momentum_7d: float
    lookback_days: int


@dataclass
class CCIDivergence:
    """CCI divergence detection at pivot extremes."""
    side: str               # "BUY" or "SELL"
    divergence_type: str    # "BULLISH" or "BEARISH"
    entry_idx: int
    ref_idx: int
    cci_at_entry: float
    cci_at_ref: float


@dataclass
class ImpulseLeg:
    """Detected impulse leg for Fibonacci analysis."""
    direction: str          # "LONG" or "SHORT"
    start_price: float
    end_price: float
    impulse_range: float
    adx_value: float


@dataclass
class BreakoutDetection:
    """S/R level breakout detection result."""
    level: SRLevel
    break_direction: str        # "ABOVE" or "BELOW"
    break_distance_atr: float
    current_price: float
    atr_value: float


@dataclass
class FadeSignal:
    """Stop-hunt fade signal with bracket levels."""
    direction: str              # "LONG" or "SHORT"
    level: SRLevel
    entry_price: float
    stop_loss: float
    take_profit: float


@dataclass
class RangeSignal:
    """Range zone entry signal."""
    direction: str          # "LONG" or "SHORT"
    zone: str               # "LOWER_ZONE" or "UPPER_ZONE"
    zones: 'RangeZones'

    def __post_init__(self):
        from .levels import RangeZones  # noqa: avoid circular at module level
