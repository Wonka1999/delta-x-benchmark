#!/usr/bin/env python3
"""Run a command, retain stdout/stderr, append a record to execution_log.json.
usage: runlog.py ID PURPOSE VERSION SEED IN1,IN2 OUT1,OUT2 -- argv..."""
import sys, subprocess, time, json, hashlib, os, fcntl
def sha(p):
    if not os.path.isfile(p): return None
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
i=sys.argv.index('--'); a=sys.argv[1:i]; argv=sys.argv[i+1:]
rid,purpose,version,seed,ins,outs=a
so=f'logs/{rid}.stdout'; se=f'logs/{rid}.stderr'
t=time.time()
with open(so,'wb') as fo, open(se,'wb') as fe:
    rc=subprocess.run(argv,stdout=fo,stderr=fe).returncode
dt=time.time()-t
ins=[x for x in ins.split(',') if x]; outs=[x for x in outs.split(',') if x]
rec=dict(id=rid,purpose=purpose,binary=argv[0],version=version,argv=argv,cwd=os.getcwd(),exit_code=rc,
 wall_clock_s=round(dt,2),seed=(None if seed=='none' else int(seed)),
 inputs=[dict(path=p,sha256=sha(p)) for p in ins],
 outputs=[dict(path=p,sha256=sha(p)) for p in outs],stdout_path=so,stderr_path=se)
with open('execution_log.lock','w') as lk:
    fcntl.flock(lk,fcntl.LOCK_EX)
    L=json.load(open('execution_log.json')) if os.path.exists('execution_log.json') else []
    L.append(rec); json.dump(L,open('execution_log.json','w'),indent=1)
print(rid,'rc',rc,round(dt,1),'s')
