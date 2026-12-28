"""Runs in the container: one JSON job per line on stdin, one JSON result per line on stdout, a few at a time."""
import json, os, sys, threading, time, traceback
from concurrent.futures import ThreadPoolExecutor

from . import grader, prove

lock = threading.Lock()
real = os.fdopen(os.dup(1), 'w')


def work(job):
    start = time.time()
    try:
        if job['mode'] == 'prove':
            out = prove.compare(job['task'], job['code'], job.get('seconds', 40))
        elif job['mode'] == 'size':
            out = {'size': grader.reference_size(job['task'])}
        else:
            out = grader.grade(job['task'], job['code'], job['mode'])
    except Exception:
        out = {'crash': traceback.format_exc()[-1500:]}
    out['id'], out['seconds'] = job['id'], round(time.time() - start, 2)
    with lock:
        print(json.dumps(out), file=real, flush=True)


if __name__ == '__main__':
    # second opinions have their own lane, so they do not wait behind a long line of answers
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 3))) as pool, ThreadPoolExecutor(1) as proofs:
        for line in sys.stdin:
            if line.strip():
                job = json.loads(line)
                (proofs if job['mode'] == 'prove' else pool).submit(work, job)
