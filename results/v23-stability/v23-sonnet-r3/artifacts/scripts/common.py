import numpy as np
AA='ACDEFGHIKLMNPQRSTVWY-'
IDX={c:i for i,c in enumerate(AA)}
def rd(p):
    out={};h=None
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): h=l[1:];out[h]=[]
        elif h: out[h].append(l)
    return {k:''.join(v) for k,v in out.items()}
def load(aln):
    d=rd(aln)
    names=list(d)
    grp=np.array([n[0] for n in names])
    mat=np.array([[IDX.get(c,20) for c in d[n].upper()] for n in names],dtype=np.int8)
    return names,grp,mat,d
def refrows(names):
    ia=[i for i,n in enumerate(names) if 'P09838' in n]
    ib=[i for i,n in enumerate(names) if 'Q9NP87' in n]
    return ia[0],ib[0]
def refpos(row):
    pos=np.zeros(len(row),dtype=int);k=0
    for j,c in enumerate(row):
        if c!=20: k+=1;pos[j]=k
    return pos
def counts(mat_idx):
    # mat_idx: (n,L) int8 -> (L,21)
    L=mat_idx.shape[1];c=np.zeros((L,21))
    for s in range(21): c[:,s]=(mat_idx==s).sum(0)
    return c
def jsd(ca,cb):
    pa=(ca+1/21)/(ca.sum(1,keepdims=True)+1);pb=(cb+1/21)/(cb.sum(1,keepdims=True)+1)
    m=0.5*(pa+pb)
    kl=lambda p,q:(p*np.log2(p/q)).sum(1)
    return 0.5*kl(pa,m)+0.5*kl(pb,m)
