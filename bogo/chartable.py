# -*- coding: utf-8 -*-
"""Bảng chữ cái tiếng Việt: phân tích / ghép ký tự theo (chữ gốc, dấu chữ, dấu thanh).

Mỗi ký tự tiếng Việt được mô hình hoá thành bộ ba:
  - base: chữ cái gốc (a, e, o, u, i, y, d, ...)
  - mark: dấu chữ  ('' không, '^' mũ, '(' trăng, '+' móc, '-' gạch của đ)
  - tone: dấu thanh (0 không, 1 sắc, 2 huyền, 3 hỏi, 4 ngã, 5 nặng)
"""

TONE_NONE, TONE_SAC, TONE_HUYEN, TONE_HOI, TONE_NGA, TONE_NANG = range(6)

MARK_NONE = ''
MARK_HAT = '^'    # â ê ô
MARK_BREVE = '('  # ă
MARK_HORN = '+'   # ơ ư
MARK_BAR = '-'    # đ

VOWEL_BASES = 'aeiouy'

# (base, mark) -> ký tự chưa mang thanh
_MARKED = {
    ('a', MARK_NONE): 'a', ('a', MARK_HAT): 'â', ('a', MARK_BREVE): 'ă',
    ('e', MARK_NONE): 'e', ('e', MARK_HAT): 'ê',
    ('o', MARK_NONE): 'o', ('o', MARK_HAT): 'ô', ('o', MARK_HORN): 'ơ',
    ('u', MARK_NONE): 'u', ('u', MARK_HORN): 'ư',
    ('i', MARK_NONE): 'i',
    ('y', MARK_NONE): 'y',
    ('d', MARK_NONE): 'd', ('d', MARK_BAR): 'đ',
}

# ký tự chưa mang thanh -> 6 biến thể (không, sắc, huyền, hỏi, ngã, nặng)
_TONED = {
    'a': 'aáàảãạ', 'ă': 'ăắằẳẵặ', 'â': 'âấầẩẫậ',
    'e': 'eéèẻẽẹ', 'ê': 'êếềểễệ',
    'i': 'iíìỉĩị',
    'o': 'oóòỏõọ', 'ô': 'ôốồổỗộ', 'ơ': 'ơớờởỡợ',
    'u': 'uúùủũụ', 'ư': 'ưứừửữự',
    'y': 'yýỳỷỹỵ',
    'd': 'd', 'đ': 'đ',
}

# bảng ngược: ký tự -> (base, mark, tone)
_ANALYZE = {}
for (_base, _mark), _plain in _MARKED.items():
    for _tone, _ch in enumerate(_TONED[_plain]):
        _ANALYZE[_ch] = (_base, _mark, _tone)


def analyze(ch):
    """char -> (base, mark, tone, upper). Ký tự ngoài bảng coi như chữ trơn."""
    lower = ch.lower()
    upper = ch != lower
    if lower in _ANALYZE:
        base, mark, tone = _ANALYZE[lower]
        return base, mark, tone, upper
    return lower, MARK_NONE, TONE_NONE, upper


def compose(base, mark, tone, upper=False):
    plain = _MARKED.get((base, mark))
    if plain is None:
        plain = _MARKED.get((base, MARK_NONE), base)
    variants = _TONED.get(plain, plain)
    ch = variants[tone] if tone < len(variants) else variants[0]
    return ch.upper() if upper else ch


def is_vowel(ch):
    return analyze(ch)[0] in VOWEL_BASES


def base_of(ch):
    return analyze(ch)[0]


def mark_of(ch):
    return analyze(ch)[1]


def tone_of(ch):
    return analyze(ch)[2]


def add_mark(ch, mark):
    base, _, tone, upper = analyze(ch)
    return compose(base, mark, tone, upper)


def add_tone(ch, tone):
    base, mark, _, upper = analyze(ch)
    return compose(base, mark, tone, upper)
