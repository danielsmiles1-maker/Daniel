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
