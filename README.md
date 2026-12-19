# IPO Allotment Status Bot

[![Version](https://img.shields.io/badge/version-1.4.1-blue.svg)](https://github.com/AbGisHere/IPO-Allotment-Status-Bot/tree/v1.4.1)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-26A5E4.svg?logo=telegram&logoColor=white)](https://core.telegram.org/bots)
[![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](#requirements)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux-lightgrey.svg)](#setup)

A Telegram bot that reminds you to apply for watched Indian IPOs, tells you when allotment goes live, and checks whether you got shares.

Release notes: [CHANGELOG.md](CHANGELOG.md).

- 📅 **`/upcoming`**: shows the IPO calendar, with each IPO's allotment (BoA) date and registrar
- 👀 **`/select TONBO`**: works out the registrar and alerts you as soon as allotment goes live
- 🔔 **Application reminders**: for watched IPOs, a message at 10 AM IST on opening day and at 9 AM IST on closing day
- 🎉 **Auto status check**: when an allotment goes live, it checks your saved PANs and says whether you got shares
- 🔍 **`/status TONBO`**: checks allotment for all your saved PANs whenever you ask
- 💼 **`/portfolio`**: once an IPO's results are in, it moves off `/list` into your portfolio, showing what each PAN got

- 🔔 **Mac and phone notifications** (optional): a macOS banner and/or a phone push via the free [ntfy](https://ntfy.sh) app, turned on from Telegram with `/notify`

Supported registrars:

| Registrar | Go-live alert | PAN status check | Site |
|---|:-:|:-:|---|
| MUFG Intime (formerly Link Intime) | ✅ | ✅ | https://in.mpms.mufg.com/Initial_Offer/public-issues.html |
| KFintech | ✅ | ✅ | https://ipostatus.kfintech.com |
| Bigshare Services | ✅ | ✅ | https://ipo.bigshareonline.com/IPO_Status.html |
| Maashitla Securities | ✅ | ✅ | https://maashitla.com/allotment-status/public-issues |
| Purva Sharegistry | ✅ | ✅ | https://www.purvashare.com/investor-service/ipo-query |
| Skyline Financial Services | ✅ | ✅ | https://www.skylinerta.com/ipo.php |
| Cameo Corporate Services | ✅ | ❌ (captcha) | https://ipostatus1.cameoindia.com/ |

## Requirements

- Python 3.9+, standard library only, so there's nothing to `pip install`
- `openssl` on your `PATH` (built into macOS and most Linux distros)
- A Telegram bot token from [@BotFather](https://t.me/BotFather)

## Setup

```bash
git clone https://github.com/AbGisHere/IPO-Allotment-Status-Bot.git
cd IPO-Allotment-Status-Bot
cp .env.example .env        # then paste your bot token into .env
```

To run it in the foreground:

```bash
python3 bot.py
```

To run it in the background on macOS (it auto-starts on login and restarts if it crashes):

```bash
./install_launchd.sh
# logs:  tail -f ~/Library/Logs/telegram/ipo-allotment-bot.log
# restart after updating: launchctl kickstart -k gui/$(id -u)/com.ipoallotmentbot
# stop:  launchctl bootout gui/$(id -u)/com.ipoallotmentbot
```

Then open your bot in Telegram and send `/start`. **The first chat to do this becomes the bot's only owner**, and it ignores everyone else.

## Commands

| Command | What it does |
|---|---|
| `/upcoming` | Upcoming, open and closed IPOs, with application dates, BoA date and registrar |
| `/select <name>` | Watch an IPO for application reminders and allotment alerts. Matching is fuzzy, so `tonbo`, `TONBO`, `Tonbo Imaging` and small typos like `Tonbo Imagng` all work. |
| `/unselect <name>` | Stop watching an IPO |
| `/list` | Watched IPOs and whether each one is out yet |
| `/pan <PAN> [label]` | Save a PAN. You can save several, e.g. one per family member. |
| `/pan` | List saved PANs (masked) |
| `/pan remove <PAN or label>` | Delete a saved PAN |
| `/status [name]` | Allotment result for every saved PAN. While the bot is still retrying "no record yet" PANs, this counts as a retry. |
| `/portfolio` | IPOs whose allotment is out, with each PAN's result. An IPO moves here from `/list` once every PAN has a result. |
| `/portfolio remove <name>` | Delete an IPO from the portfolio |
| `/check` | Poll the registrars right now |
| `/all on` / `/all off` | Also alert on every new allotment, not just watched ones |
| `/notify` | Show which Mac / phone notifications are on |
| `/notify mac on` / `off` | macOS notifications (with sound) for allotment alerts and application reminders |
| `/notify phone on` / `off` | Phone pushes for allotment alerts and application reminders via the free ntfy app. The bot replies with a private topic to subscribe to. |
| `/notify test` | Send a test notification |
| `/clear` | Delete every message in the chat. Telegram limits bots to messages from the last 48 hours. |
| `/help` | Show all commands |

`python3 bot.py --check-once` prints the calendar and registrar counts. It doesn't need Telegram.

### Example alert

```
🚨 Allotment is out!

TONBO IMAGING INDIA LIMITED
Registrar: KFintech
https://ipostatus.kfintech.com/

Your allotment
• Me (ABxxxxx34F): 🎉 Allotted 21 of 21 shares (Retail)
```

## Notifications outside Telegram

Telegram already notifies your phone, but you can also get alerts that don't depend on it. Both are off by default, are turned on from the bot, and receive allotment alerts and application reminders.

- **Mac:** `/notify mac on`. Uses macOS's built-in notifications (`osascript`), so there's nothing to install. If no banner appears, allow notifications for **Script Editor** in System Settings → Notifications.
- **Phone:** `/notify phone on`, then install [ntfy](https://ntfy.sh) (App Store / Play Store, no account needed) and subscribe to the topic the bot sends you. Anyone who knows the topic name can read its messages, so keep it private. The pushes never include your PAN, only the label you gave it. `/notify phone off` retires the topic.

Allotment notifications have one line per saved PAN, for example:

```
🚨 Allotment out: TONBO IMAGING INDIA LIMITED
🎉 Me: allotted 21 of 21 shares
😞 Mom: not allotted (0 of 42)
```

## Configuration

Set these in `.env`, or as environment variables:

| Variable | Default | Description |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | (required) | Token from @BotFather |
| `FAST_INTERVAL` | `30` | Seconds between checks once a watched IPO's BoA date has arrived |
| `FAST_FROM_HOUR` | `15` | On the BoA date, check every 30 min before this hour (0–23) and every `FAST_INTERVAL` from it |
| `DAILY_CHECK_HOUR` | `9` | Hour of the day (0–23, local time) for the single daily check while nothing is due yet |
| `NTFY_SERVER` | `https://ntfy.sh` | ntfy server for phone pushes, if you self-host one |

## How it works

- **Calendar:** IPO names, dates and statuses come from Investorgain's live IPO table. Each IPO's registrar comes from its detail page and is cached in `state.json`.
- **Application reminders:** every IPO in `/list` with calendar dates gets an opening-day message at **10 AM IST** and a closing-day reminder at **9 AM IST**, regardless of the host's timezone or allotment polling schedule. Dates refresh through the ten-minute calendar cache, including extensions. Existing watched IPOs are included automatically. Raw keywords need an exact calendar name match before reminders are available. Each reminder's delivery is saved in `state.json`, so restarts and reselecting the IPO don't repeat it. If the bot wakes up late, it sends reminders due that same day; it skips past days. The bot must be running and the host awake to deliver on time. These reminders don't track whether you've already applied.
- **MUFG Intime:** the company dropdown comes from `IPO.aspx/GetDetails`. Results come from `IPO.aspx/SearchOnPan`, using the AES-encrypted token the page itself generates.
- **KFintech:** the company list is hardcoded in the site's JS bundle (`main.<hash>.js`). The bot downloads the bundle again only when the hash changes. Results come from the site's own API, with the PAN and client ID sent as headers.
- **Bigshare, Purva, Skyline, Cameo:** the company list is the dropdown on each site's lookup page. Bigshare results come from its `Data.aspx/FetchIpodetails` endpoint; Purva and Skyline submit the page's own form (with its CSRF token) and read the result table.
- **Maashitla:** the company list and results come from the JSON API its site uses.
- A company only appears on a registrar's list once its allotment is out, which is what triggers the alert.
- **Polling:** registrar checks follow the BoA dates. Telegram commands always respond instantly, whatever the schedule.
  - **Before a watched IPO's BoA date:** one check a day at `DAILY_CHECK_HOUR` (9 AM). Each check also re-reads the calendar, and the bot messages you if a BoA date has moved.
  - **On the BoA date:** every 30 min until `FAST_FROM_HOUR` (3 PM), then every `FAST_INTERVAL` (30s) until it's out, overnight included. Results usually come out in the evening, roughly 5–10 PM, but some come out earlier and some late at night.
  - **After the BoA date, if it still isn't out:** every 30s. An IPO watched by keyword has no BoA date, so it's always treated as due.
  - **Every 2 min:** while the bot is retrying "no record yet" PANs, or `/all on` is set. When an IPO first appears on a registrar, its data sometimes isn't uploaded yet, so "not found" PANs are retried for up to 3 hours.
- **Portfolio:** each PAN's result (shares applied, allotted and category) is saved with the IPO. Once no PANs are left to retry, the IPO moves from the watchlist to the portfolio, so it stops being polled. `/status <name>` re-checks it and updates the saved result.

## Project structure

```
bot.py              # the bot (single file, stdlib only)
test_bot.py         # offline regression tests: python3 -m unittest -v
install_launchd.sh  # macOS background service installer
.env.example        # config template
state.json          # created at runtime: watchlist, portfolio, PANs, caches (gitignored)
CHANGELOG.md        # release notes
```

## Development

Run the offline regression tests without contacting Telegram or the registrars:

```bash
python3 -m unittest -v
```

The tests use temporary state files and leave your saved PANs and watchlist untouched.

## Privacy

- PANs and allotment results are stored only in your local `state.json`, which is gitignored and never leaves your machine, except when the bot sends them to the registrar to look up your allotment.
- The bot deletes your `/pan` message from the chat after saving it, and masks PANs in every reply.
- The bot replies only to its owner's chat.
- Phone pushes (if you turn them on) go through ntfy and contain only the IPO name and your PAN labels, never a PAN.

## Limitations

- IPOs handled by other registrars (Mudra RTA, Integrated Registry, and so on) appear in `/upcoming` marked ⚠️, but the bot can't monitor them yet.
- Cameo's lookup needs an image captcha, so for Cameo IPOs the bot alerts you when allotment is out and links to the site, but can't check your PAN.
- It relies on unofficial website endpoints, so if a site changes its page, that part may break.
- It only runs while the host machine is awake.

## Disclaimer

This project isn't affiliated with or endorsed by MUFG Intime, KFin Technologies, Bigshare, Maashitla, Purva Sharegistry, Skyline, Cameo, Investorgain, ntfy, NSE, BSE or SEBI. It's for personal use, to check your own allotment status. Always confirm results on the registrar's official website. The software is provided as is, without warranty. See [LICENSE](LICENSE).

## License

[MIT](LICENSE) © 2026 Abhinav Gupta
