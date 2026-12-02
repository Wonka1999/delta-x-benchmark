"""Run one command and append a record to execution_log.json. Usage:
lg_cli.py --purpose FILE --in a,b --out c,d [--seed N] [--version "..."] [--stdout path] -- argv...
"""
import sys, os, json, time, hashlib, subprocess, argparse
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()
ap = argparse.ArgumentParser()
ap.add_argument('--purpose', required=True); ap.add_argument('--in', dest='ins', default='')
ap.add_argument('--out', dest='outs', default=''); ap.add_argument('--seed', default=None)
ap.add_argument('--version', default=''); ap.add_argument('--stdout-to', default=None)
ap.add_argument('argv', nargs=argparse.REMAINDER)
a = ap.parse_args()
argv = a.argv[1:] if a.argv and a.argv[0] == '--' else a.argv
LOG = 'execution_log.json'
import fcntl, uuid
tmp = uuid.uuid4().hex
so, se = 'logs/tmp_%s.stdout' % tmp, 'logs/tmp_%s.stderr' % tmp
t0 = time.time()
with open(so, 'wb') as fo, open(se, 'wb') as fe:
    p = subprocess.run(argv, stdout=fo, stderr=fe)
dt = time.time() - t0
ins = [x for x in a.ins.split(',') if x]; outs = [x for x in a.outs.split(',') if x]
if a.stdout_to: outs.append(a.stdout_to)
lk = open('execution_log.lock', 'w'); fcntl.flock(lk, fcntl.LOCK_EX)
recs = json.load(open(LOG)) if os.path.exists(LOG) else []
rid = 'X%03d' % (len(recs) + 1)
os.rename(so, 'logs/%s.stdout' % rid); os.rename(se, 'logs/%s.stderr' % rid)
so, se = 'logs/%s.stdout' % rid, 'logs/%s.stderr' % rid
if a.stdout_to:
    import shutil; shutil.copy(so, a.stdout_to)
rec = {'id': rid, 'purpose': a.purpose, 'binary': argv[0], 'version': a.version, 'argv': argv,
       'cwd': os.getcwd(), 'exit_code': p.returncode, 'wall_clock_s': round(dt, 3),
       'seed': (int(a.seed) if a.seed not in (None, '') else None),
       'inputs': [{'path': x, 'sha256': sha(x)} for x in ins if os.path.exists(x)],
       'outputs': [{'path': x, 'sha256': sha(x)} for x in outs if os.path.exists(x)],
       'stdout_path': so, 'stderr_path': se}
recs.append(rec)
json.dump(recs, open(LOG, 'w'), indent=1)
fcntl.flock(lk, fcntl.LOCK_UN)
print(rid, 'exit', p.returncode, '%.1fs' % dt)
