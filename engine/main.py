#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Điểm vào của engine BoGo.

  main.py --ibus   : do ibus-daemon gọi (khai báo trong bogo.xml)
  main.py          : chạy tay để thử — tự đăng ký component với IBus
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                    # bản cài: bogo/ nằm cạnh main.py
sys.path.insert(0, os.path.dirname(HERE))   # trong repo: bogo/ nằm ở thư mục cha

import gi
gi.require_version('IBus', '1.0')
from gi.repository import IBus, GLib, GObject

from ibus_engine import BogoEngine  # noqa: E402  (cần import để đăng ký GType)

BUS_NAME = 'org.freedesktop.IBus.BoGoVN'
ENGINE_NAME = 'bogo-vn'


def build_component():
    component = IBus.Component.new(
        BUS_NAME, 'BoGo Vietnamese input engine', '0.1.0', 'GPL-3.0',
        'bogo', '', os.path.join(HERE, 'main.py') + ' --ibus', 'ibus-bogo')
    component.add_engine(IBus.EngineDesc.new(
        ENGINE_NAME, 'BoGo (Tiếng Việt)', 'Bộ gõ tiếng Việt Telex/VNI',
        'vi', 'GPL-3.0', 'bogo', '', 'us'))
    return component


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ibus', action='store_true',
                        help='chạy dưới ibus-daemon')
    args = parser.parse_args()

    IBus.init()
    bus = IBus.Bus()
    if not bus.is_connected():
        print('Không kết nối được ibus-daemon. IBus có đang chạy không?',
              file=sys.stderr)
        sys.exit(1)

    mainloop = GLib.MainLoop()
    bus.connect('disconnected', lambda *a: mainloop.quit())

    factory = IBus.Factory.new(bus.get_connection())
    factory.add_engine(ENGINE_NAME, GObject.type_from_name('BogoEngine'))

    if args.ibus:
        bus.request_name(BUS_NAME, 0)
    else:
        bus.register_component(build_component())
        print('Đã đăng ký engine tạm thời. Chọn "BoGo (Tiếng Việt)" trong '
              'danh sách input source để thử. Ctrl+C để dừng.')

    mainloop.run()


if __name__ == '__main__':
    main()
