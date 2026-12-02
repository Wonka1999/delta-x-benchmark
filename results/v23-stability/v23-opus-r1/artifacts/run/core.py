import sys, json, numpy as np
AA = "ACDEFGHIKLMNPQRSTVWY-"
IDX = {c:i for i,c in enumerate(AA)}
def read_fa(p):
    d={}; n=None
    for l in open(p):
        l=l.rstrip()
        if not l: continue
        if l[0]=='>': n=l[1:]; d[n]=[]
        else: d[n].append(l)
    return {k:''.join(v).upper() for k,v in d.items()}

def encode(seqs):
    M = np.full((len(seqs), len(seqs[0])), IDX['-'], dtype=np.int8)
    for i,s in enumerate(seqs):
        for j,c in enumerate(s):
            M[i,j] = IDX.get(c, IDX['-'])
    return M

def counts(M):
    # M: n x L ints -> 21 x L counts
    L = M.shape[1]
    C = np.zeros((21, L), dtype=np.float64)
    for a in range(21):
        C[a] = (M==a).sum(axis=0)
    return C

def jsd(CA, CB):
    pa = CA / np.maximum(CA.sum(axis=0), 1e-12)
    pb = CB / np.maximum(CB.sum(axis=0), 1e-12)
    m = 0.5*(pa+pb)
    def kl(p,m):
        with np.errstate(divide='ignore', invalid='ignore'):
            t = np.where(p>0, p*np.log2(p/np.maximum(m,1e-300)), 0.0)
        return t.sum(axis=0)
    return 0.5*kl(pa,m) + 0.5*kl(pb,m)

def refmap(aln_seq):
    """alignment column -> 1-based residue index in that sequence, or 0 if gap"""
    out = np.zeros(len(aln_seq), dtype=np.int32); k=0
    for j,c in enumerate(aln_seq):
        if c!='-': k+=1; out[j]=k
    return out
