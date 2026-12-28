TITLE, LEVEL, SPLIT = 'Slow multiplier', 'hard', 'exam'
IN = {'rst': 1, 'start': 1, 'a': 8, 'b': 8}
OUT = {'product': 16, 'busy': 1, 'done': 1}


class Chip:
    product, left, result, done = 0, 0, 0, 0

    def out(self, start, a, b):
        return {'product': self.product, 'busy': self.left > 0, 'done': self.done}

    def tick(self, start, a, b):
        self.done = 0
        if self.left:
            self.left -= 1
            if not self.left:
                self.product, self.done = self.result, 1
        elif start:
            self.left, self.result = 8, a * b


def visible():
    return [{'start': 1, 'a': 12, 'b': 11}] + [{}] * 10


def hidden(rng):
    rows = []
    for a, b in [(255, 255), (0, 77), (1, 200), (128, 2), (2, 128), (255, 1)] + [(rng.randrange(256), rng.randrange(256)) for _ in range(20)]:
        rows += [{'start': 1, 'a': a, 'b': b}] + [{'start': rng.random() < .4, 'a': rng.randrange(256), 'b': rng.randrange(256)} for _ in range(8)]
        rows += [{'a': 9, 'b': 9}] * rng.randrange(3)
    return rows + [{'start': 1, 'a': rng.randrange(256), 'b': rng.randrange(256)} for _ in range(60)]


BUGS = {
    'The highest carry is lost': [('{hi, lo} <= {sum,', "{hi, lo} <= {1'b0, sum[7:0],"), ('product <= {sum,', "product <= {1'b0, sum[7:0],")],
    'Shows half-finished results': [('else if (last) product', 'else if (busy) product')],
    'Done stays on until the next start': [('done <= last & ~rst', 'done <= (last | done & ~start) & ~rst')],
    'Takes nine clocks': [('last = busy & &n;', 'last = busy & over; reg over; always @(posedge clk) over <= busy & &n;'), ('if (busy) begin', 'if (busy & ~over) begin')],
    'New numbers while busy spoil the result': [('m <= a;\n      lo', 'lo'), ('done <= last & ~rst;', 'done <= last & ~rst; if (start) m <= a;')],
}
