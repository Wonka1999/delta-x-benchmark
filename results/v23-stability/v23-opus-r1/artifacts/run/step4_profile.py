import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import read_fa, refmap
HMM_AA = list("ACDEFGHIKLMNPQRSTVWY")
def parse_hmm(p):
    lines=open(p).read().split('\n')
    i=0
    while not lines[i].startswith('HMM '): i+=1
    i+=2
    if lines[i].strip().startswith('COMPO'): i+=1
    i+=2
    em=[]
    while i < len(lines):
        l=lines[i]
        if l.strip()=='//' : break
        parts=l.split()
        if len(parts)>=21 and parts[0].isdigit():
            v=np.array([float(x) if x!='*' else np.inf for x in parts[1:21]])
            em.append(np.exp(-v))
        i+=3
    return np.array(em)
def colmap(alnfile):
    S=read_fa(alnfile); seqs=list(S.values()); L=len(seqs[0])
    nz=np.zeros(L,dtype=bool)
    for s in seqs:
        arr=np.frombuffer(s.encode(),dtype=np.uint8)
        nz |= (arr != ord('-'))
    return np.where(nz)[0]   # joint col index (0-based) of each match state
EA=parse_hmm(sys.argv[1]); EB=parse_hmm(sys.argv[2])
cA=colmap(sys.argv[3]); cB=colmap(sys.argv[4])
print('matchA',EA.shape,'colsA',len(cA),'matchB',EB.shape,'colsB',len(cB))
L=1783
PA=np.full((L,20),np.nan); PB=np.full((L,20),np.nan)
PA[cA]=EA[:len(cA)]; PB[cB]=EB[:len(cB)]
ok=~np.isnan(PA[:,0]) & ~np.isnan(PB[:,0])
sk=np.full(L,np.nan)
pa=PA[ok]; pb=PB[ok]
pa=pa/pa.sum(1,keepdims=True); pb=pb/pb.sum(1,keepdims=True)
m=0.5*(pa+pb)
def kl(p,m): return (p*np.log2(p/m)).sum(1)
sk[ok]=0.5*kl(pa,m)+0.5*kl(pb,m)
np.savez(sys.argv[5], hmm_jsd=sk, ok=ok)
S=read_fa(sys.argv[6]); refA=refmap(S['mTdT|P09838'])
LA=int(refA.max()); v=np.zeros(LA)
for j,p in enumerate(refA):
    if p>0 and ok[j]: v[p-1]=sk[j]
rng=np.random.default_rng(int(sys.argv[7]))
def winmean(x,w):
    c=np.concatenate([[0],np.cumsum(x)]); return (c[w:]-c[:-w])/w
nperm=10000
for w in (9,15,21,31):
    obs=winmean(v,w); o=obs.max(); i=int(obs.argmax())
    nm=np.array([winmean(rng.permutation(v),w).max() for _ in range(nperm)])
    print('w=%d best=%d-%d val=%.4f p=%.5f'%(w,i+1,i+w,o,(1+(nm>=o).sum())/(1+nperm)))
wm=winmean(v,21); order=np.argsort(-wm)[:8]
print('top21:',[(int(i+1),int(i+21),round(float(wm[i]),4)) for i in order])
# value restricted to the nominated span 378-397
for (s,e) in [(378,397),(378,398),(384,405)]:
    sub=v[s-1:e]; print('span %d-%d mean=%.4f'%(s,e,sub.mean()))
    nm=np.array([winmean(rng.permutation(v),e-s+1).max() for _ in range(2000)])
    print('   perm p (vs max-window null, 2000 perms) = %.5f'%((1+(nm>=sub.mean()).sum())/2001))
