TITLE, LEVEL, SPLIT = 'People in a room', 'easy', 'exam'
IN = {'rst': 1, 'enter': 1, 'leave': 1}
OUT = {'people': 7, 'full': 1, 'empty': 1}


class Chip:
    n = 0

    def out(self, enter, leave):
        return {'people': self.n, 'full': self.n == 100, 'empty': self.n == 0}

    def tick(self, enter, leave):
        self.n = max(0, min(100, self.n + enter - leave))


def visible():
    return [{'enter': e, 'leave': l} for e, l in [(1, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (0, 1), (1, 0)]]


def hidden(rng):
    walk = lambda p, n: [{'enter': rng.random() < p, 'leave': rng.random() < 1 - p} for _ in range(n)]
    return walk(.4, 40) + [{'enter': 1}] * 104 + [{'enter': 1, 'leave': 1}] * 2 + walk(.6, 40) + [{'leave': 1}] * 104 + [{'enter': 1, 'leave': 1}] * 2 + walk(.5, 20)


BUGS = {
    'Lets in a 101st person': [("people == 7'd100", "people == 7'd101")],
    'Goes below zero': [(' & ~empty', '')],
    'Someone entering and leaving at once counts as entering': [('enter & ~leave &', 'enter &')],
    'Keeps counting when full': [(' & ~full', '')],
    'An empty room is not reported after reset': [("rst) people <= 7'd0", "rst) people <= 7'd1")],
}
