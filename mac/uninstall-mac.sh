#!/bin/bash
# Gỡ BoGo khỏi macOS.
set -e
PLIST=~/Library/LaunchAgents/com.bogo.ime.plist
launchctl unload "$PLIST" 2>/dev/null || true
rm -f "$PLIST"
echo "Đã gỡ LaunchAgent. Muốn xoá cấu hình: rm -rf ~/Library/'Application Support'/bogo"
