import sys, numpy as np, json
aln, out, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
def rd(p):
    n=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s.append([])
        elif l: s[-1].append(l)
    return n,[''.join(x) for x in s]
names,seqs=rd(aln)
ncol=len(seqs[0]); AA='ACDEFGHIKLMNPQRSTVWY-'; idx={c:i for i,c in enumerate(AA)}
M=np.array([[idx.get(c.upper(),20) for c in s] for s in seqs],dtype=np.int8)
lab=np.array([n.split('__')[0] for n in names])
A=np.where(lab=='A')[0]; B=np.where(lab=='B')[0]
def find(sub): return [i for i,n in enumerate(names) if sub in n][0]
iA=find('P09838'); iB=find('Q9NP87')
def pos_map(i):
    p=np.zeros(ncol,int); k=0
    for c in range(ncol):
        if M[i,c]!=20: k+=1; p[c]=k
    return p
pA=pos_map(iA); pB=pos_map(iB)
def freq(rows):
    f=np.zeros((ncol,21))
    for a in range(21): f[:,a]=(M[rows]==a).sum(0)
    return f
def jsd(f,g,pc=0.5):
    f=f+pc*np.ones(21)/21; g=g+pc*np.ones(21)/21
    f=f/f.sum(-1,keepdims=True); g=g/g.sum(-1,keepdims=True); m=(f+g)/2
    kl=lambda x,y:(x*np.log2(x/y)).sum(-1)
    return 0.5*kl(f,m)+0.5*kl(g,m)
obs=jsd(freq(A),freq(B))
rng=np.random.default_rng(seed)
nB=len(B); h=nB//2
null=[]
for r in range(200):
    for G in (A,B):
        sub=rng.permutation(G)[:2*h]   # size-matched to B halves
        null.append(jsd(freq(sub[:h]),freq(sub[h:2*h])))
null=np.array(null)  # (400,ncol)
nullmed=np.median(null,0); nullq=(null<obs[None,:]).mean(0)
gapA=(M[A]==20).mean(0); gapB=(M[B]==20).mean(0)
np.savez(out,obs=obs,nullmed=nullmed,nullq=nullq,null95=np.quantile(null,.95,axis=0),pA=pA,pB=pB,gapA=gapA,gapB=gapB,ncol=ncol,
         fA=freq(A),fB=freq(B))
print('ncol',ncol,'nA',len(A),'nB',len(B),'refA',iA,'refB',iB,'frac cols nullq>0.95',float((nullq>0.95).mean()),'median obs',float(np.median(obs)),'median nullmed',float(np.median(nullmed)))
