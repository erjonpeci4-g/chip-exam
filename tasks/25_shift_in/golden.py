TITLE, LEVEL, SPLIT = 'Bits from another chip', 'hard', 'practice'
IN = {'rst': 1, 'sclk': 1, 'cs_n': 1, 'mosi': 1}
OUT = {'data': 8, 'ready': 1, 'bits': 3}


class Chip:
    def __init__(self):
        self.old, self.got, self.data, self.ready = 0, '', 0, 0

    def out(self, sclk, cs_n, mosi):
        return {'data': self.data, 'ready': self.ready, 'bits': len(self.got)}

    def tick(self, sclk, cs_n, mosi):
        rising, self.old, self.ready = sclk > self.old, sclk, 0
        if cs_n:
            self.got = ''
        elif rising:
            self.got += str(mosi)
            if len(self.got) == 8:
                self.data, self.ready, self.got = int(self.got, 2), 1, ''


def send(byte, n=8, rng=None):
    rows = []
    for i in range(7, 7 - n, -1):
        b = byte >> i & 1
        rows += [{'sclk': 0, 'mosi': b}] * (rng.randint(1, 3) if rng else 1) + [{'sclk': 1, 'mosi': b}] * (rng.randint(1, 3) if rng else 1)
    return rows


def visible():
    return [{'cs_n': 1}] + send(0b01010011) + [{'cs_n': 1}] * 2


def hidden(rng):
    off = [{'cs_n': 1, 'sclk': 1, 'mosi': 1}, {'cs_n': 1}]
    rows = send(0xA6) + send(0x35) + off + send(0xFF, 5) + off + send(0x81, 8, rng) + send(0, 3) + [{'cs_n': 1, 'sclk': 1}, {'sclk': 1, 'mosi': 1}] + send(0x7E, 8, rng)
    for _ in range(10):
        rows += send(rng.randrange(256), rng.choice((8, 8, 8, 3, 7)), rng) + off * rng.randrange(2)
    return rows + [{'sclk': rng.random() < .5, 'cs_n': rng.random() < .03, 'mosi': rng.random() < .5} for _ in range(200)]


BUGS = {
    'Lowest bit first': [('data <= {s, mosi}', 'data <= {mosi, s[0], s[1], s[2], s[3], s[4], s[5], s[6]}')],
    'Reads a bit at every clock while sclk is 1': [('sclk & ~old & ~cs_n', 'sclk & ~cs_n')],
    'An unfinished byte is kept': [('if (rst | cs_n) bits', 'if (rst) bits')],
    'Reads on the falling edge': [('sclk & ~old', '~sclk & old')],
    'Forgets sclk while the chip is not selected': [('old <= sclk & ~rst', 'old <= sclk & ~rst & ~cs_n')],
}
