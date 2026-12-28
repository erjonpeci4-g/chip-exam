TITLE, LEVEL, SPLIT = 'Stopwatch', 'medium', 'exam'
IN = {'rst': 1, 'tick': 1, 'button': 1, 'clear': 1}
OUT = {'tens': 3, 'ones': 4, 'running': 1}


class Chip:
    seconds, running = 0, 0

    def out(self, tick, button, clear):
        return {'tens': self.seconds // 10, 'ones': self.seconds % 10, 'running': self.running}

    def tick(self, tick, button, clear):
        if self.running and tick:
            self.seconds = (self.seconds + 1) % 60
        if not self.running and clear:
            self.seconds = 0
        if button:
            self.running ^= 1


def visible():
    go, tick = {'button': 1}, {'tick': 1}
    return [tick, go, tick, tick, {}, tick, {'clear': 1}, {'button': 1, 'tick': 1}, tick, {'clear': 1}, {}]


def hidden(rng):
    rows = [{'button': 1}] + [{'tick': 1}] * 63 + [{'button': 1, 'clear': 1}, {'button': 1, 'clear': 1}] + [{'tick': 1, 'clear': 1}] * 3
    for p in (.02, .15, .5):
        rows += [{'tick': rng.random() < .8, 'button': rng.random() < p, 'clear': rng.random() < .2} for _ in range(130)]
    return rows


BUGS = {
    'Counts to 99': [("tens == 3'd5 ?", "tens == 3'd7 ?")],
    'Clear also works while running': [('if (~running & clear)', 'if (clear)')],
    'Ones go to 10': [('nine = ones[3] & ones[0]', 'nine = ones[3] & ones[1]')],
    'The last second is lost when stopping': [('running & tick)', 'running & tick & ~button)')],
    'The watch counts while stopped': [('else if (running & tick)', 'else if (tick)')],
}
