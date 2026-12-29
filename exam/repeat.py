"""Does a second run agree? Grades every exam answer again from the start and compares with the stored grades.
Tolerance: none. The verdict, the size, the gates and the wrong clocks all have to be the same.

python -m exam.repeat
"""
from .room import Room
from .score import GRADES, key, lines
from .tasks import ROOT

FIELDS = 'verdict', 'why', 'size', 'cells', 'errors', 'visible', 'hidden', 'trace'

if __name__ == '__main__':
    stored = {g['key']: g for g in lines(GRADES)}
    answers = {(a['task'], a['code']): stored[key(a['task'], a['code'])] for a in lines(ROOT / 'data/answers-exam.jsonl')}
    with Room(3) as room:
        asked = {k: room.ask(*k) for k in answers}
        different = [(k[0], [f for f in FIELDS if asked[k].result().get(f) != g.get(f)], g['verdict'], asked[k].result().get('verdict')) for k, g in answers.items()]
    different = [d for d in different if d[1]]
    print(f'{len(answers)} different answers graded again, {len(answers) - len(different)} the same in every field, '
          f'{sum(d[2] != d[3] for d in different)} with another verdict')
    for d in different[:20]:
        print(d)
