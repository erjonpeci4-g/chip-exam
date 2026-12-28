TITLE, LEVEL, SPLIT = 'Message checksum', 'medium', 'exam'
IN = {'rst': 1, 'start': 1, 'valid': 1, 'data': 8}
OUT = {'crc': 8, 'ok': 1}


def crc8(message):
    """Long division on one big number, a different way from the shift register in the reference."""
    rest = 255
    for byte in message:
        rest = (rest ^ byte) << 8
        for bit in range(15, 7, -1):
            if rest >> bit & 1:
                rest ^= 0x107 << (bit - 8)
    return rest


class Chip:
    def __init__(self):
        self.message = []

    def out(self, start, valid, data):
        c = crc8(self.message)
        return {'crc': c, 'ok': c == 0}

    def tick(self, start, valid, data):
        if start:
            self.message = []
        if valid:
            self.message.append(data)


def visible():
    return [{'valid': 1, 'data': 0x31}, {'valid': 1, 'data': 0x32}, {'data': 0x55}, {'start': 1, 'valid': 1, 'data': 0}, {'start': 1}, {}]


def hidden(rng):
    rows = []
    for _ in range(12):
        message = [rng.randrange(256) for _ in range(rng.randint(1, 6))]
        for i, b in enumerate(message + [crc8(message)]):
            rows += [{'data': rng.randrange(256)}] * rng.randrange(2) + [{'start': i == 0, 'valid': 1, 'data': b}]
        rows += [{}]
    return rows + [{'start': rng.random() < .1, 'valid': rng.random() < .8, 'data': rng.randrange(256)} for _ in range(100)]


BUGS = {
    'Starts at 0 instead of 255': [("start ? 8'hFF", "start ? 8'h00")],
    'Uses the wrong polynomial': [("8'h07 :", "8'h31 :")],
    'Only seven steps per byte': [('i < 8', 'i < 7')],
    'The first byte of a new message is lost': [('if (valid) begin', 'if (valid & ~start) begin')],
    'Takes in bytes that are not valid': [('if (valid) begin', 'if (1) begin')],
}
