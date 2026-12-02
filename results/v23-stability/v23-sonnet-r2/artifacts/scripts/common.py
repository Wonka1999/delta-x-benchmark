import numpy as np
AA='ACDEFGHIKLMNPQRSTVWY'
def rd(p):
    names,seqs=[],[]
    for l in open(p):
        l=l.rstrip()
        if l.startswith('>'): names.append(l[1:]); seqs.append([])
        elif names: seqs[-1].append(l)
    return names,[''.join(s) for s in seqs]
REFA=open('data/refs.fasta').read().split('>')[1].split('\n',1)[1].replace('\n','')
def load_aln(p, hmm=False):
    names,seqs=rd(p)
    ia=[i for i,s in enumerate(seqs) if s.replace('-','').replace('.','').upper()==REFA][0]
    ib=[i for i,n in enumerate(names) if n.startswith('hPolmu')][0]
    return names,seqs,ia,ib
def refmaps(seqs,ia,ib,matchonly=False):
    """column -> ref position for A (mTdT) and B (hPolmu); match columns only if matchonly (hmmalign)"""
    mA,mB={},{}; a=b=0
    for c,(x,y) in enumerate(zip(seqs[ia],seqs[ib])):
        if x not in '-.': a+=1; 
        if y not in '-.': b+=1
        if x not in '-.' and (not matchonly or x.isupper()): mA[c]=a
        if y not in '-.' and (not matchonly or y.isupper()): mB[c]=b
    return mA,mB
def wmeans(v,w):
    c=np.concatenate([[0.0],np.cumsum(v,dtype=np.float64)]); return (c[w:]-c[:-w])/w
