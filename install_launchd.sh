#!/bin/bash
# Run the bot in the background on macOS, auto-start on login, auto-restart if it crashes.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
LABEL="com.ipoallotmentbot"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
PY="$(command -v python3)"
# launchd opens the log and enters the working directory before Python starts, and
# macOS blocks it from doing that inside ~/Documents (exit 78, EX_CONFIG), so keep
# both outside the project folder. bot.py finds its own files from __file__.
LOGDIR="$HOME/Library/Logs/telegram"
LOG="$LOGDIR/ipo-allotment-bot.log"
mkdir -p "$LOGDIR"

cat > "$PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>$DIR/bot.py</string></array>
  <key>WorkingDirectory</key><string>$HOME</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$LOG</string>
  <key>StandardErrorPath</key><string>$LOG</string>
</dict></plist>
PLIST

launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Installed. Logs: $LOG"
echo "Stop with: launchctl bootout gui/$(id -u)/$LABEL"
