# crypto-strategy-lib

Shared trading strategy library — pure computation, zero external dependencies. Provides technical analysis indicators, S/R detection, and signal detectors for 6 institutional-grade crypto trading strategies.

---

## Key Principles

- **Zero external dependencies** — Python stdlib only. No numpy, no pandas, no TA-Lib.
- **Pure functions** — Data in, data out. No I/O, no network calls, no state mutation.
- **Consumers own I/O** — The library never fetches data. Consumers pass OHLCV arrays.
- **No confidence scoring** — Raw detections only. Each consumer applies its own scoring.

---

## Installation

### Local development (editable install)

```bash
# From any project that needs the library:
pip install -e /path/to/crypto-strategy-lib

# Example — from the parent bot repo root:
pip install -e crypto-strategy-lib/

# Example — from the MCP server directory:
cd mcp-crypto-signals
pip install -e ../crypto-strategy-lib
```

### In a virtual environment

```bash
# Create and activate venv
python3 -m venv venv
source venv/bin/activate   # macOS/Linux

# Install the library
pip install -e /path/to/crypto-strategy-lib
```

### In requirements.txt

```txt
# Point to the local library (relative path from project root)
-e ../crypto-strategy-lib

# Or absolute path
-e /Users/you/projects/crypto-strategy-lib
```

### In pyproject.toml (PEP 621)

```toml
[project]
dependencies = [
    "crypto-strategy-lib @ file:///absolute/path/to/crypto-strategy-lib",
]
```

### In a Dockerfile

```dockerfile
# Copy the library into the build context
COPY crypto-strategy-lib/ /build/crypto-strategy-lib/
RUN pip install --no-cache-dir /build/crypto-strategy-lib/

# Then copy and install your project
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
```

### Verify installation

```bash
python -c "import crypto_strategy_lib; print(crypto_strategy_lib.__version__)"
# Output: 0.1.0
```

---

## Project Structure

```
crypto-strategy-lib/
├── pyproject.toml
├── crypto_strategy_lib/
│   ├── __init__.py
│   ├── ta/
│   │   ├── indicators.py        # SMA, EMA, MACD, ATR, CCI, RSI, ADX, rolling min/max
│   │   └── sr_detection.py      # Swing points, clustering, S/R level detection
│   ├── strategies/
│   │   ├── trax.py              # N-day rolling extreme detection
│   │   ├── cci_divergence.py    # CCI divergence at pivot extremes
│   │   ├── fib_pullback.py      # Fibonacci 0.618 pullback with MACD confirmation
│   │   ├── range_midline.py     # ADX-filtered range zone reversion
│   │   ├── market_breadth.py    # Market breadth regime classification
│   │   └── stop_hunt.py         # S/R breakout fade detection
│   └── models/
│       ├── levels.py            # SRLevel, PivotPoint, RangeZones, FibLevels
│       ├── signals.py           # TRAXDetection, CCIDivergence, ImpulseLeg, etc.
│       └── market.py            # MarketBreadth, RegimeClassification
└── tests/
    ├── test_indicators.py       # 21 TA indicator tests
    ├── test_sr_detection.py     # 8 S/R detection tests
    └── test_strategies/
        ├── test_trax.py         # 8 TRAX tests
        ├── test_cci.py          # 7 CCI divergence tests
        ├── test_fib.py          # 8 Fibonacci tests
        ├── test_rmr.py          # 7 range midline tests
        ├── test_breadth.py      # 8 market breadth tests
        └── test_stop_hunt.py    # 12 stop-hunt tests
```

---

## Usage

### TA Indicators

```python
from crypto_strategy_lib.ta.indicators import sma, ema, macd, atr, cci, rsi, adx

closes = [100.0, 101.5, 99.8, 102.3, 103.1, ...]  # price series

# Simple Moving Average
sma_values = sma(closes, period=20)          # List[Optional[float]]

# MACD
macd_line, signal_line, histogram = macd(closes, fast=12, slow=26, signal=9)

# RSI
rsi_values = rsi(closes, period=14)

# ADX (requires highs, lows, closes)
adx_values = adx(highs, lows, closes, period=14)

# ATR
atr_values = atr(highs, lows, closes, period=14)
```

### S/R Detection

```python
from crypto_strategy_lib.ta.sr_detection import detect_sr_levels

levels = detect_sr_levels(highs, lows, closes, swing_window=3, min_touches=2)
for level in levels:
    print(f"{'Resistance' if level.is_resistance else 'Support'}: "
          f"{level.price:.2f} ({level.touches} touches)")
```

### TRAX — Extreme Detection

```python
from crypto_strategy_lib.strategies.trax import detect_extremes, compute_momentum

detections = detect_extremes(highs, lows, closes, lookback_days=30, symbol="BTCUSDT")
for det in detections:
    print(f"{det.symbol} {det.direction} at {det.extreme_type} "
          f"anchor={det.anchor_price}, momentum={det.momentum_7d:.4f}")

momentum = compute_momentum(closes, period=7)  # float or None
```

### CCI Divergence

```python
from crypto_strategy_lib.strategies.cci_divergence import detect_cci_divergence, compute_sl_tp

divergence = detect_cci_divergence(highs, lows, closes, cci_period=20)
if divergence:
    sl, tp = compute_sl_tp(
        side=divergence.side, entry_price=closes[-1],
        highs=highs, lows=lows,
        entry_idx=divergence.entry_idx, ref_idx=divergence.ref_idx,
        atr_value=current_atr,
    )
    print(f"{divergence.side} — {divergence.divergence_type} divergence, SL={sl}, TP={tp}")
```

### Fibonacci Pullback

```python
from crypto_strategy_lib.strategies.fib_pullback import (
    find_impulse_leg, compute_fib_levels, check_macd_confirmation, is_at_fib_618,
)
from crypto_strategy_lib.ta.indicators import adx

adx_values = adx(highs, lows, closes)
impulse = find_impulse_leg(highs, lows, closes, adx_values, lookback=60, min_adx=25.0)
if impulse:
    fibs = compute_fib_levels(impulse)
    macd_ok = check_macd_confirmation(closes, impulse.direction)
    near_618 = is_at_fib_618(closes[-1], closes[-2], fibs.fib_618, impulse.direction)
    print(f"{impulse.direction} impulse, fib_618={fibs.fib_618:.2f}, "
          f"target_1618={fibs.fib_1618:.2f}, MACD={'confirmed' if macd_ok else 'pending'}")
```

### Range Midline Reversion

```python
from crypto_strategy_lib.strategies.range_midline import detect_range, detect_zone_entry

zones = detect_range(highs, lows, closes, range_bars=50, adx_max=35.0)
if zones:
    entry = detect_zone_entry(closes, zones)
    if entry:
        print(f"{entry.direction} in {entry.zone} — "
              f"range [{zones.range_low:.2f}, {zones.range_high:.2f}], midline={zones.midline:.2f}")
```

### Market Breadth & Regime

```python
from crypto_strategy_lib.strategies.market_breadth import compute_breadth, classify_regime

# Build {symbol: 24h_change_pct} from your data source
symbols_change = {"BTCUSDT": 0.02, "ETHUSDT": -0.01, "SOLUSDT": 0.05, ...}

breadth = compute_breadth(symbols_change, min_change_threshold=0.001)
regime = classify_regime(breadth, threshold=7, down_peak=previous_peak)
print(f"Regime: {regime.regime}, Up: {breadth.up_count}/{breadth.total_count}")
```

### StopHunt Brackets

```python
from crypto_strategy_lib.strategies.stop_hunt import detect_breakout, validate_fade, compute_bracket_levels
from crypto_strategy_lib.ta.sr_detection import detect_sr_levels

levels = detect_sr_levels(highs, lows, closes)
for level in levels:
    breakout = detect_breakout(current_close, level, atr_value=current_atr)
    if breakout and validate_fade(breakout, ema_50=current_ema):
        fade = compute_bracket_levels(breakout, rr_target=4.0)
        print(f"{fade.direction} fade at {level.price:.2f} — "
              f"entry={fade.entry_price:.2f}, SL={fade.stop_loss:.2f}, TP={fade.take_profit:.2f}")
```

---

## Integration with Existing Projects

### Parent Bot (IntelligentBinanceCryptoBot)

The parent bot uses the library through a thin re-export in `src/utils/ta.py`:

```python
# src/utils/ta.py — all TA functions come from the library
from crypto_strategy_lib.ta.indicators import sma, ema, macd, atr, cci, adx, ...
```

All strategy files that import `from ...utils.ta import ...` automatically use the library. No changes needed to existing strategy code.

### MCP Server (mcp-crypto-signals)

The MCP server delegates detection to the library and adds its own confidence scoring:

```python
# engine/strategies/trax_signals.py
from crypto_strategy_lib.strategies.trax import detect_extremes, compute_momentum

def scan_trax_signals(fetcher, symbols, ...):
    for symbol in symbols:
        _, highs, lows, closes, _ = fetcher.get_ohlcv_arrays(symbol, "1d", lookback)
        detections = detect_extremes(highs, lows, closes, ...)
        for det in detections:
            confidence = _mcp_confidence_score(det)  # MCP-specific
            signals.append(TRAXSignal(..., confidence=confidence))
```

### Any New Project

```python
pip install -e /path/to/crypto-strategy-lib

# Then use any module directly:
from crypto_strategy_lib.ta.indicators import rsi, macd
from crypto_strategy_lib.strategies.fib_pullback import find_impulse_leg
from crypto_strategy_lib.models.levels import SRLevel
```

---

## Running Tests

```bash
cd crypto-strategy-lib

# Run all 79 tests
python -m pytest tests/ -v

# Run specific module
python -m pytest tests/test_indicators.py -v
python -m pytest tests/test_strategies/test_fib.py -v
```

---

## API Reference

### Models

| Dataclass | Module | Fields |
|-----------|--------|--------|
| `SRLevel` | `models.levels` | `price`, `touches`, `is_resistance`, `last_touch_idx` |
| `PivotPoint` | `models.levels` | `index`, `price` |
| `RangeZones` | `models.levels` | `range_high`, `range_low`, `midline`, `lower_zone`, `upper_zone`, `range_height`, `adx_value` |
| `FibLevels` | `models.levels` | `fib_236`, `fib_382`, `fib_500`, `fib_618`, `fib_786`, `fib_1000`, `fib_1618` |
| `TRAXDetection` | `models.signals` | `symbol`, `direction`, `extreme_type`, `anchor_price`, `current_price`, `momentum_7d`, `lookback_days` |
| `CCIDivergence` | `models.signals` | `side`, `divergence_type`, `entry_idx`, `ref_idx`, `cci_at_entry`, `cci_at_ref` |
| `ImpulseLeg` | `models.signals` | `direction`, `start_price`, `end_price`, `impulse_range`, `adx_value` |
| `BreakoutDetection` | `models.signals` | `level`, `break_direction`, `break_distance_atr`, `current_price`, `atr_value` |
| `FadeSignal` | `models.signals` | `direction`, `level`, `entry_price`, `stop_loss`, `take_profit` |
| `RangeSignal` | `models.signals` | `direction`, `zone`, `zones` |
| `MarketBreadth` | `models.market` | `up_count`, `down_count`, `total_count`, `up_pct`, `down_pct` |
| `RegimeClassification` | `models.market` | `regime`, `breadth`, `down_peak`, `recovery_pct` |

### Function Signatures

All functions follow the contract: **`(List[float], ...) → dataclass | None`**

| Function | Module | Input | Output |
|----------|--------|-------|--------|
| `sma(values, period)` | `ta.indicators` | price series | `List[Optional[float]]` |
| `ema(values, period)` | `ta.indicators` | price series | `List[Optional[float]]` |
| `macd(values, fast, slow, signal)` | `ta.indicators` | price series | `Tuple[List, List, List]` |
| `atr(highs, lows, closes, period)` | `ta.indicators` | OHLC | `List[Optional[float]]` |
| `cci(highs, lows, closes, period)` | `ta.indicators` | OHLC | `List[Optional[float]]` |
| `rsi(values, period)` | `ta.indicators` | price series | `List[Optional[float]]` |
| `adx(highs, lows, closes, period)` | `ta.indicators` | OHLC | `List[Optional[float]]` |
| `detect_sr_levels(highs, lows, closes, ...)` | `ta.sr_detection` | OHLC | `List[SRLevel]` |
| `detect_extremes(highs, lows, closes, ...)` | `strategies.trax` | OHLC | `List[TRAXDetection]` |
| `detect_cci_divergence(highs, lows, closes, ...)` | `strategies.cci_divergence` | OHLC | `Optional[CCIDivergence]` |
| `find_impulse_leg(highs, lows, closes, adx_vals, ...)` | `strategies.fib_pullback` | OHLC + ADX | `Optional[ImpulseLeg]` |
| `detect_range(highs, lows, closes, ...)` | `strategies.range_midline` | OHLC | `Optional[RangeZones]` |
| `compute_breadth(symbols_24h_change, ...)` | `strategies.market_breadth` | dict | `MarketBreadth` |
| `detect_breakout(close, level, atr, ...)` | `strategies.stop_hunt` | scalars | `Optional[BreakoutDetection]` |
