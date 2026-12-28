TITLE, LEVEL, SPLIT = 'Lamp dimmer', 'easy', 'practice'
IN = {'rst': 1, 'level': 4}
OUT = {'lamp': 1, 'round': 1}


class Chip:
    n = 0

    def out(self, level):
        return {'lamp': self.n % 15 < level, 'round': self.n % 15 == 14}

    def tick(self, level):
        self.n += 1


def visible():
    return [{'level': 3}] * 17


def hidden(rng):
    steady = [{'level': l} for l in range(16) for _ in range(16)]
    return steady + [{'level': rng.randrange(16)} for _ in range(100)]


BUGS = {
    'One round takes 16 clocks': [("n == 4'd14;", "n == 4'd15;")],
    'Level 0 still flickers': [('n < level', 'n <= level')],
    'Takes the new level only at the start of a round': [('assign lamp = n < level;', 'reg [3:0] l; always @(posedge clk) if (rst | round) l <= level; assign lamp = n < l;')],
    'The round light comes at the start': [('assign round = n == 4\'d14;', "wire last = n == 4'd14; assign round = n == 4'd0;"), ('rst | round', 'rst | last')],
}
