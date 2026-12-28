TITLE, LEVEL, SPLIT = 'Which one is oldest', 'hard', 'exam'
IN = {'rst': 1, 'touch': 1, 'place': 2}
OUT = {'oldest': 2, 'newest': 2, 'same': 1}


class Chip:
    def __init__(self):
        self.last_use, self.now = {0: 0, 1: 1, 2: 2, 3: 3}, 4

    def out(self, touch, place):
        newest = max(self.last_use, key=self.last_use.get)
        return {'oldest': min(self.last_use, key=self.last_use.get), 'newest': newest, 'same': touch and place == newest}

    def tick(self, touch, place):
        if touch:
            self.last_use[place] = self.now
        self.now += 1


def visible():
    return [{'touch': t, 'place': p} for t, p in [(1, 0), (1, 2), (0, 1), (1, 2), (1, 1), (0, 0)]]


def hidden(rng):
    from itertools import permutations
    rows = []
    for order in permutations(range(4)):  # every order of use, then every next use
        for p in range(4):
            rows += [{'touch': 1, 'place': o} for o in order] + [{'touch': 0, 'place': 3 - p}, {'touch': 1, 'place': p}, {'touch': 0, 'place': p}]
    return rows + [{'touch': rng.random() < .8, 'place': rng.randrange(4)} for _ in range(200)]


BUGS = {
    'First in, first out instead of least used': [('else if (touch & ~same) begin', 'else if (touch & ~same & at_a) begin')],
    'Using the newest place again breaks the order': [('touch & ~same) begin', 'touch) begin')],
    'Place b is never moved up': [('if (at_a | at_b) b <= c;', 'if (at_a) b <= c;')],
    'Starts in the wrong order': [("{2'd0, 2'd1, 2'd2, 2'd3}", "{2'd3, 2'd2, 2'd1, 2'd0}")],
    'Same is shown without a touch': [('touch & place == d', 'place == d')],
}
