import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
npz = np.load(sys.argv[1]); SEED=int(sys.argv[2]); rng=np.random.default_rng(SEED)
D=npz['D']; null95=npz['null95']; excess=npz['excess']; occA=npz['occA']; occB=npz['occB']
refA=npz['refA']; refB=npz['refB']
LA=int(refA.max()); LB=int(refB.max())
print("LA(mTdT)",LA,"LB(hPolmu)",LB)
def proj(vec, ref, L):
    out=np.zeros(L)
    for j,p in enumerate(ref):
        if p>0: out[p-1]=vec[j]
    return out
eA = proj(excess, refA, LA)
occdiff = np.abs(occA-occB)
oA = proj(occdiff, refA, LA)
def winmean(v,w):
    if w==1: return v.copy()
    c=np.concatenate([[0],np.cumsum(v)])
    return (c[w:]-c[:-w])/w
def scan(v, ws, nperm=10000):
    res={}
    perms=np.array([rng.permutation(v) for _ in range(nperm)])
    for w in ws:
        obs=winmean(v,w); o=obs.max(); i=int(obs.argmax())
        nullmax=np.array([winmean(perms[r],w).max() for r in range(nperm)])
        p=(1+ (nullmax>=o).sum())/(1+nperm)
        res[w]=dict(obs_max=float(o), start=i+1, end=i+w, p=float(p),
                    null_mean=float(nullmax.mean()), null_q95=float(np.quantile(nullmax,0.95)))
    return res, perms
ws=[1,3,5,9,15,21,31,41,51,75,101]
rA_,permsA = scan(eA, ws)
print("=== JSD-excess, refA frame (mTdT P09838) ===")
for w in ws: print(w, rA_[w])
rO_,permsO = scan(oA, ws)
print("=== |occA-occB|, refA frame ===")
for w in ws: print(w, rO_[w])
np.savez('work_scan.npz', eA=eA, oA=oA)
# top windows w=21 for eA and oA
for nm,v in (("eA",eA),("oA",oA)):
    wm=winmean(v,21); order=np.argsort(-wm)[:12]
    print(nm,"top21 windows:", [(int(i+1),int(i+21),round(float(wm[i]),4)) for i in order])
