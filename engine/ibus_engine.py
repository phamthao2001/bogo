# -*- coding: utf-8 -*-
"""Engine IBus cho BoGo.

Hai chế độ hiển thị:
  - preedit=false (mặc định): chữ commit thẳng vào ứng dụng ngay khi gõ,
    khi từ biến đổi engine gửi Backspace giả + phần chữ mới (kiểu EVKey).
    Không có gạch chân — GTK luôn tự vẽ gạch chân cho preedit nên đây là
    cách duy nhất bỏ hẳn nó.
  - preedit=true: từ đang gõ nằm trong preedit (gạch chân do client vẽ),
    chốt khi gặp phím kết thúc từ. Ổn định hơn trong ứng dụng lạ.
"""

import json
import os

import gi
gi.require_version('IBus', '1.0')
from gi.repository import IBus

from bogo import ime
from bogo.session import TypingSession

CONFIG_PATH = os.path.expanduser('~/.config/ibus-bogo/config.json')
DEFAULT_CONFIG = {'input_method': 'telex', 'tone_style': 'old',
                  'preedit': False}

# Khoảng keyval của các phím bổ trợ (Shift_L .. Hyper_R): bỏ qua, không commit
_MODIFIER_KEYS = (0xffe1, 0xffee)


def load_config():
    try:
        with open(CONFIG_PATH) as f:
            cfg = dict(DEFAULT_CONFIG, **json.load(f))
    except (OSError, ValueError):
        cfg = dict(DEFAULT_CONFIG)
        try:
            os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
            with open(CONFIG_PATH, 'w') as f:
                json.dump(cfg, f, indent=2)
        except OSError:
            pass
    if cfg['input_method'] not in ('telex', 'vni'):
        cfg['input_method'] = 'telex'
    if cfg['tone_style'] not in ('old', 'new'):
        cfg['tone_style'] = 'old'
    return cfg


class BogoEngine(IBus.Engine):
    __gtype_name__ = 'BogoEngine'

    def __init__(self):
        super(BogoEngine, self).__init__()
        cfg = load_config()
        self._im = cfg['input_method']
        self._style = cfg['tone_style']
        self._use_preedit = bool(cfg.get('preedit', False))
        self._session = TypingSession(self._im, self._style)
        self._raw = ''
        self._display = ''

    # ---- trạng thái / hiển thị -------------------------------------------

    def _clear(self):
        self._raw = ''
        self._display = ''
        self._session.reset()

    def _refresh(self):
        self._display = ime.display(self._raw, self._im, self._style)
        self._update_preedit()

    def _update_preedit(self):
        # không gắn thuộc tính underline: chữ đang gõ hiển thị như chữ thường
        # (vẫn là preedit — click ra ngoài / mất focus sẽ tự chốt)
        text = IBus.Text.new_from_string(self._display)
        n = len(self._display)
        self.update_preedit_text_with_mode(text, n, n > 0,
                                           IBus.PreeditFocusMode.COMMIT)

    def _commit(self, text=None):
        if text is None:
            text = self._display
        if text:
            self.commit_text(IBus.Text.new_from_string(text))
        self._clear()
        self.update_preedit_text_with_mode(IBus.Text.new_from_string(''), 0,
                                           False, IBus.PreeditFocusMode.CLEAR)

    # ---- IBus callbacks ---------------------------------------------------

    def do_process_key_event(self, keyval, keycode, state):
        try:
            return self._process_key_event(keyval, keycode, state)
        except Exception:
            # không được để exception nuốt phím trong im lặng: ghi log,
            # nhả phím cho ứng dụng
            import traceback
            try:
                with open('/tmp/ibus-bogo-error.log', 'a') as f:
                    traceback.print_exc(file=f)
            except OSError:
                pass
            self._clear()
            return False

    def _key_surface(self, keyval, keycode, state):
        """Chế độ không preedit: chữ đã nằm trong ứng dụng, khi biến đổi
        thì gửi Backspace giả rồi commit phần mới (cùng một đường D-Bus
        nên thứ tự được bảo toàn)."""
        if state & (IBus.ModifierType.CONTROL_MASK
                    | IBus.ModifierType.MOD1_MASK
                    | IBus.ModifierType.SUPER_MASK):
            self._session.reset()
            return False

        if keyval == IBus.KEY_BackSpace:
            self._session.backspace()
            return False

        ch = IBus.keyval_to_unicode(keyval)
        if isinstance(ch, int):
            ch = chr(ch) if ch else ''
        if not ch or ord(ch) < 0x20 or ch == '\x7f':
            # Enter, Esc, mũi tên...: con trỏ rời từ đang gõ
            self._session.reset()
            return False

        action = self._session.feed(ch)
        if action[0] == 'pass':
            return False
        _, n_backspace, text = action
        for _ in range(n_backspace):
            self.forward_key_event(IBus.KEY_BackSpace, 14, 0)
            self.forward_key_event(IBus.KEY_BackSpace, 14,
                                   IBus.ModifierType.RELEASE_MASK)
        self.commit_text(IBus.Text.new_from_string(text))
        return True

    def _commit_and_forward(self, keyval, keycode, state):
        """Chốt từ đang gõ rồi gửi lại phím qua daemon.

        commit_text và forward_key_event cùng đi một đường D-Bus nên giữ
        đúng thứ tự; nếu chỉ return False thì ứng dụng xử lý phím ngay
        trong khi commit còn đang trên đường đi -> phím chen lên trước từ."""
        if not self._raw:
            return False
        self._commit()
        self.forward_key_event(keyval, keycode, state)
        return True

    def _process_key_event(self, keyval, keycode, state):
        if state & IBus.ModifierType.RELEASE_MASK:
            return False
        if _MODIFIER_KEYS[0] <= keyval <= _MODIFIER_KEYS[1]:
            return False
        if not self._use_preedit:
            return self._key_surface(keyval, keycode, state)
        if state & (IBus.ModifierType.CONTROL_MASK
                    | IBus.ModifierType.MOD1_MASK
                    | IBus.ModifierType.SUPER_MASK):
            return self._commit_and_forward(keyval, keycode, state)

        if keyval == IBus.KEY_BackSpace:
            if not self._raw:
                return False
            # xoá theo ký tự hiển thị; phần còn lại coi như chữ thô
            self._raw = self._display[:-1]
            self._refresh()
            return True

        if keyval == IBus.KEY_Escape:
            if not self._raw:
                return False
            self._commit(self._raw)  # trả lại đúng phím đã gõ
            return True

        # keyval_to_unicode: pygobject cũ trả int, bản mới trả str ('' nếu
        # không phải ký tự in được)
        ch = IBus.keyval_to_unicode(keyval)
        if isinstance(ch, int):
            ch = chr(ch) if ch else ''
        if not ch or ord(ch) < 0x20 or ch == '\x7f':
            # Enter, Tab, phím điều hướng, chức năng...
            return self._commit_and_forward(keyval, keycode, state)

        if ch.isalpha() or (self._im == 'vni' and ch.isdigit() and self._raw):
            self._raw += ch
            self._refresh()
            return True

        # space, dấu câu, số (telex)...: chốt cả từ lẫn ký tự vừa gõ trong
        # một lần commit để giữ đúng thứ tự
        if self._raw:
            self._commit(self._display + ch)
            return True
        return False

    def do_focus_out(self):
        # preedit mode COMMIT: client tự chốt phần đang gõ khi mất focus
        self._clear()

    def do_reset(self):
        self._clear()

    def do_disable(self):
        self._clear()
