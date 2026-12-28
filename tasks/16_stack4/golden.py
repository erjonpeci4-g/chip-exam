TITLE, LEVEL, SPLIT = 'Stack of plates', 'medium', 'practice'
IN = {'rst': 1, 'push': 1, 'pop': 1, 'din': 4}
OUT = {'top': 4, 'depth': 3, 'error': 1}


class Chip:
    def __init__(self):
        self.pile, self.error = [], 0

    def out(self, push, pop, din):
        return {'top': self.pile[-1] if self.pile else 0, 'depth': len(self.pile), 'error': self.error}

    def tick(self, push, pop, din):
        if push and pop:
            self.pile[-1:] = [din]
        elif push:
            if len(self.pile) == 4:
                self.error = 1
            else:
                self.pile.append(din)
        elif pop:
            if self.pile:
                self.pile.pop()
            else:
                self.error = 1


def visible():
    return [{'push': a, 'pop': b, 'din': d} for a, b, d in [(1, 0, 5), (1, 0, 9), (0, 0, 3), (0, 1, 0), (1, 1, 7), (0, 1, 0), (0, 0, 0)]]


def hidden(rng):
    push, pop = lambda d: {'push': 1, 'din': d}, {'pop': 1, 'din': 6}
    rows = [{'push': 1, 'pop': 1, 'din': 11}, pop] + [push(d) for d in (1, 2, 4, 8)] + [{'push': 1, 'pop': 1, 'din': 15}] + [pop] * 4 + [{'din': 9}] * 2
    rows += [push(d) for d in (3, 5, 9, 14, 7)] + [pop] * 4 + [{'rst': 1}, pop, push(6), pop, {'rst': 1}]
    for p in (.8, .3, .55):
        for _ in range(8):
            rows += [{'push': rng.random() < p, 'pop': rng.random() < 1 - p, 'din': rng.randrange(16)} for _ in range(12)] + [{'rst': 1}]
    return rows


BUGS = {
    'A fifth number is counted': [('push & ~depth[2] & (~pop | none)', 'push & (~pop | none)')],
    'Push and pop together only pop': [('else if (swap) a <= din;', 'else if (swap) {a, b, c, d} <= {b, c, d, 4\'d0};')],
    'Push and pop on an empty stack is lost': [('(~pop | none)', '~pop')],
    'The error light goes out again': [("none)) error <= 1'b1;", "none)) error <= 1'b1; else error <= 1'b0;")],
    'Taking from an empty stack is not an error': [(' | (pop & ~push & none)', '')],
    'Shows an old number when empty': [('assign top = a;', 'reg [3:0] old; always @(posedge clk) if (rst) old <= 0; else if (a != 0) old <= a; assign top = none ? old : a;')],
}
