#!/home/hew/anaconda3/bin/python
"""Run a command and append a record to execution_log.json (locked append)."""
import argparse, fcntl, hashlib, json, os, subprocess, sys, time
ap = argparse.ArgumentParser()
ap.add_argument('--id', required=True); ap.add_argument('--purpose', required=True)
ap.add_argument('--version', required=True); ap.add_argument('--seed', default=None)
ap.add_argument('--in', dest='ins', action='append', default=[])
ap.add_argument('--out', dest='outs', action='append', default=[])
ap.add_argument('--stdout', default=None)
ap.add_argument('cmd', nargs=argparse.REMAINDER)
a = ap.parse_args()
cmd = a.cmd[1:] if a.cmd and a.cmd[0] == '--' else a.cmd
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''): h.update(c)
    return h.hexdigest()
so = a.stdout or f'logs/{a.id}.stdout'; se = f'logs/{a.id}.stderr'
ins = [{'path': p, 'sha256': sha(p)} for p in a.ins]
t0 = time.time(); st = time.strftime('%Y-%m-%dT%H:%M:%S')
with open(so, 'wb') as fo, open(se, 'wb') as fe:
    rc = subprocess.run(cmd, stdout=fo, stderr=fe).returncode
dt = time.time() - t0
def expand(p):
    if os.path.isdir(p):
        return [os.path.join(r,f) for r,_,fs in os.walk(p) for f in sorted(fs)]
    return [p] if os.path.exists(p) else []
outs = [{'path': q, 'sha256': sha(q)} for p in a.outs for q in expand(p)]
missing = [p for p in a.outs if not os.path.exists(p)]
if a.stdout is None and os.path.getsize(so) > 0: pass
rec = {'id': a.id, 'purpose': a.purpose, 'binary': cmd[0], 'version': a.version, 'argv': cmd,
       'cwd': os.getcwd(), 'exit_code': rc, 'wall_clock_s': round(dt, 2), 'seed': a.seed,
       'started_at': st, 'inputs': ins, 'outputs': outs + ([{'path': so, 'sha256': sha(so)}] if a.stdout else []),
       'stdout_path': so, 'stderr_path': se}
if missing: rec['missing_outputs'] = missing
with open('execution_log.json.lock', 'w') as lk:
    fcntl.flock(lk, fcntl.LOCK_EX)
    log = json.load(open('execution_log.json')) if os.path.exists('execution_log.json') else []
    log.append(rec)
    json.dump(log, open('execution_log.json', 'w'), indent=1)
print(a.id, 'exit', rc, round(dt, 1), 's', file=sys.stderr)
sys.exit(0)
