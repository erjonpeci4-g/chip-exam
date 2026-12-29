"""Asks a second, independent judge: is this design equal to the reference for EVERY possible input?

Tests can only try some inputs. Here both designs, already turned into gates, are put side by side in one circuit
that raises an alarm when they differ, and ABC tries to prove that the alarm can never go off (PDR), or finds inputs
that set it off (BMC). Returns 'same', 'different' or 'unknown' (not settled in the time given).
"""
import shutil, tempfile
from functools import lru_cache
from pathlib import Path

from .grader import SYNTH, GATES, run, wrapper
from .tasks import all_tasks

SCRIPT = '''read_verilog -sv one.v two.v miter.v
hierarchy -top miter
proc
flatten
opt -full -nodffe -nosdff
async2sync
dffunmap
setundef -undriven -zero
setundef -zero
techmap
opt -full -nodffe -nosdff
aigmap
opt_clean
write_aiger -zinit miter.aig
'''


def gates_of(task, code, name, work):
    folder = work / name
    folder.mkdir()
    (folder / 'answer.v').write_text(code)
    (folder / 'synth.ys').write_text(SYNTH.format(top=task.id, gates=GATES))
    text, status = run(['yosys', '-q', '-s', 'synth.ys'], folder, 60)
    if status != 0:
        return None
    return (folder / 'gate.v').read_text().replace('gate__' + task.id, f'{name}__{task.id}')


def miter(task):
    """The alarm: outputs differ while rst is low. The first clock is always a reset; after it rst is free."""
    w = sum(task.inputs.values())
    def dut(name):
        ports, at = (['.clk(clk)'] if task.clocked else []), 0
        for n, k in task.inputs.items():
            ports.append(f'.{n}(' + ('reset' if n == 'rst' else f'x[{at + k - 1}:{at}]') + ')')
            at += k
        at = 0
        for n, k in task.outputs.items():
            ports.append(f'.{n}({name}_out[{at + k - 1}:{at}])')
            at += k
        return f'  wire [{at - 1}:0] {name}_out;\n  {name}__{task.id} {name}_dut ({", ".join(ports)});\n'
    start = '  reg begun = 0;\n  always @(posedge clk) begun <= 1;\n' if task.clocked else ''
    reset = '  wire reset = x[0] | ~begun;\n' if task.clocked else '  wire reset = 0;\n'
    return (f'module miter (input clk, input [{w - 1}:0] x, output alarm);\n' + start + reset + dut('one') + dut('two')
            + '  assign alarm = (one_out != two_out) & ~reset;\nendmodule\n')


def compare(task_id, code, seconds=40):
    task = all_tasks()[task_id]
    work = Path(tempfile.mkdtemp(prefix='prove-'))
    try:
        one, two = gates_of(task, task.reference, 'one', work), gates_of(task, code, 'two', work)
        if two is None:
            return {'proof': 'unknown', 'how': 'cannot be turned into gates'}
        if 'conflicting' in (work / 'two' / 'check.txt').read_text():
            # Yosys settles such a fight by tying the wire to 0. If it is an input, that ties the reference's input too, and all looks equal.
            return {'proof': 'unknown', 'how': 'one wire is driven from two places'}
        for name, text in (('one.v', one), ('two.v', two), ('miter.v', miter(task)), ('m.ys', SCRIPT)):
            (work / name).write_text(text)
        text, status = run(['yosys', '-q', '-s', 'm.ys'], work, 60)
        if status != 0:
            raise RuntimeError('formal check: ' + text.strip()[-300:])  # a fault of the check, not an open question
        if task.clocked:
            steps = [('bmc3 -F 60 -T 10', 12), (f'scorr; dc2; pdr -T {seconds}', seconds + 15),
                     ('scorr; dc2; orpos; sat -C 2000000', 20), ('bmc3 -F 400 -T 20', 30)]
        else:
            steps = [('sat -C 2000000', 60)]
        for command, limit in steps:
            text, _ = run(['yosys-abc', '-c', f'read_aiger miter.aig; strash; {command}; print_status'], work, limit + 5)
            if 'Property proved' in text or 'UNSATISFIABLE' in text or 'Networks are equivalent' in text:
                return {'proof': 'same', 'how': command}
            if 'was asserted in frame' in text or 'SATISFIABLE' in text:
                return {'proof': 'different', 'how': command}
        return {'proof': 'unknown', 'how': text.strip()[-200:]}
    finally:
        shutil.rmtree(work, ignore_errors=True)
