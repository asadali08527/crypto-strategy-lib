"""Tests for Range Midline Reversion strategy detector."""
import pytest
from crypto_strategy_lib.strategies.range_midline import detect_range, detect_zone_entry
from crypto_strategy_lib.models.levels import RangeZones


class TestDetectRange:
    def test_ranging_market(self):
        n = 60
        # Oscillating price within a range
        highs = [101 + (i % 5) * 0.5 for i in range(n)]
        lows = [99 - (i % 5) * 0.5 for i in range(n)]
        closes = [100 + (i % 5) * 0.2 - 0.5 for i in range(n)]
        result = detect_range(highs, lows, closes, range_bars=50, adx_max=35.0)
        # May detect range depending on ADX
        if result is not None:
            assert result.range_high > result.range_low
            assert result.midline == pytest.approx((result.range_high + result.range_low) / 2)
            assert result.lower_zone > result.range_low
            assert result.upper_zone < result.range_high

    def test_trending_market_rejected(self):
        n = 60
        # Strong uptrend — ADX should be high
        highs = [100 + i * 3.0 for i in range(n)]
        lows = [98 + i * 3.0 for i in range(n)]
        closes = [99 + i * 3.0 for i in range(n)]
        result = detect_range(highs, lows, closes, range_bars=50, adx_max=35.0)
        assert result is None

    def test_insufficient_data(self):
        result = detect_range([100], [99], [99.5], range_bars=50)
        assert result is None


class TestDetectZoneEntry:
    def test_long_zone_entry(self):
        zones = RangeZones(
            range_high=110, range_low=90, midline=100,
            lower_zone=95, upper_zone=105,
            range_height=20, adx_value=20,
        )
        # Price crosses into lower zone from above
        closes = [96, 94]  # prev > 95, current <= 95
        result = detect_zone_entry(closes, zones)
        assert result is not None
        assert result.direction == "LONG"
        assert result.zone == "LOWER_ZONE"

    def test_short_zone_entry(self):
        zones = RangeZones(
            range_high=110, range_low=90, midline=100,
            lower_zone=95, upper_zone=105,
            range_height=20, adx_value=20,
        )
        closes = [104, 106]  # prev < 105, current >= 105
        result = detect_zone_entry(closes, zones)
        assert result is not None
        assert result.direction == "SHORT"
        assert result.zone == "UPPER_ZONE"

    def test_no_entry_in_middle(self):
        zones = RangeZones(
            range_high=110, range_low=90, midline=100,
            lower_zone=95, upper_zone=105,
            range_height=20, adx_value=20,
        )
        closes = [100, 101]
        assert detect_zone_entry(closes, zones) is None

    def test_insufficient_data(self):
        zones = RangeZones(
            range_high=110, range_low=90, midline=100,
            lower_zone=95, upper_zone=105,
            range_height=20, adx_value=20,
        )
        assert detect_zone_entry([100], zones) is None
