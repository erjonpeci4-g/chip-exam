TITLE, LEVEL, SPLIT = 'Pedestrian crossing', 'medium', 'practice'
IN = {'rst': 1, 'button': 1}
OUT = {'car': 2, 'walk': 1, 'wait_light': 1}


class Chip:
    phase, age, asked = 'green', 1, False

    def out(self, button):
        return {'car': ['green', 'yellow', 'red'].index(self.phase), 'walk': self.phase == 'red', 'wait_light': self.asked}

    def tick(self, button):
        self.asked = self.asked or bool(button)
        over = {'green': self.age >= 8 and self.asked, 'yellow': self.age == 2, 'red': self.age == 5}[self.phase]
        self.age += 1
        if over:
            self.phase, self.age = {'green': 'yellow', 'yellow': 'red', 'red': 'green'}[self.phase], 1
            if self.phase == 'red':
                self.asked = False


def visible():
    return [{'button': i == 2} for i in range(20)]


def hidden(rng):
    rows = []
    for gap in (0, 0, 3, 7, 8, 9, 12, 14, 15, 16, 20, 25):
        rows += [{}] * gap + [{'button': 1}]
    for p in (.05, .3, .9):
        rows += [{'button': rng.random() < p} for _ in range(120)]
    return rows


BUGS = {
    'Green can end after 7 clocks': [("n == 3'd7 & want", "n >= 3'd6 & want")],
    'A press during red is forgotten': [('want & ~(car[0] & next)', 'want & ~car[1] & ~(car[0] & next)')],
    'Changes even when nobody asked': [("(n == 3'd7 & want)", "(n == 3'd7)")],
    'Yellow lasts three clocks': [("n == 3'd1", "n == 3'd2")],
    'The request is cleared too early, when yellow begins': [('~(car[0] & next)', '~(~|car & next)')],
}
