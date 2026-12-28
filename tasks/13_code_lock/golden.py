TITLE, LEVEL, SPLIT = 'Door code lock', 'medium', 'exam'
IN = {'rst': 1, 'press': 1, 'key': 4}
OUT = {'open': 1, 'fails': 2, 'alarm': 1}
CODE = [3, 1, 4, 2]


class Chip:
    def __init__(self):
        self.typed, self.open, self.fails = [], 0, 0

    def out(self, press, key):
        return {'open': self.open, 'fails': self.fails, 'alarm': self.fails == 3}

    def tick(self, press, key):
        if not press or self.fails == 3:
            return
        self.open = 0
        self.typed.append(key)
        if len(self.typed) == 4:
            self.open = self.typed == CODE
            self.fails = 0 if self.open else self.fails + 1
            self.typed = []


def type_in(digits, rng=None):
    rows = []
    for d in digits:
        rows += [{'press': 0, 'key': d}] * (rng.randrange(3) if rng else 0) + [{'press': 1, 'key': d}]
    return rows


def visible():
    return type_in([3, 1, 4, 2]) + [{}] + type_in([3, 1, 4, 5]) + [{}]


def hidden(rng):
    rows = type_in([3, 1, 4, 2, 3, 1, 4, 2])
    for at in range(4):  # one wrong digit in each place, never three wrong groups in a row
        for bit in (1, 2, 4, 8):
            wrong = list(CODE)
            wrong[at] ^= bit
            rows += type_in(wrong, rng) + type_in(CODE, rng)
    rows += type_in([1, 3, 1, 4], rng) + type_in([2, 9, 9, 2], rng) + type_in(CODE, rng) + [{}] * 3
    rows += type_in([0, 1, 4, 2] * 2, rng) + type_in(CODE, rng) + type_in([3, 0, 4, 2] * 3, rng) + type_in(CODE * 2, rng) + type_in([1] * 9, rng)
    return rows


BUGS = {
    'Any wrong digit but the last still opens': [('(bad & |place) | key != want', 'key != want')],
    'Alarm after two wrong codes': [('alarm = &fails', 'alarm = fails[1]')],
    'A right code does not clear the wrong ones': [("fails + 2'd1 : 2'd0", "fails + 2'd1 : fails")],
    'The door stays open while the next code is typed': [('open <= &place & ~wrong', 'open <= &place ? ~wrong : open')],
    'The alarm can be typed away': [('press & ~alarm', 'press')],
    'Only looks at the low three bits of a digit': [('key != want', 'key[2:0] != want[2:0]')],
}
