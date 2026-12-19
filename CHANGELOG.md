# Changelog

## 1.4.2 — 2026-12-19

- Fix the launchd service failing to start (exit 78, EX_CONFIG): `install_launchd.sh` now runs the bot from your home folder and logs to `~/Library/Logs/telegram/ipo-allotment-bot.log`, since macOS stops launchd from opening a log or working folder inside `~/Documents`.

## 1.4.1 — 2026-12-17

- Fix registrars showing as "Unknown" for new IPOs: Investorgain's calendar now links each IPO's `/gmp/` page, which no longer carries the registrar, so the lookup reads the matching `/ipo/` page first and falls back to the old one.
- Show each watched IPO's application dates in `/list`.
- Ignore rotated bot logs (`bot.log*`).

## 1.4.0 — 2026-10-26

- Add application reminders for watched IPOs: opening day at 10 AM IST and closing day at 9 AM IST.
- Include existing watched IPOs automatically when they match the IPO calendar, and send reminders through Telegram and enabled Mac/ntfy notifications.
- Refresh application dates through the ten-minute calendar cache to follow schedule changes and extensions. Check reminders every minute independently of the registrar polling schedule.
- Save successful Telegram reminder deliveries so restarts and reselecting an IPO don't repeat them. Retry failed Telegram sends. Catch up on reminders due today after downtime, while skipping past days.
- Show application dates and reminder times when selecting an IPO. Update bot help, notification descriptions, setup instructions, and development documentation.
- Add offline regression tests for reminder timing, persistence, calendar changes, failed delivery, and calendar date parsing.

Reminders require the bot to be running and the host awake. They do not track whether an application has already been placed. No new dependencies or configuration are required.

Earlier versions are available in the repository's Git tags and GitHub releases.
