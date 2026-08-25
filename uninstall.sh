#!/bin/bash
# Gỡ BoGo khỏi hệ thống.
set -e

echo "==> Bỏ BoGo khỏi input sources"
python3 - <<'EOF'
from gi.repository import Gio, GLib
s = Gio.Settings.new('org.gnome.desktop.input-sources')
cur = [tuple(x) for x in s.get_value('sources') if tuple(x) != ('ibus', 'bogo-vn')]
s.set_value('sources', GLib.Variant('a(ss)', cur))
EOF

echo "==> Xoá file cài đặt"
sudo rm -rf /usr/share/ibus-bogo
sudo rm -f /usr/share/ibus/component/bogo.xml

echo "==> Khởi động lại IBus"
ibus restart
echo "Đã gỡ BoGo."
