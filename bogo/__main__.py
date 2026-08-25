# -*- coding: utf-8 -*-
"""Thử bộ gõ ngoài IBus:  python3 -m bogo [--vni] [--new] tieengs vieetj"""

import sys

from .ime import display


def main():
    args = sys.argv[1:]
    im = 'vni' if '--vni' in args else 'telex'
    style = 'new' if '--new' in args else 'old'
    words = [a for a in args if not a.startswith('--')]
    if not words:
        print(__doc__.strip())
        return
    for w in words:
        print('%s -> %s' % (w, display(w, im, style)))


if __name__ == '__main__':
    main()
