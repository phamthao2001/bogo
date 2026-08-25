# -*- coding: utf-8 -*-
"""Phân tích âm tiết tiếng Việt: tách phụ âm đầu / vần / phụ âm cuối,
kiểm tra hợp lệ và đặt dấu thanh đúng vị trí."""

from . import chartable as ct

INITIALS = {
    '', 'b', 'c', 'ch', 'd', 'đ', 'g', 'gh', 'gi', 'h', 'k', 'kh', 'l',
    'm', 'n', 'ng', 'ngh', 'nh', 'p', 'ph', 'q', 'qu', 'r', 's', 't',
    'th', 'tr', 'v', 'x',
}

FINALS = {'', 'c', 'ch', 'm', 'n', 'ng', 'nh', 'p', 't'}

# Các vần hợp lệ (đã bỏ dấu thanh, giữ dấu chữ). Bao gồm cả một số trạng thái
# trung gian khi đang gõ (vd "uo" trước khi thành "ươ").
NUCLEI = set("""
a ă â e ê i o ô ơ u ư y
ai ao au ay âu ây eo êu ia iê iu oa oă oe oi ôi ơi oo
ua uâ uê ui uo uô uơ ươ uy ưa ưi ưo ưu yê
iêu yêu oai oay oao oeo uây uôi ươi ươu uya uyê uyu
""".split())


def separate(word):
    """Tách word thành (phụ âm đầu, vần, phần đuôi).

    Phần đuôi lấy toàn bộ từ sau cụm nguyên âm đầu tiên; nếu nó còn chứa
    nguyên âm thì từ không phải cấu trúc âm tiết tiếng Việt (xem malformed()).
    Xử lý riêng 'qu' và 'gi' (u/i thuộc phụ âm đầu khi sau nó còn nguyên âm).
    """
    n = len(word)
    i = 0
    while i < n and not ct.is_vowel(word[i]):
        i += 1
    j = i
    while j < n and ct.is_vowel(word[j]):
        j += 1
    initial, nucleus, final = word[:i], word[i:j], word[j:]

    low = initial.lower()
    if len(nucleus) >= 2:
        if low == 'q' and nucleus[0].lower() == 'u':
            initial, nucleus = initial + nucleus[0], nucleus[1:]
        elif low == 'g' and nucleus[0].lower() == 'i':
            initial, nucleus = initial + nucleus[0], nucleus[1:]
    return initial, nucleus, final


def has_vowel(s):
    return any(ct.is_vowel(c) for c in s)


def malformed(word):
    """True nếu sau phụ âm cuối lại xuất hiện nguyên âm (vd 'ưindo')."""
    _, _, final = separate(word)
    return has_vowel(final)


def strip_tones(s):
    return ''.join(ct.add_tone(c, ct.TONE_NONE) for c in s)


def current_tone(nucleus):
    for ch in nucleus:
        t = ct.tone_of(ch)
        if t != ct.TONE_NONE:
            return t
    return ct.TONE_NONE


def is_valid(word):
    """Từ có phải cấu trúc âm tiết tiếng Việt (bỏ qua dấu thanh) không."""
    if not word:
        return True
    if any(not ch.isalpha() for ch in word):
        return False
    initial, nucleus, final = separate(word)
    if initial.lower() not in INITIALS:
        return False
    if not nucleus:
        return final == ''
    if strip_tones(nucleus.lower()) not in NUCLEI:
        return False
    return final.lower() in FINALS


def tone_position(nucleus, has_final, style='old'):
    """Vị trí đặt dấu thanh trong vần (đã bỏ dấu thanh).

    style='old': hòa, khỏe, thúy — style='new': hoà, khoẻ, thuý.
    """
    marked = [i for i, ch in enumerate(nucleus) if ct.mark_of(ch) != ct.MARK_NONE]
    if marked:
        return marked[-1]
    if len(nucleus) == 1:
        return 0
    if len(nucleus) >= 3:
        return 1
    if has_final:
        return 1
    if style == 'new' and nucleus.lower() in ('oa', 'oe', 'uy'):
        return 1
    return 0


def refresh_tone(word, style='old', tone=None):
    """Đặt lại dấu thanh vào đúng vị trí. tone=None giữ thanh hiện có,
    tone=0 xoá thanh, ngược lại thay bằng thanh mới."""
    initial, nucleus, final = separate(word)
    if not nucleus:
        return word
    if tone is None:
        tone = current_tone(nucleus)
    stripped = strip_tones(nucleus)
    if tone == ct.TONE_NONE:
        return initial + stripped + final
    pos = tone_position(stripped, final != '', style)
    new_nucleus = stripped[:pos] + ct.add_tone(stripped[pos], tone) + stripped[pos + 1:]
    return initial + new_nucleus + final
