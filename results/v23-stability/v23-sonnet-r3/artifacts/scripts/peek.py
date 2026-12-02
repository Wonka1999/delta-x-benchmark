import numpy as np,sys
z=np.load('aln/colstats_linsi.npz',allow_pickle=True)
obs,nulls,gA,gB,pA,pB=z['obs'],z['nulls'],z['gapA'],z['gapB'],z['posA'],z['posB']
occ=np.maximum(1-gA,1-gB)
sc=(occ>=0.25)|(pA>0)|(pB>0)
print('scorable cols',sc.sum(),'with refA',(pA>0).sum(),'refB',(pB>0).sum(),'both',((pA>0)&(pB>0)).sum())
ex=obs-np.median(nulls,axis=0)
# profile along refA positions in blocks of 20
for s in range(1,511,20):
    m=(pA>=s)&(pA<s+20)
    mb=pB[m&(pB>0)]
    print('mTdT %3d-%3d'%(s,s+19),'meanJSD %.3f excess %.3f nullQ99 %.3f gapA %.2f gapB %.2f'%(obs[m].mean(),ex[m].mean(),np.quantile(nulls[:,m],.99),gA[m].mean(),gB[m].mean()),'hPolmu',(mb.min(),mb.max()) if len(mb) else None)
