import numpy as np,json,sys
seed=int(sys.argv[1]); rng=np.random.default_rng(seed)
def emis(p):
    L=[l.rstrip('\n') for l in open(p)]
    i=[k for k,l in enumerate(L) if l.startswith('HMM ')][0]
    E=[];k=i+3
    while k<len(L):
        t=L[k].split()
        if t and t[0]=='//': break
        if t and t[0].isdigit():
            E.append([float(x) if x!='*' else np.inf for x in t[1:21]])
            k+=3
        else: k+=1
    return np.exp(-np.array(E))
A=emis('out/A.hmm'); B=emis('out/B.hmm')
A=A/A.sum(1,keepdims=True); B=B/B.sum(1,keepdims=True)
def jsd(P,Q):
    M=.5*(P+Q)
    def kl(X,Y):
        with np.errstate(divide='ignore',invalid='ignore'):
            t=X*np.log2(X/Y); t[~np.isfinite(t)]=0
        return t.sum(1)
    return .5*kl(P,M)+.5*kl(Q,M)
s=jsd(A,B)
mask=np.load('out/rfmask.npy'); cols=np.where(mask)[0]
m=np.load('out/map.npz',allow_pickle=True); pA=m['pA'];pB=m['pB']
print('states',len(s),'cols',len(cols),'mean',round(float(s.mean()),4))
# smoothed scan w=9 over states
w=9; k=np.convolve(s,np.ones(w)/w,mode='same')
top=np.argsort(k)[::-1][:60]; sel=[]
for t in sorted(top,key=lambda i:-k[i]):
    if all(abs(t-x)>w for x in sel): sel.append(t)
    if len(sel)>=5: break
for t in sel:
    print('state',int(t),'meanJSD9',round(float(k[t]),3),'col',int(cols[t]),'refA',int(pA[cols[t]]),'refB',int(pB[cols[t]]))
# window returned by this method: maximal run of states with s above its 90th pct, around best peak
thr=float(np.quantile(s,0.90)); best=int(sel[0])
a=best
while a>0 and s[a-1]>=thr*0.5: a-=1
b=best
while b<len(s)-1 and s[b+1]>=thr*0.5: b+=1
ra=[int(pA[cols[i]]) for i in range(a,b+1) if pA[cols[i]]>0]
rb=[int(pB[cols[i]]) for i in range(a,b+1) if pB[cols[i]]>0]
# permutation p: mean s of that state window vs random same-length state windows
W=b-a+1; o=float(s[a:b+1].mean()); NS=20000
st=rng.integers(0,len(s)-W,NS); nn=np.array([s[x:x+W].mean() for x in st])
p=float(max((nn>=o).sum()/NS,1/NS))
res={'method':'profile_model','states':int(len(s)),'thr90':thr,'state_window':[int(a),int(b)],
 'refA_start':min(ra),'refA_end':max(ra),'refB_start':min(rb),'refB_end':max(rb),
 'mean_jsd_window':o,'null_mean':float(nn.mean()),'p_value':p,'n_perm':NS,'seed':seed,
 'effn_A':0.899139,'effn_B':1.174728}
print(json.dumps(res))
json.dump(res,open('out/hmmdiff.json','w'),indent=1)
