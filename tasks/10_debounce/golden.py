TITLE, LEVEL, SPLIT = 'Flickering button', 'medium', 'exam'
IN = {'rst': 1, 'noisy': 1}
OUT = {'clean': 1, 'waiting': 1}


class Chip:
    clean, run = 0, 0

    def out(self, noisy):
        return {'clean': self.clean, 'waiting': self.run > 0}

    def tick(self, noisy):
        self.run = self.run + 1 if noisy != self.clean else 0
        if self.run == 4:
            self.clean, self.run = noisy, 0


def visible():
    return [{'noisy': b} for b in (0, 1, 0, 1, 1, 1, 1, 1, 0, 0, 1)]


def hidden(rng):
    rows = []
    for _ in range(50):
        rows += [{'noisy': rng.random() < .5}] * rng.randint(1, 7)
    return rows


BUGS = {
    'Waits for three clocks instead of four': [("n == 2'd3", "n == 2'd2"), ('n <= n + 2\'d1;', "n <= n == 2'd2 ? 2'd0 : n + 2'd1;")],
    'A flicker does not restart the count': [("else if (noisy == clean) n <= 2'd0;", 'else if (noisy == clean) n <= n;')],
    'Only filters the press, not the release': [("if (n == 2'd3) clean", "if (n == 2'd3 | clean) clean")],
    'The waiting light misses the first clock': [('waiting = |n', 'waiting = n[1]')],
}
