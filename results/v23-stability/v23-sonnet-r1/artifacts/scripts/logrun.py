import sys, json, subprocess, time, hashlib, os, argparse
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
ap=argparse.ArgumentParser()
ap.add_argument('--id');ap.add_argument('--purpose');ap.add_argument('--inputs',nargs='*',default=[])
ap.add_argument('--outputs',nargs='*',default=[]);ap.add_argument('--seed',default=None)
ap.add_argument('--vercmd',default=None);ap.add_argument('--stdout-to',default=None)
ap.add_argument('cmd',nargs=argparse.REMAINDER)
a=ap.parse_args()
cmd=a.cmd[1:] if a.cmd and a.cmd[0]=='--' else a.cmd
ver=None
if a.vercmd:
    r=subprocess.run(a.vercmd,shell=True,capture_output=True,text=True)
    ver=((r.stdout+r.stderr).strip().splitlines() or [''])[0]
so=f'logs/{a.id}.stdout';se=f'logs/{a.id}.stderr'
t=time.time()
with open(so,'w') as fo, open(se,'w') as fe:
    if a.stdout_to:
        with open(a.stdout_to,'w') as fx: r=subprocess.run(cmd,stdout=fx,stderr=fe)
    else:
        r=subprocess.run(cmd,stdout=fo,stderr=fe)
w=time.time()-t
outs=list(a.outputs)+([a.stdout_to] if a.stdout_to else [])
rec=dict(id=a.id,purpose=a.purpose,binary=cmd[0],version=ver,argv=cmd,cwd=os.getcwd(),exit_code=r.returncode,
 wall_clock_s=round(w,2),seed=a.seed,
 inputs=[dict(path=p,sha256=sha(p)) for p in a.inputs if os.path.exists(p)],
 outputs=[dict(path=p,sha256=sha(p)) for p in outs if os.path.exists(p)],stdout_path=so,stderr_path=se)
L=json.load(open('execution_log.json')) if os.path.exists('execution_log.json') else []
L.append(rec);json.dump(L,open('execution_log.json','w'),indent=1)
print(a.id,'exit',r.returncode,round(w,1),'s')
sys.exit(0)
