import numpy as np, sys
d=np.load('aln/auto.npz'); obs=d['obs']; q=d['nullq']; gA=d['gapA']; gB=d['gapB']
def rd(p):
    names, seqs = [], []
    for l in open(p):
        l=l.rstrip()
        if l.startswith('>'): names.append(l[1:]); seqs.append([])
        elif names: seqs[-1].append(l)
    return names,[''.join(s).upper() for s in seqs]
names,seqs=rd('logs/mafft_auto.stdout')
refA=open('data/refs.fasta').read().split('>')[1].split('\n',1)[1].replace('\n','')
ia=[i for i,s in enumerate(seqs) if s.replace('-','')==refA][0]
ib=[i for i,n in enumerate(names) if n.startswith('hPolmu')][0]
print(names[ia],names[ib])
cA=[];cB=[]
a=b=0
mapA={};mapB={}
for c,(x,y) in enumerate(zip(seqs[ia],seqs[ib])):
    if x!='-': a+=1; mapA[c]=a
    if y!='-': b+=1; mapB[c]=b
nongap=1-(gA*322+gB*167)/489
print('cols with nongap>=0.1',(nongap>=0.1).sum(),'>=0.5',(nongap>=0.5).sum())
sc=[c for c in range(len(obs)) if nongap[c]>=0.1]
print('frac nullq>=.95 among scorable',np.mean(q[sc]>=0.95), 'median obs',np.median(obs[sc]))
# profile along mTdT residues, 10-col bins
import collections
for start in range(0,len(obs),40):
    cs=range(start,min(start+40,len(obs)))
    ra=[mapA[c] for c in cs if c in mapA]; rb=[mapB[c] for c in cs if c in mapB]
    print(start, 'A',(min(ra),max(ra)) if ra else None,'B',(min(rb),max(rb)) if rb else None,'meanJSD %.3f'%obs[list(cs)].mean(),'gapA %.2f gapB %.2f'%(gA[list(cs)].mean(),gB[list(cs)].mean()),'q>=.95 %.2f'%(q[list(cs)]>=.95).mean())
