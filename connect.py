# connect.py - attach to the MT5 terminal that is already open and logged in.
# This bot never logs in and never switches accounts.

import os
import MetaTrader5 as mt5
from dotenv import load_dotenv
import config
from log import log

REAL_ACCOUNT_NOTE = ("This MT5 is logged into a real-money account. The bot only places trades on a practice "
                     "account, unless you add ALLOW_REAL_ACCOUNT=1 to your .env file")


def connect(trading=True):
    load_dotenv()
    path = os.getenv("MT5_PATH")        # optional: which MT5 to attach to
    ok = mt5.initialize(path=path) if path else mt5.initialize()
    if not ok:
        raise SystemExit(f"Could not reach MT5 {mt5.last_error()} - open MT5, log in, then run again")
    account = mt5.account_info()
    if account is None:
        raise SystemExit("MT5 is open but not logged in - log in inside MT5, then run again")
    if account.trade_mode == mt5.ACCOUNT_TRADE_MODE_REAL and os.getenv("ALLOW_REAL_ACCOUNT") != "1":
        if trading:
            raise SystemExit(REAL_ACCOUNT_NOTE)
        log("Note: " + REAL_ACCOUNT_NOTE)
    if not mt5.symbol_select(config.SYMBOL, True):
        raise SystemExit(f"{config.SYMBOL} is not in Market Watch")
    log(f"Connected to MT5 | {config.SYMBOL} ready")
    if not algo_trading_on():
        log("Algo Trading is OFF in MT5 - switch it on before the news")


def algo_trading_on():
    term = mt5.terminal_info()
    return bool(term and term.trade_allowed)
