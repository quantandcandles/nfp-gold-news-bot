# day_end.py - end of the trading day: cancel every waiting order, close every trade

import time
from orders import my_orders, my_positions, cancel_order, close_position
from log import log


def close_everything():
    for _ in range(5):
        orders, positions = my_orders(), my_positions()
        if not orders and not positions:
            return True
        for o in orders:
            cancel_order(o)
        for p in positions:
            close_position(p)
        time.sleep(1)
    log("Some orders or trades are still open - close them in MT5")
    return False
