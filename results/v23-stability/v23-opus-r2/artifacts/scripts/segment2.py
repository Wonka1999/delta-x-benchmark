import numpy as np,json,sys
seed=int(sys.argv[1]); QB=float(sys.argv[2]); NS=int(sys.argv[3])
rng=np.random.default_rng(seed)
d=np.load('out/stats_fftnsi.npz',allow_pickle=True); m=np.load('out/map.npz',allow_pickle=True)
z=d['z']; pA=m['pA']; pB=m['pB']; scor=m['scor']; L=len(z)
base=float(np.quantile(z[scor],QB))
s=np.where(scor,z-base,0.0)
def kadane_all(x,k=10):
    xx=x.copy(); segs=[]
    for _ in range(k):
        cur=0;bv=-1e18;st=0;bb=be=0
        for i,v in enumerate(xx):
            if cur<=0: cur=v; st=i
            else: cur+=v
            if cur>bv: bv=cur;bb=st;be=i
        if bv<=0: break
        segs.append((bb,be,float(bv))); xx[bb:be+1]=-1e9
    return segs
segs=kadane_all(s)
def maxseg(x):
    cur=0.0;bv=-1e18
    for v in x:
        cur = v if cur<=0 else cur+v
        if cur>bv: bv=cur
    return bv
null=np.array([maxseg(np.roll(s,int(rng.integers(1,L)))) for _ in range(NS)])
res={'baseline_quantile':QB,'baseline_z':base,'n_perm':NS,'seed':seed,'segments':[]}
for (a,b,v) in segs[:6]:
    ra=[int(x) for x in pA[a:b+1] if x>0]; rb=[int(x) for x in pB[a:b+1] if x>0]
    nx=int((null>=v).sum())
    res['segments'].append({'c0':int(a),'c1':int(b),'score':v,'ncol':int(b-a+1),
      'refA_start':(min(ra) if ra else None),'refA_end':(max(ra) if ra else None),
      'refB_start':(min(rb) if rb else None),'refB_end':(max(rb) if rb else None),
      'nA':len(ra),'nB':len(rb),'mean_z':float(z[a:b+1].mean()),
      'n_exceed':nx,'p_circshift':float(max(nx/NS,1.0/NS))})
res['null_mean']=float(null.mean()); res['null_q95']=float(np.quantile(null,0.95))
print(json.dumps(res,indent=1))
json.dump(res,open('out/segments_q%s.json'%str(QB).replace('.',''),'w'),indent=1)
