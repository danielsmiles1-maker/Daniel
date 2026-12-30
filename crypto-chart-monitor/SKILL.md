---
name: crypto-chart-monitor
description: Multi-timeframe chart monitor for a crypto and share watchlist. Use when asked whether a coin is overbought or oversold, for RSI or the 30-day / 200-day average on any timeframe (15m, 30m, 1h, 2h, 4h, 1D, 1W), to bring up a chart, to check breakout or breakdown trigger levels, or to see how far the 20/100-day trend rule is from flipping. Signals only; never places orders.
---

# Crypto chart monitor

Signals and alerts only. Never place, size or route an order. End every signal with:
"This is a model signal, not financial advice. No order has been placed."

## Run it

```
python3 scripts/scan.py                                  # whole watchlist: 15m, 1h, 4h, 1D, 1W
python3 scripts/scan.py --symbols BTC,SOL --timeframes 1h,2h,4h
python3 scripts/scan.py --json                           # for a routine to parse
```

Output per coin and timeframe: RSI 14 with status, 30-period and 200-period simple averages,
price against both; then the 20/100-day trend rule with the distance to a flip; then every
trigger in `watchlist.json` marked FIRED or waiting. Needs Python 3 only (no packages) and
HTTPS access to api.kraken.com. Shares in the `stocks` section are not scanned by the script:
use FMP daily closes for them.

## Definitions

- RSI: 14-period, Wilder smoothing. 70 or more is OVERBOUGHT, 30 or less is OVERSOLD.
- "30-day average" and "200-day average": simple averages of daily closes. On another
  timeframe they are 30 and 200 candles of that timeframe.
- `close_above` / `close_below`: the last CLOSED candle of the timeframe, never the forming one.
- Trend rule: STAY IN CASH while the 20-day average is below the 100-day average.

## Bringing up a chart

Open `https://chartarrow.com/app/chart/<SYMBOL>?communityTimeframe=<tf>` in the browser, with
the symbol URL-encoded (`BINANCE%3ABTCUSDT`, `NASDAQ%3ANVDA`) and tf one of 15m, 1h, 4h, 1D, 1W, 1M.
Show the chart first, then the numbers, then one line on what would change the picture.

## When a trigger fires

Alert once per trigger per day. Say which level, the close that crossed it, and the next
level in that direction from `watchlist.json`. Ask the user to review that coin's levels.
The levels were drawn from the December 2026 range and have not been back-tested.
