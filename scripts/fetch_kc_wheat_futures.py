#!/usr/bin/env python3
"""Fetch the KC HRW wheat futures front-month quote (Yahoo Finance's public
chart API, symbol KE=F) and write it to kc_wheat_futures.json.

TradingView's free embeddable ticker-tape widget cannot resolve CBOT futures
symbols (CBOT:KE1!, CBOT:ZW1!, etc. all show a permanent error icon --
confirmed by testing several CBOT/NYMEX/COMEX futures symbols side by side
with a working ETF/forex symbol) -- CME/CBOT futures data is evidently
restricted to signed-in/paid TradingView accounts, even for delayed quotes.
This script replaces that embed with a quote fetched server-side, the same
pattern already used for grain_bids.json.
"""
import json
import sys
import urllib.request

YAHOO_URL = "https://query1.finance.yahoo.com/v8/finance/chart/KE=F?interval=1d&range=5d"


def fetch():
    req = urllib.request.Request(YAHOO_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.load(resp)
    meta = data["chart"]["result"][0]["meta"]
    # Futures are quoted in cents/bu; the rest of this dashboard quotes $/bu.
    price_per_bu = round(meta["regularMarketPrice"] / 100, 4)
    change_per_bu = round(meta.get("fulldayChange", 0) / 100, 4)
    return {
        "symbol": meta["symbol"],
        "contract_label": meta.get("shortName", meta["symbol"]),
        "price_per_bu": price_per_bu,
        "change_per_bu": change_per_bu,
        "change_pct": meta.get("fulldayChangePercent"),
        "day_high_per_bu": round(meta["regularMarketDayHigh"] / 100, 4) if meta.get("regularMarketDayHigh") else None,
        "day_low_per_bu": round(meta["regularMarketDayLow"] / 100, 4) if meta.get("regularMarketDayLow") else None,
        "market_time_epoch": meta.get("regularMarketTime"),
        "source": "Yahoo Finance (public chart API), symbol KE=F",
        "source_url": "https://finance.yahoo.com/quote/KE=F/",
        "note": "Front-month continuous KC HRW wheat futures (CBOT). Delayed quote, for reference only -- not a cash bid at any specific elevator.",
    }


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "kc_wheat_futures.json"
    quote = fetch()
    with open(out_path, "w") as f:
        json.dump(quote, f, indent=2)
        f.write("\n")
    print(f"Wrote {out_path}: {quote['contract_label']} ${quote['price_per_bu']}/bu")


if __name__ == "__main__":
    main()
