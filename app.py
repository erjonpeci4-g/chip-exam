"""The Chip Exam page. Needs only Python: all results are ready-made in app/data.json.

With Docker running, "Test your own" also grades a new design, in the same closed container the models were graded in.
"""
import json, shutil, subprocess, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORT = 8041
OWN = {f'127.0.0.1:{PORT}', f'localhost:{PORT}'}
FILES = {'/': ('app/page.html', 'text/html; charset=utf-8'), '/data.json': ('app/data.json', 'application/json'),
         **{f'/fonts/ChakraPetch-{w}.ttf': (f'app/fonts/ChakraPetch-{w}.ttf', 'font/ttf') for w in ('Regular', 'Bold')}}
room, room_lock, state = None, threading.Lock(), {'docker': 'no'}


def docker(*args, **more):
    return subprocess.run(['docker', *args], capture_output=True, **more).returncode == 0


def look_for_docker():
    from exam.room import IMAGE
    try:
        if shutil.which('docker') and docker('info', timeout=20):
            state['docker'] = 'ready' if docker('image', 'inspect', IMAGE) else 'can build'
    except subprocess.TimeoutExpired:
        pass


def build():
    from exam.room import IMAGE
    state['docker'] = 'building'
    state['docker'] = 'ready' if docker('build', '-t', IMAGE, str(HERE / 'docker')) else 'failed'


def grade(task, code):
    global room
    from exam.room import Room
    with room_lock:
        if room is None or room.p.poll() is not None:
            room = Room(2)
    return room.ask(task, code).result(timeout=240)


class Page(BaseHTTPRequestHandler):
    def send(self, body, kind='application/json', status=200):
        body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        for k, v in {'Content-Type': kind, 'Content-Length': len(body), 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff',
                     'Content-Security-Policy': "default-src 'self' 'unsafe-inline' data:; connect-src 'self'"}.items():
            self.send_header(k, str(v))
        self.end_headers()
        self.wfile.write(body)

    def ours(self):
        """Only this page may talk to the server, not another site open in the same browser."""
        origin = self.headers.get('Origin')
        return self.headers.get('Host') in OWN and (origin is None or origin.split('//')[-1] in OWN)

    def do_GET(self):
        path = self.path.split('?')[0]
        if not self.ours():
            return self.send({'error': 'Not allowed'}, status=403)
        if path == '/api/state':
            return self.send(state)
        if path not in FILES:
            return self.send({'error': 'Not found'}, status=404)
        file, kind = FILES[path]
        self.send((HERE / file).read_bytes(), kind)

    def do_POST(self):
        if not self.ours() or 'application/json' not in self.headers.get('Content-Type', ''):
            return self.send({'error': 'Not allowed'}, status=403)
        size = int(self.headers.get('Content-Length', 0))
        if size > 100_000:
            return self.send({'error': 'That design is too long'}, status=413)
        body = json.loads(self.rfile.read(size) or '{}')
        if self.path == '/api/build' and state['docker'] in ('can build', 'failed'):
            threading.Thread(target=build, daemon=True).start()
            return self.send({'docker': 'building'})
        if self.path == '/api/grade' and state['docker'] == 'ready':
            from exam.tasks import all_tasks
            if body.get('task') not in all_tasks():
                return self.send({'error': 'There is no such chip'}, status=400)
            try:
                got = grade(body['task'], str(body.get('code', '')))
            except Exception:
                return self.send({'error': 'The test did not finish. Try again.'}, status=500)
            got.pop('seen', None)
            return self.send(got if 'crash' not in got else {'error': 'The test did not finish. Try again.'})
        self.send({'error': 'This needs Docker'}, status=409)

    def log_message(self, *_):
        pass


if __name__ == '__main__':
    threading.Thread(target=look_for_docker, daemon=True).start()
    server = ThreadingHTTPServer(('127.0.0.1', PORT), Page)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if room:
            room.__exit__()
