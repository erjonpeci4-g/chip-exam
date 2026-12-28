TITLE, LEVEL, SPLIT, CLOCKED = 'Rotary knob', 'easy', 'exam', False
IN = {'gray': 4}
OUT = {'position': 4, 'north': 1}
WHERE = {n ^ (n >> 1): n for n in range(16)}


class Chip:
    def out(self, gray):
        return {'position': WHERE[gray], 'north': WHERE[gray] in (15, 0, 1)}


def visible():
    return [{'gray': g} for g in (0b0000, 0b0001, 0b0011, 0b0010, 0b1000)]


def hidden(rng):
    return [{'gray': g} for g in range(16)]


BUGS = {
    'Turns numbers into Gray code instead of back': [('{gray[3], ^gray[3:2], ^gray[3:1], ^gray}', 'gray ^ (gray >> 1)')],
    'The lowest bit ignores the top bit': [(', ^gray}', ', ^gray[2:0]}')],
    'Position 14 also counts as north': [(' & ~(gray[3] & gray[0])', '')],
    'Position 15 is not north': [('~(gray[3] & gray[0])', '~gray[3]')],
}
