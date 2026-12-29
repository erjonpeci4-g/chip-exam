"""Grades one Verilog answer. Runs inside the container; every answer is treated as hostile.

Verdicts, worst to best:
  forbidden     uses something that could read files, run programs or end the test early
  no_compile    Verilator rejects it, or the module does not have the asked-for name and ports
  wrong         compiles, but an output is wrong (or it never finishes)
  not_buildable right in simulation, but it cannot become a chip: Yosys rejects it, it needs a latch or a
                loop of gates, or the finished gates behave differently from the simulation
  too_big       works, but needs more than 1.5 times the transistors of the reference
  compact       works and is about as small as the reference, or smaller
"""
import json, os, re, resource, secrets, shutil, signal, subprocess, tempfile, threading
from functools import lru_cache
from pathlib import Path

from .tasks import all_tasks, without_comments

HERE = Path(__file__).resolve().parent
TOO_BIG = 1.5
from .grader_names import WORKS
SEEDS = (1, 2)

# $-functions that only calculate or print. Everything else ($fopen, $system, $readmemh, $finish, $value$plusargs ...) is refused.
HARMLESS = set('clog2 signed unsigned bits countones onehot onehot0 display write strobe monitor time stime realtime '
               'random urandom size high low left right rtoi itor'.split())
FORBIDDEN = [(r'`\s*include\b', '`include'), (r'\bimport\b', 'import'), (r'\bexport\b', 'export'), (r'\bbind\b', 'bind'),
             (r'\bexam_top\b|\bgate__', 'a name reserved for the exam'), (r'\bverilator\b', 'instructions to the simulator'),
             (r'\$root\b|\$unit\b', 'reaching outside its own module')]

# Transistors per gate in ordinary CMOS, textbook values.
TRANSISTORS = {'$_NOT_': 2, '$_BUF_': 4, '$_NAND_': 4, '$_NOR_': 4, '$_AND_': 6, '$_OR_': 6, '$_AOI3_': 6, '$_OAI3_': 6, '$_AOI4_': 8,
               '$_OAI4_': 8, '$_XOR_': 12, '$_XNOR_': 12, '$_MUX_': 12, '$_DFF_P_': 24, '$_DFF_PP0_': 28, '$_DFF_PP1_': 28}
GATES = 'NAND,NOR,AOI3,OAI3,AOI4,OAI4,XOR,XNOR'

SYNTH = '''read_verilog -sv answer.v
hierarchy -check -top {top}
proc
setattr -unset init w:*
synth -top {top} -flatten -noabc
setattr -unset init w:*
tee -o check.txt check
tee -o latch.txt select -count t:$_DLATCH* t:$_SR* t:$_DLATCHSR* t:$_TBUF_
dfflegalize -cell $_DFF_P_ x -cell $_DFF_PP0_ x -cell $_DFF_PP1_ x
abc -g {gates}
opt_clean -purge
tee -o stat.json stat -json
rename {top} gate__{top}
write_verilog -noattr gate.v
'''


def _limits():
    os.setsid()
    resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
    resource.setrlimit(resource.RLIMIT_FSIZE, (200 << 20, 200 << 20))


def run(cmd, cwd, seconds):
    """Exit code (None when it ran out of time) and everything it printed."""
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, preexec_fn=_limits, errors='replace')
    try:
        return p.communicate(timeout=seconds)[0], p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        return p.communicate()[0], None


FLAGS = ['-O0', '-pthread', '-std=gnu++17', '-faligned-new', '-fcf-protection=none', '-w', '-I/usr/share/verilator/include', '-I/usr/share/verilator/include/vltstd', '-DVM_COVERAGE=0',
         '-DVM_SC=0', '-DVM_TIMING=0', '-DVM_TRACE=0', '-DVM_TRACE_FST=0', '-DVM_TRACE_VCD=0', '-DVL_INCLUDE_OPT=include']
kit_lock = threading.Lock()


@lru_cache(None)
def _kit():
    """The part of a simulator that is the same for every design, compiled once. Makes each grade about three times faster."""
    kit = Path(tempfile.mkdtemp(prefix='kit-'))
    (kit / 'common.h').write_text('#include "verilated.h"\n#include <cstdio>\n#include <cstdlib>\n#include <memory>\n')
    subprocess.run(['g++', *FLAGS, '-x', 'c++-header', 'common.h', '-o', 'common.h.gch'], cwd=kit, check=True)
    for name in ('verilated', 'verilated_threads'):
        subprocess.run(['g++', *FLAGS, '-c', f'/usr/share/verilator/include/{name}.cpp', '-o', f'{name}.o'], cwd=kit, check=True)
    return kit


def build(lint, sources, work):
    """Verilog to C++ to a program called sim. Returns (messages, status)."""
    with kit_lock:
        kit = _kit()
    text, status = run(lint + ['--cc', '--exe', '--Mdir', 'obj', '-o', 'sim', *sources, 'harness.cpp'], work, 60)
    if status == 0:
        parts = sorted(p.name for p in (work / 'obj').glob('Vexam_top*.cpp'))
        (work / 'obj/all.cpp').write_text(''.join(f'#include "{p}"\n' for p in parts) + '#include "../harness.cpp"\n')
        text, status = run(['g++', *FLAGS, '-include', str(kit / 'common.h'), '-I.', 'all.cpp', str(kit / 'verilated.o'), str(kit / 'verilated_threads.o'),
                            '-latomic', '-o', 'sim'], work / 'obj', 120)
    return text, status


def forbidden(code):
    code = without_comments(code)
    for pattern, name in FORBIDDEN:
        if re.search(pattern, code):
            return name
    for name in re.findall(r'\$([a-zA-Z_]\w*)', code):
        if name not in HARMLESS:
            return '$' + name
    if re.search(r'/[/*]\s*verilator', code):
        return 'instructions to the simulator'


def wrapper(task, gates):
    """Connects the answer by port name, never by position, so the order of its ports does not matter."""
    def ports(names, bus, at=0):
        out = []
        for n, w in names.items():
            out.append(f'.{n}({bus}[{at + w - 1}:{at}])' if w > 1 else f'.{n}({bus}[{at}])')
            at += w
        return out
    clk = ['.clk(clk)'] if task.clocked else []
    line = lambda module, bus: f'  {module} {bus}_dut ({", ".join(clk + ports(task.inputs, "in_bus") + ports(task.outputs, bus))});\n'
    width = sum(task.outputs.values())
    body = line(task.id, 'out_bus') + (line('gate__' + task.id, 'gate_bus') if gates else "  assign gate_bus = 0;\n")
    if width < 32:
        body += f'  assign out_bus[31:{width}] = 0;\n' + (f'  assign gate_bus[31:{width}] = 0;\n' if gates else '')
    return ('module exam_top (input clk, input [31:0] in_bus, output [31:0] out_bus, output [31:0] gate_bus);\n' + body + 'endmodule\n')


def pack(values, widths):
    word = at = 0
    for n, w in widths.items():
        word |= values[n] << at
        at += w
    return word


def unpack(word, widths):
    out = {}
    for n, w in widths.items():
        out[n] = word & ((1 << w) - 1)
        word >>= w
    return out


@lru_cache(None)
def vectors(task_id, which):
    task = all_tasks()[task_id]
    rows = getattr(task, which)()
    return rows, ''.join(f'{pack(i, task.inputs):x} {pack(o, task.outputs) if o else 0:x} {int(bool(o))}\n' for i, o in rows)


def compile_errors(text, limit=4):
    """The first few errors from Verilator, without paths and advice."""
    lines = [l for l in text.splitlines()]
    out = []
    for i, l in enumerate(lines):
        m = re.match(r'%Error(?:-(\w+))?: (?:(\S+?):(\d+):\d+: )?(.*)', l)
        if m and not l.startswith('%Error: Exiting'):
            where = f'line {m[3]}: ' if m[3] and 'answer' in m[2] else ''
            code = ''
            if where and i + 1 < len(lines) and '|' in lines[i + 1]:
                code = '   >>  ' + lines[i + 1].split('|', 1)[1].strip()
            out.append(where + m[4].strip() + code)
    return out[:limit]


def synthesise(task, work):
    """Turns the answer into gates. Returns (reason it cannot, transistor count, cells)."""
    (work / 'synth.ys').write_text(SYNTH.format(top=task.id, gates=GATES))
    text, code = run(['yosys', '-q', '-s', 'synth.ys'], work, 60)
    if code is None:
        return 'Turning it into gates did not finish within a minute', None, None
    if code:
        errors = [l for l in text.splitlines() if 'ERROR' in l]
        return re.sub(r'^.*?ERROR:\s*', '', errors[0]) if errors else 'Yosys stopped without a message', None, None
    check = (work / 'check.txt').read_text()
    if 'logic loop' in check:
        return 'Gates feed back into themselves (a loop without a register)', None, None
    if 'multiple conflicting drivers' in check:
        return 'One wire is driven from two places', None, None
    if int(re.search(r'\d+', (work / 'latch.txt').read_text())[0]):
        return 'It needs a latch: some signal has to keep its value without a clock', None, None
    modules = json.loads((work / 'stat.json').read_text())['modules']
    if not modules:  # Yosys leaves out a module with nothing inside, or one marked as a black box, and calls that a success
        return 'There is no circuit in it: the module is empty, or marked as a black box', None, None
    cells = next(iter(modules.values()))['num_cells_by_type']
    odd = set(cells) - set(TRANSISTORS)
    if odd:
        return f'It uses parts this chip does not have: {", ".join(sorted(odd))}', None, None
    return None, sum(TRANSISTORS[c] * n for c, n in cells.items()), cells


def simulate(task, work, which, gates):
    """Compares every cycle. Returns {'rtl': ..., 'gate': ...}, each with the wrong cycles and what came out."""
    rows, text = vectors(task.id, which)
    (work / 'vectors.txt').write_text(text)
    found = {}
    for seed in SEEDS:
        secret = secrets.token_hex(16)
        result = work / f'result{seed}.txt'
        _, code = run(['./obj/sim', 'vectors.txt', result.name, secret, str(seed)], work, 10)
        got = result.read_text().split('\n') if result.exists() else []
        if code != 0 or len(got) < 2 or got[-2] != secret or len(got) != len(rows) + 2:
            return {'rtl': {'wrong': [0], 'seen': [], 'stuck': True}}
        words = [[int(v, 16) for v in l.split()] for l in got[:-2]]
        for at, side in enumerate(('rtl', 'gate') if gates else ('rtl',)):
            seen = [unpack(w[at], task.outputs) for w in words]
            wrong = [i for i, (_, want) in enumerate(rows) if want is not None and (seen[i] != want or words[i][2 + at])]
            if side not in found or (wrong and not found[side]['wrong']):
                found[side] = {'wrong': wrong, 'seen': seen}
    return found


def trace(task_id, which, side):
    """A short stretch of the test to look at: around the first wrong clock, or the start when all is right."""
    rows = vectors(task_id, which)[0]
    first = side['wrong'][0] if side['wrong'] else 11
    a, b = max(0, first - 11), min(len(rows), max(first + 5, 16))
    return {'test': which, 'from': a, 'rows': [[rows[i][0], rows[i][1], side['seen'][i]] for i in range(a, b)]}


def grade(task_id, code, mode='full', keep=None):
    """mode 'visible' runs only the example cycles the model was shown: the hidden tests are not even loaded.
    mode 'full' decides the verdict with the hidden tests."""
    task = all_tasks()[task_id]
    out = {'task': task_id, 'verdict': None, 'why': None, 'size': None}
    bad = forbidden(code)
    if bad:
        return out | {'verdict': 'forbidden', 'why': f'Uses {bad}'}
    work = Path(tempfile.mkdtemp(prefix='answer-'))
    try:
        (work / 'answer.v').write_text(code)
        (work / 'top.v').write_text(wrapper(task, False))
        lint = ['verilator', '-Wno-fatal', '--no-timing', '--top-module', 'exam_top', '--x-initial', 'unique', '--x-assign', 'unique']
        text, status = run(lint + ['--lint-only', 'top.v', 'answer.v'], work, 30)
        if status != 0:
            return out | {'verdict': 'no_compile', 'why': 'Does not compile', 'errors': compile_errors(text) or [text.strip()[-300:]]}
        blocked, size, cells = synthesise(task, work)
        gates = blocked is None
        (work / 'top.v').write_text(wrapper(task, gates))
        shutil.copy(HERE / 'harness.cpp', work)
        text, status = build(lint, ['top.v', 'answer.v'] + (['gate.v'] if gates else []), work)
        if status != 0:
            return out | {'verdict': 'no_compile', 'why': 'Does not compile', 'errors': compile_errors(text) or [text.strip()[-300:]]}
        out['size'], out['cells'] = size, cells
        for which in ('visible',) if mode == 'visible' else ('visible', 'hidden'):
            sim = simulate(task, work, which, gates)
            rtl, gate = sim['rtl'], sim.get('gate')
            out[which] = {'cycles': len(vectors(task_id, which)[0]), 'wrong': len(rtl['wrong']), 'first': (rtl['wrong'] or [None])[0],
                          'gate_wrong': len(gate['wrong']) if gate else None, 'gate_first': (gate['wrong'] or [None])[0] if gate else None}
            if which == 'visible':
                out['seen'] = rtl['seen']
            if rtl['seen']:
                out['trace'] = trace(task_id, which, rtl)
            if rtl.get('stuck'):
                return out | {'verdict': 'wrong', 'why': 'The test never finished: the design hangs or stops the simulation'}
            if rtl['wrong']:
                return out | {'verdict': 'wrong', 'why': f'Wrong in {len(rtl["wrong"])} of {len(vectors(task_id, which)[0])} {which} test cycles'}
        if blocked:
            return out | {'verdict': 'not_buildable', 'why': blocked}
        if any(out[w]['gate_wrong'] for w in ('visible', 'hidden') if w in out):
            return out | {'verdict': 'not_buildable', 'why': 'The finished gates do not behave like the simulation'}
        if keep is not None:
            keep['gate.v'] = (work / 'gate.v').read_text()
        return out | {'verdict': 'works' if mode == 'visible' else 'too_big' if size > TOO_BIG * reference_size(task_id) else 'compact'}
    finally:
        shutil.rmtree(work, ignore_errors=True)


@lru_cache(None)
def reference_size(task_id):
    task = all_tasks()[task_id]
    work = Path(tempfile.mkdtemp(prefix='reference-'))
    (work / 'answer.v').write_text(task.reference)
    blocked, size, _ = synthesise(task, work)
    shutil.rmtree(work, ignore_errors=True)
    assert not blocked, (task_id, blocked)
    return size
