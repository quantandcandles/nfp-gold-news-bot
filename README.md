<div align="center">

<img src="assets/banner.gif" alt="NFP Gold News Bot: trades gold around the US jobs report" width="100%">

<br><br>

<a href="https://github.com/quantandcandles/nfp-gold-news-bot/archive/refs/heads/main.zip"><img src="https://img.shields.io/badge/⬇_DOWNLOAD_THE_FREE_BOT-E5482E?style=for-the-badge&labelColor=E5482E" alt="Download The Free Bot" height="42"></a>&nbsp;
<a href="https://youtu.be/8rbkAaNJl_Y"><img src="https://img.shields.io/badge/▶_WATCH_THE_BUILD-FF0000?style=for-the-badge&labelColor=FF0000" alt="Watch the build on YouTube" height="42"></a>

<br>

![price](https://img.shields.io/badge/price-free-17B567?style=flat-square)
![language](https://img.shields.io/badge/language-Python_3.10%2B-3776AB?style=flat-square)
![platform](https://img.shields.io/badge/platform-MetaTrader_5-0A5FA8?style=flat-square)
![setup](https://img.shields.io/badge/setup-about_5_minutes-FFB31F?style=flat-square)
![runs](https://img.shields.io/badge/runs-once_a_month-111827?style=flat-square)

[![YouTube](https://img.shields.io/badge/YouTube-Subscribe-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@quantandcandles)
[![Telegram](https://img.shields.io/badge/Telegram-Free%20Bots-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/quantandcandles)
[![Instagram](https://img.shields.io/badge/Instagram-Follow-E4405F?style=for-the-badge&logo=instagram&logoColor=white)](https://www.instagram.com/quantandcandles)

**[What it does](#-what-it-does)** · **[Setup](#-setup)** · **[Settings](#%EF%B8%8F-settings)** · **[Files](#-files)** · **[Custom bots](#%EF%B8%8F-want-a-bot-for-your-own-strategy)**

</div>

---

## ⚡ What it does

Trades gold (XAUUSD) around the US jobs report (NFP), once a month.

<img src="assets/how-it-works.png" alt="The five moments of NFP day: orders before the news, the news, breakeven, trailing stop, day end" width="100%">

| Moment | What the bot does |
|---|---|
| 📅 **Finds the date** | reads the official NFP dates from the BLS website |
| ⏱️ **Before the news** | places a buy stop above the price and a sell stop below it |
| 🛡️ **Trade opens** | starting stop, then a breakeven move, then a trailing stop |
| 🌙 **Day end** | everything is closed and any order that never opened is cancelled |

---

## 🚀 Setup

**1.** Install **Python 3.10+** and **MetaTrader 5** from your broker

**2.** Open a terminal in the bot folder and install what it needs

```bash
pip install -r requirements.txt
```

**3.** Open MT5, log in, add **XAUUSD** to Market Watch and switch on **Algo Trading**

**4.** Only if you have more than one MT5: copy `.env.example` to `.env` and set the path to `terminal64.exe`

**5.** Check the plan. It shows the next NFP and asks the broker to check the orders. Nothing is sent

```bash
python check.py
```

**6.** On NFP day, start the bot before the order time and leave it running until it says it's done

```bash
python bot.py
```

> [!IMPORTANT]
> The bot refuses to trade on a real-money account unless you add `ALLOW_REAL_ACCOUNT=1` to `.env`. Test it on a practice account first.

> [!NOTE]
> The bot never logs in and never switches accounts. It attaches to the MT5 that is already open.

> [!TIP]
> BLS blocks programs that don't say who they are. Put your own name and contact in `BLS_USER_AGENT` in `config.py`.

---

## ⚙️ Settings

Everything is in `config.py`.

| Setting | Default | What it does |
|---------|:-------:|--------------|
| `LOTS` | `0.10` | size of each trade |
| `MINUTES_BEFORE` | `5` | minutes before the news when the orders are placed |
| `ORDER_DISTANCE` | `10.0` | $ above and below the price |
| `START_STOP` | `10.0` | starting stop, in $ |
| `BREAKEVEN_AT` | `10.0` | this far in profit, the stop moves to the open price |
| `TRAIL_DISTANCE` | `30.0` | the stop follows the best price at this distance, in $ |
| `DAY_END_SERVER` | `23:55` | broker server time when everything is closed |

---

## 📦 Files

<details>
<summary><b>See what every file does</b></summary>

<br>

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

</details>

---

## 🛠️ Want a bot for your own strategy?

Send me your rules, your market and your platform, and I turn it into a bot that runs on your account.

✅ MT5 EAs  ✅ Telegram signal copiers  ✅ Prop firm safe bots  ✅ Crypto bots

[![DM on Telegram](https://img.shields.io/badge/DM_%40fxwithalex-Tell_me_your_strategy-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/fxwithalex)

---

<div align="center">

### Did it help you? Give it a ⭐

**More free bots:** [on Telegram](https://t.me/quantandcandles) · **How they are built:** [on YouTube](https://www.youtube.com/@quantandcandles)

⚠️ **Trading involves risk.** News trading is fast and prices can jump past your orders. This bot is shared for education. Test it first. You are responsible for what runs on your account.

**Built by [Quant & Candles](https://www.youtube.com/@quantandcandles)**

</div>
