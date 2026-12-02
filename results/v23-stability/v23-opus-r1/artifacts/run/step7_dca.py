import numpy as np, json
cols=np.load('results/dca_cols.npy'); refA=np.load('results/dca_refA.npy')
f='results/dca_A/MFDCA_apc_fn_scores_subA.trim.txt'
I=[];J=[];V=[]
for l in open(f):
    l=l.strip()
    if not l or l.startswith('#'): continue
    p=l.split()
    try: i,j,v=int(p[0]),int(p[1]),float(p[2])
    except: continue
    I.append(i);J.append(j);V.append(v)
I=np.array(I);J=np.array(J);V=np.array(V)
L=len(cols)
S=np.zeros((L,L)); S[I-1,J-1]=V; S=S+S.T
sep=np.abs(np.subtract.outer(np.arange(L),np.arange(L)))
mask=sep>=5
strength=np.array([np.sort(S[k][mask[k]])[-10:].mean() for k in range(L)])
LA=510; v=np.zeros(LA); seen=np.zeros(LA,bool)
for k in range(L):
    p=int(refA[k])
    if p>0: v[p-1]=strength[k]; seen[p-1]=True
rng=np.random.default_rng(20261201)
def winmean(x,w):
    c=np.concatenate([[0],np.cumsum(x)]); return (c[w:]-c[:-w])/w
out={}
for w in (9,21,31):
    o=winmean(v,w); mx=float(o.max()); i=int(o.argmax())
    nm=np.array([winmean(rng.permutation(v),w).max() for _ in range(10000)])
    out['w%d'%w]=dict(best_start=i+1,best_end=i+w,value=mx,p=float((1+(nm>=mx).sum())/10001),null_q95=float(np.quantile(nm,0.95)))
s,e=378,398
val=float(v[s-1:e].mean())
nm=np.array([winmean(rng.permutation(v),e-s+1).max() for _ in range(10000)])
out['span_378_398']=dict(value=val,p=float((1+(nm>=val).sum())/10001),null_q95=float(np.quantile(nm,0.95)),null_mean=float(nm.mean()))
out['n_pairs']=int(len(V)); out['L_trimmed']=int(L); out['nseq']=322
out['depth_per_position']=322/float(L)
json.dump(out,open('results/dca.json','w'),indent=1)
print(json.dumps(out,indent=1))
