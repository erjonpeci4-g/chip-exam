TITLE, LEVEL, SPLIT, CLOCKED = 'Volume limiter', 'easy', 'exam', False
IN = {'x': 8, 'limit': 7}
OUT = {'y': 8, 'clipped': 1}


class Chip:
    def out(self, x, limit):
        value = x - 256 if x > 127 else x
        y = max(-limit, min(limit, value))
        return {'y': y & 255, 'clipped': y != value}


def visible():
    return [{'x': x & 255, 'limit': l} for x, l in [(5, 10), (20, 10), (-20, 10), (-5, 10), (100, 127)]]


def hidden(rng):
    edge = [{'x': (s * l + d) & 255, 'limit': l} for l in (0, 1, 2, 63, 64, 100, 126, 127) for s in (1, -1) for d in (-1, 0, 1)]
    return edge + [{'x': x, 'limit': l} for x in (127, 128, 129, 255, 0) for l in (0, 1, 126, 127)] + \
        [{'x': rng.randrange(256), 'limit': rng.randrange(128)} for _ in range(300)]


BUGS = {
    'Treats the sample as unsigned': [('wire signed [7:0] s', 'wire [7:0] s')],
    'Negative samples are not limited': [('s < low', "1'b0")],
    'Says clipped only when too high': [('over | under', 'over')],
    'Says clipped when exactly at the limit': [('clipped = over | under', 'clipped = over | under | (s == top)')],
    'Negative limit is one too low': [('low = -top', 'low = ~top')],
}
