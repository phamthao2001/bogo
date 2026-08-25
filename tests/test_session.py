# -*- coding: utf-8 -*-
import unittest

from bogo.session import TypingSession


def run(session, keys):
    """Mô phỏng màn hình: áp dụng từng action lên chuỗi văn bản."""
    screen = ''
    for ch in keys:
        if ch == '\b':
            act = session.backspace()
            screen = screen[:-1]
            continue
        act = session.feed(ch)
        if act[0] == 'pass':
            screen += ch
        else:
            _, bs, text = act
            screen = screen[:len(screen) - bs] + text
    return screen


class SessionTest(unittest.TestCase):
    def test_transform_diff(self):
        s = TypingSession()
        for ch in 'ti':
            self.assertEqual(s.feed(ch)[0], 'pass', ch)
        s.feed('e')
        self.assertEqual(s.feed('e'), ('replace', 1, 'ê'))
        for ch in 'ng':
            self.assertEqual(s.feed(ch)[0], 'pass', ch)
        self.assertEqual(s.feed('s'), ('replace', 3, 'ếng'))

    def test_screen_simulation(self):
        cases = [
            ('tieengs vieetj', 'tiếng việt'),
            ('dduwocj ', 'được '),
            ('vietje', 'việt'),
            ('dauda', 'đâu'),
            ('there windows', 'there windows'),
            ('w', 'ư'),
            ('ww', 'w'),
        ]
        for keys, expected in cases:
            s = TypingSession()
            self.assertEqual(run(s, keys), expected, keys)

    def test_backspace(self):
        s = TypingSession()
        self.assertEqual(run(s, 'vieetj\bn'), 'viện')

    def test_word_reset_on_punctuation(self):
        s = TypingSession()
        self.assertEqual(run(s, 'hoaf, nhes'), 'hòa, nhé')

    def test_vni_digits(self):
        s = TypingSession('vni')
        self.assertEqual(run(s, 'tie6ng1 2024'), 'tiếng 2024')


if __name__ == '__main__':
    unittest.main()
