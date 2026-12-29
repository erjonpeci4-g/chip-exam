"""Lets one model sit the exam. Start it through the graphics card queue:

python C:/Users/erjon/Projects/gpu.py chip-exam python -m exam.run_models <model> <split> [--attempts 5] [--style plain] [--minutes 80]

Every attempt starts with a one-shot answer. If that answer fails the visible check, the model is shown the compiler
messages or its results on the example test and may try again, up to 3 times. So "one shot" and "with feedback" share the same
first answer, and any difference comes from the feedback. The hidden tests are not used here at all.
Everything is saved after each answer, and a second run goes on where the first one stopped.
"""
import argparse, hashlib, json, os, subprocess, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .ask import SYSTEM, feedback, question, repair, take_code
from .room import Room
from .tasks import ROOT, all_tasks

THINK = 5000  # tokens for thinking, after which the model has to answer
MODELS = {  # name: (where the weights are, answers at the same time, extra settings)
    'qwen2.5-coder-1.5b': ('ollama:qwen2.5-coder:1.5b', 4, {}),
    'qwen2.5-coder-3b': ('ollama:qwen2.5-coder:3b', 4, {}),
    'qwen2.5-coder-7b': ('ollama:qwen2.5-coder:7b', 2, {}),
    'qwen3.5-4b': (str(ROOT.parent / 'support-desk/models/qwen3.5-4b-q4.gguf'), 4, {'chat_template_kwargs': {'enable_thinking': False}}),
    'qwen3.5-4b-thinking': (str(ROOT.parent / 'support-desk/models/qwen3.5-4b-q4.gguf'), 3, {'chat_template_kwargs': {'enable_thinking': True}, 'max_tokens': THINK + 4000}),
}
SETTINGS = {'temperature': 0.7, 'top_p': 0.95, 'top_k': 40, 'max_tokens': 4000}
REPAIRS = 3
PORT = 8141
SERVER = Path(os.environ['LOCALAPPDATA']) / 'Programs/Ollama/lib/ollama/llama-server.exe'


def weights(where):
    if not where.startswith('ollama:'):
        return where
    name, tag = where[7:].split(':')
    home = Path.home() / '.ollama/models'
    manifest = json.loads((home / 'manifests/registry.ollama.ai/library' / name / tag).read_text())
    layer = next(l for l in manifest['layers'] if l['mediaType'].endswith('image.model'))
    return str(home / 'blobs' / layer['digest'].replace(':', '-'))


def seed(*parts):
    return int(hashlib.sha256('/'.join(map(str, parts)).encode()).hexdigest()[:7], 16)


class Server:
    def __init__(self, model):
        where, self.slots, self.extra = MODELS[model]
        env = os.environ | {'PATH': f'{SERVER.parent / "cuda_v13"};{SERVER.parent};' + os.environ['PATH'], 'GGML_BACKEND_PATH': str(SERVER.parent / 'cuda_v13/ggml-cuda.dll')}
        think = ['--reasoning-budget', str(THINK), '--reasoning-budget-message', ' I have thought long enough. I will write the answer now.'] if model.endswith('-thinking') else []
        self.log = open(ROOT / f'server-{model}.log', 'w')
        self.p = subprocess.Popen([SERVER, '-m', weights(where), '--port', str(PORT), '--host', '127.0.0.1', '-ngl', '99', '-c', str((self.extra.get('max_tokens', SETTINGS['max_tokens']) + 4600) * self.slots),
                                   '-np', str(self.slots), '-fa', 'on', '-ctk', 'q8_0', '-ctv', 'q8_0', '--jinja', '-t', '3', '--cache-ram', '0', '--no-webui', *think], env=env, stdout=self.log, stderr=self.log)
        for _ in range(600):  # slow when the laptop is busy
            try:
                urllib.request.urlopen(f'http://127.0.0.1:{PORT}/health', timeout=2)
                if 'without GPU support' in Path(self.log.name).read_text(errors='ignore'):
                    self.close()
                    raise SystemExit('The model server did not find the graphics card')
                return
            except OSError:
                if self.p.poll() is not None:
                    raise SystemExit('The model server stopped, see its log')
                time.sleep(1)
        self.close()
        raise SystemExit('The model server did not start')

    def write(self, messages, s):
        body = {'messages': messages, 'seed': s, 'cache_prompt': True} | SETTINGS | self.extra
        r = urllib.request.Request(f'http://127.0.0.1:{PORT}/v1/chat/completions', json.dumps(body).encode(), {'Content-Type': 'application/json'})
        out = json.load(urllib.request.urlopen(r, timeout=1200))
        return out['choices'][0]['message']['content'] or '', out['usage']['completion_tokens'], out['choices'][0]['finish_reason']

    def close(self):
        self.p.terminate()
        self.p.wait(20)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('model', choices=MODELS)
    a.add_argument('split', choices=['practice', 'exam'])
    a.add_argument('--attempts', type=int, default=5)
    a.add_argument('--style', default='plain')
    a.add_argument('--minutes', type=float, default=80)
    a = a.parse_args()
    file = ROOT / 'data' / f'answers-{a.split}.jsonl'
    past = {}
    for line in file.read_text(encoding='utf8').splitlines() if file.exists() else []:
        r = json.loads(line)
        if r['model'] == a.model and (r['round'] == 0 or r['style'] == a.style):
            past[r['task'], r['attempt'], r['round']] = r
    stop, lock, wrote = time.time() + a.minutes * 60, threading.Lock(), [0, time.time()]
    server = Server(a.model)

    def sit(job):
        task, attempt = job
        messages = [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': question(task)}]
        for n in range(REPAIRS + 1):
            row = past.get((task.id, attempt, n))
            if row is None:
                if time.time() > stop:
                    return False
                start = time.time()
                text, tokens, finish = server.write(messages, seed(a.model, task.id, attempt, n, a.style if n else ''))
                code = take_code(text, task)
                look = room.ask(task.id, code, 'visible').result()
                if 'crash' in look:
                    raise RuntimeError(look['crash'])
                row = {'model': a.model, 'task': task.id, 'attempt': attempt, 'round': n, 'style': a.style if n else None, 'text': text, 'code': code,
                       'tokens': tokens, 'finish': finish, 'seconds': round(time.time() - start, 1), 'visible': look['verdict'],
                       'told': None if look['verdict'] == 'works' else feedback(task, look, a.style)}
                with lock, open(file, 'a', encoding='utf8', newline='\n') as f:
                    f.write(json.dumps(row) + '\n')
                    wrote[0] += 1
            if row['visible'] == 'works':
                return True
            messages = repair(task, row['code'], row['told'], a.style)
        return True

    try:
        with Room() as room, ThreadPoolExecutor(server.slots) as pool:
            jobs = [(t, i) for i in range(a.attempts) for t in all_tasks().values() if t.split == a.split]
            whole = list(pool.map(sit, jobs))
    finally:
        server.close()
    print(f'{a.model} {a.split} {a.style}: {sum(whole)} of {len(jobs)} attempts complete, {wrote[0]} new answers in {(time.time() - wrote[1]) / 60:.1f} minutes')


if __name__ == '__main__':
    main()
