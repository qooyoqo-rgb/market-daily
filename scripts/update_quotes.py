"""Fetch market snapshots for the static website; uses only Python's standard library."""

import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
INSTRUMENTS = (("gold", "GC=F"), ("nasdaq", "^IXIC"))


def finite(value):
    return isinstance(value, (int, float)) and math.isfinite(value)


def fetch_quote(instrument):
    instrument_id, symbol = instrument
    last_error = None
    for host in ("query1.finance.yahoo.com", "query2.finance.yahoo.com"):
        for attempt in range(2):
            try:
                url = f"https://{host}/v8/finance/chart/{quote(symbol, safe='')}?interval=1d&range=1mo"
                request = Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
                with urlopen(request, timeout=15) as response:
                    chart = json.load(response)["chart"]["result"][0]
                meta = chart["meta"]
                price, timestamp = meta["regularMarketPrice"], meta["regularMarketTime"]
                if not finite(price) or price <= 0 or not finite(timestamp):
                    raise ValueError("Invalid quote")
                closes = chart["indicators"]["quote"][0]["close"]
                points = [{"time": t, "value": v} for t, v in zip(chart.get("timestamp", []), closes) if finite(v)]
                previous = meta.get("previousClose")
                if not finite(previous):
                    if finite(meta.get("fulldayPrice")) and finite(meta.get("fulldayChange")):
                        previous = meta["fulldayPrice"] - meta["fulldayChange"]
                    else:
                        previous = points[-2]["value"] if len(points) >= 2 else None
                return {"id": instrument_id, "price": price, "time": timestamp,
                        "change": price - previous if finite(previous) else None,
                        "percent": (price - previous) / previous * 100 if finite(previous) and previous else None,
                        "points": points, "source": "Yahoo Finance"}
            except Exception as error:
                last_error = error
                if attempt == 0:
                    time.sleep(2)
    raise RuntimeError(f"Cannot fetch {symbol}: {last_error}")


def main():
    # Do not overwrite the previous complete snapshot if either upstream fails.
    with ThreadPoolExecutor(max_workers=2) as pool:
        quotes = list(pool.map(fetch_quote, INSTRUMENTS))
    body = {"fetchedAt": datetime.now(timezone.utc).isoformat(), "quotes": quotes}
    target = ROOT / "data" / "quotes.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(body, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    temporary.replace(target)
    print("Updated gold and Nasdaq quotes.")


if __name__ == "__main__":
    main()
