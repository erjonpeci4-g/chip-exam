"""Loads the tasks and turns each golden model into test vectors.

A task folder holds:
  spec.md       what the model is asked for (it defines the output for every possible input)
  reference.v   my own solution, also the size reference
  golden.py     a second, separate implementation in Python that says what the right outputs are,
                plus the visible and hidden inputs and hand-planted bugs

A test is a list of cycles: set the inputs, let the logic settle, compare the outputs, tick the clock.
Outputs are not compared while rst is high, so an asynchronous reset is accepted too.
"""
import importlib.util, random, re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / 'tasks'


class Task:
    def __init__(self, path):
        self.id = path.name[3:]
        self.number = int(path.name[:2])
        self.path = path
        self.spec = (path / 'spec.md').read_text(encoding='utf8').strip()
        self.reference = (path / 'reference.v').read_text(encoding='utf8')
        loader = importlib.util.spec_from_file_location('golden_' + self.id, path / 'golden.py')
        self.golden = importlib.util.module_from_spec(loader)
        loader.loader.exec_module(self.golden)
        g = self.golden
        self.title, self.level, self.split = g.TITLE, g.LEVEL, g.SPLIT
        self.inputs, self.outputs = g.IN, g.OUT          # {name: width}
        self.bugs = g.BUGS                               # {what is wrong: [(old, new), ...]}
        self.clocked = getattr(g, 'CLOCKED', True)

    def _cycles(self, rows):
        """Inputs in, (inputs, expected outputs) out. The golden model starts over whenever rst is high."""
        chip, done = self.golden.Chip(), []
        for row in rows:
            row = {k: int(row.get(k, 0)) & ((1 << w) - 1) for k, w in self.inputs.items()}
            if self.clocked:
                rst = row['rst']
                out = None if rst else chip.out(**{k: v for k, v in row.items() if k != 'rst'})
            else:
                out = chip.out(**row)
            if out is not None:
                assert set(out) == set(self.outputs), (self.id, out)
                out = {k: int(out[k]) for k in self.outputs}
                assert all(0 <= out[k] < 1 << w for k, w in self.outputs.items()), (self.id, out)
            done.append((row, out))
            if self.clocked:
                if row['rst']:
                    chip = self.golden.Chip()
                else:
                    chip.tick(**{k: v for k, v in row.items() if k != 'rst'})
        return done

    @lru_cache(None)
    def visible(self):
        return self._cycles(self._reset() + list(self.golden.visible()))

    @lru_cache(None)
    def hidden(self):
        """The task's own directed and random cases, then resets dropped in at random moments."""
        rng = random.Random(f'chip-exam/{self.id}')
        rows = self._reset() + list(self.golden.hidden(rng))
        if self.clocked:
            for n in range(48):
                # the other inputs are busy during a reset, and one clock of reset has to be enough
                busy = {k: rng.randrange(1 << w) for k, w in self.inputs.items()}
                case = list(self.golden.hidden(rng))
                # half of them start in the middle of a case, so that anything can be the first input after a reset
                at = rng.randrange(len(case)) if n % 2 else 0
                rows += [busy | {'rst': 1}] + case[at:at + rng.randint(3, 80 if n % 2 else 40)]
        return self._cycles(rows)

    def _reset(self):
        return [{'rst': 1}, {'rst': 1}] if self.clocked else []

    def broken(self):
        """The hand-planted bugs as complete designs."""
        for name, swaps in self.bugs.items():
            code = self.reference
            for old, new in swaps:
                assert code.count(old) == 1, f'{self.id}: "{old}" is in the reference {code.count(old)} times'
                code = code.replace(old, new)
            yield name, code


@lru_cache(None)
def all_tasks():
    return {t.id: t for t in (Task(p) for p in sorted(FOLDER.iterdir()) if (p / 'golden.py').exists())}


def header(task):
    """The module line every answer must use."""
    port = lambda way, name, w: f'  {way} {f"[{w - 1}:0] " if w > 1 else ""}{name}'
    lines = [port('input ', n, w) for n, w in task.inputs.items()] + [port('output', n, w) for n, w in task.outputs.items()]
    if task.clocked:
        lines.insert(0, '  input  clk')
    return f'module {task.id} (\n' + ',\n'.join(lines) + '\n);'


def without_comments(code):
    return re.sub(r'//[^\n]*|/\*.*?\*/', ' ', code, flags=re.S)
