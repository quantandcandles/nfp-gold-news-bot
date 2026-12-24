# log.py - print a line with the time and keep a copy in logs/

import os
from datetime import datetime

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")


def log(msg):
    stamp = datetime.now().strftime("%H:%M:%S")
    line = f"[{stamp}] {msg}"
    print("\r" + line + " " * 10)
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(os.path.join(LOG_DIR, f"nfp_bot_{datetime.now():%Y-%m-%d}.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")
