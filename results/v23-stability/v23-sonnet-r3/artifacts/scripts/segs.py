import numpy as np,sys
aln=sys.argv[1]
z=np.load('aln/colstats_%s.npz'%aln,allow_pickle=True)
obs,nulls,gA,gB,pA,pB=z['obs'],z['nulls'],z['gapA'],z['gapB'],z['posA'],z['posB']
occ=np.maximum(1-gA,1-gB)
sc=((occ>=0.25)|(pA>0)|(pB>0))
first=np.where(pA>=140)[0][0]
cols=np.array([j for j in np.where(sc)[0] if j>=first])
ex=(obs-np.median(nulls,axis=0))[cols]
def segs(s,k):
    s=s.copy();out=[]
    for _ in range(k):
        best=-1e9;cur=0;st=0;bs=be=None
        for i,v in enumerate(s):
            if cur<=0: cur=0;st=i
            cur+=v
            if cur>best and v>-1e8: best=cur;bs=st;be=i
        if best<=0: break
        out.append((best,bs,be));s[bs:be+1]=-1e9
    return out
for q in (50,75):
    base=np.percentile(ex,q);s=ex-base
    print('baseline pct',q,'value %.3f'%base)
    for sc_,a,b in segs(s,6):
        ca,cb=cols[a],cols[b]
        ra=pA[ca:cb+1][pA[ca:cb+1]>0];rb=pB[ca:cb+1][pB[ca:cb+1]>0]
        print('  score %.2f ncols %d refA %s refB %s meanEx %.3f'%(sc_,b-a+1,(ra.min(),ra.max()) if len(ra) else None,(rb.min(),rb.max()) if len(rb) else None,ex[a:b+1].mean()))
