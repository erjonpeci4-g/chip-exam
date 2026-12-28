TITLE, LEVEL, SPLIT = 'Waiting line', 'hard', 'exam'
IN = {'rst': 1, 'push': 1, 'pop': 1, 'din': 8}
OUT = {'front': 8, 'count': 3, 'full': 1, 'empty': 1}


class Chip:
    def __init__(self):
        self.line = []

    def out(self, push, pop, din):
        n = len(self.line)
        return {'front': self.line[0] if n else 0, 'count': n, 'full': n == 4, 'empty': n == 0}

    def tick(self, push, pop, din):
        n = len(self.line)
        if pop and n:
            self.line.pop(0)
        if push and n < 4:
            self.line.append(din)


def visible():
    return [{'push': a, 'pop': b, 'din': d} for a, b, d in [(1, 0, 17), (1, 0, 34), (0, 0, 99), (0, 1, 0), (1, 1, 51), (0, 1, 0), (0, 1, 0), (0, 0, 0)]]


def hidden(rng):
    byte = lambda: rng.randrange(256)
    rows = [{'push': 1, 'pop': 1, 'din': 200}, {'pop': 1}, {'pop': 1}, {}] + [{'push': 1, 'din': 1 + 50 * i} for i in range(5)] + [{'push': 1, 'pop': 1, 'din': 77}] + [{'pop': 1}] * 5
    for p in (.8, .25, .5):
        rows += [{'push': rng.random() < p, 'pop': rng.random() < 1 - p, 'din': byte()} for _ in range(90)]
    return rows


BUGS = {
    'A push into a full line overwrites the front': [('if (put) store', 'if (push) store')],
    'Accepts a push into a full line when something leaves': [('put = push & ~full', 'put = push & (~full | pop)')],
    'Pop on an empty line breaks the order': [('take = pop & ~empty', 'take = pop & (~empty | push)')],
    'Shows an old byte when empty': [("empty ? 8'd0 : store[rp]", 'store[rp]')],
    'Full already at three': [('assign full = count[2];', "assign full = count >= 3'd3;")],
    'Last in comes out first': [('store[rp];', "store[wp - 2'd1];")],
}
