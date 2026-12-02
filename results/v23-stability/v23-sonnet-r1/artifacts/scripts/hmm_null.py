# profile_model null: build HMMs from random size-matched halves within each subfamily, JSD per match state between halves
import sys, subprocess, numpy as np, os
from concurrent.futures import ThreadPoolExecutor
aln, prefix, nrep, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
HB='/home/hew/anaconda3/envs/bioflow_hmmer/bin/hmmbuild'
sys.path.insert(0,'scripts')
def emis(p):
    E=[]; lines=open(p).read().splitlines()
    i=[k for k,l in enumerate(lines) if l.startswith('HMM ')][0]+5
    while not lines[i].startswith('//'):
        t=lines[i].split(); E.append([0.0 if x=='*' else np.exp(-float(x)) for x in t[1:21]]); i+=3
    return np.array(E)
def jsd(f,g):
    f=f/f.sum(1,keepdims=True); g=g/g.sum(1,keepdims=True); m=(f+g)/2
    kl=lambda x,y:(np.where(x>0,x*np.log2(np.where(x>0,x,1)/np.where(y>0,y,1)),0)).sum(1)
    return 0.5*kl(f,m)+0.5*kl(g,m)
def one(r):
    pre=f'{prefix}_r{r}'
    subprocess.run([sys.executable,'scripts/mk_sto_halves.py',aln,pre,str(seed+r)],check=True)
    for L in 'AB':
        for k in '12':
            subprocess.run([HB,'--amino','--hand','--cpu','1','-n',f'{L}{k}',f'{pre}_{L}{k}.hmm',f'{pre}_{L}{k}.sto'],check=True,stdout=subprocess.DEVNULL)
    out=[jsd(emis(f'{pre}_{L}1.hmm'),emis(f'{pre}_{L}2.hmm')) for L in 'AB']
    for L in 'AB':
        for k in '12':
            for e in ('hmm','sto'): os.remove(f'{pre}_{L}{k}.{e}')
    return out
with ThreadPoolExecutor(8) as ex: res=list(ex.map(one,range(nrep)))
arr=np.array([x for r in res for x in r]); np.save(prefix+'.hmmnull.npy',arr); print(arr.shape)
