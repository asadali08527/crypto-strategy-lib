"""Tests for TA indicators."""
import pytest
from crypto_strategy_lib.ta.indicators import (
    sma, ema, macd, true_range, atr, typical_price,
    cci, rsi, adx, rolling_min, rolling_max,
)


class TestSMA:
    def test_basic(self):
        result = sma([1, 2, 3, 4, 5], 3)
        assert result[0] is None
        assert result[1] is None
        assert result[2] == pytest.approx(2.0)
        assert result[3] == pytest.approx(3.0)
        assert result[4] == pytest.approx(4.0)

    def test_period_too_large(self):
        assert sma([1, 2], 5) == [None, None]

    def test_period_zero(self):
        assert sma([1, 2, 3], 0) == [None, None, None]

    def test_constant_values(self):
        result = sma([5.0, 5.0, 5.0, 5.0], 2)
        assert result[1] == pytest.approx(5.0)
        assert result[3] == pytest.approx(5.0)


class TestEMA:
    def test_basic(self):
        result = ema([1, 2, 3, 4, 5], 3)
        assert result[0] is None
        assert result[1] is None
        assert result[2] == pytest.approx(2.0)  # first EMA = SMA
        assert result[3] is not None
        assert result[4] is not None

    def test_period_too_large(self):
        assert ema([1, 2], 5) == [None, None]

    def test_trending_up(self):
        vals = [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
        result = ema(vals, 3)
        # EMA should lag behind in uptrend
        for i in range(3, len(vals)):
            assert result[i] < vals[i]


class TestMACD:
    def test_short_data(self):
        ml, sl, hist = macd([1, 2, 3], fast=12, slow=26, signal=9)
        assert all(v is None for v in ml)

    def test_produces_values(self):
        # 50 data points should be enough for MACD(12,26,9)
        data = [100 + i * 0.5 for i in range(50)]
        ml, sl, hist = macd(data)
        non_none_ml = [v for v in ml if v is not None]
        assert len(non_none_ml) > 0
        # In uptrend, MACD line should be positive
        assert non_none_ml[-1] > 0


class TestTrueRange:
    def test_basic(self):
        highs = [10, 12, 11]
        lows = [8, 9, 9]
        closes = [9, 11, 10]
        tr = true_range(highs, lows, closes)
        assert tr[0] is None
        assert tr[1] == pytest.approx(max(12 - 9, abs(12 - 9), abs(9 - 9)))
        assert tr[2] == pytest.approx(max(11 - 9, abs(11 - 11), abs(9 - 11)))


class TestATR:
    def test_basic(self):
        # Generate enough data for ATR(14)
        highs = [100 + i for i in range(30)]
        lows = [98 + i for i in range(30)]
        closes = [99 + i for i in range(30)]
        result = atr(highs, lows, closes, 14)
        non_none = [v for v in result if v is not None]
        assert len(non_none) > 0
        assert all(v > 0 for v in non_none)

    def test_insufficient_data(self):
        result = atr([10, 11], [9, 10], [9.5, 10.5], 14)
        assert all(v is None for v in result)


class TestCCI:
    def test_basic(self):
        # Enough data for CCI(20)
        highs = [100 + i * 0.5 for i in range(30)]
        lows = [99 + i * 0.5 for i in range(30)]
        closes = [99.5 + i * 0.5 for i in range(30)]
        result = cci(highs, lows, closes, 20)
        non_none = [v for v in result if v is not None]
        assert len(non_none) > 0


class TestRSI:
    def test_all_gains(self):
        vals = [i * 1.0 for i in range(20)]  # steadily increasing
        result = rsi(vals, 14)
        non_none = [v for v in result if v is not None]
        assert len(non_none) > 0
        assert non_none[-1] == 100.0

    def test_all_losses(self):
        vals = [20 - i * 1.0 for i in range(20)]  # steadily decreasing
        result = rsi(vals, 14)
        non_none = [v for v in result if v is not None]
        assert len(non_none) > 0
        assert non_none[-1] == pytest.approx(0.0, abs=0.01)

    def test_insufficient_data(self):
        assert rsi([1, 2, 3], 14) == [None, None, None]


class TestADX:
    def test_trending_market(self):
        # Strong uptrend
        highs = [100 + i * 2 for i in range(50)]
        lows = [98 + i * 2 for i in range(50)]
        closes = [99 + i * 2 for i in range(50)]
        result = adx(highs, lows, closes, 14)
        non_none = [v for v in result if v is not None]
        assert len(non_none) > 0
        # ADX should be high in strong trend
        assert non_none[-1] > 25

    def test_insufficient_data(self):
        result = adx([10, 11], [9, 10], [9.5, 10.5], 14)
        assert all(v is None for v in result)


class TestRollingMinMax:
    def test_rolling_min(self):
        result = rolling_min([5, 3, 8, 2, 7], 3)
        assert result[0] is None
        assert result[1] is None
        assert result[2] == 3  # min(5,3,8)
        assert result[3] == 2  # min(3,8,2)
        assert result[4] == 2  # min(8,2,7)

    def test_rolling_max(self):
        result = rolling_max([5, 3, 8, 2, 7], 3)
        assert result[2] == 8  # max(5,3,8)
        assert result[3] == 8  # max(3,8,2)
        assert result[4] == 8  # max(8,2,7)

    def test_window_zero(self):
        assert rolling_min([1, 2, 3], 0) == [None, None, None]
        assert rolling_max([1, 2, 3], 0) == [None, None, None]
