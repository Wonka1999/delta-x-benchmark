import sys,numpy as np,collections
sys.path.insert(0,'scripts')
from common import *
for n in ('linsi','ginsi','auto'):
    names,grp,mat,d=load('aln/%s.fasta'%n);ia,ib=refrows(names);pa,pb=refpos(mat[ia]),refpos(mat[ib])
    cs=[int(np.where(pa==377)[0][0]),int(np.where(pa==398)[0][0]),int(np.where(pb==362)[0][0]),int(np.where(pb==382)[0][0])]
    c0,c1=min(cs),max(cs);L=(mat[:,c0:c1+1]!=20).sum(1)
    for g in 'AB':
        v=L[grp==g];print(n,g,'cols',c0+1,c1+1,'mean %.2f median %.1f'%(v.mean(),np.median(v)),sorted(collections.Counter(v.tolist()).items()))
