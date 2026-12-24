"""Save gold ticks (bid and ask) around each past NFP release, for a tick-by-tick test of the rules.
Price data only: no login, no account details. Attaches to the MT5 that is already open."""
import csv
import gzip
import os
import time
from datetime import datetime, timezone

import MetaTrader5 as mt5

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "ticks")

# past NFP releases, all at 08:30 New York = 15:30 broker server time
RELEASES = ["2025-08-01", "2025-09-05", "2025-11-20", "2025-12-16", "2026-01-09", "2026-02-11",
            "2026-03-06", "2026-05-08", "2026-06-05", "2026-07-02", "2026-08-07", "2026-09-04",
            "2026-10-02", "2026-11-06", "2026-12-04"]


def connect():
    """Never logs in or switches accounts."""
    if load_dotenv:
        load_dotenv(os.path.join(HERE, "..", ".env"))
    path = os.getenv("MT5_PATH")
    if (mt5.initialize(path=path) if path else mt5.initialize()):
        return
    raise SystemExit(f"Could not reach MT5 {mt5.last_error()} - open MT5, log in, and run this again")


def gold_symbol():
    for name in ("XAUUSD", "XAUUSD.", "XAUUSDm", "XAUUSD+", "GOLD"):
        if mt5.symbol_info(name):
            return name
    raise SystemExit("No gold symbol found in Market Watch")


def server_time(text):
    # MT5 reads datetimes as UTC, and its price history is stamped in server time
    return datetime.fromisoformat(text).replace(tzinfo=timezone.utc)


def main():
    connect()
    symbol = gold_symbol()
    mt5.symbol_select(symbol, True)
    os.makedirs(OUT, exist_ok=True)
    print(f"Gold symbol: {symbol}")
    for day in RELEASES:
        start, end = server_time(f"{day} 15:10:00"), server_time(f"{day} 23:59:59")
        ticks = None
        for _ in range(5):                      # MT5 downloads tick history on the first ask
            ticks = mt5.copy_ticks_range(symbol, start, end, mt5.COPY_TICKS_ALL)
            if ticks is not None and len(ticks) > 0:
                break
            time.sleep(3)
        if ticks is None or len(ticks) == 0:
            print(f"  {day}: no ticks on this broker")
            continue
        path = os.path.join(OUT, f"{symbol}_ticks_{day}.csv.gz")
        with gzip.open(path, "wt", newline="") as f:
            w = csv.writer(f)
            w.writerow(["time_msc", "bid", "ask"])
            for t in ticks:
                w.writerow([int(t["time_msc"]), f"{t['bid']:.2f}", f"{t['ask']:.2f}"])
        release_ms = int(server_time(f"{day} 15:30:00").timestamp() * 1000)
        near = [t for t in ticks if release_ms - 60_000 <= t["time_msc"] <= release_ms + 300_000]
        widest = max((t["ask"] - t["bid"] for t in near), default=0)
        first = datetime.fromtimestamp(ticks[0]["time_msc"] / 1000, tz=timezone.utc).strftime("%H:%M:%S")
        print(f"  {day}: {len(ticks):,} ticks from {first} | widest spread at the news ${widest:.2f}")
    mt5.shutdown()
    print(f"Done. Files are in: {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main()
