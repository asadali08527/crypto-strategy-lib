"""Support / Resistance detection via swing-point clustering.

Pure geometry on price data. No datetime dependency, no external imports.
"""
from typing import List

from ..models.levels import SRLevel


def find_swing_points(
    highs: List[float],
    lows: List[float],
    window: int = 3,
) -> tuple[list[tuple[int, float]], list[tuple[int, float]]]:
    """Return (swing_highs, swing_lows) as (index, price) pairs."""
    swing_highs: list[tuple[int, float]] = []
    swing_lows: list[tuple[int, float]] = []
    for i in range(window, len(highs) - window):
        is_high = all(highs[i] >= highs[i + d] for d in range(-window, window + 1) if d != 0)
        if is_high:
            swing_highs.append((i, highs[i]))
        is_low = all(lows[i] <= lows[i + d] for d in range(-window, window + 1) if d != 0)
        if is_low:
            swing_lows.append((i, lows[i]))
    return swing_highs, swing_lows


def cluster_levels(
    points: list[tuple[int, float]],
    tolerance_pct: float = 0.005,
    min_touches: int = 2,
) -> List[SRLevel]:
    """Cluster nearby price points into S/R levels."""
    if not points:
        return []
    sorted_pts = sorted(points, key=lambda x: x[1])
    clusters: list[list[tuple[int, float]]] = []
    current: list[tuple[int, float]] = [sorted_pts[0]]

    for pt in sorted_pts[1:]:
        ref_price = current[0][1]
        if ref_price == 0:
            current.append(pt)
            continue
        if abs(pt[1] - ref_price) / ref_price <= tolerance_pct:
            current.append(pt)
        else:
            clusters.append(current)
            current = [pt]
    clusters.append(current)

    levels: List[SRLevel] = []
    for cluster in clusters:
        if len(cluster) < min_touches:
            continue
        avg_price = sum(p for _, p in cluster) / len(cluster)
        last_idx = max(i for i, _ in cluster)
        levels.append(SRLevel(
            price=avg_price,
            touches=len(cluster),
            is_resistance=False,  # caller determines
            last_touch_idx=last_idx,
        ))
    return levels


def detect_sr_levels(
    highs: List[float],
    lows: List[float],
    closes: List[float],
    swing_window: int = 3,
    tolerance_pct: float = 0.005,
    min_touches: int = 2,
) -> List[SRLevel]:
    """Detect support and resistance levels from OHLC data."""
    swing_highs, swing_lows = find_swing_points(highs, lows, swing_window)

    resistance = cluster_levels(swing_highs, tolerance_pct, min_touches)
    for lv in resistance:
        lv.is_resistance = True

    support = cluster_levels(swing_lows, tolerance_pct, min_touches)
    for lv in support:
        lv.is_resistance = False

    all_levels = resistance + support
    all_levels.sort(key=lambda lv: lv.touches, reverse=True)
    return all_levels
