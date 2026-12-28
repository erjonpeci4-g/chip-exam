TITLE, LEVEL, SPLIT, CLOCKED = 'Zeros in front', 'easy', 'practice', False
IN = {'x': 8}
OUT = {'count': 4, 'none': 1}


class Chip:
    def out(self, x):
        return {'count': 8 - x.bit_length(), 'none': x == 0}


def visible():
    return [{'x': x} for x in (0b00010110, 0b10000000, 0b01010101, 0b00000011)]


def hidden(rng):
    return [{'x': x} for x in range(256)]


BUGS = {
    'Zero gives 7 instead of 8': [("4'd8", "4'd7")],
    'Counts from the wrong half': [('hi ? x[7:4] : x[3:0]', 'hi ? x[3:0] : x[7:4]')],
    'The none light is stuck off': [('assign none = ~|x;', "assign none = 1'b0;")],
    'Odd counts come out one too low': [("~n[3] & (n[2] | ~n[1])", "1'b0")],
}
