import json, numpy as np, pandas as pd
from Bio import Align
P=json.load(open('pdb/parsed.json'))
def rd(p):
    n=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s.append('')
        elif l: s[-1]+=l
    return dict(zip(n,s))
refs=rd('data/refs.fasta'); mP=refs['mPolmu|Q9JIW4']; hP=refs['hPolmu|Q9NP87']
al=Align.PairwiseAligner(); al.mode='global'; al.match_score=2; al.mismatch_score=-1; al.open_gap_score=-6; al.extend_gap_score=-1
a=al.align(mP,hP)[0]; m2h={}
for (s1,e1),(s2,e2) in zip(*a.aligned):
    for k in range(e1-s1): m2h[s1+k+1]=s2+k+1
d=np.load('work_aln/localpair.cs.npz'); pA=d['pA']; pB=d['pB']; A2B={int(x):int(y) for x,y in zip(pA,pB) if x>0 and y>0}
TD=['1JMS','4I27','4I2A','4QZ8','5D49']; PM=['4LZD','4LZG','4M04','4YCX','6WIC','7KSS','2IHM']
# state per structure per mTdT-frame position: 1 resolved, 0 unresolved-in-SEQRES, nan not in SEQRES / unmapped
def state(pid):
    c=P[pid]['chains']['A']; S=set(c['seqres_ref_positions']); C=set(c['coord_ref_positions'])
    if pid=='2IHM': S={m2h[x] for x in S if x in m2h}; C={m2h[x] for x in C if x in m2h}
    return S,C
st={pid:state(pid) for pid in TD+PM}
H2A={b:a_ for a_,b in A2B.items()}
def vec(pid):
    S,C=st[pid]; v=np.full(511,np.nan)
    for p in range(1,511):
        key=p if pid in TD else A2B.get(p)
        if key is None: continue
        if key in C: v[p]=1
        elif key in S: v[p]=0
    return v
V={pid:vec(pid) for pid in TD+PM}
json.dump({k:[None if np.isnan(x) else int(x) for x in v] for k,v in V.items()},open('sup/state_vectors.json','w'))
W=15; rows=[]
def dis(u,v,lo,hi):
    s=slice(lo,hi+1); m=~np.isnan(u[s])&~np.isnan(v[s]); return float((u[s][m]!=v[s][m]).mean()) if m.sum()>=8 else np.nan
for s in range(132,511-W):
    e=s+W-1
    cr=[dis(V[t],V[p],s,e) for t in TD for p in PM]
    nt=[dis(V[x],V[y],s,e) for i,x in enumerate(TD) for y in TD[i+1:]]; npl=[dis(V[x],V[y],s,e) for i,x in enumerate(PM) for y in PM[i+1:]]
    fT=np.nanmean([1-np.nanmean(V[t][s:e+1]) for t in TD]); fM=np.nanmean([1-np.nanmean(V[t][s:e+1]) for t in PM])
    allnull=[x for x in nt+npl if not np.isnan(x)]
    if np.isnan(np.nanmean(cr)) or not allnull: continue
    cm=float(np.nanmean(cr)); p=(1+sum(x>=cm for x in allnull))/(len(allnull)+1)
    rows.append(dict(start=s,end=e,cross_disagree=cm,null_max=max(allnull),null_mean=float(np.mean(allnull)),p_emp=p,n_null=len(allnull),unres_frac_TdT=float(fT),unres_frac_Polmu=float(fM)))
df=pd.DataFrame(rows); df.to_csv('sup/disorder_screen.tsv',sep='\t',index=False)
pd.set_option('display.width',250)
top=[];used=[]
for _,r in df.sort_values('cross_disagree',ascending=False).iterrows():
    if all(abs(r.start-u)>=W for u in used): used.append(r.start); top.append(r)
    if len(top)==8: break
print(pd.DataFrame(top).round(3).to_string())
for t in TD+PM: 
    v=V[t]; print(t,'unresolved-in-SEQRES mTdT-frame positions:',[int(x) for x in np.where(v==0)[0]][:60])
