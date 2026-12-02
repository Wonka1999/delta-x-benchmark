import sys,numpy as np
sys.path.insert(0,'scripts'); from common import *
names,seqs,ia,ib=load_aln('logs/mafft_linsi.stdout'); mA,mB=refmaps(seqs,ia,ib)
d=np.load('aln/linsi.npz'); gA,gB=d['gapA'],d['gapB']; obs=d['obs']
c1,c2=944,992
print('c1,c2 0-based',c1,c2,'refA',mA.get(c1),mA.get(c2))
for c in list(range(c1-12,c1+3))+list(range(c2-3,c2+14)):
    print(c,'gapA %.2f gapB %.2f JSD %.2f'%(gA[c],gB[c],obs[c]),'A',mA.get(c),'B',mB.get(c),seqs[ia][c],seqs[ib][c])
