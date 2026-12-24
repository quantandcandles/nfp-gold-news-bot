# server_clock.py - turn New York release times into broker server time

import time
from datetime import datetime, timedelta, timezone
import MetaTrader5 as mt5
import config
from log import log


def measure_offset(wait_seconds=30):
    """Hours between the broker server clock and UTC. Uses a brand-new gold price only:
    an old price (market closed, daily break) would give the wrong clock."""
    if config.SERVER_UTC_OFFSET is not None:
        return float(config.SERVER_UTC_OFFSET)
    first = mt5.symbol_info_tick(config.SYMBOL)
    if first is None:
        return None
    for _ in range(int(wait_seconds / 0.2)):
        time.sleep(0.2)
        tick = mt5.symbol_info_tick(config.SYMBOL)
        if tick is not None and tick.time_msc != first.time_msc:      # a new price just arrived
            diff = tick.time_msc / 1000 - time.time()                 # server stamps are written as if UTC
            hours = round(diff / 1800) / 2
            if -12 <= hours <= 14 and abs(diff - hours * 3600) < 30:
                return hours
            return None
    return None


def wait_for_offset():
    shown = False
    while True:
        hours = measure_offset()
        if hours is not None:
            return hours
        if not shown:
            log("Waiting for live gold prices to read the server clock (is the market open?) ...")
            shown = True
        time.sleep(5)


def to_server(moment, offset):
    """Any timezone-aware time -> broker server clock (no timezone attached)."""
    return moment.astimezone(timezone.utc).replace(tzinfo=None) + timedelta(hours=offset)


def server_now(offset):
    return datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(hours=offset)


def as_mt5_time(server_dt):
    """MT5 reads every datetime as UTC, but its price history is stamped in server time."""
    return server_dt.replace(tzinfo=timezone.utc)
