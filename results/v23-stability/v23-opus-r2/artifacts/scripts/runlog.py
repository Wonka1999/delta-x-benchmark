import argparse, hashlib, json, os, subprocess, sys, time

def sha(p):
    try:
        h=hashlib.sha256()
        with open(p,'rb') as f:
            for c in iter(lambda:f.read(1<<20),b''): h.update(c)
        return h.hexdigest()
    except Exception as e:
        return "UNAVAILABLE:%s"%e

ap=argparse.ArgumentParser()
ap.add_argument('--id',required=True); ap.add_argument('--purpose',required=True)
ap.add_argument('--version',default='')
ap.add_argument('--seed',default=None)
ap.add_argument('--inputs',default=''); ap.add_argument('--outputs',default='')
ap.add_argument('--stdout-to',default=None)
ap.add_argument('cmd',nargs=argparse.REMAINDER)
a=ap.parse_args()
cmd=[c for c in a.cmd if c!='--']
log='execution_log.json'
rec={'id':a.id,'purpose':a.purpose,'binary':cmd[0],'version':a.version,'argv':cmd,
     'cwd':os.getcwd()}
op='logs/%s.out'%a.id; ep='logs/%s.err'%a.id
t0=time.time()
with open(op,'wb') as o, open(ep,'wb') as e:
    r=subprocess.run(cmd,stdout=o,stderr=e)
dt=time.time()-t0
if a.stdout_to:
    os.replace(op,a.stdout_to); open(op,'w').write('stdout redirected to %s\n'%a.stdout_to)
rec['exit_code']=r.returncode; rec['wall_clock_s']=round(dt,3)
rec['seed']=(int(a.seed) if a.seed not in (None,'','None') else None)
rec['inputs']=[{'path':p,'sha256':sha(p)} for p in a.inputs.split(',') if p]
rec['outputs']=[{'path':p,'sha256':sha(p)} for p in a.outputs.split(',') if p]
rec['stdout_path']=op; rec['stderr_path']=ep
arr=json.load(open(log)) if os.path.exists(log) else []
arr.append(rec); json.dump(arr,open(log,'w'),indent=1)
print(json.dumps({'id':a.id,'exit':r.returncode,'sec':round(dt,1)}))
sys.exit(0)
