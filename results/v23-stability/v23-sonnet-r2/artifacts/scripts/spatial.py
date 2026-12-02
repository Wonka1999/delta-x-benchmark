import numpy as np, sys
aln=sys.argv[1]; npz=sys.argv[2]; seed=int(sys.argv[3])
rng=np.random.default_rng(seed)
d=np.load(npz); obs=d['obs']; gA=d['gapA']; gB=d['gapB']
ng=1-(gA*322+gB*167)/489
sc=np.where(ng>=0.1)[0]; e=obs[sc]; n=len(sc)
print('scorable cols',n)
def wm(v,w):
    c=np.concatenate([[0],np.cumsum(v)]); return (c[w:]-c[:-w])/w
res={}
for w in [1,2,3,5,8,10,15,20,30,40]:
    o=wm(e,w); mx=o.max(); loc=o.argmax()
    P=10000; cnt=0
    for _ in range(P):
        if wm(rng.permutation(e),w).max()>=mx: cnt+=1
    p=(cnt+1)/(P+1)
    print(w,'max window mean %.4f at scorable idx %d-%d (aln cols %d-%d) p=%.4f'%(mx,loc,loc+w-1,sc[loc],sc[loc+w-1],p))
