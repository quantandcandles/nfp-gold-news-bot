# trailing.py - where a trade's stop should be right now

import config


def better(side, a, b):
    """The stop that protects more: higher for a buy, lower for a sell."""
    return max(a, b) if side == "buy" else min(a, b)


def wanted_stop(side, open_price, stop, best):
    """best = the best bid since the trade opened (buy) or the best ask (sell).
    The stop only ever moves in the trade's favour."""
    sign = 1 if side == "buy" else -1
    want = stop
    if sign * (best - open_price) >= config.BREAKEVEN_AT - 1e-9:
        want = better(side, want, open_price)
    want = better(side, want, best - sign * config.TRAIL_DISTANCE)
    return want
