"""Grades everything the models wrote with the hidden tests, asks the formal check for a second opinion, and adds it up.

python -m exam.score practice|exam      grades what is new, then prints and saves the totals in data/results-<split>.json
"""
import hashlib, json, random, sys
from collections import Counter, defaultdict
from itertools import permutations
from statistics import mean, median

from .grader_names import WORKS
from .room import Room
from .tasks import ROOT, all_tasks

GRADES = ROOT / 'data' / 'grades.jsonl'
TRIES = 4  # one first answer and up to three repairs


def key(task, code):
    grader = ''.join((ROOT / 'exam' / f).read_text(encoding='utf8') for f in ('grader.py', 'harness.cpp', 'prove.py'))
    t = all_tasks()[task]
    return hashlib.sha256('\0'.join((task, code, t.reference, repr(t.hidden()), grader)).encode()).hexdigest()[:16]


def lines(path):
    return [json.loads(l) for l in path.read_text(encoding='utf8').splitlines()] if path.exists() else []


def grade_all(answers):
    done = {g['key']: g for g in lines(GRADES)}
    keys = {}
    todo = {}
    for a in answers:
        k = keys.setdefault((a['task'], a['code']), None) or key(a['task'], a['code'])
        keys[a['task'], a['code']] = a['key'] = k
        if k not in done:
            todo[k] = a
    if todo:
        with Room() as room, open(GRADES, 'a', encoding='utf8', newline='\n') as f:
            asked = {k: room.ask(a['task'], a['code']) for k, a in todo.items()}
            for k, answer in asked.items():
                g = answer.result()
                if 'crash' in g:
                    raise SystemExit(g['crash'])
                if g['verdict'] in WORKS or g['verdict'] == 'wrong' and g['size']:
                    p = room.ask(todo[k]['task'], todo[k]['code'], 'prove').result()
                    if 'crash' in p:
                        raise SystemExit(p['crash'])
                    g['proof'] = p['proof']
                g.pop('seen', None)
                done[k] = {'key': k} | g
                f.write(json.dumps(done[k]) + '\n')
                f.flush()
    return done


def result_of(answer, grade):
    """The verdict, with one more: the model used up its whole answer without finishing the design."""
    return 'unfinished' if grade['verdict'] == 'no_compile' and answer['finish'] == 'length' else grade['verdict']


def interval(per_task, rounds=10000):
    """Average over tasks, with a 95% range from drawing the TASKS again (attempts at one task are not independent)."""
    rng = random.Random(1)
    tasks = list(per_task.values())
    draws = sorted(mean(rng.choices(tasks, k=len(tasks))) for _ in range(rounds))
    return [round(mean(tasks), 4), round(draws[int(rounds * .025)], 4), round(draws[int(rounds * .975)], 4)]


def summary(split, style):
    answers = [a for a in lines(ROOT / f'data/answers-{split}.jsonl') if a['round'] == 0 or a['style'] == style]
    grades = grade_all(answers)
    works = lambda a: grades[a['key']]['verdict'] in WORKS
    out = {'split': split, 'style': style, 'models': {}}
    for model in dict.fromkeys(a['model'] for a in answers):
        tries = defaultdict(list)
        for a in answers:
            if a['model'] == model:
                tries[a['task'], a['attempt']].append(a)
        for t in tries.values():
            t.sort(key=lambda a: a['round'])
        tasks = sorted({t for t, _ in tries}, key=lambda t: all_tasks()[t].number)
        of = {t: [tries[t, i] for i in sorted(i for u, i in tries if u == t)] for t in tasks}
        first = {t: mean(works(r[0]) for r in of[t]) for t in tasks}
        last = {t: mean(works(r[-1]) for r in of[t]) for t in tasks}

        def again(t):
            """Same number of tries and the same visible check, but the model is told nothing: just new first answers."""
            firsts = [r[0] for r in of[t]]
            got = []
            for order in permutations(firsts, min(TRIES, len(firsts))):
                got.append(works(next((a for a in order if a['visible'] == 'works'), order[-1])))
            return mean(got)

        retry = {t: again(t) for t in tasks}
        finals = [r[-1] for t in tasks for r in of[t]]
        firsts = [r[0] for t in tasks for r in of[t]]
        verdicts = lambda rows: dict(Counter(result_of(a, grades[a['key']]) for a in rows))
        ratio = [grades[a['key']]['size'] / SIZES[a['task']] for a in finals if works(a)]
        out['models'][model] = {
            'attempts': len(finals), 'one_shot': interval(first), 'feedback': interval(last), 'retry': interval(retry),
            'gain': interval({t: last[t] - first[t] for t in tasks}), 'gain_over_retry': interval({t: last[t] - retry[t] for t in tasks}),
            'after_round': [round(mean(works(r[min(n, len(r) - 1)]) for t in tasks for r in of[t]), 4) for n in range(TRIES)],
            'compact': round(mean(grades[a['key']]['verdict'] == 'compact' for a in finals), 4),
            'first_verdicts': verdicts(firsts), 'final_verdicts': verdicts(finals),
            'by_level': {lv: [round(mean(x[t] for t in tasks if all_tasks()[t].level == lv), 4) for x in (first, last)]
                         for lv in ('easy', 'medium', 'hard') if any(all_tasks()[t].level == lv for t in tasks)},
            'by_task': {t: [first[t], last[t]] for t in tasks},
            'passed_visible_failed_hidden': sum(a['visible'] == 'works' and not works(a) for a in finals),
            'passed_visible': sum(a['visible'] == 'works' for a in finals),
            'size_ratio': {'median': round(median(ratio), 2), 'max': round(max(ratio), 2), 'smaller_than_mine': sum(r < 1 for r in ratio), 'of': len(ratio)} if ratio else None,
            'first_cut_off': sum(a['finish'] == 'length' for a in firsts),
            'cut_off': sum(a['finish'] == 'length' for r in tries.values() for a in r),
            'tokens': sum(a['tokens'] for r in tries.values() for a in r)}
    unique = {a['key']: grades[a['key']] for a in answers}.values()
    out['second_opinion'] = {'accepted': dict(Counter(g['proof'] for g in unique if g['verdict'] in WORKS)),
                             'rejected': dict(Counter(g['proof'] for g in unique if g['verdict'] == 'wrong' and 'proof' in g))}
    return out


SIZES = {}


def load_sizes():
    path = ROOT / 'data' / 'sizes.json'
    want = {t.id: hashlib.sha256(t.reference.encode()).hexdigest()[:12] for t in all_tasks().values()}
    have = json.loads(path.read_text()) if path.exists() else {}
    if {t: have.get(t, {}).get('of') for t in want} != want:
        with Room() as room:
            asked = {t: room.ask(t, '', 'size') for t in want}
            have = {t: {'of': want[t], 'size': f.result()['size']} for t, f in asked.items()}
        path.write_text(json.dumps(have, indent=1))
    SIZES.update({t: h['size'] for t, h in have.items()})


if __name__ == '__main__':
    split = sys.argv[1]
    load_sizes()
    for style in sys.argv[2:] or ['plain']:
        s = summary(split, style)
        (ROOT / f'data/results-{split}{"" if split == "exam" else "-" + style}.json').write_text(json.dumps(s, indent=1))
        print(f'--- {split}, {style}')
        for m, r in s['models'].items():
            print(m, r['attempts'], '| one shot', r['one_shot'], '| feedback', r['feedback'], '| blind retry', r['retry'], '| gain', r['gain'], '| over retry', r['gain_over_retry'])
            print('   rounds', r['after_round'], 'first', r['first_verdicts'], 'final', r['final_verdicts'], 'size', r['size_ratio'], 'visible ok, hidden wrong', r['passed_visible_failed_hidden'], 'of', r['passed_visible'], 'cut off', r['cut_off'], 'first answers cut off', r['first_cut_off'])
        print('second opinion', s['second_opinion'])
