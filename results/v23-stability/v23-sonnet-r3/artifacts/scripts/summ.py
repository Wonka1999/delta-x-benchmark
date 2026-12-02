import sys,json
sys.path.insert(0,'scripts')
from pdbparse import *
R=refs()
rows=[('1JMS','A','mTdT'),('4I27','A','mTdT'),('4I2A','A','mTdT'),('4QZ9','A','mTdT'),('5D49','A','mTdT'),
('4M04','A','hPolmu'),('4LZD','A','hPolmu'),('4LZG','A','hPolmu'),('5TWQ','A','hPolmu'),('7KTN','A','hPolmu'),('6AEC','A','hPolmu'),('2IHM','A','hPolmu'),('2IHM','B','hPolmu')]
out=[]
for pid,ch,ref in rows:
    seq,obs=parse('pdb/%s.pdb'%pid,ch);r=R[ref]
    ms=nw(seq,r);os_=''.join(T3.get(o[0],'X') for o in obs);mo=nw(os_,r)
    ids=sum(1 for i,j in enumerate(ms) if j>=0 and seq[i]==r[j])/max(1,sum(1 for j in ms if j>=0))
    rs=sorted(j+1 for j in ms if j>=0);ro=sorted(j+1 for j in mo if j>=0)
    def runs(x):
        o=[]
        for v in x:
            if o and v==o[-1][1]+1: o[-1][1]=v
            else: o.append([v,v])
        return o
    print(pid,ch,ref,'SEQRES len',len(seq),'obs',len(obs),'identity to ref %.3f'%ids,'SEQRES ref-runs',runs(rs),'observed ref-runs',runs(ro))
