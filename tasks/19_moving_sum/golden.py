TITLE, LEVEL, SPLIT = 'Sensor sum', 'medium', 'exam'
IN = {'rst': 1, 'valid': 1, 'x': 8}
OUT = {'sum': 10, 'ready': 1}


class Chip:
    def __init__(self):
        self.seen = []

    def out(self, valid, x):
        return {'sum': sum(self.seen[-4:]), 'ready': len(self.seen) >= 4}

    def tick(self, valid, x):
        if valid:
            self.seen.append(x)


def visible():
    return [{'valid': v, 'x': x} for v, x in [(1, 10), (1, 20), (0, 99), (1, 30), (1, 40), (1, 50), (0, 0)]]


def hidden(rng):
    return [{'valid': 1, 'x': 255}] * 6 + [{'valid': 1, 'x': 0}] * 5 + [{'valid': rng.random() < .7, 'x': rng.randrange(256)} for _ in range(150)]


BUGS = {
    'Adds up only the last three': [('sum + x - d', 'sum + x - c')],
    'The sum overflows at 8 bits': [('sum <= sum + x - d;', "sum <= (sum + x - d) & 10'h0FF;")],
    'Never drops old readings': [('sum + x - d', 'sum + x')],
    'Ready one reading too late': [('assign ready = n[2];', 'assign ready = n[2] & n[0];')],
    'Counts readings that are not valid': [('else if (valid) begin', 'else begin')],
}
