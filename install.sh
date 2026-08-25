#!/bin/bash
# Cài BoGo vào hệ thống (cần sudo) và thêm vào danh sách input source.
set -e
cd "$(dirname "$0")"

DEST=/usr/share/ibus-bogo

echo "==> Cài đặt file vào $DEST"
sudo rm -rf "$DEST"
sudo mkdir -p "$DEST"
sudo cp -r bogo engine/main.py engine/ibus_engine.py "$DEST"/
sudo chmod +x "$DEST/main.py"
sudo cp engine/bogo.xml /usr/share/ibus/component/bogo.xml

echo "==> Khởi động lại IBus"
ibus restart
sleep 1

echo "==> Thêm BoGo vào input sources của GNOME"
python3 - <<'EOF'
from gi.repository import Gio, GLib
s = Gio.Settings.new('org.gnome.desktop.input-sources')
cur = [tuple(x) for x in s.get_value('sources')]
if ('ibus', 'bogo-vn') not in cur:
    cur.append(('ibus', 'bogo-vn'))
    s.set_value('sources', GLib.Variant('a(ss)', cur))
    print('Đã thêm BoGo (Tiếng Việt) vào danh sách input source.')
else:
    print('BoGo đã có trong danh sách input source.')
EOF

echo
echo "Xong! Nhấn Super+Space để chuyển sang 'BoGo (Tiếng Việt)' và gõ thử."
echo "Cấu hình Telex/VNI, kiểu bỏ dấu: ~/.config/ibus-bogo/config.json (sửa xong chạy: ibus restart)"
