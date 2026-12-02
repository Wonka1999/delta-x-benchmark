import numpy as np,json,sys
seed=int(sys.argv[1]); rng=np.random.default_rng(seed)
d=np.load('out/stats_fftnsi.npz',allow_pickle=True); m=np.load('out/map.npz',allow_pickle=True)
z=d['z'].copy(); pA=m['pA']; pB=m['pB']; scor=m['scor']
L=len(z)
base=np.median(z[scor])
print('median z over scorable cols',round(float(base),3),'mean',round(float(z[scor].mean()),3))
s=np.where(scor,z-base,0.0)   # score only at scorable columns
# maximal scoring segments (greedy, Ruzzo-Tompa)
def ruzzo_tompa(x):
    segs=[];cur=None;tot=0
    i=0
    # simple O(n^2) on top candidates: use RT
    best=[];L=len(x)
    start=0;run=0.0;mx=-1e18;mxi=-1;segs=[]
    # Kadane repeated with masking
    xx=x.copy()
    for _ in range(12):
        cur=0;bs=0;bb=0;be=0;bv=-1e18
        st=0
        for i,v in enumerate(xx):
            if cur<=0: cur=v; st=i
            else: cur+=v
            if cur>bv: bv=cur;bb=st;be=i
        if bv<=0: break
        segs.append((bb,be,bv))
        xx[bb:be+1]=-1e9
    return segs
segs=ruzzo_tompa(s)
print('top maximal-scoring segments (col_start,col_end,score, refA span, refB span, ncols):')
out=[]
for (a,b,v) in segs[:8]:
    ra=[int(x) for x in pA[a:b+1] if x>0]; rb=[int(x) for x in pB[a:b+1] if x>0]
    out.append(dict(c0=int(a),c1=int(b),score=float(v),
        refA=(min(ra),max(ra)) if ra else None, refB=(min(rb),max(rb)) if rb else None,
        ncol=int(b-a+1), nA=len(ra), nB=len(rb), meanz=float(z[a:b+1].mean())))
    print(out[-1])
json.dump(out,open('out/segments.json','w'),indent=1)
# spatial enrichment null: circular shift of the per-column z vector, preserving autocorrelation
def maxseg_score(x):
    cur=0;bv=-1e18
    for v in x:
        cur = v if cur<=0 else cur+v
        if cur>bv: bv=cur
    return bv
NS=10000
obsmax=segs[0][2]
null=np.empty(NS)
for i in range(NS):
    k=rng.integers(1,L)
    null[i]=maxseg_score(np.roll(s,k))
p=(null>=obsmax).mean()
print('obs max-segment score',round(obsmax,2),'null mean',round(float(null.mean()),2),
      'null 95th',round(float(np.quantile(null,0.95)),2),'p_circshift',max(p,1.0/NS),'exceed',int((null>=obsmax).sum()))
json.dump({'obs_max_segment_score':float(obsmax),'null_mean':float(null.mean()),
 'null_q95':float(np.quantile(null,0.95)),'n_perm':NS,'n_exceed':int((null>=obsmax).sum()),
 'p_value':float(max(p,1.0/NS)),'seed':seed,'baseline_median_z':float(base)},
 open('out/enrichment.json','w'),indent=1)
