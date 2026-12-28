TITLE, LEVEL, SPLIT, CLOCKED = 'Judges vote', 'easy', 'practice', False
IN = {'yes': 5, 'veto': 1}
OUT = {'count': 3, 'passed': 1, 'unanimous': 1}


class Chip:
    def out(self, yes, veto):
        n = bin(yes).count('1')
        return {'count': n, 'passed': n > 2 and not veto, 'unanimous': n == 5 and not veto}


def visible():
    return [{'yes': y, 'veto': v} for y, v in [(0, 0), (1, 0), (0b111, 0), (0b111, 1), (0b11111, 0), (0b10110, 0)]]


def hidden(rng):
    return [{'yes': y, 'veto': v} for y in range(32) for v in (0, 1)]


BUGS = {
    'Needs four votes instead of three': [('count >= 3', 'count > 3')],
    'The veto does not stop a unanimous vote': [('(count == 5) & ~veto', '(count == 5)')],
    'One judge is counted twice and another never': [('yes[3] + yes[4]', 'yes[3] + yes[3]')],
    'The veto also hides the count': [('yes[0] + yes[1]', '(veto ? 0 : yes[0]) + yes[1]')],
}
