import numpy as np,json,sys
rng=np.random.default_rng(int(sys.argv[1]))
def rd(p):
    d={};n=None;o=[]
    for l in open(p):
        l=l.rstrip()
        if l.startswith('>'): n=l[1:];d[n]=[];o.append(n)
        elif n: d[n].append(l)
    return {k:''.join(v).upper() for k,v in d.items()},o
aln,order=rd('out/aln_fftnsi.fasta'); g=json.load(open('out/groups.json'))
A=[n for n in order if g[n]=='A']; B=[n for n in order if g[n] in ('B','B_ref')]
L=len(aln[order[0]])
MA=np.array([list(aln[n]) for n in A]); MB=np.array([list(aln[n]) for n in B])
ba=np.zeros(L)
for c in range(L):
    ca,cb=MA[:,c],MB[:,c]
    syms=set(ca)|set(cb); best=0.5
    for s in syms:
        acc=0.5*((ca==s).mean()+(cb!=s).mean())
        best=max(best,acc,1-acc)
    ba[c]=best
m=np.load('out/map.npz',allow_pickle=True); pA=m['pA'];pB=m['pB']
w=9;k=np.convolve(ba,np.ones(w)/w,mode='same')
top=np.argsort(k)[::-1][:80];sel=[]
for t in sorted(top,key=lambda i:-k[i]):
    if all(abs(t-x)>w for x in sel): sel.append(t)
    if len(sel)>=5: break
for t in sel: print('col',int(t),'balacc9',round(float(k[t]),3),'refA',int(pA[t]),'refB',int(pB[t]))
# window the classifier returns: contiguous cols around best peak with ba>=0.80
best=sel[0];a=best;b=best
while a>0 and ba[a-1]>=0.80: a-=1
while b<L-1 and ba[b+1]>=0.80: b+=1
ra=[int(pA[i]) for i in range(a,b+1) if pA[i]>0]; rb=[int(pB[i]) for i in range(a,b+1) if pB[i]>0]
o=float(ba[a:b+1].mean()); W=b-a+1; NS=20000
st=rng.integers(0,L-W,NS); nn=np.array([ba[x:x+W].mean() for x in st])
p=float(max((nn>=o).sum()/NS,1/NS))
res=dict(method='classifier',cols=[int(a),int(b)],refA_start=min(ra),refA_end=max(ra),
 refB_start=min(rb),refB_end=max(rb),mean_balanced_accuracy=o,null_mean=float(nn.mean()),p_value=p,n_perm=NS,
 max_balanced_accuracy=float(ba.max()),seed=int(sys.argv[1]))
print(json.dumps(res)); json.dump(res,open('out/clf.json','w'),indent=1)
