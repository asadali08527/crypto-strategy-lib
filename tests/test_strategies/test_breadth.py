"""Tests for Market Breadth strategy detector."""
import pytest
from crypto_strategy_lib.strategies.market_breadth import compute_breadth, classify_regime


class TestComputeBreadth:
    def test_mostly_up(self):
        data = {f"SYM{i}USDT": 0.05 for i in range(80)}
        data.update({f"DOWN{i}USDT": -0.05 for i in range(20)})
        breadth = compute_breadth(data, min_change_threshold=0.001)
        assert breadth.up_count == 80
        assert breadth.down_count == 20
        assert breadth.total_count == 100
        assert breadth.up_pct == pytest.approx(0.8)

    def test_mostly_down(self):
        data = {f"SYM{i}USDT": -0.05 for i in range(90)}
        data.update({f"UP{i}USDT": 0.05 for i in range(10)})
        breadth = compute_breadth(data, min_change_threshold=0.001)
        assert breadth.up_count == 10
        assert breadth.down_count == 90

    def test_empty_input(self):
        breadth = compute_breadth({})
        assert breadth.total_count == 1  # avoid div by zero
        assert breadth.up_count == 0

    def test_threshold_filter(self):
        # Changes below threshold count as "down"
        data = {"A": 0.0005, "B": 0.002, "C": -0.003}
        breadth = compute_breadth(data, min_change_threshold=0.001)
        assert breadth.up_count == 1  # only B
        assert breadth.down_count == 2


class TestClassifyRegime:
    def test_risk_on(self):
        from crypto_strategy_lib.models.market import MarketBreadth
        breadth = MarketBreadth(up_count=95, down_count=5, total_count=100, up_pct=0.95, down_pct=0.05)
        result = classify_regime(breadth, threshold=7, down_peak=0)
        assert result.regime == "RISK_ON"

    def test_risk_off(self):
        from crypto_strategy_lib.models.market import MarketBreadth
        breadth = MarketBreadth(up_count=40, down_count=60, total_count=100, up_pct=0.4, down_pct=0.6)
        result = classify_regime(breadth, threshold=7, down_peak=50)
        assert result.regime == "RISK_OFF"

    def test_recovery(self):
        from crypto_strategy_lib.models.market import MarketBreadth
        breadth = MarketBreadth(up_count=80, down_count=20, total_count=100, up_pct=0.8, down_pct=0.2)
        # down_peak was 60, now only 20 → recovery (20 < 60 * 0.5 = 30)
        result = classify_regime(breadth, threshold=7, down_peak=60)
        assert result.regime == "RECOVERY"
        assert result.recovery_pct > 0

    def test_down_peak_tracking(self):
        from crypto_strategy_lib.models.market import MarketBreadth
        breadth = MarketBreadth(up_count=10, down_count=90, total_count=100, up_pct=0.1, down_pct=0.9)
        result = classify_regime(breadth, threshold=7, down_peak=50)
        assert result.down_peak == 90  # updated to new high
