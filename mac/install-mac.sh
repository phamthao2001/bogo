#!/bin/bash
# Cài BoGo trên macOS: cài pyobjc, tạo LaunchAgent tự chạy khi đăng nhập.
set -e
cd "$(dirname "$0")"

if [ "$(uname)" != "Darwin" ]; then
  echo "Script này chạy trên macOS." >&2
  exit 1
fi

PYTHON=$(command -v python3)
echo "==> Cài pyobjc (framework Quartz)"
"$PYTHON" -m pip install --user pyobjc-framework-Quartz

PLIST=~/Library/LaunchAgents/com.bogo.ime.plist
SCRIPT="$(pwd)/bogo_mac.py"

echo "==> Tạo LaunchAgent $PLIST"
mkdir -p ~/Library/LaunchAgents
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.bogo.ime</string>
  <key>ProgramArguments</key>
  <array>
    <string>$PYTHON</string>
    <string>$SCRIPT</string>
  </array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardErrorPath</key><string>/tmp/bogo-mac.log</string>
  <key>StandardOutPath</key><string>/tmp/bogo-mac.log</string>
</dict>
</plist>
EOF

launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"

cat <<'MSG'

Xong phần cài. VIỆC CUỐI CÙNG phải làm tay:
  System Settings > Privacy & Security > Accessibility
  -> bật cho python3 (đường dẫn in ra ở trên) hoặc cho Terminal.
Không có quyền này event tap không tạo được (xem /tmp/bogo-mac.log).

Dùng: gõ ở bất kỳ đâu, Ctrl+Option+Space để bật/tắt tiếng Việt.
Cấu hình: ~/Library/Application Support/bogo/config.json
  (input_method: telex|vni, tone_style: old|new), đổi xong:
  launchctl unload/load lại file plist.
MSG
