# -*- coding: utf-8 -*-
"""Luật gõ Telex / VNI.

API chính:
  - display(raw, im, style): chuỗi phím thô -> chuỗi hiển thị (có fallback
    trả lại phím gốc khi từ không phải tiếng Việt).
  - process_word(raw, im, style) -> (composed, literal_flag)
  - process_key(word, key, im, style, prev) -> chuỗi mới hoặc UNDO
"""

from . import chartable as ct
from . import syllable as sy

# Giá trị trả về đặc biệt: phím lặp lại để huỷ hiệu ứng của chính nó
UNDO = object()

TELEX_TONES = {'s': 1, 'f': 2, 'r': 3, 'x': 4, 'j': 5, 'z': 0}
VNI_TONES = {'1': 1, '2': 2, '3': 3, '4': 4, '5': 5, '0': 0}


def _spread_horn(word):
    """Lan dấu móc: 'ư' + 'o' trơn -> 'ươ' khi vần đã đi tiếp
    ('dduwocj' -> 'được', 'cuwoi' -> 'cươi'). Chỉ lan khi sau chữ o còn
    phụ âm cuối hoặc nguyên âm khác — đang gõ dở 'tưo' thì để nguyên."""
    initial, nucleus, final = sy.separate(word)
    for i in range(len(nucleus) - 1):
        b1, m1, _, _ = ct.analyze(nucleus[i])
        b2, m2, t2, up2 = ct.analyze(nucleus[i + 1])
        if (b1 == 'u' and m1 == ct.MARK_HORN
                and b2 == 'o' and m2 == ct.MARK_NONE
                and (final != '' or i + 1 < len(nucleus) - 1)):
            nucleus = (nucleus[:i + 1]
                       + ct.compose('o', ct.MARK_HORN, t2, up2)
                       + nucleus[i + 2:])
            return initial + nucleus + final
    return word


def _append(word, key, style):
    return sy.refresh_tone(_spread_horn(word + key), style)


def _apply_tone(word, tone, style):
    initial, nucleus, final = sy.separate(word)
    if not nucleus or sy.has_vowel(final):
        return None
    if final and final.lower() not in sy.FINALS:
        return None
    cur = sy.current_tone(nucleus)
    if tone == ct.TONE_NONE:
        if cur == ct.TONE_NONE:
            return None
        return sy.refresh_tone(word, style, tone=ct.TONE_NONE)
    if cur == tone:
        return UNDO
    return sy.refresh_tone(word, style, tone=tone)


def _apply_hat(word, base, style, adjacent):
    """Telex a/e/o: đội mũ cho nguyên âm cùng chữ trong vần.

    adjacent=True khi phím trước đó chính là chữ này (aa/ee/oo liền nhau) —
    luôn cho phép. Gõ bù từ xa ('vietj'+'e' -> 'việt', 'dau'+'a' -> 'dâu')
    chỉ bị chặn khi dấu rơi vào nguyên âm cuối từ mà không có phụ âm cuối —
    đúng hình dạng của từ tiếng Anh ('there', 'cheese'...)."""
    initial, nucleus, final = sy.separate(word)
    if not nucleus or sy.has_vowel(final):
        return None
    if final and final.lower() not in sy.FINALS:
        return None
    for i in reversed(range(len(nucleus))):
        b, m, t, up = ct.analyze(nucleus[i])
        if b == base:
            if not adjacent and not final and i == len(nucleus) - 1:
                return None
            if m == ct.MARK_HAT:
                return UNDO
            new_nucleus = (nucleus[:i] + ct.compose(b, ct.MARK_HAT, t, up)
                           + nucleus[i + 1:])
            return sy.refresh_tone(initial + new_nucleus + final, style)
    return None


def _apply_hat_scan(word, style):
    """VNI 6: đội mũ cho nguyên âm a/e/o cuối cùng trong vần."""
    initial, nucleus, final = sy.separate(word)
    if not nucleus or sy.has_vowel(final):
        return None
    for i in reversed(range(len(nucleus))):
        b, m, t, up = ct.analyze(nucleus[i])
        if b in 'aeo':
            if m == ct.MARK_HAT:
                return UNDO
            new_nucleus = nucleus[:i] + ct.compose(b, ct.MARK_HAT, t, up) + nucleus[i + 1:]
            return sy.refresh_tone(initial + new_nucleus + final, style)
    return None


def _apply_horn_breve(word, targets, style):
    """Telex w / VNI 7,8: móc cho u,o (ư ơ), trăng cho a (ă).

    Ưu tiên cặp 'uo' -> 'ươ'; sau đó quét nguyên âm từ phải sang trái,
    ưu tiên ứng viên cho ra vần hợp lệ (vd 'mua'+w -> 'mưa' thay vì 'muă').
    """
    initial, nucleus, final = sy.separate(word)
    if not nucleus or sy.has_vowel(final):
        return None
    chars = [ct.analyze(c) for c in nucleus]

    if 'u' in targets and 'o' in targets:
        for i in reversed(range(len(nucleus) - 1)):
            b1, m1, t1, up1 = chars[i]
            b2, m2, t2, up2 = chars[i + 1]
            if (b1 == 'u' and b2 == 'o'
                    and m1 in (ct.MARK_NONE, ct.MARK_HORN)
                    and m2 in (ct.MARK_NONE, ct.MARK_HORN)):
                if m1 == ct.MARK_HORN and m2 == ct.MARK_HORN:
                    return UNDO
                new_nucleus = (nucleus[:i]
                               + ct.compose('u', ct.MARK_HORN, t1, up1)
                               + ct.compose('o', ct.MARK_HORN, t2, up2)
                               + nucleus[i + 2:])
                return sy.refresh_tone(initial + new_nucleus + final, style)

    fallback = None
    for i in reversed(range(len(nucleus))):
        b, m, t, up = chars[i]
        if b not in targets:
            continue
        mark = ct.MARK_BREVE if b == 'a' else ct.MARK_HORN
        if m == mark:
            return UNDO
        if m == ct.MARK_HAT and b != 'a':
            continue  # không chuyển ô -> ơ
        new_nucleus = nucleus[:i] + ct.compose(b, mark, t, up) + nucleus[i + 1:]
        candidate = sy.refresh_tone(initial + new_nucleus + final, style)
        if sy.strip_tones(new_nucleus.lower()) in sy.NUCLEI:
            return candidate
        if fallback is None:
            fallback = candidate
    return fallback


def _apply_dbar(word):
    """Telex dd / VNI 9: gạch chữ d đầu từ, cho phép gõ bù ('dau'+'d' -> 'đau')."""
    if not word:
        return None
    initial, nucleus, final = sy.separate(word)
    if initial.lower() not in ('d', 'đ'):
        return None
    if sy.has_vowel(final):
        return None
    if final and final.lower() not in sy.FINALS:
        return None
    if initial.lower() == 'd':
        return ct.add_mark(word[0], ct.MARK_BAR) + word[1:]
    return UNDO


def process_key(word, key, im='telex', style='old', prev=''):
    """Xử lý một phím trên từ hiện tại. prev là phím thô ngay trước đó
    (dùng cho luật gõ liền aa/ee/oo của Telex)."""
    k = key.lower()
    if im == 'telex':
        if k in TELEX_TONES:
            r = _apply_tone(word, TELEX_TONES[k], style)
            if r is not None:
                return r
        elif k in 'aeo':
            r = _apply_hat(word, k, style, adjacent=(prev.lower() == k))
            if r is not None:
                return r
        elif k == 'w':
            r = _apply_horn_breve(word, 'auo', style)
            if r is not None:
                return r
            return _append(word, 'Ư' if key.isupper() else 'ư', style)
        elif k == 'd':
            r = _apply_dbar(word)
            if r is not None:
                return r
    else:  # vni
        if k in VNI_TONES:
            r = _apply_tone(word, VNI_TONES[k], style)
            if r is not None:
                return r
        elif k == '6':
            r = _apply_hat_scan(word, style)
            if r is not None:
                return r
        elif k == '7':
            r = _apply_horn_breve(word, 'uo', style)
            if r is not None:
                return r
        elif k == '8':
            r = _apply_horn_breve(word, 'a', style)
            if r is not None:
                return r
        elif k == '9':
            r = _apply_dbar(word)
            if r is not None:
                return r
    return _append(word, key, style)


def process_word(raw, im='telex', style='old'):
    """Gõ lại toàn bộ chuỗi phím thô. Trả về (composed, literal).

    Khi một phím lặp huỷ hiệu ứng (ss, ww, aa lần hai...), lần xuất hiện
    trước của phím đó bị loại khỏi chuỗi và phím hiện tại được chèn thô —
    đúng ngữ nghĩa "gõ đôi để ra ký tự gốc" của Telex/VNI. literal=True
    nghĩa là người dùng đã chủ động huỷ, không nên fallback về chuỗi thô nữa.
    """
    composed = ''
    literal = False
    for i, key in enumerate(raw):
        prev = raw[i - 1] if i > 0 else ''
        result = process_key(composed, key, im, style, prev)
        if result is UNDO:
            prefix = raw[:i]
            k = key.lower()
            pos = next((j for j in reversed(range(len(prefix)))
                        if prefix[j].lower() == k), None)
            if pos is None:
                composed = _append(composed, key, style)
            else:
                replayed, _ = process_word(prefix[:pos] + prefix[pos + 1:], im, style)
                composed = _append(replayed, key, style)
            literal = True
        else:
            composed = result
    return composed, literal


def display(raw, im='telex', style='old'):
    """Chuỗi hiển thị cho người dùng: kết quả gõ, hoặc trả lại phím gốc
    nếu từ ghép ra không phải âm tiết tiếng Việt hợp lệ."""
    composed, literal = process_word(raw, im, style)
    if literal or composed == raw or sy.is_valid(composed):
        return composed
    return raw
