"""Builds dist/chip-exam.zip with only what someone needs to run the app and to test their own design."""
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
FILES = ['start.py', 'app.py', 'README.md', 'LICENSE.md', 'app/page.html', 'app/data.json', 'app/fonts/OFL.txt',
         'app/fonts/ChakraPetch-Regular.ttf', 'app/fonts/ChakraPetch-Bold.ttf', 'docker/Dockerfile',
         *[f'exam/{f}' for f in ('__init__.py', 'tasks.py', 'grader.py', 'grader_names.py', 'prove.py', 'worker.py', 'room.py', 'harness.cpp')],
         *[str(p.relative_to(HERE)).replace('\\', '/') for p in sorted((HERE / 'tasks').glob('*/*')) if p.is_file()]]

out = HERE / 'dist/chip-exam.zip'
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in FILES:
        z.write(HERE / f, f'chip-exam/{f}')
print(out, f'{out.stat().st_size / 2**20:.1f} MB')
