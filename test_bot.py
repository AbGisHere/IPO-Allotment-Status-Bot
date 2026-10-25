"""Offline regression tests for application reminders: python3 -m unittest -v."""

import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

import bot


class ApplicationReminderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        state_file = patch.object(bot, "STATE_FILE", Path(self.tmp.name) / "state.json")
        state_file.start()
        self.addCleanup(state_file.stop)
        self.state = bot.load_state()
        self.state["owner_chat_id"] = 123
        # An existing watchlist entry, created before reminders were supported.
        self.state["watchlist"] = [{"name": "Example IPO", "boa": "2026-11-02", "found": None}]
        self.ipo = {"name": "Example IPO", "slug": "/ipo/example/1/",
                    "open_date": "2026-10-26", "close_date": "2026-10-28"}
        calendar = patch.object(bot, "fetch_ipos", return_value=[self.ipo])
        self.calendar = calendar.start()
        self.addCleanup(calendar.stop)
        pushes = patch.object(bot, "push")
        self.push = pushes.start()
        self.addCleanup(pushes.stop)
        self.tg = Mock()
        self.tg.send.return_value = True

    def check(self, day, hour, minute=0):
        bot.check_application_reminders(self.state, self.tg,
                                        datetime(2026, 10, day, hour, minute, tzinfo=bot.IST))

    def test_opening_and_closing_at_their_due_times(self):
        self.check(26, 9, 59)
        self.tg.send.assert_not_called()
        self.check(26, 10)
        self.assertIn("applications open today", self.tg.send.call_args.args[1])
        self.check(26, 11)
        self.check(27, 10)
        self.check(28, 8, 59)
        self.assertEqual(self.tg.send.call_count, 1)
        self.check(28, 9)
        self.assertIn("Last day to apply", self.tg.send.call_args.args[1])
        self.check(28, 12)
        self.assertEqual(self.tg.send.call_count, 2)
        self.assertEqual(self.push.call_count, 2)

    def test_restart_and_reselect_do_not_repeat(self):
        self.check(26, 10)
        self.state = bot.load_state()
        self.check(26, 11)
        self.state["watchlist"] = [dict(self.state["watchlist"][0])]
        self.check(26, 12)
        self.assertEqual(self.tg.send.call_count, 1)

    def test_restart_catches_up_today_but_not_previous_days(self):
        self.check(28, 11)
        self.assertEqual(self.tg.send.call_count, 1)
        self.assertIn("Last day", self.tg.send.call_args.args[1])
        self.check(29, 10)
        self.assertEqual(self.tg.send.call_count, 1)

    def test_extended_close_date_replaces_old_reminder(self):
        self.ipo["close_date"] = "2026-10-29"
        self.check(28, 9)
        self.tg.send.assert_not_called()
        self.check(29, 9)
        self.assertEqual(self.tg.send.call_count, 1)

    def test_failed_delivery_is_retried_and_not_pushed(self):
        self.tg.send.return_value = False
        self.check(26, 10)
        self.push.assert_not_called()
        self.tg.send.return_value = True
        self.check(26, 10, 1)
        self.check(26, 10, 2)
        self.assertEqual(self.tg.send.call_count, 2)
        self.push.assert_called_once()

    def test_calendar_failure_does_not_send_from_stale_dates(self):
        self.check(26, 9)
        self.calendar.side_effect = RuntimeError("offline")
        self.check(26, 10)
        self.tg.send.assert_not_called()

    def test_unknown_dates_and_unwatched_or_archived_issues_are_skipped(self):
        self.ipo["open_date"] = ""
        self.check(26, 10)
        self.state["watchlist"][0]["found"] = {"name": "Example IPO"}
        self.check(28, 9)
        self.state["watchlist"] = []
        self.check(28, 10)
        self.tg.send.assert_not_called()

    def test_calendar_machine_dates_are_kept(self):
        rows = [{"~ipo_name": "Example IPO", "Open": "31-Dec", "Close": "2-Jan",
                 "~Srt_Open": "2026-12-31", "~Srt_Close": "2027-01-02"}]
        with patch.object(bot, "_rsc_text", return_value=""), \
                patch.object(bot, "_rsc_json", return_value=rows), \
                patch.object(bot, "http"), patch.dict(bot._ig_cache, at=0):
            parsed = self.real_fetch(max_age=0)[0]
        self.assertEqual(parsed["open_date"], "2026-12-31")
        self.assertEqual(parsed["close_date"], "2027-01-02")

    real_fetch = staticmethod(bot.fetch_ipos)


class TelegramDeliveryTests(unittest.TestCase):
    def test_send_reports_api_rejection_and_success(self):
        tg = bot.Telegram("dummy")
        with patch.object(tg, "call", return_value={"ok": False, "description": "rejected"}):
            self.assertFalse(tg.send(123, "Reminder"))
        with patch.object(tg, "call", return_value={"ok": True}):
            self.assertTrue(tg.send(123, "Reminder"))


if __name__ == "__main__":
    unittest.main()
