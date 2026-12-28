TITLE, LEVEL, SPLIT = 'Hour hand', 'easy', 'exam'
IN = {'rst': 1, 'tick': 1}
OUT = {'hour': 4, 'pm': 1}


class Chip:
    hours = 0

    def out(self, tick):
        return {'hour': self.hours % 12 or 12, 'pm': self.hours // 12 % 2}

    def tick(self, tick):
        self.hours += tick


def visible():
    return [{'tick': t} for t in (0, 1, 1, 0, 1, 1)]


def hidden(rng):
    return [{'tick': 1}] * 30 + [{'tick': rng.random() < .8} for _ in range(60)]


BUGS = {
    'Counts to 0 after 12': [("4'd12 ? 4'd1", "4'd12 ? 4'd0")],
    'Afternoon starts at 1 instead of 12': [("hour == 4'd11", "hour == 4'd12")],
    'Goes straight from 11 to 1': [("hour == 4'd12 ?", "hour == 4'd11 ?")],
    'Does not wait for the tick': [('else if (tick)', 'else')],
    'Afternoon never turns back to morning': [('pm <= ~pm', "pm <= 1'b1")],
}
