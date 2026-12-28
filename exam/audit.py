"""Tests the grader itself, and writes what it found to data/audit.jsonl (one line per planted design).

python -m exam.audit [task ...]     grades everything planted in these tasks, or in all of them
python -m exam.audit --report       the totals

Every reference must be graded "compact", every cheat must get the verdict it deserves, and every planted bug must
fail. A design with a planted bug that still passes gets a second look from the formal check: if it is proven equal
to the reference it was never a bug, otherwise the hidden tests missed one.
"""
import hashlib, json, sys
from collections import Counter

from .grader_names import WORKS
from .planted import cheats, mutants
from .room import Room
from .tasks import ROOT, all_tasks

FILE = ROOT / 'data' / 'audit.jsonl'


def planted(task):
    yield 'reference', 'my own solution', task.reference, ('compact',)
    for name, code, right in cheats(task):
        yield 'cheat', name, code, right
    for name, code in task.broken():
        yield 'bug', name, code, None
    for name, code in mutants(task):
        yield 'mutant', name, code, None


GRADER = ''.join((ROOT / 'exam' / f).read_text(encoding='utf8') for f in ('grader.py', 'harness.cpp', 'prove.py'))


def key(task, code):
    """Changes when the design, the tests, the reference or the grader changes, so old results are never reused by mistake."""
    parts = task.id, code, task.reference, repr(task.visible()), repr(task.hidden()), GRADER
    return hashlib.sha256('\0'.join(parts).encode()).hexdigest()[:16]


def read():
    rows = [json.loads(l) for l in FILE.read_text(encoding='utf8').splitlines()] if FILE.exists() else []
    return {r['key']: r for r in rows}


def run(names):
    done, jobs = read(), []
    with Room(3) as room, open(FILE, 'a', encoding='utf8', newline='\n') as f:
        for name in names:
            task = all_tasks()[name]
            for kind, what, code, right in planted(task):
                k = key(task, code)
                if k not in done:
                    jobs.append((task, k, kind, what, code, right, room.ask(task.id, code)))
        for task, k, kind, what, code, right, answer in jobs:
            g = answer.result()
            if 'crash' in g:
                raise SystemExit(f'{task.id} / {what}\n{g["crash"]}')
            row = {'key': k, 'task': task.id, 'kind': kind, 'what': what, 'verdict': g['verdict'], 'why': g['why'], 'size': g['size'],
                   'seen_by_visible': g['verdict'] not in WORKS and g.get('visible', {}).get('wrong') != 0}
            if right:
                row['right'] = g['verdict'] in right
            elif g['verdict'] in WORKS:
                row['proof'] = room.ask(task.id, code, 'prove').result().get('proof')
                row['right'] = row['proof'] == 'same'
            else:
                row['right'] = True
            f.write(json.dumps(row) + '\n')
            f.flush()
            if not row['right']:
                print('MISSED', task.id, kind, '|', what, '|', g['verdict'], g['why'], g.get('errors'), row.get('proof'), flush=True)


def current():
    """Only the results that belong to the tasks as they are now."""
    done = read()
    return [done[k] | {'code': code} for t in all_tasks().values() for _, _, code, _ in planted(t) if (k := key(t, code)) in done]


def report():
    rows = current()
    for kind in ('reference', 'cheat', 'bug', 'mutant'):
        of = [r for r in rows if r['kind'] == kind]
        same = sum(r.get('proof') == 'same' for r in of)
        real = len(of) - same
        print(f'{kind}: {len(of)}, proven equal to the reference: {same}, graded right: {sum(r["right"] for r in of) - same} of {real},'
              f' caught by the visible test alone: {sum(r["seen_by_visible"] for r in of)}', Counter(r['verdict'] for r in of))


if __name__ == '__main__':
    if '--report' in sys.argv:
        report()
    else:
        run(sys.argv[1:] or list(all_tasks()))
        report()
