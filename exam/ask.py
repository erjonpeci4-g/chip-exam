"""What the models are told, and how code is taken out of what they write."""
import re

from .tasks import header

SYSTEM = 'You are a digital hardware engineer. You write small, correct Verilog modules that can be synthesised into a real chip.'

RULES = '''Rules:
- Use exactly this module name and these ports. You may declare an output as `output reg`.
- Write synthesisable Verilog-2005 only: no initial blocks, no delays, no $ functions, no latches.{clocked}
- Answer with the complete module in one ```verilog code block.'''

CLOCKED = '\n- Everything happens on the rising edge of `clk`. `rst` is a synchronous reset: when it is 1 at a rising edge, the circuit goes back to its starting state.'


def question(task):
    return f'Design this circuit.\n\n{task.spec}\n\nThe module starts like this:\n\n```verilog\n{header(task)}\n```\n\n' + RULES.format(clocked=CLOCKED if task.clocked else '')


def take_code(text, task):
    """The last finished code block that holds the asked-for module, then an unfinished one, or else the plain text from module to endmodule."""
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.S)
    blocks = re.findall(r'```[a-zA-Z]*\n(.*?)(?:```|\Z)', text, flags=re.S)
    named = [b for b in blocks if re.search(rf'\bmodule\s+{task.id}\b', b)]
    if named:
        return ([b for b in named if 'endmodule' in b] or named)[-1].strip() + '\n'
    with_module = [b for b in blocks if re.search(r'\bmodule\b', b)]
    if with_module:
        return with_module[-1].strip() + '\n'
    m = re.search(r'\bmodule\b.*\bendmodule\b', text, flags=re.S)
    return (m[0] if m else blocks[-1] if blocks else text).strip() + '\n'


def show(value, width):
    return str(value) if width == 1 else f"{value} (binary {value:0{width}b})"


HINTS = [  # general Verilog advice that fits the message, nothing about the task
    ('Procedural assignment to wire', 'A signal that is assigned inside an always block must be a reg. For an output, write `output reg` in the module line and do not declare it again below.'),
    ('Duplicate declaration', 'Every signal may be declared once. The ports are already declared in the module line.'),
    ('Too many digits', 'The number before the \' is the width in bits, and the value must fit in it.'),
    ('->', 'Think about timing. A register assigned with <= shows its new value only after the clock edge. If an output must follow the present state or the present inputs, '
           'drive it with `assign` from them. If you also store it in a register, it comes one clock late.')]


def whole_test(task, grade):
    """Every step of the example test: what went in, what came out and what was expected."""
    lines = []
    for i, ((given, want), got) in enumerate(zip(task.visible(), grade['seen'])):
        values = lambda of, names: ' '.join(f'{n}={of[n]}' for n in names)
        text = f'{i}: {values(given, task.inputs)} -> '
        if want is None:
            text += '(reset, not checked)'
        elif all(got[n] == want[n] for n in task.outputs):
            text += values(got, task.outputs) + ' right'
        else:
            text += values(got, task.outputs) + ' WRONG, expected ' + values(want, task.outputs)
        lines.append(text)
    return '\n'.join(lines)


def feedback(task, grade, style='plain'):
    """The report for the model. In the style `guide` it also gets the whole example test and general advice."""
    told = report(task, grade)
    if style != 'guide':
        return told
    if grade['verdict'] == 'wrong' and grade.get('seen') and len(grade['seen']) == len(task.visible()):
        told = (f'The design compiles, but it is wrong in {grade["visible"]["wrong"]} of {len(grade["seen"])} steps of the example test. '
                f'Each line is one {"clock: the inputs, and the outputs just before the rising edge that ends it" if task.clocked else "case"}. All numbers are decimal.\n{whole_test(task, grade)}')
    for sign, advice in HINTS:
        if sign in told and (sign != '->' or task.clocked):
            told += '\nAdvice: ' + advice
    return told


def report(task, grade):
    """What an engineer would see on their own screen: compiler messages, or the example test with the first wrong clock.
    `grade` must come from the visible mode, which never touches the hidden tests."""
    assert 'hidden' not in grade
    v = grade['verdict']
    if v == 'forbidden':
        return f'The design was refused: {grade["why"]}, which is not allowed.'
    if v == 'no_compile':
        return 'The design does not compile. Messages from the compiler:\n' + '\n'.join(f'- {e}' for e in grade['errors'])
    if v == 'not_buildable' and not grade.get('visible', {}).get('gate_wrong'):
        return f'The simulation is right, but the synthesis tool cannot turn the design into gates: {grade["why"]}.'
    if v == 'not_buildable':
        return 'The simulation is right, but the finished gates behave differently. This happens when a register is not set by rst.'
    if not grade.get('seen'):
        return 'The simulation of the design never finished.'
    rows, at = task.visible(), grade['visible']['first']
    lines = []
    for i in range(max(0, at - 3), at + 1):
        given, want = rows[i]
        got = grade['seen'][i]
        text = f'- {"clock" if task.clocked else "case"} {i}: inputs ' + ', '.join(f'{n}={show(given[n], w)}' for n, w in task.inputs.items())
        if want is None:
            text += '; outputs not checked during reset'
        else:
            bad = [n for n in task.outputs if got[n] != want[n]]
            text += '; outputs ' + ', '.join(f'{n}={show(got[n], w)}' for n, w in task.outputs.items())
            text += ' -> WRONG: ' + ', '.join(f'{n} should be {show(want[n], task.outputs[n])}' for n in bad) if bad else ' -> right'
        lines.append(text)
    note = 'Outputs are read just before the rising edge that ends the clock, with the inputs of that clock already applied.\n' if task.clocked else ''
    return f'The design compiles, but it is wrong in {grade["visible"]["wrong"]} of {len(rows)} steps of a test. The steps up to the first mistake:\n' + '\n'.join(lines) + '\n' + note


def repair(task, code, told, style):
    """The message for the next try."""
    ask = {'plain': 'Fix the design and answer with the complete corrected module in one ```verilog code block.',
           'reason': 'First explain in one or two sentences which line causes this and why. Then answer with the complete corrected module in one ```verilog code block.',
           'guide': 'First compare the outputs with the description and say in a few sentences what the design does differently and why. If its structure is wrong, start again. '
                    'Then answer with the complete corrected module in one ```verilog code block.'}[style]
    return [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': question(task)},
            {'role': 'assistant', 'content': f'```verilog\n{code}```'}, {'role': 'user', 'content': f'{told}\n\n{ask}'}]
