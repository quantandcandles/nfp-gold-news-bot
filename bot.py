# bot.py - the NFP gold news bot
#   python bot.py           run it for the next NFP release
#   python bot.py --check   show the plan and ask the broker to check the orders (nothing is sent)

import sys
import time
from datetime import timedelta
import MetaTrader5 as mt5
import config
from log import log
from display import banner, status_line, clock
from connect import connect, algo_trading_on
from nfp_calendar import next_release, CalendarError
from server_clock import wait_for_offset, to_server, server_now, as_mt5_time
from orders import gold, straddle_prices, place_order, check_order, my_orders, my_positions
from manage import TradeWatcher
from day_end import close_everything
from report import day_results


def plan():
    try:
        release_ny = next_release()
    except CalendarError as e:
        raise SystemExit(f"No orders: {e}")
    offset = wait_for_offset()
    release = to_server(release_ny, offset)
    place_at = release - timedelta(minutes=config.MINUTES_BEFORE)
    hh, mm = map(int, config.DAY_END_SERVER.split(":"))
    day_end = release.replace(hour=hh, minute=mm, second=0, microsecond=0)
    log(f"Next NFP: {release_ny:%a %d %b %Y %H:%M} New York  =  {release:%H:%M} server time")
    log(f"Orders go in at {place_at:%H:%M} | everything closes at {day_end:%H:%M} (server time)")
    return offset, release, place_at, day_end


def price_now():
    tick = mt5.symbol_info_tick(config.SYMBOL)
    return tick.bid if tick else 0.0


def check():
    offset, release, place_at, day_end = plan()
    info = gold()
    price = price_now()
    log(f"If the orders went in now, with gold at {price:.2f}:")
    for side, (entry, sl) in straddle_prices(price, info.digits).items():
        ok, answer = check_order(side, entry, sl)
        log(f"  {side.upper()} STOP {entry:.2f} | stop {sl:.2f} | broker: {answer}")
    log(f"Algo Trading in MT5: {'ON' if algo_trading_on() else 'OFF'}")
    log("Check only - nothing was sent")


def wait_until(target, offset, label):
    while True:
        left = (target - server_now(offset)).total_seconds()
        if left <= 0:
            print()
            return
        status_line(f"{label} in {clock(left)} | gold {price_now():,.2f}")
        time.sleep(config.LOOP_SECONDS)


def place_straddle(offset, release):
    """Both waiting orders, priced from gold 5 minutes before the news. Retries until the release."""
    info = gold()
    price = price_now()
    prices = straddle_prices(price, info.digits)
    log(f"Gold at {price:.2f} - placing the buy stop and the sell stop")
    placed, warned = {}, False
    while server_now(offset) < release:
        if not algo_trading_on():
            if not warned:
                log("Algo Trading is OFF - switch it on in MT5 to place the orders")
                warned = True
            time.sleep(1)
            continue
        for side, (entry, sl) in prices.items():
            if side not in placed:
                ticket = place_order(side, entry, sl)
                if ticket:
                    placed[side] = ticket
        if len(placed) == 2:
            return True
        time.sleep(1)
    log(f"News is out - {len(placed)} of 2 orders placed")
    return bool(placed)


def manage_until(day_end, offset, release):
    watcher = TradeWatcher()
    news_out = server_now(offset) >= release
    while server_now(offset) < day_end:
        if not news_out and server_now(offset) >= release:
            print()
            log("NFP IS OUT")
            news_out = True
        positions = watcher.update()
        if news_out and not positions and not my_orders():
            print()
            log("Both trades are finished for today")
            return
        if not news_out:
            status_line(f"NFP in {clock((release - server_now(offset)).total_seconds())} | gold {price_now():,.2f}")
        else:
            trades = " | ".join(f"{'BUY' if p.type == mt5.POSITION_TYPE_BUY else 'SELL'} "
                                f"{(p.price_current - p.price_open) / 0.1 * (1 if p.type == mt5.POSITION_TYPE_BUY else -1):+.0f} pips"
                                for p in positions) or "no trade open yet"
            status_line(f"{trades} | day close in {clock((day_end - server_now(offset)).total_seconds())}")
        time.sleep(config.LOOP_SECONDS)
    print()
    log("End of the trading day - closing everything")
    close_everything()
    watcher.update()


def summary(release, offset):
    day_start = release.replace(hour=0, minute=0, second=0, microsecond=0)
    results = day_results(as_mt5_time(day_start), as_mt5_time(server_now(offset) + timedelta(minutes=1)))
    if not results:
        log("No trades today")
        return
    for r in results:
        log(f"  {r['side'].upper():4} {r['open']:.2f} -> {r['close']:.2f}  {r['pips']:+d} pips  ({r['how']})")
    log(f"Total: {sum(r['pips'] for r in results):+d} pips")


def run():
    offset, release, place_at, day_end = plan()
    if server_now(offset) >= day_end:
        log("Today's NFP trading day is already over")
        return
    if my_orders() or my_positions():
        log("This bot's orders or trades are already in MT5 - picking them up")
    else:
        wait_until(place_at, offset, "Orders go in")
        if server_now(offset) > place_at + timedelta(seconds=60):
            log("Started too late - the 5-minute mark has passed, so no orders today")
            return
        if not place_straddle(offset, release):
            log("No orders went in - stopping")
            return
    manage_until(day_end, offset, release)
    summary(release, offset)


if __name__ == "__main__":
    checking = "--check" in sys.argv
    banner()
    connect(trading=not checking)
    try:
        check() if checking else run()
    except KeyboardInterrupt:
        print()
        log("Stopped by you - orders and trades in MT5 stay as they are")
    finally:
        mt5.shutdown()
