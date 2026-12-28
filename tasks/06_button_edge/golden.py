TITLE, LEVEL, SPLIT = 'Button press', 'easy', 'practice'
IN = {'rst': 1, 'btn': 1}
OUT = {'pressed': 1, 'released': 1, 'held': 1}


class Chip:
    before = 0

    def out(self, btn):
        return {'pressed': (self.before, btn) == (0, 1), 'released': (self.before, btn) == (1, 0), 'held': self.before}

    def tick(self, btn):
        self.before = btn


def visible():
    return [{'btn': b} for b in (0, 1, 1, 0, 0, 1)]


def hidden(rng):
    return [{'btn': rng.random() < .5} for _ in range(60)]


BUGS = {
    'Pressed stays on while the button is held': [('btn & ~held', 'btn')],
    'Reports the release as a press': [('btn & ~held', 'btn ^ held')],
    'Reset does not clear the memory': [('btn & ~rst', 'btn')],
    'Pressed comes one clock late': [('assign pressed = btn & ~held;', 'reg p; always @(posedge clk) p <= btn & ~held & ~rst; assign pressed = p;')],
}
