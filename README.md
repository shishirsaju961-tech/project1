# SIDE TICK — Range Breakout STRATEGY (community rebuild)

An open-source Pine Script v6 reconstruction of the closed-source TradingView
strategy ["SIDE TICK - Range Breakout STRATEGY" by SideTick](https://www.tradingview.com/v/nG4WQrtx/),
rebuilt from its published description. The original source code is not
publicly available, so this is a functional rebuild — behavior will not match
the original trade-for-trade.

## What it does

1. A **time-defined reference window** (default `0915-0920`, exchange time)
   establishes the day's high/low range.
2. A confirmed **close beyond the range** triggers a breakout trade — either
   immediately ("Breakout close") or after a pullback to the broken level
   ("Breakout + retest").
3. The **stop loss** sits on the far side of the range, buffered by a
   configurable ATR multiple; the **take profit** is a risk-to-reward multiple
   of the stop distance.
4. **Position size** is derived from a fixed percentage of equity risked per
   trade.
5. Optional **EMA-200 trend filter** (longs above / shorts below) and
   **ADX strength filter**.
6. Trade limits: **max trades per day**, **cooldown bars** between entries,
   **time-based exit** after N bars, and a forced **flat at session end**.
7. On-chart range/entry/stop/target lines and a **dashboard** with trades
   today, win rate, net profit, and filter status.

## Usage

1. Open any chart on TradingView and launch the **Pine Editor**.
2. Paste the contents of `side-tick-range-breakout-strategy.pine` and click
   **Add to chart**.
3. Adjust the *Range window* and *Trading window* inputs to your market
   (defaults are NSE-style intraday hours; sessions use the exchange
   timezone of the chart's symbol). Use an intraday timeframe small enough
   that the range window contains at least one full bar.

## Disclaimer

For research and education only. This is not the original SideTick script and
not financial advice. Backtest results do not guarantee future performance.
