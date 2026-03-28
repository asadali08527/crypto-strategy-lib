"""Market breadth and regime classification models."""
from dataclasses import dataclass
from math import floor


@dataclass
class MarketBreadth:
    """Market breadth computed from 24h price changes."""
    up_count: int
    down_count: int
    total_count: int
    up_pct: float
    down_pct: float


@dataclass
class RegimeClassification:
    """Market regime classification result."""
    regime: str             # "RISK_ON", "RISK_OFF", "RECOVERY"
    breadth: MarketBreadth
    down_peak: int
    recovery_pct: float
