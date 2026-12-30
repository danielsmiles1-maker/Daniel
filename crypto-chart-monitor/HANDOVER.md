# Handover: chart monitor for the crypto-trading-bot channel

From a Claude Code session, 30 December 2026. For Claude Duet, crypto-trading-bot channel.
This is a proposal for the user to confirm in the channel. Nothing in it authorises an order.

## 1. Keep what already runs

The "Daily crypto signal alert" stays exactly as it is: 20-day against 100-day average on FMP
daily closes, for BTC, XRP, SOL and NEAR, with its closing line ("This is a model signal, not
financial advice. No order has been placed."). It is the only back-tested rule here.

## 2. Add three things

**A. To the daily alert (same run, same time)**
- A flip-watch line per coin: the gap between the 20-day and 100-day average, and the price the
  coin would have to hold for 30 days to flip the signal (the average of its last 70 daily closes).
- The daily-close triggers in section 4: say FIRED or how far away each one is.
- Daily RSI 14 status (overbought at 70 or more, oversold at 30 or less).
- ETH as watch-only. The 20/100-day rule has not been tested on ETH.

**B. A 4-hourly check (new routine)**
- Run just after each 4h candle closes: 00:05, 04:05, 08:05, 12:05, 16:05, 20:05 UTC
  (02:05, 06:05, 10:05, 14:05, 18:05, 22:05 SAST).
- Check per coin: 4h RSI 14 crossing 70 or 30, and price within 1% of a daily-close trigger.
- Message only when something new fires. Stay silent otherwise. One alert per trigger per day.

**C. On request**
- "Show me SOL on the 1h", "is XRP overbought", "what is the 200-day average on BTC":
  bring up the chart, then give RSI 14, the 30-period and 200-period averages and the
  overbought/oversold status for the timeframe asked (15m, 30m, 1h, 2h, 4h, 1D, 1W).

**Shares (NVDA, TSLA, ANT)**
- Daily closes only, after the US close (21:00 UTC, 23:00 SAST), reported with the morning alert.
- The user also has a share-trading-bot channel: ask them which channel these belong in.
- ANT listed on 19 November 2026, so it has no 100-day average until about April 2027.

## 3. Definitions

- RSI: 14-period, Wilder smoothing.
- "30-day average", "200-day average": simple averages of daily closes; on another timeframe,
  30 and 200 candles of that timeframe.
- close_above / close_below: the last CLOSED candle, never the one still forming.
- Data: FMP daily closes for the trend rule (unchanged). For intraday timeframes, Kraken's public
  OHLC endpoint (the script below) or the chart at
  `https://chartarrow.com/app/chart/BINANCE%3ABTCUSDT?communityTimeframe=4h`
  (timeframes 15m, 1h, 4h, 1D, 1W, 1M; shares use e.g. `NASDAQ%3ANVDA`).

## 4. Triggers and levels (set 30 December 2026)

| Asset | Daily close above | Daily close below | Levels |
|---|---|---|---|
| BTC | 51,070 (range breakout) | 47,600 (loses 3-day lows) | 51,050 Range high, 47,630 28 Dec low, 44,420 21 Dec low, 42,460 Higher low, 40,790 Crash low |
| ETH | 1,624 (new high for the bounce) | 1,520 (loses 28 Dec low) | 1,724 Pre-crash high, 1,624 25 Dec high, 1,520 28 Dec low, 1,445 22 Dec low, 1,303 Higher low, 1,242 Crash low |
| XRP | 0.7880 (back above daily 20 EMA area) | 0.7430 (loses 29 Dec low) | 0.8335 Range high, 0.7434 29 Dec low, 0.7144 16 Dec low, 0.6454 Crash low |
| SOL | 63.20 (range breakout) | 57.99 (loses 28 Dec low) | 63.20 Range high, 57.99 28 Dec low, 56.23 21 Dec low, 52.91 Higher low, 51.94 Crash low |
| NEAR | 2.5700 (clears 14 Dec high and 4h 200 EMA) | 2.0700 (loses 28 Dec low) | 3.0400 8 Dec high, 2.5630 14 Dec high, 2.4610 19 Dec high, 2.3100 Breakout level, 2.0700 28 Dec low, 2.0290 22 Dec low |
| NVDA | 146.25 (range breakout) | 137.70 (loses 28 Dec low) | 159.98 1 Dec high, 146.25 21 Dec high, 137.71 28 Dec low, 133.61 23 Dec low, 130.35 17 Dec gap, 124.50 20 Nov low, 118.25 16 Dec low |
| TSLA | 406.20 (clears 21 Dec high) | 378.80 (loses 28 Dec low and 200-day average) | 430.50 3 Dec high, 406.20 21 Dec high, 379.78 28 Dec low, 357.70 7 Dec low, 343.60 11 Dec low |
| ANT | 161.87 (new high since listing) | 149.20 (loses 29 Dec low) | 161.87 24 Dec high, 149.21 29 Dec low, 135.12 22 Dec low, 111.50 IPO first trade, 73.85 25 Nov low |

Every crypto asset also carries a 4h RSI trigger at 70 and at 30; the shares carry a daily one.
These levels come from the December 2026 range and have NOT been back-tested. When one fires,
alert, then ask the user to review that asset's levels.

## 5. Where things stood at handover (30 December 2026, about 13:15 UTC)

| Coin | Trend rule | 20-day vs 100-day | Price to flip within 30 days | Days to flip if price stays flat |
|---|---|---|---|---|
| BTC | STAY IN CASH | -30.8% | 61,448 | 71 |
| ETH | STAY IN CASH (untested) | -26.6% | 1,810 | 63 |
| XRP | STAY IN CASH | -30.4% | 0.9743 | 99 |
| SOL | STAY IN CASH | -32.2% | 74.37 | 73 |
| NEAR | STAY IN CASH | -37.8% | 3.2064 | 84 |

Computed from Kraken daily closes; the gaps match the FMP-based alert for 29 December.

## 6. Governance

- Signals and alerts only. No orders, no position sizing, no transfers.
- The user places every trade themselves.
- Keep the closing line on every signal message.

## 7. Files

`watchlist.json`, `scripts/market.py` and `scripts/scan.py` follow. Python 3 standard library
only. `python3 scripts/scan.py` prints the full scan; `--json` gives it machine-readable.

### watchlist.json

```json
{
 "_comment": "Levels set on 30 Dec 2026 from the December range. close_above / close_below use the last CLOSED candle of the timeframe. Review the levels whenever one fires.",
 "symbols": {
  "BTC": {
   "pair": "XBTUSDT",
   "chartarrow": "BINANCE:BTCUSDT",
   "levels": [
    {
     "price": 51050,
     "label": "Range high"
    },
    {
     "price": 47630,
     "label": "28 Dec low"
    },
    {
     "price": 44420,
     "label": "21 Dec low"
    },
    {
     "price": 42460,
     "label": "Higher low"
    },
    {
     "price": 40790,
     "label": "Crash low"
    }
   ],
   "triggers": [
    {
     "timeframe": "1D",
     "type": "close_above",
     "level": 51070,
     "note": "range breakout"
    },
    {
     "timeframe": "1D",
     "type": "close_below",
     "level": 47600,
     "note": "loses 3-day lows"
    },
    {
     "timeframe": "4h",
     "type": "rsi_above",
     "level": 70,
     "note": "4h overbought"
    },
    {
     "timeframe": "4h",
     "type": "rsi_below",
     "level": 30,
     "note": "4h oversold"
    }
   ]
  },
  "ETH": {
   "pair": "ETHUSDT",
   "chartarrow": "BINANCE:ETHUSDT",
   "levels": [
    {
     "price": 1724,
     "label": "Pre-crash high"
    },
    {
     "price": 1624,
     "label": "25 Dec high"
    },
    {
     "price": 1520,
     "label": "28 Dec low"
    },
    {
     "price": 1445,
     "label": "22 Dec low"
    },
    {
     "price": 1303,
     "label": "Higher low"
    },
    {
     "price": 1242,
     "label": "Crash low"
    }
   ],
   "triggers": [
    {
     "timeframe": "1D",
     "type": "close_above",
     "level": 1624,
     "note": "new high for the bounce"
    },
    {
     "timeframe": "1D",
     "type": "close_below",
     "level": 1520,
     "note": "loses 28 Dec low"
    },
    {
     "timeframe": "4h",
     "type": "rsi_above",
     "level": 70,
     "note": "4h overbought"
    },
    {
     "timeframe": "4h",
     "type": "rsi_below",
     "level": 30,
     "note": "4h oversold"
    }
   ]
  },
  "XRP": {
   "pair": "XRPUSDT",
   "chartarrow": "BINANCE:XRPUSDT",
   "levels": [
    {
     "price": 0.8335,
     "label": "Range high"
    },
    {
     "price": 0.7434,
     "label": "29 Dec low"
    },
    {
     "price": 0.7144,
     "label": "16 Dec low"
    },
    {
     "price": 0.6454,
     "label": "Crash low"
    }
   ],
   "triggers": [
    {
     "timeframe": "1D",
     "type": "close_above",
     "level": 0.788,
     "note": "back above daily 20 EMA area"
    },
    {
     "timeframe": "1D",
     "type": "close_below",
     "level": 0.743,
     "note": "loses 29 Dec low"
    },
    {
     "timeframe": "4h",
     "type": "rsi_above",
     "level": 70,
     "note": "4h overbought"
    },
    {
     "timeframe": "4h",
     "type": "rsi_below",
     "level": 30,
     "note": "4h oversold"
    }
   ]
  },
  "SOL": {
   "pair": "SOLUSDT",
   "chartarrow": "BINANCE:SOLUSDT",
   "levels": [
    {
     "price": 63.2,
     "label": "Range high"
    },
    {
     "price": 57.99,
     "label": "28 Dec low"
    },
    {
     "price": 56.23,
     "label": "21 Dec low"
    },
    {
     "price": 52.91,
     "label": "Higher low"
    },
    {
     "price": 51.94,
     "label": "Crash low"
    }
   ],
   "triggers": [
    {
     "timeframe": "1D",
     "type": "close_above",
     "level": 63.2,
     "note": "range breakout"
    },
    {
     "timeframe": "1D",
     "type": "close_below",
     "level": 57.99,
     "note": "loses 28 Dec low"
    },
    {
     "timeframe": "4h",
     "type": "rsi_above",
     "level": 70,
     "note": "4h overbought"
    },
    {
     "timeframe": "4h",
     "type": "rsi_below",
     "level": 30,
     "note": "4h oversold"
    }
   ]
  },
  "NEAR": {
   "pair": "NEARUSD",
   "chartarrow": "BINANCE:NEARUSDT",
   "levels": [
    {
     "price": 3.04,
     "label": "8 Dec high"
    },
    {
     "price": 2.563,
     "label": "14 Dec high"
    },
    {
     "price": 2.461,
     "label": "19 Dec high"
    },
    {
     "price": 2.31,
     "label": "Breakout level"
    },
    {
     "price": 2.07,
     "label": "28 Dec low"
    },
    {
     "price": 2.029,
     "label": "22 Dec low"
    }
   ],
   "triggers": [
    {
     "timeframe": "1D",
     "type": "close_above",
     "level": 2.57,
     "note": "clears 14 Dec high and 4h 200 EMA"
    },
    {
     "timeframe": "1D",
     "type": "close_below",
     "level": 2.07,
     "note": "loses 28 Dec low"
    },
    {
     "timeframe": "4h",
     "type": "rsi_above",
     "level": 70,
     "note": "4h overbought"
    },
    {
     "timeframe": "4h",
     "type": "rsi_below",
     "level": 30,
     "note": "4h oversold"
    }
   ]
  }
 },
 "stocks": {
  "_comment": "Not read by scan.py (Kraken has no shares). Use FMP daily closes, as the existing alerts do; open the ChartArrow chart for intraday views.",
  "NVDA": {
   "chartarrow": "NASDAQ:NVDA",
   "levels": [
    {
     "price": 159.98,
     "label": "1 Dec high"
    },
    {
     "price": 146.25,
     "label": "21 Dec high"
    },
    {
     "price": 137.71,
     "label": "28 Dec low"
    },
    {
     "price": 133.61,
     "label": "23 Dec low"
    },
    {
     "price": 130.35,
     "label": "17 Dec gap"
    },
    {
     "price": 124.5,
     "label": "20 Nov low"
    },
    {
     "price": 118.25,
     "label": "16 Dec low"
    }
   ],
   "triggers": [
    {
     "timeframe": "1D",
     "type": "close_above",
     "level": 146.25,
     "note": "range breakout"
    },
    {
     "timeframe": "1D",
     "type": "close_below",
     "level": 137.7,
     "note": "loses 28 Dec low"
    },
    {
     "timeframe": "1D",
     "type": "rsi_above",
     "level": 70,
     "note": "daily overbought"
    },
    {
     "timeframe": "1D",
     "type": "rsi_below",
     "level": 30,
     "note": "daily oversold"
    }
   ]
  },
  "TSLA": {
   "chartarrow": "NASDAQ:TSLA",
   "levels": [
    {
     "price": 430.5,
     "label": "3 Dec high"
    },
    {
     "price": 406.2,
     "label": "21 Dec high"
    },
    {
     "price": 379.78,
     "label": "28 Dec low"
    },
    {
     "price": 357.7,
     "label": "7 Dec low"
    },
    {
     "price": 343.6,
     "label": "11 Dec low"
    }
   ],
   "triggers": [
    {
     "timeframe": "1D",
     "type": "close_above",
     "level": 406.2,
     "note": "clears 21 Dec high"
    },
    {
     "timeframe": "1D",
     "type": "close_below",
     "level": 378.8,
     "note": "loses 28 Dec low and 200-day average"
    },
    {
     "timeframe": "1D",
     "type": "rsi_above",
     "level": 70,
     "note": "daily overbought"
    },
    {
     "timeframe": "1D",
     "type": "rsi_below",
     "level": 30,
     "note": "daily oversold"
    }
   ]
  },
  "ANT": {
   "chartarrow": "NASDAQ:ANT",
   "note": "Listed 19 Nov 2026: no 100-day or 200-day average exists yet, so the 20/100-day rule cannot run before about April 2027.",
   "levels": [
    {
     "price": 161.87,
     "label": "24 Dec high"
    },
    {
     "price": 149.21,
     "label": "29 Dec low"
    },
    {
     "price": 135.12,
     "label": "22 Dec low"
    },
    {
     "price": 111.5,
     "label": "IPO first trade"
    },
    {
     "price": 73.85,
     "label": "25 Nov low"
    }
   ],
   "triggers": [
    {
     "timeframe": "1D",
     "type": "close_above",
     "level": 161.87,
     "note": "new high since listing"
    },
    {
     "timeframe": "1D",
     "type": "close_below",
     "level": 149.2,
     "note": "loses 29 Dec low"
    },
    {
     "timeframe": "1D",
     "type": "rsi_above",
     "level": 70,
     "note": "daily overbought"
    },
    {
     "timeframe": "1D",
     "type": "rsi_below",
     "level": 30,
     "note": "daily oversold"
    }
   ]
  }
 }
}
```

### scripts/market.py

```python
"""Shared data and indicator functions for the crypto chart monitor.

Data source: Kraken's public OHLC endpoint (no key needed). It returns up to
720 candles per interval; the last candle is still forming.
"""
import json
import urllib.request

API = "https://api.kraken.com/0/public/OHLC"
NATIVE = {"15m": 15, "30m": 30, "1h": 60, "4h": 240, "1D": 1440}
TIMEFRAMES = ["15m", "30m", "1h", "2h", "4h", "1D", "1W"]
MONDAY_OFFSET = 4 * 86400  # 1970-01-05 was a Monday


def _get(pair, interval):
    req = urllib.request.Request(f"{API}?pair={pair}&interval={interval}", headers={"User-Agent": "chart-monitor/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    if d.get("error"):
        raise RuntimeError(f"Kraken error for {pair}: {d['error']}")
    rows = next(v for k, v in d["result"].items() if k != "last")
    return [{"t": int(x[0]), "o": float(x[1]), "h": float(x[2]), "l": float(x[3]), "c": float(x[4]), "v": float(x[6])} for x in rows]


def _resample(cs, key):
    out = []
    for x in cs:
        k = key(x["t"])
        if out and out[-1]["k"] == k:
            b = out[-1]
            b["h"] = max(b["h"], x["h"]); b["l"] = min(b["l"], x["l"]); b["c"] = x["c"]; b["v"] += x["v"]
        else:
            out.append({"k": k, "t": x["t"], "o": x["o"], "h": x["h"], "l": x["l"], "c": x["c"], "v": x["v"]})
    return out


def candles(pair, tf):
    """Candles for a timeframe, oldest first. 2h is built from 1h, 1W (Monday start) from 1D."""
    if tf in NATIVE:
        return _get(pair, NATIVE[tf])
    if tf == "2h":
        return _resample(_get(pair, 60), lambda t: t // 7200)
    if tf == "1W":
        return _resample(_get(pair, 1440), lambda t: (t - MONDAY_OFFSET) // 604800)
    raise ValueError(f"Unknown timeframe {tf}; use one of {TIMEFRAMES}")


def weekly_sma200(pair):
    """200-week average from Kraken's native weekly candles (daily history is too short for it)."""
    c = [x["c"] for x in _get(pair, 10080)]
    return sum(c[-200:]) / 200 if len(c) >= 200 else None


def sma(v, n):
    return sum(v[-n:]) / n if len(v) >= n else None


def sma_series(v, n):
    out, s = [None] * len(v), 0.0
    for i, x in enumerate(v):
        s += x
        if i >= n:
            s -= v[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


def rsi_series(c, n=14):
    """Wilder's RSI."""
    out = [None] * len(c)
    if len(c) <= n:
        return out
    g = l = 0.0
    for i in range(1, n + 1):
        d = c[i] - c[i - 1]; g += max(d, 0); l += max(-d, 0)
    g /= n; l /= n
    out[n] = 100 - 100 / (1 + g / l) if l else 100.0
    for i in range(n + 1, len(c)):
        d = c[i] - c[i - 1]
        g = (g * (n - 1) + max(d, 0)) / n; l = (l * (n - 1) + max(-d, 0)) / n
        out[i] = 100 - 100 / (1 + g / l) if l else 100.0
    return out


def rsi_label(r):
    if r is None: return "n/a"
    if r >= 70: return "OVERBOUGHT"
    if r <= 30: return "OVERSOLD"
    if r >= 60: return "strong"
    if r <= 40: return "weak"
    return "neutral"


def fmt(x):
    if x is None: return "n/a"
    return f"{x:,.0f}" if x >= 1000 else (f"{x:.2f}" if x >= 10 else f"{x:.4f}")

```

### scripts/scan.py

```python
#!/usr/bin/env python3
"""Multi-timeframe scan: price, 30- and 200-period averages, RSI and overbought/oversold
status for each coin, plus a check of the alert triggers in watchlist.json.

  python3 scan.py                       # whole watchlist, default timeframes
  python3 scan.py --symbols BTC,SOL --timeframes 1h,4h,1D
  python3 scan.py --json                # machine-readable
"""
import argparse, datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market as m

HERE = os.path.dirname(os.path.abspath(__file__))


def scan_symbol(pair, tfs):
    rows = {}
    for tf in tfs:
        cs = m.candles(pair, tf)
        c = [x["c"] for x in cs]
        s200 = m.sma(c, 200)
        if tf == "1W" and s200 is None:
            s200 = m.weekly_sma200(pair)
        r = m.rsi_series(c)[-1]
        s30 = m.sma(c, 30)
        above = [None if a is None else c[-1] > a for a in (s30, s200)]
        trend = "n/a" if None in above else ("above both" if all(above) else ("below both" if not any(above) else "mixed"))
        rows[tf] = {"last": c[-1], "last_closed": c[-2], "sma30": s30, "sma200": s200, "rsi": r, "status": m.rsi_label(r),
                    "trend": trend, "candle_open_utc": dt.datetime.fromtimestamp(cs[-1]["t"], dt.timezone.utc).strftime("%Y-%m-%d %H:%M")}
    return rows


def trend_rule(pair):
    """The 20-day vs 100-day average rule on CLOSED daily candles, plus how far it is from flipping."""
    c = [x["c"] for x in m.candles(pair, "1D")][:-1]
    a20, a100 = m.sma(c, 20), m.sma(c, 100)
    flip30 = sum(c[-70:]) / 70  # constant price that, held for 30 days, makes the 20-day meet the 100-day
    sim, days = list(c), None
    for n in range(1, 201):
        sim.append(c[-1])
        if m.sma(sim, 20) >= m.sma(sim, 100):
            days = n; break
    return {"close": c[-1], "sma20": a20, "sma100": a100, "gap_pct": (a20 / a100 - 1) * 100, "signal": "IN MARKET" if a20 > a100 else "STAY IN CASH",
            "price_to_flip_in_30d": flip30, "days_to_flip_if_flat": days}


def check_triggers(sym, cfg, rows_cache):
    hits = []
    for t in cfg.get("triggers", []):
        tf = t["timeframe"]
        if tf not in rows_cache:
            rows_cache.update(scan_symbol(cfg["pair"], [tf]))
        row = rows_cache[tf]
        kind, lvl = t["type"], t["level"]
        value = row["rsi"] if kind.startswith("rsi") else row["last_closed"]
        fired = value > lvl if kind in ("close_above", "rsi_above") else value < lvl
        hits.append({"symbol": sym, "timeframe": tf, "type": kind, "level": lvl, "value": value, "fired": fired, "note": t.get("note", "")})
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--watchlist", default=os.path.join(HERE, "..", "watchlist.json"))
    ap.add_argument("--symbols", help="comma-separated, e.g. BTC,ETH (default: all in the watchlist)")
    ap.add_argument("--timeframes", default="15m,1h,4h,1D,1W")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    wl = json.load(open(a.watchlist))["symbols"]
    syms = [s.strip().upper() for s in a.symbols.split(",")] if a.symbols else list(wl)
    tfs = [t.strip() for t in a.timeframes.split(",")]
    out = {"generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), "source": "Kraken public OHLC", "symbols": {}, "triggers": []}
    for s in syms:
        if s not in wl:
            sys.exit(f"{s} is not in the watchlist ({', '.join(wl)})")
        rows = scan_symbol(wl[s]["pair"], tfs)
        out["symbols"][s] = {"pair": wl[s]["pair"], "timeframes": rows, "trend_rule": trend_rule(wl[s]["pair"])}
        out["triggers"] += check_triggers(s, wl[s], dict(rows))
    if a.json:
        print(json.dumps(out, indent=1)); return
    print(f"Scan at {out['generated_utc']} UTC. Source: {out['source']}. RSI is 14-period; averages are simple (SMA).\n")
    for s, d in out["symbols"].items():
        first = next(iter(d["timeframes"].values()))
        print(f"### {s} ({d['pair']}) last {m.fmt(first['last'])}\n")
        print("| Timeframe | RSI 14 | Status | 30-period avg | 200-period avg | Price vs averages |")
        print("|---|---|---|---|---|---|")
        for tf, r in d["timeframes"].items():
            print(f"| {tf} | {r['rsi']:.1f} | {r['status']} | {m.fmt(r['sma30'])} | {m.fmt(r['sma200'])} | {r['trend']} |")
        print()
    print("### Trend rule: 20-day vs 100-day average (closed daily candles)\n")
    print("| Coin | Signal | Last close | 20-day avg | 100-day avg | Gap | Price to flip within 30 days | Days to flip if price stays flat |")
    print("|---|---|---|---|---|---|---|---|")
    for s, d in out["symbols"].items():
        t = d["trend_rule"]
        print(f"| {s} | {t['signal']} | {m.fmt(t['close'])} | {m.fmt(t['sma20'])} | {m.fmt(t['sma100'])} | {t['gap_pct']:+.1f}% | {m.fmt(t['price_to_flip_in_30d'])} | {t['days_to_flip_if_flat'] or 'over 200'} |")
    print()
    fired = [t for t in out["triggers"] if t["fired"]]
    print(f"### Triggers: {len(fired)} of {len(out['triggers'])} fired\n")
    for t in out["triggers"]:
        mark = "FIRED" if t["fired"] else "waiting"
        val = f"{t['value']:.1f}" if t["type"].startswith("rsi") else m.fmt(t["value"])
        print(f"- [{mark}] {t['symbol']} {t['timeframe']} {t['type']} {m.fmt(t['level']) if not t['type'].startswith('rsi') else t['level']} (now {val}) {t['note']}")


if __name__ == "__main__":
    main()

```
