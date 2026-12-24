# check.py - shows the plan for the next NFP and asks the broker to check both orders.
# Nothing is sent. Same as:  python bot.py --check

import MetaTrader5 as mt5
from display import banner
from connect import connect
from bot import check

if __name__ == "__main__":
    banner()
    connect(trading=False)
    try:
        check()
    finally:
        mt5.shutdown()
