TITLE, LEVEL, SPLIT = 'Secret knock', 'medium', 'practice'
IN = {'rst': 1, 'valid': 1, 'knock': 1}
OUT = {'hit': 1, 'hits': 4}


class Chip:
    heard, hit, hits = '', 0, 0

    def out(self, valid, knock):
        return {'hit': self.hit, 'hits': self.hits}

    def tick(self, valid, knock):
        if valid:
            self.heard += str(knock)
        self.hit = bool(valid) and self.heard.endswith('1011')
        self.hits = min(15, self.hits + self.hit)


def visible():
    return [{'valid': 1, 'knock': b} for b in (1, 0, 1, 1, 0, 0, 1)] + [{}] * 2


def hidden(rng):
    rows = [{'valid': 1, 'knock': b} for b in (1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1)] + [{'valid': 0, 'knock': 1}] * 2
    for b in (1, 0, 1, 1, 0, 1, 1):
        rows += [{'valid': 1, 'knock': b}, {'valid': 0, 'knock': 1 - b}]
    rows += [{'valid': rng.random() < .7, 'knock': rng.random() < .6} for _ in range(150)]
    return rows + [{'valid': 1, 'knock': b} for b in (0, 1, 1) * 17]


BUGS = {
    'Overlapping knocks are missed': [("{s == 2'd2, 1'b1}", "&s ? 2'd0 : {s == 2'd2, 1'b1}")],
    'Listens even when valid is 0': [('if (valid) s <=', 's <=')],
    'The hit light stays on while nothing is heard': [('hit <= found;', 'if (valid) hit <= found;')],
    'The count goes back to 0 after 15': [('found & ~&hits', 'found')],
    'Also accepts 1, 1, 1, 1': [("{s == 2'd2, 1'b1}", "{s == 2'd2 | s == 2'd1, 1'b1}")],
    '1, 0, 1, 0 starts over completely': [('{s[0], 1\'b0}', "{s == 2'd1, 1'b0}")],
}
