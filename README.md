<div align="center">

# 🤖 NFP Gold News Bot (Python + MT5)

**Built in public by [Quant & Candles](https://www.youtube.com/@quantandcandles)**
Trading strategies turned into running code · Forex · Gold · Crypto · Prop firms · AI

[![YouTube](https://img.shields.io/badge/YouTube-Watch%20the%20build-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@quantandcandles)
[![Telegram](https://img.shields.io/badge/Telegram-Free%20Bots-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/quantandcandles)
[![Instagram](https://img.shields.io/badge/Instagram-Follow-E4405F?style=for-the-badge&logo=instagram&logoColor=white)](https://www.instagram.com/quantandcandles)

</div>

---

## ⚡ What it does

Trades gold (XAUUSD) around the US jobs report (NFP), once a month.

- Reads the official NFP dates from the BLS website
- Shortly before the release it places a buy stop above the price and a sell stop below it
- Every open trade gets a starting stop, a breakeven move and a trailing stop
- At the end of the trading day everything is closed and any order that never opened is cancelled

Every number is a setting in `config.py`.

## 🚀 Setup (5 minutes)

1. Install Python 3.10+ and MetaTrader 5 from your broker
2. `pip install -r requirements.txt`
3. Open MT5, log in, add XAUUSD to Market Watch and switch on **Algo Trading**
4. Only if you have more than one MT5: copy `.env.example` to `.env` and set the path to `terminal64.exe`
5. `python check.py` (or `python bot.py --check`) shows the next NFP and asks the broker to check the orders (nothing is sent)
6. On NFP day, run `python bot.py` before the order time and leave it running until it says it's done

The bot never logs in and never switches accounts: it attaches to the MT5 that is already open.
It also refuses to place trades on a real-money account unless you add `ALLOW_REAL_ACCOUNT=1` to `.env`, so test it on a practice account first.

The bot reads the NFP dates from bls.gov. BLS blocks programs that don't say who they are, so put your own name and contact in `BLS_USER_AGENT` in `config.py`.

## 📦 Files

| File | Job |
|------|-----|
| `config.py` | every setting |
| `bot.py` | the main loop |
| `check.py` | the plan for the next NFP, nothing sent |
| `connect.py` | attaches to the open MT5 |
| `nfp_calendar.py` | official NFP dates from BLS |
| `server_clock.py` | New York time to broker time |
| `orders.py` | places, cancels and closes orders |
| `trailing.py` | stop rules |
| `manage.py` | watches open trades |
| `day_end.py` | end-of-day close |
| `report.py` | trade results from MT5 history |
| `display.py` | what you see in the terminal |
| `log.py` | log lines and log files |

## 🛠️ Want this built for your own strategy?

Send me your rules, your market and your platform, and I turn it into a bot that runs on your account. MT5 EAs, Telegram signal copiers, prop firm safe bots, crypto bots.

**DM [@fxwithalex](https://t.me/fxwithalex) on Telegram**

---

<div align="center">

⚠️ **Trading involves risk.** News trading is fast and prices can jump past your orders. This bot is shared for education. Test it first. You are responsible for what runs on your account.

Made with ☕ by Quant & Candles

</div>
