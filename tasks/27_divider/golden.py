TITLE, LEVEL, SPLIT = 'Slow divider', 'hard', 'exam'
IN = {'rst': 1, 'start': 1, 'n': 8, 'd': 8}
OUT = {'quotient': 8, 'rest': 8, 'busy': 1, 'done': 1}


class Chip:
    answer, left, result, done = (0, 0), 0, (0, 0), 0

    def out(self, start, n, d):
        return {'quotient': self.answer[0], 'rest': self.answer[1], 'busy': self.left > 0, 'done': self.done}

    def tick(self, start, n, d):
        self.done = 0
        if self.left:
            self.left -= 1
            if not self.left:
                self.answer, self.done = self.result, 1
        elif start:
            self.left, self.result = 8, divmod(n, d) if d else (255, n)


def visible():
    return [{'start': 1, 'n': 100, 'd': 7}] + [{}] * 10


def hidden(rng):
    rows = []
    for n, d in [(255, 1), (255, 255), (0, 9), (7, 200), (254, 255), (200, 0), (0, 0), (255, 128), (255, 129), (128, 2)] + [(rng.randrange(256), rng.choice((rng.randrange(256), rng.randrange(1, 20)))) for _ in range(24)]:
        rows += [{'start': 1, 'n': n, 'd': d}] + [{'start': rng.random() < .4, 'n': rng.randrange(256), 'd': rng.randrange(256)} for _ in range(8)]
        rows += [{'n': 9, 'd': 9}] * rng.randrange(3)
    return rows + [{'start': 1, 'n': rng.randrange(256), 'd': rng.randrange(40)} for _ in range(60)]


BUGS = {
    'Wrong when the rest equals the divisor': [('fits = ~less[9]', 'fits = ~less[9] & |less[8:0]')],
    'Wrong for divisors above 127': [('wire fits = ~less[9];', 'wire fits = ~less[9] & ~r[7];')],
    'Dividing by 0 gives 0': [('fits = ~less[9]', 'fits = ~less[9] & |by')],
    'The rest is never updated': [('{q[6:0], fits, r2}', '{q[6:0], fits, rest}')],
    'Listens to start while busy': [('if (busy) begin', 'if (busy & ~start) begin')],
}
