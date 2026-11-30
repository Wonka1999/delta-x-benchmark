import numpy as np
AA='ACDEFGHIKLMNPQRSTVWY'; IDX={a:i for i,a in enumerate(AA)}
def rd(f):
    d={};k=None
    for l in open(f):
        l=l.strip()
        if l.startswith('>'):k=l[1:];d[k]=[]
        elif k is not None:d[k].append(l)
    return {k:''.join(v) for k,v in d.items()}
def load_aln(path,labels='aln/labels.tsv'):
    d=rd(path); lab=dict(l.rstrip('\n').split('\t') for l in open(labels))
    names=list(d); L=len(d[names[0]])
    X=np.full((len(names),L),20,dtype=np.int8)
    for i,n in enumerate(names):
        s=d[n].upper()
        for j,c in enumerate(s): X[i,j]=IDX.get(c,20)
    y=np.array([lab[n] for n in names])
    return names,X,y,d
def refrows(names,d,refs='data/refs.fasta'):
    r=rd(refs); out={}
    for key in ['mTdT|P09838','hPolmu|Q9NP87']:
        tgt=r[key]
        for n in names:
            if d[n].replace('-','').upper()==tgt: out[key]=n;break
    return out
def posmap(row):
    """alignment col -> 1-based residue index (0 if gap)"""
    m=np.zeros(len(row),dtype=int);k=0
    for j,c in enumerate(row):
        if c!='-': k+=1; m[j]=k
    return m
def weights(X,thr=0.8):
    n=X.shape[0]; w=np.zeros(n)
    ng=(X!=20)
    for i in range(n):
        both=ng&ng[i]; same=((X==X[i])&both).sum(1); tot=both.sum(1)
        ident=same/np.maximum(tot,1)
        w[i]=1.0/max((ident>=thr).sum(),1)
    return w
def freqs(X,w,lam=1.0):
    """weighted residue freqs per column with uniform pseudocount; returns (L,20), occupancy"""
    n,L=X.shape; F=np.zeros((L,20)); 
    for a in range(20): F[:,a]=((X==a)*w[:,None]).sum(0)
    tot=F.sum(1); occ=tot/max(w.sum(),1e-9)
    F=(F+lam/20)/(tot[:,None]+lam)
    return F,occ
def jsd(P,Q):
    M=(P+Q)/2
    def kl(a,b): return (a*np.log2(a/b)).sum(-1)
    return 0.5*kl(P,M)+0.5*kl(Q,M)
