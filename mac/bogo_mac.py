#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BoGo cho macOS — bộ gõ tiếng Việt kiểu event-tap (như OpenKey/EVKey).

Chặn phím toàn cục qua Quartz CGEventTap; ký tự thường được nhả thẳng cho
ứng dụng, khi luật gõ biến đổi từ đang gõ thì nuốt phím và gửi
backspace + phần chữ mới. Toàn bộ luật gõ nằm trong package `bogo`
(dùng chung với bản Linux/IBus).

Yêu cầu:
  pip3 install pyobjc-framework-Quartz
  Cấp quyền Accessibility cho python3 (System Settings > Privacy & Security).

Phím tắt: Ctrl+Option+Space bật/tắt bộ gõ.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))  # để import package bogo cạnh mac/

import Quartz  # noqa: E402

from bogo.session import TypingSession  # noqa: E402

CONFIG_PATHS = [
    os.path.expanduser('~/Library/Application Support/bogo/config.json'),
    os.path.expanduser('~/.config/bogo/config.json'),
]
DEFAULT_CONFIG = {'input_method': 'telex', 'tone_style': 'old'}

# Đánh dấu event do chính mình gửi để tap không xử lý lại
MAGIC = 0xB060
BACKSPACE_KEYCODE = 51


def load_config():
    for path in CONFIG_PATHS:
        try:
            with open(path) as f:
                return dict(DEFAULT_CONFIG, **json.load(f))
        except (OSError, ValueError):
            continue
    try:
        os.makedirs(os.path.dirname(CONFIG_PATHS[0]), exist_ok=True)
        with open(CONFIG_PATHS[0], 'w') as f:
            json.dump(DEFAULT_CONFIG, f, indent=2)
    except OSError:
        pass
    return dict(DEFAULT_CONFIG)


def _post_key(keycode, text=None):
    """Gửi một cặp keydown/keyup tổng hợp, có gắn MAGIC."""
    for down in (True, False):
        ev = Quartz.CGEventCreateKeyboardEvent(None, keycode, down)
        if text is not None:
            Quartz.CGEventKeyboardSetUnicodeString(ev, len(text), text)
        Quartz.CGEventSetIntegerValueField(
            ev, Quartz.kCGEventSourceUserData, MAGIC)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, ev)


def send_backspaces(n):
    for _ in range(n):
        _post_key(BACKSPACE_KEYCODE)


def send_text(text):
    # gửi từng ký tự một cho chắc — một số ứng dụng chỉ nhận
    # ký tự đầu của chuỗi unicode dài
    for ch in text:
        _post_key(0, ch)


class BogoTap(object):
    def __init__(self):
        cfg = load_config()
        self.session = TypingSession(cfg['input_method'], cfg['tone_style'])
        self.enabled = True
        self.tap = None

    # ---- callback ---------------------------------------------------------

    def handle(self, proxy, etype, event, refcon):
        if etype == Quartz.kCGEventTapDisabledByTimeout:
            Quartz.CGEventTapEnable(self.tap, True)
            return event
        if Quartz.CGEventGetIntegerValueField(
                event, Quartz.kCGEventSourceUserData) == MAGIC:
            return event  # event của chính mình

        if etype in (Quartz.kCGEventLeftMouseDown,
                     Quartz.kCGEventRightMouseDown):
            self.session.reset()  # click chuột = chuyển vị trí con trỏ
            return event

        if etype != Quartz.kCGEventKeyDown:
            return event

        flags = Quartz.CGEventGetFlags(event)
        keycode = Quartz.CGEventGetIntegerValueField(
            event, Quartz.kCGKeyboardEventKeycode)
        ctrl = flags & Quartz.kCGEventFlagMaskControl
        alt = flags & Quartz.kCGEventFlagMaskAlternate
        cmd = flags & Quartz.kCGEventFlagMaskCommand

        # Ctrl+Option+Space: bật / tắt bộ gõ
        if keycode == 49 and ctrl and alt:
            self.enabled = not self.enabled
            self.session.reset()
            return None

        if not self.enabled:
            return event

        if cmd or ctrl or alt:
            self.session.reset()  # phím tắt ứng dụng
            return event

        if keycode == BACKSPACE_KEYCODE:
            self.session.backspace()
            return event

        # lấy ký tự thật theo layout hiện hành
        _, chars = Quartz.CGEventKeyboardGetUnicodeString(event, 4, None, None)
        if not chars or ord(chars[0]) < 0x20 or chars[0] == '\x7f':
            self.session.reset()  # mũi tên, Enter, Esc, Tab...
            return event

        action = self.session.feed(chars[0])
        if action[0] == 'pass':
            return event
        _, n_bs, text = action
        send_backspaces(n_bs)
        send_text(text)
        return None  # nuốt phím gốc

    # ---- vòng lặp chính ---------------------------------------------------

    def run(self):
        mask = (Quartz.CGEventMaskBit(Quartz.kCGEventKeyDown)
                | Quartz.CGEventMaskBit(Quartz.kCGEventLeftMouseDown)
                | Quartz.CGEventMaskBit(Quartz.kCGEventRightMouseDown))
        self.tap = Quartz.CGEventTapCreate(
            Quartz.kCGSessionEventTap,
            Quartz.kCGHeadInsertEventTap,
            Quartz.kCGEventTapOptionDefault,
            mask, self.handle, None)
        if self.tap is None:
            print('Không tạo được event tap. Hãy cấp quyền Accessibility cho '
                  'python3 trong System Settings > Privacy & Security '
                  '> Accessibility rồi chạy lại.', file=sys.stderr)
            sys.exit(1)
        source = Quartz.CFMachPortCreateRunLoopSource(None, self.tap, 0)
        Quartz.CFRunLoopAddSource(Quartz.CFRunLoopGetCurrent(), source,
                                  Quartz.kCFRunLoopCommonModes)
        Quartz.CGEventTapEnable(self.tap, True)
        print('BoGo đang chạy (Ctrl+Option+Space để bật/tắt). Ctrl+C để thoát.')
        Quartz.CFRunLoopRun()


if __name__ == '__main__':
    BogoTap().run()
