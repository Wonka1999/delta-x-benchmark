import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
alnp=sys.argv[1]; SEED=int(sys.argv[2]); outnpz=sys.argv[3]
rng=np.random.default_rng(SEED)
S=read_fa(alnp); names=list(S.keys())
seen=set(); An=[];Bn=[]
for n in names:
    if n.startswith('TDT|'):
        a=n.split('|')[1]
        if a in seen: continue
        seen.add(a); An.append(n)
for n in names:
    if n.startswith('POLM|'):
        a=n.split('|')[1]
        if a in seen: continue
        seen.add(a); Bn.append(n)
for n in ('hPolmu|Q9NP87','mPolmu|Q9JIW4'):
    if n in S and n.split('|')[1] not in seen: seen.add(n.split('|')[1]); Bn.append(n)
MA=encode([S[n] for n in An]); MB=encode([S[n] for n in Bn])
nA,L=MA.shape; nB=MB.shape[0]
def ctab(M):
    C=np.zeros((21,M.shape[1]))
    for a in range(21): C[a]=(M==a).sum(0)
    return C
def balacc(trA,trB,teA,teB,alpha=0.5):
    pA=(ctab(trA)+alpha); pA/=pA.sum(0)
    pB=(ctab(trB)+alpha); pB/=pB.sum(0)
    assignA = pA>pB                      # 21 x L boolean: letter predicted as class A
    qA=ctab(teA); qA/=np.maximum(qA.sum(0),1e-12)
    qB=ctab(teB); qB/=np.maximum(qB.sum(0),1e-12)
    tprA=(qA*assignA).sum(0); tprB=(qB*(~assignA)).sum(0)
    return 0.5*(tprA+tprB)
NREP=200
obs=np.zeros((NREP,L)); nul=np.zeros((NREP,L))
for r in range(NREP):
    pa=rng.permutation(nA); pb=rng.permutation(nB)
    a1,a2=pa[:nA//2],pa[nA//2:]; b1,b2=pb[:nB//2],pb[nB//2:]
    obs[r]=balacc(MA[a1],MB[b1],MA[a2],MB[b2])
    # within-A null: quarter-split of A vs A
    q=rng.permutation(nA); n4=nA//4
    nul[r]=balacc(MA[q[:n4]],MA[q[n4:2*n4]],MA[q[2*n4:3*n4]],MA[q[3*n4:4*n4]])
BA=obs.mean(0); BAnull=nul.mean(0); nul95=np.quantile(nul,0.95,axis=0)
ex=BA-nul95
refA=refmap(S['mTdT|P09838']); LA=int(refA.max())
v=np.zeros(LA)
for j,p in enumerate(refA):
    if p>0: v[p-1]=ex[j]
np.savez(outnpz, BA=BA, BAnull=BAnull, nul95=nul95, ex=ex, vA=v)
def winmean(x,w):
    c=np.concatenate([[0],np.cumsum(x)]); return (c[w:]-c[:-w])/w
nperm=10000
for w in (5,9,15,21,31,41):
    o=winmean(v,w); mx=o.max(); i=int(o.argmax())
    nm=np.array([winmean(rng.permutation(v),w).max() for _ in range(nperm)])
    print('w=%d best=%d-%d val=%.4f p=%.5f'%(w,i+1,i+w,mx,(1+(nm>=mx).sum())/(1+nperm)))
wm=winmean(v,21); order=np.argsort(-wm)[:8]
print('top21:',[(int(i+1),int(i+21),round(float(wm[i]),4)) for i in order])
for (s,e) in [(378,397),(378,398)]:
    sub=v[s-1:e]; w=e-s+1
    nm=np.array([winmean(rng.permutation(v),w).max() for _ in range(5000)])
    print('span %d-%d mean=%.4f perm_p=%.5f'%(s,e,sub.mean(),(1+(nm>=sub.mean()).sum())/5001))
print('mean BA obs over refA span 378-397:', float(np.mean([BA[j] for j,p in enumerate(refA) if p and 378<=p<=397])))
print('mean BAnull95 same:', float(np.mean([nul95[j] for j,p in enumerate(refA) if p and 378<=p<=397])))
print('genome-wide mean ex:', float(v.mean()))
