# config.py - every setting in one place. Change these, not the bot code.
# Gold: 1 pip = $0.10, so $10 = 100 pips and $30 = 300 pips.

SYMBOL = "XAUUSD"
LOTS = 0.10                 # size of each trade

# the two waiting orders
MINUTES_BEFORE = 5          # placed this many minutes before the NFP release
ORDER_DISTANCE = 10.0       # $ above the price (buy stop) and $ below it (sell stop)

# stops, in $ from each trade's own open price
START_STOP = 10.0           # starting stop
BREAKEVEN_AT = 10.0         # this far in profit -> stop moves to the open price
TRAIL_DISTANCE = 30.0       # the stop follows the best price at this distance
TRAIL_STEP = 0.10           # only send a stop change when it moves at least this much
STOP_CHANGE_EVERY_MS = 1000 # and at most once a second per trade
LOG_STOP_EVERY = 5.0        # write the trailing stop to the log every $5 it moves

# end of the trading day, broker server time: every trade closed, every order cancelled
DAY_END_SERVER = "23:55"

# official NFP (Employment Situation) dates from the BLS website
# BLS blocks programs that don't say who runs them, so the bot names itself and a contact
BLS_USER_AGENT = "QuantAndCandles-NFP-Bot/1.0 (+https://t.me/quantandcandles)"
BLS_SOURCES = [
    "https://www.bls.gov/schedule/news_release/empsit.htm",
    "https://www.bls.gov/schedule/news_release/bls.ics",
]

# broker server clock vs UTC in hours. None = measure it from MT5 prices
SERVER_UTC_OFFSET = None

MAGIC = 240004              # tag so the bot only touches its own orders and trades
COMMENT = "nfp_straddle"
DEVIATION = 50              # points of slippage allowed when closing at market
LOOP_SECONDS = 0.5          # how often the bot checks prices
