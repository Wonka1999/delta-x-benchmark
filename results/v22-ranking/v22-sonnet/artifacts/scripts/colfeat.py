import sys,numpy as np
sys.path.insert(0,'scripts'); from common import *
tag=sys.argv[1]; aln=f'aln/{tag}.fasta'; SEED=20261130; R=200; NSUB=80
names,X,y,d=load_aln(aln); rr=refrows(names,d)
rA=posmap(d[rr['mTdT|P09838']]); rB=posmap(d[rr['hPolmu|Q9NP87']])
XA=X[y=='A']; XB=X[y=='B']
wA=weights(XA); wB=weights(XB)
rng=np.random.default_rng(SEED)
L=X.shape[1]
FA,oA=freqs(XA,wA); FB,oB=freqs(XB,wB)
full=jsd(FA,FB)
btw=np.zeros((R,L)); nul=np.zeros((2*R,L))
def sub(Xs,ws,idx): 
    w=ws[idx]; return freqs(Xs[idx],w)[0]
for r in range(R):
    pa=rng.permutation(len(XA))[:2*NSUB]; pb=rng.permutation(len(XB))[:2*NSUB]
    a1,a2,b1,b2=pa[:NSUB],pa[NSUB:],pb[:NSUB],pb[NSUB:]
    fa1,fa2,fb1,fb2=[sub(XA,wA,i) if k<2 else sub(XB,wB,i) for k,i in enumerate([a1,a2,b1,b2])]
    btw[r]=jsd(fa1,fb1); nul[2*r]=jsd(fa1,fa2); nul[2*r+1]=jsd(fb1,fb2)
obs=btw.mean(0); nmed=np.median(nul,0)
q=(nul<=obs[None,:]).mean(0)
with open(f'out/colfeat_{tag}.tsv','w') as o:
    o.write('col\trefA_pos\trefB_pos\tresA\tresB\tjsd_full\tjsd_between_sub\tjsd_null_median\teffect\tnull_quantile\toccA\toccB\n')
    ra=d[rr['mTdT|P09838']]; rb=d[rr['hPolmu|Q9NP87']]
    for j in range(L):
        o.write(f"{j+1}\t{rA[j]}\t{rB[j]}\t{ra[j] if rA[j] else '-'}\t{rb[j] if rB[j] else '-'}\t{full[j]:.5f}\t{obs[j]:.5f}\t{nmed[j]:.5f}\t{obs[j]-nmed[j]:.5f}\t{q[j]:.4f}\t{oA[j]:.3f}\t{oB[j]:.3f}\n")
print(tag,'cols',L,'nA',len(XA),'nB',len(XB),'sumwA',wA.sum().round(1),'sumwB',wB.sum().round(1))
sc=(rA>0)&(rB>0); print('scorable',sc.sum(),'frac q>0.95 among scorable',(q[sc]>0.95).mean().round(3))
