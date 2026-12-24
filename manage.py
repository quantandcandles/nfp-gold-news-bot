# manage.py - watch every open trade: keep its best price and move its stop

from datetime import datetime, timezone
import MetaTrader5 as mt5
import config
from log import log
from orders import my_positions, set_stop, side_of
from trailing import wanted_stop
from report import trade_result


def _mt5_time(msc):
    return datetime.fromtimestamp(msc / 1000, tz=timezone.utc)


class TradeWatcher:
    def __init__(self):
        self.best = {}          # trade ticket -> best price since it opened
        self.last_msc = None    # newest price tick already counted
        self.sent_at = {}       # trade ticket -> when its stop was last changed (ms)
        self.shown = {}         # trade ticket -> stop last written to the log
        tick = mt5.symbol_info_tick(config.SYMBOL)
        self.started_msc = tick.time_msc if tick else 0

    def _new_ticks(self):
        tick = mt5.symbol_info_tick(config.SYMBOL)
        if tick is None:
            return []
        if self.last_msc is None:
            self.last_msc = tick.time_msc
            return [tick]
        got = mt5.copy_ticks_from(config.SYMBOL, _mt5_time(self.last_msc), 100000, mt5.COPY_TICKS_ALL)
        new = [t for t in (got if got is not None else []) if t["time_msc"] > self.last_msc]
        if new:
            self.last_msc = int(new[-1]["time_msc"])
        return new or [tick]

    def _best_since_open(self, pos, side):
        best = pos.price_open
        got = mt5.copy_ticks_from(config.SYMBOL, _mt5_time(pos.time_msc), 100000, mt5.COPY_TICKS_ALL)
        for t in (got if got is not None else []):
            if t["time_msc"] >= pos.time_msc:
                best = max(best, t["bid"]) if side == "buy" else min(best, t["ask"])
        return best

    def update(self):
        positions = my_positions()
        ticks = self._new_ticks()
        info = mt5.symbol_info(config.SYMBOL)
        tick = mt5.symbol_info_tick(config.SYMBOL)
        gap = max(info.trade_stops_level, info.trade_freeze_level) * info.point

        for pos in positions:
            side = side_of(pos)
            if pos.ticket not in self.best:
                self.best[pos.ticket] = self._best_since_open(pos, side)
                if pos.time_msc < self.started_msc - 2000:
                    log(f"{side.upper()} already open from {pos.price_open:.2f} | stop {pos.sl:.2f}")
                else:
                    log(f"{side.upper()} OPENED at {pos.price_open:.2f} | stop {pos.sl:.2f}")
            best = self.best[pos.ticket]
            for t in ticks:
                if _field(t, "time_msc") >= pos.time_msc:
                    best = max(best, _field(t, "bid")) if side == "buy" else min(best, _field(t, "ask"))
            self.best[pos.ticket] = best

            stop = pos.sl or (pos.price_open - config.START_STOP if side == "buy" else pos.price_open + config.START_STOP)
            want = round(wanted_stop(side, pos.price_open, stop, best), info.digits)
            moved = (want - stop) if side == "buy" else (stop - want)
            room = (tick.bid - want) if side == "buy" else (want - tick.ask)
            waited = tick.time_msc - self.sent_at.get(pos.ticket, 0) >= config.STOP_CHANGE_EVERY_MS
            if moved >= config.TRAIL_STEP - 1e-9 and room > gap and waited and set_stop(pos, want):
                self.sent_at[pos.ticket] = tick.time_msc
                self._show(pos, side, want)

        still_open = {p.ticket for p in positions}
        for ticket in [t for t in self.best if t not in still_open]:
            r = trade_result(ticket)
            if r:
                log(f"{r['side'].upper()} CLOSED at {r['close']:.2f} | {r['pips']:+d} pips | {r['how']}")
            for d in (self.best, self.sent_at, self.shown):
                d.pop(ticket, None)
        return positions

    def _show(self, pos, side, stop):
        """Log the breakeven move, then the trailing stop every LOG_STOP_EVERY dollars."""
        last = self.shown.get(pos.ticket)
        at_open = abs(stop - pos.price_open) < 1e-6
        gained = None if last is None else abs(stop - last)
        if at_open and last is None:
            log(f"{side.upper()} +100 pips - stop moved to breakeven {stop:.2f}")
        elif last is None or gained >= config.LOG_STOP_EVERY - 1e-9:
            locked = round((stop - pos.price_open) / 0.1 * (1 if side == "buy" else -1))
            log(f"{side.upper()} trailing stop {stop:.2f} | {locked:+d} pips locked in")
        else:
            return
        self.shown[pos.ticket] = stop


def _field(t, name):
    return t[name] if not hasattr(t, name) else getattr(t, name)
