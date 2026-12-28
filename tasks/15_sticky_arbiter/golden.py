TITLE, LEVEL, SPLIT = 'Sharing a printer', 'medium', 'practice'
IN = {'rst': 1, 'req': 4}
OUT = {'grant': 4, 'busy': 1}


class Chip:
    owner = None

    def out(self, req):
        return {'grant': 0 if self.owner is None else 1 << self.owner, 'busy': self.owner is not None}

    def tick(self, req):
        if self.owner is None or not req >> self.owner & 1:
            asking = [i for i in range(4) if req >> i & 1]
            self.owner = asking[0] if asking else None


def visible():
    return [{'req': r} for r in (0b0000, 0b0100, 0b0101, 0b0111, 0b0011, 0b0010, 0b0000, 0b0000)]


def hidden(rng):
    rows = []
    for a in range(4):
        for r in range(16):
            rows += [{'req': 0}, {'req': 1 << a}, {'req': r}, {'req': r}]
    req = 0
    for _ in range(150):
        req ^= 1 << rng.randrange(4)
        rows.append({'req': req})
    return rows


BUGS = {
    'A lower number can take the printer away': [('else if (~|(grant & req)) grant', 'else grant')],
    'The highest number goes first': [('req & (~req + 4\'d1)', "req[3] ? 4'd8 : req[2] ? 4'd4 : req[1] ? 4'd2 : {3'd0, req[0]}")],
    'An empty clock is needed between two machines': [('grant <= req & (~req + 4\'d1)', "grant <= |grant ? 4'd0 : req & (~req + 4'd1)")],
    'Busy also shows when someone is only asking': [('busy = |grant', 'busy = |grant | |req')],
}
