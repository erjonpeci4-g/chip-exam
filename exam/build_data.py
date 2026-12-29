"""Puts everything the page needs into app/data.json: tasks, answers, grades and totals. All real results.

python -m exam.build_data
"""
import json

from . import audit
from .grader_names import WORKS
from .score import SIZES, grade_all, lines, load_sizes, result_of
from .tasks import ROOT, all_tasks, header

NAMES = {'qwen2.5-coder-1.5b': 'Qwen Coder 1.5B', 'qwen2.5-coder-3b': 'Qwen Coder 3B', 'qwen2.5-coder-7b': 'Qwen Coder 7B', 'qwen3.5-4b': 'Qwen 3.5 4B',
         'qwen3.5-4b-thinking': 'Qwen 3.5 4B, thinking first'}


def main():
    load_sizes()
    tasks = {t.id: {'number': t.number, 'title': t.title, 'level': t.level, 'split': t.split, 'spec': t.spec, 'header': header(t), 'clocked': t.clocked,
                    'inputs': t.inputs, 'outputs': t.outputs, 'reference': t.reference, 'size': SIZES[t.id],
                    'example': next(iter(t.broken()))[1], 'cycles': len(t.hidden())} for t in all_tasks().values()}
    answers = [a for a in lines(ROOT / 'data/answers-exam.jsonl')]
    grades = grade_all(answers)
    sat = {}
    for a in sorted(answers, key=lambda a: a['round']):
        g = grades[a['key']]
        sat.setdefault(a['model'], {}).setdefault(a['task'], {}).setdefault(a['attempt'], []).append({
            'code': a['code'], 'verdict': (r := result_of(a, g)), 'why': 'The answer ran out of space before the design was finished' if r == 'unfinished' else g['why'], 'size': g['size'], 'errors': g.get('errors'), 'trace': g.get('trace'),
            'hidden': g.get('hidden'), 'visible': g.get('visible'), 'told': a['told'], 'proof': g.get('proof')})
    rows = audit.current()
    of = lambda kind: [r for r in rows if r['kind'] == kind and r.get('proof') != 'same']
    tests = {k: {'planted': len(of(k)), 'right': sum(r['right'] for r in of(k)), 'visible': sum(r['seen_by_visible'] for r in of(k)),
                 'same': sum(r.get('proof') == 'same' for r in rows if r['kind'] == k)} for k in ('reference', 'cheat', 'bug', 'mutant')}
    results = json.loads((ROOT / 'data/results-exam.json').read_text())
    data = {'tasks': tasks, 'names': {m: NAMES[m] for m in NAMES if m in sat}, 'works': WORKS, 'answers': {m: {t: [s[i] for i in sorted(s)] for t, s in ts.items()} for m, ts in sat.items()},
            'results': results, 'audit': tests}
    out = ROOT / 'app/data.json'
    out.write_text(json.dumps(data, separators=(',', ':')), encoding='utf8')
    print(out, f'{out.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
