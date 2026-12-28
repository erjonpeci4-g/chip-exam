TITLE, LEVEL, SPLIT = 'Sharing a microphone', 'medium', 'exam'
IN = {'rst': 1, 'req': 4}
OUT = {'grant': 4}


class Chip:
    last = 3

    def pick(self, req):
        for step in range(1, 5):
            who = (self.last + step) % 4
            if req >> who & 1:
                return who

    def out(self, req):
        who = self.pick(req)
        return {'grant': 0 if who is None else 1 << who}

    def tick(self, req):
        who = self.pick(req)
        if who is not None:
            self.last = who


def visible():
    return [{'req': r} for r in (0b0001, 0b0011, 0b0011, 0b1111, 0b1111, 0b0000, 0b1001)]


def hidden(rng):
    rows = [{'req': 15}] * 9
    for a in range(4):  # every last person against every set of requests
        for r in range(16):
            rows += [{'req': 1 << a}, {'req': 0}, {'req': r}]
    return rows + [{'req': rng.randrange(16)} for _ in range(150)]


BUGS = {
    'Person 0 always goes first': [('? later : req', '? req : req')],
    'Forgets the last person when nobody asks': [('else if (|req) done', 'else done')],
    'Person 3 can be skipped after person 2': [("wire [3:0] later = req & {1'b1, ~done}", "wire [3:0] later = req & {~done[2], ~done}"), ("|(req & {1'b1, ~done})", '|later')],
    'After reset the search starts with person 1': [("done <= 3'b000", "done <= 3'b001")],
    'The same person can be granted twice in a row': [('{grant[2], |grant[2:1]}', '{1\'b0, grant[2]}'), (', |grant[2:0]};', ', |grant[2:1]};')],
}
