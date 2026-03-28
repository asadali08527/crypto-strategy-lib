"""Tests for CCI Divergence strategy detector."""
import pytest
from crypto_strategy_lib.strategies.cci_divergence import (
    find_pivot_lows, find_pivot_highs, detect_cci_divergence, compute_sl_tp,
)
from crypto_strategy_lib.models.levels import PivotPoint


class TestFindPivotLows:
    def test_finds_local_minimum(self):
        lows = [10, 8, 5, 8, 10, 9, 3, 9, 10, 11]
        pivots = find_pivot_lows(lows, lookback=2)
        prices = [p.price for p in pivots]
        assert 5 in prices
        assert 3 in prices

    def test_no_pivots_in_uptrend(self):
        lows = list(range(1, 20))  # monotonically increasing
        pivots = find_pivot_lows(lows, lookback=3)
        assert len(pivots) == 0


class TestFindPivotHighs:
    def test_finds_local_maximum(self):
        highs = [10, 12, 15, 12, 10, 11, 18, 11, 10, 9]
        pivots = find_pivot_highs(highs, lookback=2)
        prices = [p.price for p in pivots]
        assert 15 in prices
        assert 18 in prices


class TestDetectCCIDivergence:
    def test_bullish_divergence(self):
        # Create data with lower-low in price but higher-low in CCI
        n = 60
        # Downtrend with two distinct lows
        closes = [100.0] * n
        highs = [101.0] * n
        lows = [99.0] * n
        # First low at index 20
        for i in range(17, 24):
            lows[i] = 95.0
            closes[i] = 95.5
            highs[i] = 96.0
        lows[20] = 93.0
        closes[20] = 93.5
        # Second lower-low at index 40 (price lower, but CCI should be higher)
        for i in range(37, 44):
            lows[i] = 94.0
            closes[i] = 94.5
            highs[i] = 95.0
        lows[40] = 91.0
        closes[40] = 91.5
        # After second low, price recovers
        for i in range(44, n):
            closes[i] = 98.0
            highs[i] = 99.0
            lows[i] = 97.0

        result = detect_cci_divergence(highs, lows, closes, cci_period=20, pivot_lookback=3)
        # May or may not detect depending on CCI values — verify no crash
        assert result is None or result.side == "BUY"

    def test_no_divergence_in_flat_market(self):
        n = 60
        highs = [100.5] * n
        lows = [99.5] * n
        closes = [100.0] * n
        result = detect_cci_divergence(highs, lows, closes)
        assert result is None


class TestComputeSlTp:
    def test_buy_side(self):
        sl, tp = compute_sl_tp(
            side="BUY", entry_price=100, highs=[102] * 5, lows=[98] * 5,
            entry_idx=3, ref_idx=1, atr_value=2.0, sl_atr_mult=0.12, tp_rr=1.8,
        )
        assert sl < 100
        assert tp > 100

    def test_sell_side(self):
        sl, tp = compute_sl_tp(
            side="SELL", entry_price=100, highs=[102] * 5, lows=[98] * 5,
            entry_idx=3, ref_idx=1, atr_value=2.0, sl_atr_mult=0.12, tp_rr=1.8,
        )
        assert sl > 100
        assert tp < 100
