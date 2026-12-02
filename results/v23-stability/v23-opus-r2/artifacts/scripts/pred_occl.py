import sys,json,numpy as np
rng=np.random.default_rng(int(sys.argv[1]))
def atoms(p,prot=True):
    out=[]
    for l in open(p):
        if l.startswith('ATOM'):
            out.append((l[21],int(l[22:26]),l[12:16].strip(),np.array([float(l[30:38]),float(l[38:46]),float(l[46:54])]),float(l[60:66] or 0)))
    return out
def readmat(p):
    r=[]
    for l in open(p):
        t=l.split()
        if len(t)==5 and t[0] in ('0','1','2'): r.append([float(x) for x in t[1:]])
    m=np.array(r); return m[:,0],m[:,1:]
pred=atoms('struct/pred_mTdT_P09838.pdb')
dna=atoms('struct/4M04_nuc.pdb')
t,R=readmat('struct/F24.mat')   # transforms 4M04_A_prot -> pred_mTdT frame
dnat=[(c,rn,nm,t+R.dot(x)) for c,rn,nm,x,_ in dna if c=='T']
T=np.array([x[3] for x in dnat])
d={}
for ch,rn,nm,x,b in pred:
    dd=np.sqrt(((T-x)**2).sum(1)).min()
    d[rn]=min(d.get(rn,1e9),float(dd))
SPAN=(378,397); thr=4.0
sp=[r for r in sorted(d) if SPAN[0]<=r<=SPAN[1]]
occl=set(r for r in d if d[r]<thr)
frac=len([r for r in sp if r in occl])/len(sp)
ks=sorted(d); W=len(sp)
arr=np.array([1 if k in occl else 0 for k in ks]); cs=np.concatenate([[0],np.cumsum(arr)])
NS=100000; st=rng.integers(0,len(ks)-W,NS); nf=(cs[st+W]-cs[st])/W
p=float(max((nf>=frac).sum()/NS,1/NS))
# pLDDT in span (B-factor column of ESMFold output)
pl={}
for ch,rn,nm,x,b in pred:
    pl.setdefault(rn,[]).append(b)
plspan=float(np.mean([np.mean(pl[r]) for r in sp])); plall=float(np.mean([np.mean(v) for v in pl.values()]))
res=dict(span=list(SPAN),n_span_residues=len(sp),occluding_fraction=frac,
  min_dist_angstrom=float(min(d[r] for r in sp)),median_dist_angstrom=float(np.median([d[r] for r in sp])),
  protein_wide_median=float(np.median(list(d.values()))),
  null_mean=float(nf.mean()),null_q95=float(np.quantile(nf,0.95)),p_value=p,n_perm=NS,
  plddt_span=plspan,plddt_whole=plall,seed=int(sys.argv[1]))
print(json.dumps(res,indent=1))
json.dump(res,open('struct/pred_occl.json','w'),indent=1)
