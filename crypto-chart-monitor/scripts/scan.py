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
