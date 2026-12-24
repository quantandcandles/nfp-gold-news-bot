# display.py - what you see in the terminal

BANNER = r"""
 =============================================================
   N F P   G O L D   N E W S   B O T        XAUUSD  |  MT5
 =============================================================
   Quant & Candles
"""


def banner():
    print(BANNER)


def status_line(text):
    print("\r  " + text + " " * 8, end="", flush=True)


def clock(seconds):
    seconds = max(0, int(seconds))
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"
