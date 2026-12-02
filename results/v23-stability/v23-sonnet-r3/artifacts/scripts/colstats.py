import sys,numpy as np
sys.path.insert(0,'scripts')
from common import *
aln,out=sys.argv[1],sys.argv[2]
names,grp,mat,d=load(aln)
ia,ib=refrows(names)
A=mat[grp=='A'];B=mat[grp=='B']
rng=np.random.default_rng(20261201)
obs=jsd(counts(A),counts(B))
P=50;nulls=[]
for p in range(P):
    for G in (A,B):
        perm=rng.permutation(len(G));h=len(G)//2
        nulls.append(jsd(counts(G[perm[:h]]),counts(G[perm[h:2*h]])))
nulls=np.array(nulls)
gapA=(A==20).mean(0);gapB=(B==20).mean(0)
np.savez(out,obs=obs,nulls=nulls,gapA=gapA,gapB=gapB,posA=refpos(mat[ia]),posB=refpos(mat[ib]),
 resA=np.array(list(AA))[mat[ia]],resB=np.array(list(AA))[mat[ib]],nA=len(A),nB=len(B),ianame=names[ia],ibname=names[ib])
print('L',mat.shape[1],'nA',len(A),'nB',len(B),'refA',names[ia],'refB',names[ib])
print('obs median',np.median(obs),'null median',np.median(nulls),'frac obs>null99',(obs>np.quantile(nulls,.99,axis=0)).mean())
