import json,sys,numpy as np
ALN=sys.argv[1]; OUT=sys.argv[2]; SEED=int(sys.argv[3]); NSPLIT=int(sys.argv[4])
rng=np.random.default_rng(SEED)
def rd(p):
    d={};n=None;o=[]
    for l in open(p):
        l=l.rstrip()
        if l.startswith('>'): n=l[1:]; d[n]=[];o.append(n)
        elif n: d[n].append(l)
    return {k:''.join(v).upper() for k,v in d.items()},o
aln,order=rd(ALN)
g=json.load(open('out/groups.json'))
AA='ACDEFGHIKLMNPQRSTVWY-'
idx={c:i for i,c in enumerate(AA)}
names=[n for n in order]
L=len(aln[names[0]])
M=np.full((len(names),L),20,dtype=np.int8)
for i,n in enumerate(names):
    s=aln[n]
    M[i]=[idx.get(c,20) for c in s]
grp=np.array([g[n] for n in names])
iA=np.where(grp=='A')[0]
iB=np.where((grp=='B')|(grp=='B_ref'))[0]
# Henikoff position-based weights computed on each group's own columns
def henikoff(rows):
    sub=M[rows]
    w=np.zeros(len(rows))
    for c in range(L):
        col=sub[:,c]
        vals,cnt=np.unique(col,return_counts=True)
        if len(vals)<2: continue
        m=dict(zip(vals,cnt))
        w+= np.array([1.0/(len(vals)*m[x]) for x in col])
    w=w/w.sum()*len(rows)
    return w
wA=henikoff(iA); wB=henikoff(iB)
def freqs(rows,w):
    F=np.zeros((L,21))
    sub=M[rows]
    for k in range(21):
        F[:,k]=((sub==k)*w[:,None]).sum(0)
    F=F/F.sum(1,keepdims=True)
    return F
def jsd(P,Q):
    Mx=0.5*(P+Q)
    def kl(X,Y):
        with np.errstate(divide='ignore',invalid='ignore'):
            t=X*np.log2(X/Y); t[~np.isfinite(t)]=0
        return t.sum(1)
    return 0.5*kl(P,Mx)+0.5*kl(Q,Mx)
FA=freqs(iA,wA); FB=freqs(iB,wB)
obs=jsd(FA,FB)
# occupancy (non-gap fraction, weighted)
occA=1-FA[:,20]; occB=1-FB[:,20]
# split-half null within each subfamily
null=np.zeros((NSPLIT*2,L))
for s in range(NSPLIT):
    for j,(rows,w) in enumerate([(iA,wA),(iB,wB)]):
        p=rng.permutation(len(rows)); h=len(rows)//2
        r1=rows[p[:h]]; r2=rows[p[h:2*h]]
        w1=w[p[:h]]; w2=w[p[h:2*h]]
        null[s*2+j]=jsd(freqs(r1,w1),freqs(r2,w2))
q=(null<obs[None,:]).mean(0)
n95=np.quantile(null,0.95,axis=0)
nmean=null.mean(0); nsd=null.std(0)+1e-9
z=(obs-nmean)/nsd
np.savez(OUT,obs=obs,q=q,n95=n95,z=z,nmean=nmean,nsd=nsd,occA=occA,occB=occB,
         FA=FA,FB=FB,names=np.array(names),grp=grp,L=L)
print('L',L,'meanJSD',round(obs.mean(),4),'cols z>=3',int((z>=3).sum()),'q>=0.95',int((q>=0.95).sum()))
