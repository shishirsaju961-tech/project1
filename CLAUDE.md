# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Status

This repository contains TradingView Pine Script strategies. There is no build system, package manager, or test suite — Pine Script only compiles and runs inside TradingView's Pine Editor, so changes are verified by pasting the script into a TradingView chart.

## Contents

- `side-tick-range-breakout-strategy.pine` — Pine Script v6 strategy: an open-source rebuild of the closed-source "SIDE TICK - Range Breakout STRATEGY". A single user-timed reference candle sets a high/low range; simultaneous OCA stop-buy/stop-sell orders bracket it, the stop-loss is the opposite range boundary, and the take-profit is `entry ± (range width × RR)`. One trade per session with a forced EOD flat before session close. See `README.md` for usage.

## Conventions

- Target Pine Script v6 (`//@version=6`) for new scripts.
- Session inputs (`input.session`) are interpreted in the chart symbol's exchange timezone.
- Strategies use `process_orders_on_close = true`, so entry prices in sizing math are the signal bar's close.
