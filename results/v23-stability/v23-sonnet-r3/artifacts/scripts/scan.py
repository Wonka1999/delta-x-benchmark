import numpy as np,sys
aln=sys.argv[1]
z=np.load('aln/colstats_%s.npz'%aln,allow_pickle=True)
obs,nulls,gA,gB,pA,pB=z['obs'],z['nulls'],z['gapA'],z['gapB'],z['posA'],z['posB']
occ=np.maximum(1-gA,1-gB)
sc=((occ>=0.25)|(pA>0)|(pB>0))
first=np.where(pA>=140)[0][0]
cols=np.array([j for j in np.where(sc)[0] if j>=first])
ex=(obs-np.median(nulls,axis=0))[cols]
rng=np.random.default_rng(7)
perms=[rng.permutation(ex) for _ in range(1000)]
def rm(x,w): c=np.cumsum(np.insert(x,0,0));return (c[w:]-c[:-w])/w
for w in (1,5,9,15,21,31,51):
    r=rm(ex,w);mx=r.max()
    nm=np.array([rm(p,w).max() for p in perms]);thr=np.quantile(nm,.95)
    p=(1+(nm>=mx).sum())/1001
    hit=np.where(r>thr)[0]
    runs=[];
    for h in hit:
        if runs and h<=runs[-1][1]+1: runs[-1][1]=h
        else: runs.append([h,h])
    desc=[]
    for a,b in runs:
        ca,cb=cols[a],cols[b+w-1]
        ra=pA[ca:cb+1][pA[ca:cb+1]>0];rb=pB[ca:cb+1][pB[ca:cb+1]>0]
        desc.append('A%d-%d/B%d-%d'%(ra.min(),ra.max(),rb.min(),rb.max()) if len(ra) and len(rb) else 'x')
    print(aln,'w',w,'max %.3f thr95 %.3f p %.4f'%(mx,thr,p),desc)
