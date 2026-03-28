"""Tests for StopHunt Brackets strategy detector."""
import pytest
from crypto_strategy_lib.strategies.stop_hunt import (
    detect_breakout, validate_fade, compute_bracket_levels,
)
from crypto_strategy_lib.models.levels import SRLevel


class TestDetectBreakout:
    def test_above_resistance(self):
        level = SRLevel(price=100, touches=3, is_resistance=True, last_touch_idx=10)
        result = detect_breakout(current_close=103, level=level, atr_value=10, confirm_threshold=0.2)
        assert result is not None
        assert result.break_direction == "ABOVE"
        assert result.break_distance_atr == pytest.approx(0.3)

    def test_below_support(self):
        level = SRLevel(price=100, touches=4, is_resistance=False, last_touch_idx=10)
        result = detect_breakout(current_close=97, level=level, atr_value=10, confirm_threshold=0.2)
        assert result is not None
        assert result.break_direction == "BELOW"

    def test_no_breakout_within_threshold(self):
        level = SRLevel(price=100, touches=3, is_resistance=True, last_touch_idx=10)
        result = detect_breakout(current_close=101, level=level, atr_value=10, confirm_threshold=0.2)
        assert result is None

    def test_wrong_direction(self):
        # Price below resistance — not a breakout
        level = SRLevel(price=100, touches=3, is_resistance=True, last_touch_idx=10)
        result = detect_breakout(current_close=97, level=level, atr_value=10, confirm_threshold=0.2)
        assert result is None


class TestValidateFade:
    def test_fade_resistance_in_downtrend(self):
        from crypto_strategy_lib.models.signals import BreakoutDetection
        level = SRLevel(price=100, touches=3, is_resistance=True)
        breakout = BreakoutDetection(
            level=level, break_direction="ABOVE",
            break_distance_atr=0.3, current_price=103, atr_value=10,
        )
        # Price below EMA → downtrend → should fade
        assert validate_fade(breakout, ema_50=110) is True

    def test_no_fade_resistance_in_uptrend(self):
        from crypto_strategy_lib.models.signals import BreakoutDetection
        level = SRLevel(price=100, touches=3, is_resistance=True)
        breakout = BreakoutDetection(
            level=level, break_direction="ABOVE",
            break_distance_atr=0.3, current_price=103, atr_value=10,
        )
        # Price above EMA → uptrend → don't fade
        assert validate_fade(breakout, ema_50=95) is False

    def test_fade_support_in_uptrend(self):
        from crypto_strategy_lib.models.signals import BreakoutDetection
        level = SRLevel(price=100, touches=3, is_resistance=False)
        breakout = BreakoutDetection(
            level=level, break_direction="BELOW",
            break_distance_atr=0.3, current_price=97, atr_value=10,
        )
        # Price above EMA → uptrend → should fade
        assert validate_fade(breakout, ema_50=90) is True


class TestComputeBracketLevels:
    def test_short_fade(self):
        from crypto_strategy_lib.models.signals import BreakoutDetection
        level = SRLevel(price=100, touches=3, is_resistance=True)
        breakout = BreakoutDetection(
            level=level, break_direction="ABOVE",
            break_distance_atr=0.3, current_price=103, atr_value=10,
        )
        fade = compute_bracket_levels(breakout, entry_offset_atr=0.05, stop_atr=0.3, rr_target=4.0)
        assert fade.direction == "SHORT"
        assert fade.entry_price == pytest.approx(100.5)  # 100 + 10*0.05
        assert fade.stop_loss > fade.entry_price
        assert fade.take_profit < fade.entry_price

    def test_long_fade(self):
        from crypto_strategy_lib.models.signals import BreakoutDetection
        level = SRLevel(price=100, touches=3, is_resistance=False)
        breakout = BreakoutDetection(
            level=level, break_direction="BELOW",
            break_distance_atr=0.3, current_price=97, atr_value=10,
        )
        fade = compute_bracket_levels(breakout)
        assert fade.direction == "LONG"
        assert fade.entry_price < 100
        assert fade.stop_loss < fade.entry_price
        assert fade.take_profit > fade.entry_price
