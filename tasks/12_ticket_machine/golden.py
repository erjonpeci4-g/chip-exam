TITLE, LEVEL, SPLIT = 'Ticket machine', 'medium', 'exam'
IN = {'rst': 1, 'coin': 2, 'cancel': 1}
OUT = {'ticket': 1, 'change': 6, 'credit': 6}


class Chip:
    credit = ticket = change = 0

    def out(self, coin, cancel):
        return {'ticket': self.ticket, 'change': self.change, 'credit': self.credit}

    def tick(self, coin, cancel):
        total = self.credit + (0, 5, 10, 20)[coin]
        self.ticket = self.change = self.credit = 0
        if cancel:
            self.change = total
        elif total >= 30:
            self.ticket, self.change = 1, total - 30
        else:
            self.credit = total


def visible():
    return [{'coin': c, 'cancel': x} for c, x in [(2, 0), (0, 0), (3, 0), (0, 0), (1, 0), (0, 1), (0, 0)]]


def hidden(rng):
    rows = [{'coin': c} for c in (1, 1, 1, 1, 1, 3, 3, 3, 1, 3, 3, 2, 2, 1, 2, 0)] + [{'coin': 2}, {'coin': 3, 'cancel': 1}, {'coin': 3}, {'coin': 1}, {'coin': 3, 'cancel': 1}, {}]
    return rows + [{'coin': rng.randrange(4), 'cancel': rng.random() < .12} for _ in range(250)]


BUGS = {
    'Needs more than 30 for a ticket': [("total >= 4'd6", "total > 4'd6")],
    'Keeps the change': [("enough ? total - 4'd6 : 4'd0", "4'd0")],
    'Swallows a coin put in while cancelling': [('cancel ? total :', "cancel ? {1'b0, have} :")],
    'Cancel still gives a ticket when there is enough': [('~rst & ~cancel & enough', '~rst & enough')],
    'A coin of 20 counts as 15': [("coin == 2'd3 ? 3'd4", "coin == 2'd3 ? 3'd3")],
}
