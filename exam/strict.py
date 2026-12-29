"""Did the compiler fail designs that were right? Every answer that did not compile goes around Verilator:
Yosys turns it into gates if it can, and the formal check compares those with the reference for every possible input.
Words that are only reserved in the newer SystemVerilog (a signal called `byte`) are renamed first.

python -m exam.strict       prints the counts and saves data/strict.json
"""
import json, re
from collections import Counter

from .room import Room
from .score import GRADES, key, lines, result_of
from .tasks import ROOT, without_comments

NEW_WORDS = '''accept_on alias always_comb always_ff always_latch assert assume before bind bins binsof bit break byte chandle checker class clocking const
constraint context continue cover covergroup coverpoint cross dist do endchecker endclass endclocking endgroup endinterface endpackage endprogram endproperty
endsequence enum eventually expect export extends extern final first_match foreach forkjoin global iff ignore_bins illegal_bins implements implies import inside
int interconnect interface intersect join_any join_none let local logic longint matches modport nettype new nexttime null package packed priority program property
protected pure rand randc randcase randomize randsequence ref reject_on restrict return s_always s_eventually s_nexttime s_until s_until_with sequence shortint
shortreal soft solve static string strong struct super sync_accept_on sync_reject_on tagged this throughout timeprecision timeunit type typedef union unique unique0
until until_with untyped uwire var virtual void wait_order weak wildcard with within'''.split()


def renamed(code):
    """Only words used as the name of a declared signal are changed, never real SystemVerilog."""
    names = {w for w in NEW_WORDS if re.search(rf'\b(?:reg|wire|integer)\b[^;()]*\b{w}\b\s*(?:[;,=\[]|$)', without_comments(code), re.M)}
    return re.sub(rf'\b({"|".join(names)})\b', r'\1_name', code) if names else code


if __name__ == '__main__':
    grades = {g['key']: g for g in lines(GRADES)}
    rows = lines(ROOT / 'data/answers-exam.jsonl')
    failed = [a for a in rows if result_of(a, grades[key(a['task'], a['code'])]) == 'no_compile']
    with Room() as room:
        asked = {}
        for a in failed:
            k = a['task'], a['code']
            if k not in asked:
                new = renamed(a['code'])
                asked[k] = new != a['code'], room.ask(a['task'], new, 'prove'), room.ask(a['task'], new) if new != a['code'] else None
        out = []
        for a in failed:
            changed, proof, grade = asked[a['task'], a['code']]
            p = proof.result()
            out.append({'model': a['model'], 'task': a['task'], 'attempt': a['attempt'], 'round': a['round'], 'renamed': changed,
                        'proof': p.get('proof', 'not comparable'), 'how': p.get('how') or p.get('crash', '')[-120:], 'verdict_renamed': grade.result().get('verdict') if grade else None,
                        'message': grades[key(a['task'], a['code'])]['errors'][0]})
    (ROOT / 'data/strict.json').write_text(json.dumps(out, indent=0))
    print(len(out), 'answers did not compile;', sum(o['renamed'] for o in out), 'used a newer word as a name')
    print(Counter(o['proof'] + (': ' + o['how'] if o['proof'] == 'unknown' else '') for o in out).most_common(8))
    print('after renaming', Counter(o['verdict_renamed'] for o in out if o['renamed']))
    for o in out:
        if o['proof'] == 'same' or o['verdict_renamed'] in ('compact', 'too_big'):
            print(o)
