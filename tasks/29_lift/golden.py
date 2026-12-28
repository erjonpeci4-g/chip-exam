TITLE, LEVEL, SPLIT = 'Lift with four floors', 'hard', 'exam'
IN = {'rst': 1, 'call': 4}
OUT = {'floor': 2, 'door': 1, 'up': 1}


class Chip:
    def __init__(self):
        self.floor, self.up, self.open, self.calls = 0, 1, 0, set()

    def out(self, call):
        return {'floor': self.floor, 'door': self.open > 0, 'up': self.up}

    def tick(self, call):
        self.calls |= {i for i in range(4) if call >> i & 1}
        ahead = [f for f in self.calls if (f > self.floor if self.up else f < self.floor)]
        if self.open:
            self.open -= 1
            self.calls.discard(self.floor)
        elif self.floor in self.calls:
            self.open = 3
            self.calls.discard(self.floor)
        elif self.calls:
            if not ahead:
                self.up ^= 1
            self.floor += 1 if self.up else -1


def visible():
    return [{'call': 0b0100}] + [{}] * 5 + [{'call': 0b0001}] + [{}] * 6


def hidden(rng):
    rows = [{'call': 15}] + [{}] * 20 + [{'call': 9}] + [{}] * 14
    for a in range(4):
        for c in range(1, 16):
            rows += [{'call': 1 << a}] + [{}] * rng.randint(3, 8) + [{'call': c}] + [{}] * rng.randint(3, 18)
    for p in (.05, .2):
        rows += [{'call': sum((rng.random() < p) << i for i in range(4))} for _ in range(300)]
    return rows


BUGS = {
    'The door closes after two clocks': [("left <= 2'd3", "left <= 2'd2")],
    'Always goes up first': [('go_up = up ? above : ~below', 'go_up = above')],
    'A call for this floor while the door is open is kept': [('door | at ? here', '~door & at ? here')],
    'Passes floors without stopping when others wait above': [('else if (at) left', 'else if (at & ~(up & above)) left')],
    'Forgets calls made while moving': [('wait_for <= calls &', 'wait_for <= (door | at | ~|wait_for ? calls : wait_for) &')],
}
