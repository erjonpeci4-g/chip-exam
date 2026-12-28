TITLE, LEVEL, SPLIT = 'Serial port, receiving', 'hard', 'exam'
IN = {'rst': 1, 'line': 1}
OUT = {'data': 8, 'good': 1, 'bad': 1}


class Chip:
    def __init__(self):
        self.data, self.good, self.bad, self.past = 0, 0, 0, None

    def out(self, line):
        return {'data': self.data, 'good': self.good, 'bad': self.bad}

    def tick(self, line):
        self.good = self.bad = 0
        if self.past is None:
            if line == 0:
                self.past = [0]
            return
        self.past.append(line)
        edge = len(self.past) - 1
        if edge == 1 and line:
            self.past = None
        elif edge == 37:
            self.good, self.bad = line, 1 - line
            if line:
                self.data = sum(self.past[5 + 4 * i] << i for i in range(8))
            self.past = None


def frame(byte, stop=1):
    return [{'line': b} for b in [0] + [byte >> i & 1 for i in range(8)] + [stop] for _ in range(4)]


def visible():
    return [{'line': 1}] * 2 + frame(0b01010011) + [{'line': 1}] * 3


def hidden(rng):
    one = [{'line': 1}]
    rows = one + frame(0) + frame(255) + frame(0xA6) + one * 3 + [{'line': 0}] + one * 5 + frame(0x35, stop=0) + one * 40 + frame(0x81) + frame(0x7E) + one * 6
    for _ in range(8):  # a flickering line: only the named edges may matter
        rows += [{'line': 0}] * 2 + [{'line': rng.random() < .5} for _ in range(rng.randint(30, 45))] + one * rng.randrange(6)
    return rows + [{'line': rng.random() < .5} for _ in range(300)]


BUGS = {
    'Highest bit first': [('{line, s[7:1]}', '{s[6:0], line}')],
    'Reads every bit one clock late': [("n[1:0] == 2'd1", "n[1:0] == 2'd2")],
    'Noise on the line starts a byte': [("(line & n < 6'd2)", "(line & n == 6'd0)")],
    'A broken byte still changes the data': [('if (stop & line) data', 'if (stop) data')],
    'Never reports a missing stop bit': [('bad <= ~rst & stop & ~line', "bad <= 1'b0")],
    'Reports good again and again while the line is quiet': [('good <= ~rst & stop & line', 'good <= ~rst & (stop | good) & line')],
}
