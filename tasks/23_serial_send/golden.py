TITLE, LEVEL, SPLIT = 'Serial port, sending', 'hard', 'exam'
IN = {'rst': 1, 'send': 1, 'data': 8}
OUT = {'line': 1, 'busy': 1}


class Chip:
    def __init__(self):
        self.wave = []

    def out(self, send, data):
        return {'line': self.wave[0] if self.wave else 1, 'busy': len(self.wave) > 0}

    def tick(self, send, data):
        if self.wave:
            self.wave.pop(0)
        elif send:
            bits = [0] + [data >> i & 1 for i in range(8)] + [bin(data).count('1') % 2, 1]
            self.wave = [b for b in bits for _ in range(4)]


def visible():
    return [{'send': 1, 'data': 0b01010011}] + [{}] * 47


def hidden(rng):
    rows = []
    for d in [0, 255, 1, 128, 0x53] + [rng.randrange(256) for _ in range(6)]:
        rows += [{'data': rng.randrange(256)}] * rng.randrange(4) + [{'send': 1, 'data': d}]
        rows += [{'send': rng.random() < .3, 'data': rng.randrange(256)} for _ in range(44)]
    return rows + [{'send': 1, 'data': rng.randrange(256)} for _ in range(100)] + [{}] * 50


BUGS = {
    'Sends the highest bit first': [('{^data, data, 1\'b0}', '{^data, data[0], data[1], data[2], data[3], data[4], data[5], data[6], data[7], 1\'b0}')],
    'The parity bit is the wrong way round': [('{^data,', '{~^data,')],
    'The stop bit is one clock short': [("n == 6'd43", "n == 6'd42")],
    'A new byte can interrupt the one being sent': [('else if (~busy) begin', 'else if (~busy | send) begin'), ('busy <= send;', "busy <= busy | send;")],
    'Each bit lasts five clocks at the start': [('&n[1:0]', "n[1:0] == 2'd0 & |n")],
}
