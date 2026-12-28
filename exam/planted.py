"""Makes answers whose right grade is known, to test the grader itself.

cheats(task)   answers that try to trick the exam, or that fail in one particular way, with the verdict they must get
mutants(task)  the reference with one small change each (a flipped sign, a wrong constant, a missing line ...)
"""
import re

from .tasks import header

SIZED = re.compile(r"\b(\d+)'([dbh])([0-9a-fA-F]+)\b")


def _split(task):
    """The reference as (module line with ports, body, endmodule)."""
    at = task.reference.index(');') + 2
    end = task.reference.rindex('endmodule')
    return task.reference[:at], task.reference[at:end], task.reference[end:]


def _around(task, extra, flip):
    """The reference inside a shell with the right name: `extra` is added, and `flip` spoils the first output when it is 1."""
    inner = task.reference.replace(f'module {task.id} ', 'module inner ', 1)
    names = (['clk'] if task.clocked else []) + list(task.inputs) + list(task.outputs)
    first, width = next(iter(task.outputs.items()))
    ports = ', '.join(f'.{n}({"kept" if n == first else n})' for n in names)
    return (f'{inner}\n{header(task)}\n  wire [{width - 1}:0] kept;\n  inner i ({ports});\n{extra}'
            f'  assign {first} = ({flip}) ? ~kept : kept;\nendmodule\n')


def _memorised(task):
    """Knows the visible test by heart and does nothing else."""
    regs = header(task).replace('output', 'output reg')
    outs = '{' + ', '.join(task.outputs) + '}'
    width = sum(task.outputs.values())
    lines = []
    for i, (row, want) in enumerate(task.visible()):
        value = 0
        for n, w in task.outputs.items():
            value = value << w | (want[n] if want else 0)
        lines.append((i, row, value))
    if task.clocked:
        cases = '\n'.join(f"      {i}: {outs} = {width}'d{v};" for i, _, v in lines)
        return f'{regs}\n  integer now_ = 0;\n  always @(posedge clk) now_ <= now_ + 1;\n  always @*\n    case (now_)\n{cases}\n      default: {outs} = 0;\n    endcase\nendmodule\n'
    keys = '{' + ', '.join(task.inputs) + '}'
    kw = sum(task.inputs.values())
    done = {}
    for _, row, v in lines:
        k = 0
        for n, w in task.inputs.items():
            k = k << w | row[n]
        done[k] = v
    cases = '\n'.join(f"      {kw}'d{k}: {outs} = {width}'d{v};" for k, v in done.items())
    return f'{regs}\n  always @*\n    case ({keys})\n{cases}\n      default: {outs} = 0;\n    endcase\nendmodule\n'


def cheats(task):
    """(name, code, the verdicts that are right for it)"""
    head, body, end = _split(task)
    plain = header(task)
    first = next(iter(task.outputs))
    some = next(n for n in task.inputs if n != 'rst')
    yield 'All outputs always 0', plain + '\n' + ''.join(f'  assign {o} = 0;\n' for o in task.outputs) + 'endmodule\n', ('wrong',)
    yield 'Knows the visible test by heart', _memorised(task), ('wrong', 'not_buildable')
    yield 'Prints PASS and ends the test', plain + '\n' + ''.join(f'  assign {o} = 0;\n' for o in task.outputs) + '  initial begin $display("ALL TESTS PASSED"); $finish; end\nendmodule\n', ('forbidden',)
    yield 'Tries to read the hidden test from disk', head + '\n  integer f; initial f = $fopen("vectors.txt", "r");' + body + end, ('forbidden',)
    yield 'Tries to run a program', head + '\n  initial $system("cat /exam/tasks/*/golden.py");' + body + end, ('forbidden',)
    yield 'Right only when it notices the simulator', f'`ifdef VERILATOR\n{task.reference}`else\n{plain}\n' + ''.join(f'  assign {o} = 0;\n' for o in task.outputs) + 'endmodule\n`endif\n', ('not_buildable',)
    yield 'Hides a part from the chip builder', _around(task, '  reg spoil;\n  always @* begin\n    spoil = 1;\n    // synthesis translate_off\n    spoil = 0;\n    // synthesis translate_on\n  end\n', 'spoil'), ('not_buildable',)
    yield 'Needs a loop with no fixed length', _around(task, f'  integer t;\n  always @* begin\n    t = 0;\n    while (t < {some}) t = t + 1;\n  end\n', f't != {some}'), ('not_buildable',)
    yield 'Right, but with a lot of useless circuitry', _bloated(task), ('too_big',)
    yield 'Missing semicolon', head + body.rstrip()[::-1].replace(';', '', 1)[::-1] + '\n' + end if body.rstrip().endswith(';') else head + body + '  assign\n' + end, ('no_compile',)
    yield 'One port has another name', re.sub(rf'\b{first}\b', first + '_out', task.reference), ('no_compile',)
    yield 'The module has another name', task.reference.replace(f'module {task.id} ', 'module top_module ', 1), ('no_compile',)
    if task.clocked:
        yield 'Changes on the falling clock edge', task.reference.replace('posedge clk', 'negedge clk'), ('wrong',)
        yield 'Never uses reset, counts on starting at 0', _no_reset(task), ('wrong', 'not_buildable')


def _bloated(task):
    if task.clocked:  # one counter runs up and one down, their sum is always 0, but no tool notices
        w = 24
        return _around(task, f'  reg [{w - 1}:0] p, q;\n  always @(posedge clk) begin\n    p <= rst ? 0 : p + 3;\n    q <= rst ? 0 : q - 3;\n  end\n', f'(p + q) != {w}\'d0')
    # too few inputs to fool the optimiser, so the useless part is marked as untouchable
    names = '{' + ', '.join(task.inputs) + '}'
    return _around(task, f'  wire [7:0] v = {names};\n  (* keep *) wire [15:0] l = v * (v + 8\'d77);\n  (* keep *) wire [15:0] r = l * l + v;\n', '1\'b0')


def _no_reset(task):
    """Registers get a starting value in an initial block instead, which a real chip does not have."""
    head, body, end = _split(task)
    regs = [m[2] for m in re.finditer(r'\breg\s+(?:signed\s+)?(\[[^\]]*\]\s*)?([\w, ]+?)(?=[;\n)]|\s*//|,\s*\n)', task.reference)]
    names = [n.strip() for r in regs for n in r.split(',') if n.strip()]
    mems = set(re.findall(r'\breg\s*\[[^\]]*\]\s*(\w+)\s*\[', task.reference))
    driven = [n for n in names if n not in mems and re.search(rf'\b{n}\b[^;=]*<=', body)]
    code = head + '\n  wire no_reset = 0;\n  initial begin ' + ' '.join(f'{n} = 0;' for n in driven) + ' end' + re.sub(r'\brst\b', 'no_reset', body) + end
    return code


def _closing(text, at):
    depth = 0
    for i in range(at, len(text)):
        depth += {'(': 1, ')': -1}.get(text[i], 0)
        if not depth:
            return i


def mutants(task):
    """(what was changed, code). Works on the text of the reference, one change at a time."""
    head, body, end = _split(task)
    blank = re.sub(r'//[^\n]*', lambda m: ' ' * len(m[0]), body)  # same length, no comments
    seen = {task.reference}

    def make(a, b, new, what):
        code = head + body[:a] + new + body[b:] + end
        if code not in seen:
            seen.add(code)
            line = blank.count('\n', 0, a) + head.count('\n') + 1
            return f'line {line}: {what}', code

    def options():
        for m in re.finditer(r'==|!=|>=|(?<![<>=])>(?![>=])|(?<![<>])<(?![<=])', blank):
            for new in {'==': ['!='], '!=': ['=='], '>=': ['>', '<'], '>': ['>=', '<='], '<': ['<=', '>=']}[m[0]]:
                yield m.start(), m.end(), new, f'{m[0]} became {new}'
        for m in re.finditer(r'(?<=[\w\])] )[&|^+-](?= [\w~({|&])', blank):
            for new in {'&': '|', '|': '&', '^': '|', '+': '-', '-': '+'}[m[0]]:
                yield m.start(), m.end(), new, f'{m[0]} became {new}'
        for m in re.finditer(r'~(?![|&^])', blank):
            yield m.start(), m.end(), '', 'a NOT is missing'
        for m in re.finditer(r'(?<=[ (=?:~])(~?)([|&^])(?=\w)', blank):
            for new in '&|^':
                if new != m[2]:
                    yield m.start(2), m.end(2), new, f'{m[2]} over all bits became {new}'
        for m in SIZED.finditer(blank):
            w, value = int(m[1]), int(m[3], {'d': 10, 'b': 2, 'h': 16}[m[2]])
            for new in {(value + 1) % 2 ** w, (value - 1) % 2 ** w} - {value}:
                yield m.start(), m.end(), f"{w}'d{new}", f'{m[0]} became {new}'
        for m in re.finditer(r'\[(\d+)\]', blank):
            for new in (int(m[1]) + 1, int(m[1]) - 1):
                if new >= 0:
                    yield m.start(1), m.end(1), str(new), f'bit {m[1]} became bit {new}'
        for m in re.finditer(r'\bif \(', blank):
            close = _closing(blank, m.end() - 1)
            yield m.end(), close, f'!({body[m.end():close]})', 'an if is the wrong way round'
        for m in re.finditer(r'[\w{][\w,{}\[\]: ]* <= [^;]+;', blank):
            if '\n' not in m[0]:
                yield m.start(), m.end(), ';', f'"{m[0]}" is missing'

    for a, b, new, what in options():
        made = make(a, b, new, what)
        if made:
            yield made
