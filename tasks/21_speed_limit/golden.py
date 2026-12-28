TITLE, LEVEL, SPLIT = 'Message speed limit', 'medium', 'practice'
IN = {'rst': 1, 'ask': 1}
OUT = {'allow': 1, 'tokens': 4}


class Chip:
    tokens, clocks = 8, 0

    def out(self, ask):
        return {'allow': ask and self.tokens > 0, 'tokens': self.tokens}

    def tick(self, ask):
        self.clocks += 1
        self.tokens = min(8, self.tokens - (1 if ask and self.tokens else 0) + (self.clocks % 4 == 0))


def visible():
    return [{'ask': a} for a in (0, 1, 1, 0, 0, 0, 1, 1, 1, 0)]


def hidden(rng):
    rows = [{'ask': 1}] * 30 + [{'ask': 0}] * 40 + [{'ask': i % 4 == 3} for i in range(12)]
    for p in (.1, .3, .7):
        rows += [{'ask': rng.random() < p} for _ in range(80)]
    return rows


BUGS = {
    'Allows messages without a token': [('ask & |tokens', 'ask')],
    'Holds up to 9 tokens': [('~tokens[3])', '~(tokens[3] & tokens[0]))')],
    'Loses a token when one is added and used at once': [('allow & ~add', 'allow')],
    'Adds a token every 3 clocks': [("timer <= timer + 2'd1", "timer <= add ? 2'd1 : timer + 2'd1")],
    'Starts empty': [("tokens <= 4'd8", "tokens <= 4'd0")],
}
