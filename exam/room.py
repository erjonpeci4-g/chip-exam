"""The exam room, seen from the laptop: starts the container and sends answers in.

The container has no network, cannot write to the laptop, and gets a few processors, 2.5 GB and a limited number of processes.
"""
import itertools, json, os, subprocess, threading
from concurrent.futures import Future

from .tasks import ROOT

IMAGE = 'chip-exam-grader:1'


class Room:
    def __init__(self, workers=2):
        self.name = f'chip-exam-{os.getpid()}-{id(self) % 10000}'
        self.p = subprocess.Popen(
            ['docker', 'run', '--rm', '-i', '--name', self.name, '--network', 'none', '--read-only', '--tmpfs', '/tmp:exec,size=700m,mode=1777',
             '--memory', '2500m', '--cpus', str(workers), '--pids-limit', '300', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges',
             '-e', 'CCACHE_DIR=/tmp/ccache', '-e', 'OBJCACHE=ccache', '-e', f'WORKERS={workers}',
             '-v', f'{ROOT / "exam"}:/exam/exam:ro', '-v', f'{ROOT / "tasks"}:/exam/tasks:ro', IMAGE],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding='utf8')
        self.waiting, self.ids, self.lock = {}, itertools.count(), threading.Lock()
        threading.Thread(target=self._listen, daemon=True).start()

    def _listen(self):
        for line in self.p.stdout:
            out = json.loads(line)
            self.waiting.pop(out.pop('id')).set_result(out)
        for f in list(self.waiting.values()):
            f.set_exception(RuntimeError('The exam room closed early'))

    def ask(self, task, code='', mode='full', **more):
        f = Future()
        with self.lock:
            i = next(self.ids)
            self.waiting[i] = f
            self.p.stdin.write(json.dumps({'id': i, 'task': task, 'code': code, 'mode': mode, **more}) + '\n')
            self.p.stdin.flush()
        return f

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.p.stdin.close()
        try:
            self.p.wait(20)
        except subprocess.TimeoutExpired:
            subprocess.run(['docker', 'kill', self.name], capture_output=True)
