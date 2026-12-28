"""Opens Chip Exam. python start.py

Nothing to install or download: the page shows ready-made results. With Docker running, you can also test your own
design (the first time, the test tools are downloaded, about 500 MB).
"""
import subprocess, sys, threading, time, urllib.request, webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = 'http://127.0.0.1:8041'


def up():
    try:
        return urllib.request.urlopen(URL + '/api/state', timeout=2).status == 200
    except OSError:
        return False


def open_page():
    for _ in range(60):
        if up():
            print(f'Ready: {URL}  (press Ctrl+C here to stop)')
            return webbrowser.open(URL)
        time.sleep(.5)


if __name__ == '__main__':
    if sys.version_info < (3, 11):
        sys.exit('This needs Python 3.11 or newer: https://www.python.org/downloads')
    if up():
        print(f'Already running: {URL}')
        webbrowser.open(URL)
        sys.exit()
    threading.Thread(target=open_page, daemon=True).start()
    try:
        sys.exit(subprocess.run([sys.executable, '-X', 'utf8', HERE / 'app.py'], cwd=HERE).returncode)
    except KeyboardInterrupt:
        pass
