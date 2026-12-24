# orders.py - place, find, cancel and close the bot's own orders and trades

import MetaTrader5 as mt5
import config
from log import log

DONE = (mt5.TRADE_RETCODE_DONE, mt5.TRADE_RETCODE_PLACED)
BAD_FILLING = mt5.TRADE_RETCODE_INVALID_FILL


def gold():
    return mt5.symbol_info(config.SYMBOL)


def fillings(info):
    """Filling modes to try, the ones the broker lists first."""
    listed = []
    if info.filling_mode & 1:
        listed.append(mt5.ORDER_FILLING_FOK)
    if info.filling_mode & 2:
        listed.append(mt5.ORDER_FILLING_IOC)
    rest = [f for f in (mt5.ORDER_FILLING_FOK, mt5.ORDER_FILLING_IOC, mt5.ORDER_FILLING_RETURN) if f not in listed]
    return listed + rest


def order_life(info):
    """Waiting orders end with the trading day if the broker allows it - a safety net if the bot stops."""
    return mt5.ORDER_TIME_DAY if info.expiration_mode & 2 else mt5.ORDER_TIME_GTC


def straddle_prices(price, digits):
    """The buy stop above the price and the sell stop below it, each with its starting stop."""
    buy = round(price + config.ORDER_DISTANCE, digits)
    sell = round(price - config.ORDER_DISTANCE, digits)
    return {"buy": (buy, round(buy - config.START_STOP, digits)),
            "sell": (sell, round(sell + config.START_STOP, digits))}


def _pending_request(side, price, sl, info, filling):
    return {
        "action": mt5.TRADE_ACTION_PENDING,
        "symbol": config.SYMBOL,
        "volume": config.LOTS,
        "type": mt5.ORDER_TYPE_BUY_STOP if side == "buy" else mt5.ORDER_TYPE_SELL_STOP,
        "price": price,
        "sl": sl,
        "tp": 0.0,
        "magic": config.MAGIC,
        "comment": config.COMMENT,
        "type_time": order_life(info),
        "type_filling": filling,
    }


def place_order(side, price, sl):
    info = gold()
    res = None
    for filling in fillings(info):
        res = mt5.order_send(_pending_request(side, price, sl, info, filling))
        if res is not None and res.retcode in DONE:
            log(f"{side.upper()} STOP placed at {price:.2f} | stop {sl:.2f}")
            return res.order
        if res is None or res.retcode != BAD_FILLING:
            break
    log(f"{side.upper()} STOP not placed: {_why(res)}")
    return None


def check_order(side, price, sl):
    """Ask the broker if the order would be accepted. Nothing is sent."""
    info = gold()
    res = None
    for filling in fillings(info):
        res = mt5.order_check(_pending_request(side, price, sl, info, filling))
        if res is not None and res.retcode == 0:
            return True, "accepted"
        if res is None or res.retcode != BAD_FILLING:
            break
    return False, _why(res)


def my_orders():
    return [o for o in (mt5.orders_get(symbol=config.SYMBOL) or []) if o.magic == config.MAGIC]


def my_positions():
    return [p for p in (mt5.positions_get(symbol=config.SYMBOL) or []) if p.magic == config.MAGIC]


def side_of(pos):
    return "buy" if pos.type == mt5.POSITION_TYPE_BUY else "sell"


def cancel_order(order):
    res = mt5.order_send({"action": mt5.TRADE_ACTION_REMOVE, "order": order.ticket})
    ok = res is not None and res.retcode in DONE
    log(f"Order #{order.ticket} cancelled" if ok else f"Cancel #{order.ticket} failed: {_why(res)}")
    return ok


def close_position(pos):
    info = gold()
    tick = mt5.symbol_info_tick(config.SYMBOL)
    buy = pos.type == mt5.POSITION_TYPE_BUY
    res = None
    for filling in fillings(info):
        res = mt5.order_send({
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": config.SYMBOL,
            "volume": pos.volume,
            "type": mt5.ORDER_TYPE_SELL if buy else mt5.ORDER_TYPE_BUY,
            "position": pos.ticket,
            "price": tick.bid if buy else tick.ask,
            "deviation": config.DEVIATION,
            "magic": config.MAGIC,
            "comment": config.COMMENT,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": filling,
        })
        if res is not None and res.retcode in DONE:
            return True
        if res is None or res.retcode != BAD_FILLING:
            break
    log(f"Close #{pos.ticket} failed: {_why(res)}")
    return False


def set_stop(pos, sl):
    res = mt5.order_send({
        "action": mt5.TRADE_ACTION_SLTP,
        "symbol": config.SYMBOL,
        "position": pos.ticket,
        "sl": sl,
        "tp": pos.tp,
        "magic": config.MAGIC,
    })
    return res is not None and res.retcode in DONE


def _why(res):
    if res is None:
        return f"no answer from MT5 {mt5.last_error()}"
    return f"{res.retcode} {res.comment}"
