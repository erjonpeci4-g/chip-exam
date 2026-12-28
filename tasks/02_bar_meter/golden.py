TITLE, LEVEL, SPLIT, CLOCKED = 'Stereo level meter', 'easy', 'exam', False
IN = {'level': 4, 'dot': 1}
OUT = {'led': 8}


class Chip:
    def out(self, level, dot):
        n = min(level, 8)
        if dot:
            return {'led': 1 << (n - 1) if n else 0}
        return {'led': 2 ** n - 1}


def visible():
    return [{'level': l, 'dot': d} for l, d in [(0, 0), (3, 0), (3, 1), (8, 0), (5, 1)]]


def hidden(rng):
    return [{'level': l, 'dot': d} for l in range(16) for d in (0, 1)]


BUGS = {
    'Shows one light too many': [('level > 7', 'level > 6'), ('level > 6, level > 5', 'level > 5, level > 4'), ('level > 4, level > 3, level > 2', 'level > 3, level > 2, level > 1'), ('level > 1, level > 0', 'level > 0, 1\'b1')],
    'Dot mode lights the bottom light': [('~(bar >> 1)', '~(bar << 1)')],
    'Levels above 8 show nothing': [('dot ? bar', 'level > 8 ? 8\'d0 : dot ? bar')],
    'Dot mode does nothing': [('dot ? bar & ~(bar >> 1) : bar', 'bar')],
}
