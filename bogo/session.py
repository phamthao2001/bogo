# -*- coding: utf-8 -*-
"""Máy trạng thái cho bộ gõ kiểu thay-thế-tại-chỗ (không có preedit).

Dùng cho các nền tảng hook phím toàn cục (macOS event tap, Windows hook):
ký tự đã hiện trên màn hình, khi có biến đổi thì gửi backspace + phần mới.

  s = TypingSession('telex', 'old')
  s.feed('t') -> ('pass',)                 # nhả phím cho ứng dụng
  s.feed('s') -> ('replace', 3, 'ếng')     # nuốt phím, xoá 3 ký tự, chèn 'ếng'
"""

from . import ime


def _common_prefix_len(a, b):
    n = min(len(a), len(b))
    for i in range(n):
        if a[i] != b[i]:
            return i
    return n


class TypingSession(object):
    def __init__(self, im='telex', style='old'):
        self.im = im
        self.style = style
        self.raw = ''
        self.display = ''

    def reset(self):
        self.raw = ''
        self.display = ''

    def feed(self, ch):
        """Xử lý một ký tự in được.

        Trả ('pass',) — nhả phím cho ứng dụng như thường, hoặc
        ('replace', n, text) — nuốt phím, gửi n backspace rồi chèn text.
        """
        if ch.isalpha() or (self.im == 'vni' and ch.isdigit() and self.raw):
            old = self.display
            self.raw += ch
            self.display = ime.display(self.raw, self.im, self.style)
            if self.display == old + ch:
                return ('pass',)
            p = _common_prefix_len(old, self.display)
            return ('replace', len(old) - p, self.display[p:])
        # ký tự kết thúc từ (space, dấu câu, số với telex...)
        self.reset()
        return ('pass',)

    def backspace(self):
        """Người dùng nhấn Backspace: phím vẫn nhả cho ứng dụng,
        trạng thái lùi theo ký tự hiển thị (phần còn lại coi như chữ thô)."""
        if self.raw:
            self.display = self.display[:-1]
            self.raw = self.display
        return ('pass',)
