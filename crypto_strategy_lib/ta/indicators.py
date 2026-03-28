"""Technical Analysis indicators — pure functions, no side effects, no I/O.

All functions take List[float] price series and return List[Optional[float]].
Zero external dependencies.
"""
from typing import List, Optional, Tuple


def sma(values: List[float], period: int) -> List[Optional[float]]:
    """Simple Moving Average."""
    if period <= 0 or len(values) < period:
        return [None] * len(values)
    result: List[Optional[float]] = [None] * len(values)
    window_sum = sum(values[:period])
    result[period - 1] = window_sum / period
    for idx in range(period, len(values)):
        window_sum += values[idx] - values[idx - period]
        result[idx] = window_sum / period
    return result


def ema(values: List[float], period: int) -> List[Optional[float]]:
    """Exponential Moving Average."""
    if period <= 0 or len(values) < period:
        return [None] * len(values)
    result: List[Optional[float]] = [None] * len(values)
    multiplier = 2 / (period + 1)
    ema_prev = sum(values[:period]) / period
    result[period - 1] = ema_prev
    for idx in range(period, len(values)):
        ema_prev = (values[idx] - ema_prev) * multiplier + ema_prev
        result[idx] = ema_prev
    return result


def macd(
    values: List[float],
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> Tuple[List[Optional[float]], List[Optional[float]], List[Optional[float]]]:
    """MACD with signal line and histogram."""
    if len(values) < slow:
        none_list: List[Optional[float]] = [None] * len(values)
        return none_list, list(none_list), list(none_list)
    fast_ema = ema(values, fast)
    slow_ema = ema(values, slow)
    macd_line: List[Optional[float]] = [None] * len(values)
    for idx in range(len(values)):
        if fast_ema[idx] is None or slow_ema[idx] is None:
            continue
        macd_line[idx] = fast_ema[idx] - slow_ema[idx]

    valid_macd = [m for m in macd_line if m is not None]
    signal_line: List[Optional[float]] = [None] * len(values)
    if len(valid_macd) >= signal:
        ema_signal = ema(valid_macd, signal)
        ema_idx = 0
        for idx, value in enumerate(macd_line):
            if value is None:
                continue
            if ema_idx + signal - 1 < len(ema_signal):
                signal_line[idx] = ema_signal[ema_idx + signal - 1]
            ema_idx += 1

    histogram: List[Optional[float]] = [None] * len(values)
    for idx in range(len(values)):
        if macd_line[idx] is not None and signal_line[idx] is not None:
            histogram[idx] = macd_line[idx] - signal_line[idx]
    return macd_line, signal_line, histogram


def true_range(
    highs: List[float], lows: List[float], closes: List[float]
) -> List[Optional[float]]:
    """True Range calculation."""
    tr: List[Optional[float]] = [None] * len(highs)
    for idx in range(1, len(highs)):
        tr[idx] = max(
            highs[idx] - lows[idx],
            abs(highs[idx] - closes[idx - 1]),
            abs(lows[idx] - closes[idx - 1]),
        )
    return tr


def atr(
    highs: List[float],
    lows: List[float],
    closes: List[float],
    period: int = 14,
) -> List[Optional[float]]:
    """Average True Range (Wilder's smoothing)."""
    tr = true_range(highs, lows, closes)
    tr_values = [t for t in tr if t is not None]
    if len(tr_values) < period:
        return [None] * len(highs)
    result: List[Optional[float]] = [None] * len(highs)
    first_avg = sum(tr_values[:period]) / period
    tr_idx = 0
    for idx in range(len(highs)):
        if tr[idx] is None:
            continue
        if tr_idx == period:
            result[idx] = first_avg
            tr_idx += 1
            break
        tr_idx += 1
    atr_prev = first_avg
    for idx in range(period + 1, len(highs)):
        if tr[idx] is None:
            continue
        atr_prev = (atr_prev * (period - 1) + tr[idx]) / period
        result[idx] = atr_prev
    return result


def typical_price(
    highs: List[float], lows: List[float], closes: List[float]
) -> List[float]:
    """Typical Price = (H + L + C) / 3."""
    return [(h + l + c) / 3 for h, l, c in zip(highs, lows, closes)]


def cci(
    highs: List[float],
    lows: List[float],
    closes: List[float],
    period: int = 20,
) -> List[Optional[float]]:
    """Commodity Channel Index."""
    tp = typical_price(highs, lows, closes)
    sma_tp = sma(tp, period)
    result: List[Optional[float]] = [None] * len(tp)
    for idx in range(len(tp)):
        if idx < period - 1 or sma_tp[idx] is None:
            continue
        mean_dev = (
            sum(
                abs(tp[idx - period + 1 + offset] - sma_tp[idx])
                for offset in range(period)
            )
            / period
        )
        if mean_dev == 0:
            result[idx] = 0.0
            continue
        result[idx] = (tp[idx] - sma_tp[idx]) / (0.015 * mean_dev)
    return result


def rsi(values: List[float], period: int = 14) -> List[Optional[float]]:
    """Relative Strength Index."""
    if period <= 0 or len(values) < period + 1:
        return [None] * len(values)
    result: List[Optional[float]] = [None] * len(values)
    gains = []
    losses = []
    for i in range(1, period + 1):
        change = values[i] - values[i - 1]
        gains.append(max(change, 0))
        losses.append(max(-change, 0))
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    if avg_loss == 0:
        result[period] = 100.0
    else:
        rs = avg_gain / avg_loss
        result[period] = 100 - (100 / (1 + rs))
    for idx in range(period + 1, len(values)):
        change = values[idx] - values[idx - 1]
        gain = max(change, 0)
        loss = max(-change, 0)
        avg_gain = (avg_gain * (period - 1) + gain) / period
        avg_loss = (avg_loss * (period - 1) + loss) / period
        if avg_loss == 0:
            result[idx] = 100.0
        else:
            rs = avg_gain / avg_loss
            result[idx] = 100 - (100 / (1 + rs))
    return result


def adx(
    highs: List[float],
    lows: List[float],
    closes: List[float],
    period: int = 14,
) -> List[Optional[float]]:
    """Average Directional Index."""
    if len(highs) < period + 1:
        return [None] * len(highs)

    length = len(highs)
    plus_dm: List[float] = [0.0] * length
    minus_dm: List[float] = [0.0] * length
    tr_list: List[float] = [0.0] * length

    for idx in range(1, length):
        up_move = highs[idx] - highs[idx - 1]
        down_move = lows[idx - 1] - lows[idx]
        if up_move > down_move and up_move > 0:
            plus_dm[idx] = up_move
        elif down_move > up_move and down_move > 0:
            minus_dm[idx] = down_move
        tr_list[idx] = max(
            highs[idx] - lows[idx],
            abs(highs[idx] - closes[idx - 1]),
            abs(lows[idx] - closes[idx - 1]),
        )

    def _wilder_smooth(vals: List[float]) -> List[Optional[float]]:
        smoothed: List[Optional[float]] = [None] * length
        if length <= period:
            return smoothed
        initial_sum = sum(vals[1: period + 1])
        smoothed[period] = initial_sum / period if period else 0.0
        for i in range(period + 1, length):
            prev = smoothed[i - 1]
            if prev is None:
                continue
            smoothed[i] = ((prev * (period - 1)) + vals[i]) / period
        return smoothed

    atr_values = _wilder_smooth(tr_list)
    plus_dm_s = _wilder_smooth(plus_dm)
    minus_dm_s = _wilder_smooth(minus_dm)

    plus_di: List[Optional[float]] = [None] * length
    minus_di: List[Optional[float]] = [None] * length
    for idx in range(period, length):
        a, p, m = atr_values[idx], plus_dm_s[idx], minus_dm_s[idx]
        if a in (None, 0.0) or p is None or m is None:
            continue
        plus_di[idx] = 100 * (p / a)
        minus_di[idx] = 100 * (m / a)

    dx: List[Optional[float]] = [None] * length
    for idx in range(period, length):
        pv, mv = plus_di[idx], minus_di[idx]
        if pv is None or mv is None:
            continue
        denom = pv + mv
        dx[idx] = 0.0 if denom == 0 else 100 * abs(pv - mv) / denom

    result: List[Optional[float]] = [None] * length
    valid = [i for i in range(period, length) if dx[i] is not None]
    if len(valid) < period:
        return result
    first_window = valid[:period]
    first_adx_idx = first_window[-1]
    first_avg = sum(dx[i] for i in first_window) / period
    result[first_adx_idx] = first_avg
    adx_prev = first_avg
    for idx in valid[period:]:
        adx_prev = ((adx_prev * (period - 1)) + dx[idx]) / period
        result[idx] = adx_prev
    return result


def rolling_min(values: List[float], window: int) -> List[Optional[float]]:
    """N-period rolling minimum."""
    if window <= 0:
        return [None] * len(values)
    result: List[Optional[float]] = [None] * len(values)
    for idx in range(window - 1, len(values)):
        result[idx] = min(values[idx - window + 1: idx + 1])
    return result


def rolling_max(values: List[float], window: int) -> List[Optional[float]]:
    """N-period rolling maximum."""
    if window <= 0:
        return [None] * len(values)
    result: List[Optional[float]] = [None] * len(values)
    for idx in range(window - 1, len(values)):
        result[idx] = max(values[idx - window + 1: idx + 1])
    return result
