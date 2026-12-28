TITLE, LEVEL, SPLIT = 'Buffer for a slow receiver', 'hard', 'exam'
IN = {'rst': 1, 'in_valid': 1, 'in_data': 8, 'out_ready': 1}
OUT = {'in_ready': 1, 'out_valid': 1, 'out_data': 8}


class Chip:
    def __init__(self):
        self.line = []

    def out(self, in_valid, in_data, out_ready):
        return {'in_ready': len(self.line) < 2, 'out_valid': len(self.line) > 0, 'out_data': self.line[0] if self.line else 0}

    def tick(self, in_valid, in_data, out_ready):
        room = len(self.line) < 2
        if out_ready and self.line:
            self.line.pop(0)
        if in_valid and room:
            self.line.append(in_data)


def visible():
    return [{'in_valid': v, 'in_data': d, 'out_ready': r} for v, d, r in [(1, 17, 0), (1, 34, 0), (1, 51, 0), (0, 0, 1), (1, 68, 1), (0, 0, 1), (0, 0, 1), (0, 0, 0)]]


def hidden(rng):
    rows = [{'in_valid': 1, 'in_data': 3 * i + 1, 'out_ready': 1} for i in range(8)] + [{'in_data': 7, 'out_ready': 1}] * 3
    for p, q in ((.9, .3), (.3, .9), (.6, .6)):
        rows += [{'in_valid': rng.random() < p, 'in_data': rng.randrange(256), 'out_ready': rng.random() < q} for _ in range(100)]
    return rows


BUGS = {
    'Holds only one number': [('assign in_ready = ~two', 'assign in_ready = ~one'), ('put = in_valid & ~two', 'put = in_valid & ~one')],
    'Accepts a number when full if one leaves': [('assign in_ready = ~two', 'assign in_ready = ~two | out_ready')],
    'The second number overtakes the first': [('a <= two ? b : put', 'a <= two ? in_data : put')],
    'Loses a number when one comes and one leaves': [('put ? in_data : 8\'d0', 'put & ~take ? in_data : 8\'d0')],
    'Overwrites the waiting number while full': [('if (~two) b <=', 'if (in_valid | ~two) b <=')],
}
