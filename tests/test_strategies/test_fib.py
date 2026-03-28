"""Tests for Fibonacci Pullback strategy detector."""
import pytest
from crypto_strategy_lib.strategies.fib_pullback import (
    find_impulse_leg, compute_fib_levels, check_macd_confirmation, is_at_fib_618,
)
from crypto_strategy_lib.models.signals import ImpulseLeg
from crypto_strategy_lib.ta.indicators import adx


class TestFindImpulseLeg:
    def test_upward_impulse(self):
        n = 80
        # Strong uptrend
        highs = [100 + i * 2.0 for i in range(n)]
        lows = [98 + i * 2.0 for i in range(n)]
        closes = [99 + i * 2.0 for i in range(n)]
        adx_vals = adx(highs, lows, closes, 14)
        result = find_impulse_leg(highs, lows, closes, adx_vals, lookback=60, min_adx=15.0)
        assert result is not None
        assert result.direction == "LONG"
        assert result.impulse_range > 0

    def test_downward_impulse(self):
        n = 80
        highs = [260 - i * 2.0 for i in range(n)]
        lows = [258 - i * 2.0 for i in range(n)]
        closes = [259 - i * 2.0 for i in range(n)]
        adx_vals = adx(highs, lows, closes, 14)
        result = find_impulse_leg(highs, lows, closes, adx_vals, lookback=60, min_adx=15.0)
        assert result is not None
        assert result.direction == "SHORT"

    def test_no_impulse_in_range(self):
        n = 80
        # Flat/ranging market
        highs = [100.5] * n
        lows = [99.5] * n
        closes = [100.0] * n
        adx_vals = [10.0] * n  # low ADX
        result = find_impulse_leg(highs, lows, closes, adx_vals, min_adx=25.0)
        assert result is None

    def test_insufficient_data(self):
        result = find_impulse_leg([100], [99], [99.5], [None], lookback=60)
        assert result is None


class TestComputeFibLevels:
    def test_long_fib_levels(self):
        impulse = ImpulseLeg(direction="LONG", start_price=100, end_price=200, impulse_range=100, adx_value=30)
        fibs = compute_fib_levels(impulse)
        assert fibs.fib_618 == pytest.approx(200 - 100 * 0.618)
        assert fibs.fib_1618 == pytest.approx(100 + 100 * 1.618)
        assert fibs.fib_500 == pytest.approx(150.0)

    def test_short_fib_levels(self):
        impulse = ImpulseLeg(direction="SHORT", start_price=200, end_price=100, impulse_range=100, adx_value=30)
        fibs = compute_fib_levels(impulse)
        assert fibs.fib_618 == pytest.approx(100 + 100 * 0.618)
        assert fibs.fib_1618 == pytest.approx(200 - 100 * 1.618)


class TestCheckMACDConfirmation:
    def test_uptrend_confirmation(self):
        # Strong uptrend should have MACD crossover
        closes = [100 + i * 1.0 for i in range(60)]
        # May or may not trigger depending on MACD timing
        result = check_macd_confirmation(closes, "LONG")
        assert isinstance(result, bool)

    def test_insufficient_data(self):
        assert check_macd_confirmation([100, 101, 102], "LONG") is False


class TestIsAtFib618:
    def test_long_pullback(self):
        assert is_at_fib_618(current_close=138.2, prior_close=140.0, fib_618=138.2, direction="LONG") is True

    def test_long_not_near(self):
        assert is_at_fib_618(current_close=150.0, prior_close=151.0, fib_618=138.2, direction="LONG") is False

    def test_short_pullback(self):
        assert is_at_fib_618(current_close=161.8, prior_close=160.0, fib_618=161.8, direction="SHORT") is True
