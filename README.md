# SIDE TICK — Range Breakout STRATEGY (community rebuild)

An open-source Pine Script v6 reconstruction of the closed-source TradingView
strategy ["SIDE TICK - Range Breakout STRATEGY" by SideTick](https://www.tradingview.com/v/nG4WQrtx/),
rebuilt from its published description. The original source code is not public,
so this is a functional rebuild — it will not match the original
trade-for-trade.

## Methodology

A rules-based intraday breakout system built around a single time-defined
reference candle:

1. **Reference candle** — at a user-set hour and minute, the High and Low of
   that one candle are recorded as the reference range. A black triangle marks
   it on the chart.
2. **Bracket entry** — a stop-buy is placed one tick above the High and a
   stop-sell one tick below the Low, simultaneously. Whichever level breaks
   first triggers the trade; the opposite pending order is cancelled (OCA).
3. **Stop loss** — the opposite boundary of the reference range.
4. **Take profit** — `entry ± (range width × Risk-Reward multiplier)`.
5. **One trade per session** — once triggered, no new entries that day.
6. **EOD flat** — if neither TP nor SL is hit, the position is force-closed and
   pending orders cancelled a configurable number of minutes before session
   end (no overnight carryover).

`process_orders_on_close = true` so orders evaluate at bar close rather than
intrabar, reducing look-ahead bias.

## Default settings

- Initial capital ₹50,000, commission 0.03% per side, slippage 2 ticks.
- Default quantity 1 lot — adjust to your instrument's lot size and capital.
- Default Risk-Reward multiplier 2.0.
- Default reference candle 9:15 AM; EOD close 15 minutes before session end
  (15:15 for NSE).

## Supported markets

Built-in session presets for NSE/BSE, NYSE/NASDAQ, LSE, TSE, HKEX, SGX, ASX,
EUR, and Crypto, plus a fully custom session via manual hour/minute inputs.
Session hours are interpreted in the chart symbol's exchange timezone.

## How to use

1. Open TradingView's **Pine Editor**, paste
   `side-tick-range-breakout-strategy.pine`, and click **Add to chart**.
2. Apply it to a 1-min, 3-min, or 5-min chart of your instrument.
3. Select your market session from the dropdown.
4. Set the reference candle time (hour + minute).
5. Set your Risk-Reward multiplier and adjust quantity to your lot size.
6. Run on historical data to validate before any live use.

## Disclaimer

For research and education only. This is not the original SideTick script and
not financial advice. Backtest results do not guarantee future performance.
