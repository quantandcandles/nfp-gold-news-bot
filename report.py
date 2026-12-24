# report.py - read how a finished trade went from the MT5 history

import MetaTrader5 as mt5
import config

PIP = 0.10      # gold
REASONS = {mt5.DEAL_REASON_SL: "stop", mt5.DEAL_REASON_TP: "target", mt5.DEAL_REASON_EXPERT: "day close"}


def trade_result(ticket):
    deals = mt5.history_deals_get(position=ticket) or []
    opened = next((d for d in deals if d.entry == mt5.DEAL_ENTRY_IN), None)
    closed = [d for d in deals if d.entry in (mt5.DEAL_ENTRY_OUT, mt5.DEAL_ENTRY_OUT_BY)]
    if opened is None or not closed:
        return None
    last = closed[-1]
    side = "buy" if opened.type == mt5.DEAL_TYPE_BUY else "sell"
    sign = 1 if side == "buy" else -1
    return {
        "side": side,
        "open": opened.price,
        "close": last.price,
        "pips": round(sign * (last.price - opened.price) / PIP),
        "profit": sum(d.profit + d.commission + d.swap + d.fee for d in closed) + opened.commission,
        "how": REASONS.get(last.reason, "closed"),
    }


def day_results(day_start, now):
    """Every trade this bot finished since day_start (MT5 times)."""
    deals = mt5.history_deals_get(day_start, now) or []
    tickets = sorted({d.position_id for d in deals if d.magic == config.MAGIC and d.entry == mt5.DEAL_ENTRY_OUT})
    return [r for r in (trade_result(t) for t in tickets) if r]
