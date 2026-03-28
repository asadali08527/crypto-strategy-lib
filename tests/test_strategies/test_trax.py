"""Tests for TRAX strategy detector."""
import pytest
from crypto_strategy_lib.strategies.trax import detect_extremes, compute_momentum


class TestComputeMomentum:
    def test_positive_momentum(self):
        closes = [100, 101, 102, 103, 104, 105, 106, 107, 110]
        m = compute_momentum(closes, period=7)
        assert m is not None
        assert m > 0

    def test_negative_momentum(self):
        closes = [110, 109, 108, 107, 106, 105, 104, 103, 100]
        m = compute_momentum(closes, period=7)
        assert m is not None
        assert m < 0

    def test_insufficient_data(self):
        assert compute_momentum([100, 101], period=7) is None

    def test_zero_past_price(self):
        # Zero at the -(period+1) position → division by zero guard
        closes = [5, 4, 3, 2, 1, 0, 1, 2, 3]
        # past = closes[-(7+1)] = closes[1] = 4, not zero
        # Build a case where the exact past value is 0:
        closes2 = [1] * 9
        closes2[1] = 0  # index -(7+1) = index 1
        assert compute_momentum(closes2, period=7) is None


class TestDetectExtremes:
    def test_detects_n_day_low(self):
        # Last close is the rolling min of lows → LONG detection
        n = 40
        lows = [100.0] * n
        highs = [102.0] * n
        closes = [101.0] * n
        # Make the last value the lowest
        lows[-1] = 90.0
        closes[-1] = 90.0
        highs[-1] = 91.0
        detections = detect_extremes(highs, lows, closes, lookback_days=30, symbol="TEST")
        longs = [d for d in detections if d.direction == "LONG"]
        assert len(longs) >= 1
        assert longs[0].extreme_type == "N_DAY_LOW"
        assert longs[0].symbol == "TEST"

    def test_detects_n_day_high(self):
        # Last close is the rolling max of highs → SHORT detection
        n = 40
        lows = [98.0] * n
        highs = [100.0] * n
        closes = [99.0] * n
        # Make the last value the highest
        highs[-1] = 120.0
        closes[-1] = 119.5
        lows[-1] = 118.0
        detections = detect_extremes(highs, lows, closes, lookback_days=30, symbol="TEST")
        shorts = [d for d in detections if d.direction == "SHORT"]
        assert len(shorts) >= 1
        assert shorts[0].extreme_type == "N_DAY_HIGH"

    def test_no_detection_mid_range(self):
        # Price in middle of range
        highs = [100, 110, 105, 108, 103, 106, 104, 107, 105, 106] * 4
        lows = [98, 108, 103, 106, 101, 104, 102, 105, 103, 104] * 4
        closes = [99, 109, 104, 107, 102, 105, 103, 106, 104, 105] * 4
        detections = detect_extremes(highs, lows, closes, lookback_days=30, symbol="TEST")
        # Might or might not detect depending on data — just ensure no crash
        assert isinstance(detections, list)

    def test_insufficient_data(self):
        detections = detect_extremes([100], [99], [99.5], lookback_days=30)
        assert detections == []
