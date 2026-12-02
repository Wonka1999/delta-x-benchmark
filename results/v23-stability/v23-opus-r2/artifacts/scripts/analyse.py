import numpy as np,json,sys
seed=int(sys.argv[1]); rng=np.random.default_rng(seed)
d=np.load('out/stats_fftnsi.npz',allow_pickle=True); m=np.load('out/map.npz',allow_pickle=True)
z=d['z'];obs=d['obs'];q=d['q'];n95=d['n95'];occA=d['occA'];occB=d['occB']
pA=m['pA'];pB=m['pB'];rA=m['rA'];rB=m['rB'];scor=m['scor'];L=len(z)
R=(921,948)   # candidate region columns, inclusive
# ---- column_scores.tsv
with open('column_scores.tsv','w') as f:
    f.write('aln_column\trefA_pos_P09838\trefA_residue\trefB_pos_Q9NP87\trefB_residue\tjsd_weighted\tz_vs_splithalf_null\tnull_quantile\tnull_q95\n')
    for c in range(L):
        if not scor[c]: continue
        f.write(f"{c+1}\t{int(pA[c])}\t{rA[c]}\t{int(pB[c])}\t{rB[c]}\t{obs[c]:.6f}\t{z[c]:.4f}\t{q[c]:.4f}\t{n95[c]:.6f}\n")
print('column_scores rows',int(scor.sum()))
# ---- enrichment: region mean z vs random same-length windows (spatial permutation of position)
def meanz(a,b): return float(z[a:b+1].mean())
W=R[1]-R[0]+1; o=meanz(*R)
NS=100000
starts=rng.integers(0,L-W,NS)
nullm=np.array([z[s:s+W].mean() for s in starts])
p=max((nullm>=o).sum()/NS,1.0/NS)
enr={'test':'mean per-column z (JSD vs within-subfamily split-half null) of the nominated window, against 100000 uniformly placed windows of identical column length drawn from the same alignment (spatial placement permutation)',
 'window_cols':int(W),'observed_mean_z':o,'null_mean':float(nullm.mean()),'null_q95':float(np.quantile(nullm,0.95)),
 'n_perm':NS,'n_exceed':int((nullm>=o).sum()),'p_value':float(p),'seed':seed}
print('ENRICH',json.dumps(enr))
# ---- block permutation null (preserves local autocorrelation), block=10
def blockperm(x,bs):
    nb=int(np.ceil(len(x)/bs)); idx=rng.permutation(nb)
    bl=[x[i*bs:(i+1)*bs] for i in range(nb)]
    return np.concatenate([bl[i] for i in idx])
NB=20000
nb=np.array([blockperm(z,10)[:L][R[0]:R[1]+1].mean() for _ in range(2000)])
enr['block_perm_bs10_p']=float(max((nb>=o).sum()/2000,1/2000)); enr['block_perm_null_mean']=float(nb.mean())
# ---- granularity: window tests
gr=[]
for w in [1,2,3,5,9,15,21,28]:
    # best window of size w inside region vs random placement of size w
    best=max(z[c:c+w].mean() for c in range(R[0],R[1]-w+2))
    st=rng.integers(0,L-w,20000); nn=np.array([z[s:s+w].mean() for s in st])
    pv=max((nn>=best).sum()/20000,1/20000)
    gr.append({'window_residues':int(w),'best_mean_z_in_region':float(best),'null_mean':float(nn.mean()),'p_value':float(pv)})
    print('W',w,'best',round(best,2),'p',pv)
# ---- single position separability: is the best column separable from its immediate neighbours?
# test: |z_i - z_{i+-1}| for region columns vs background distribution of adjacent-column |dz|
adj=np.abs(np.diff(z[scor]))
bg95=float(np.quantile(adj,0.95))
cols=[c for c in range(R[0],R[1]+1) if scor[c]]
sep=[]
for i,c in enumerate(cols[1:-1],1):
    dl=abs(z[c]-z[cols[i-1]]); dr=abs(z[c]-z[cols[i+1]])
    sep.append((int(pA[c]),float(min(dl,dr)),bool(min(dl,dr)>bg95)))
nsep=sum(1 for s in sep if s[2])
# permutation p for the best single position
bestc=cols[int(np.argmax([z[c] for c in cols]))]
i=cols.index(bestc)
dmin=min(abs(z[bestc]-z[cols[i-1]]),abs(z[bestc]-z[cols[i+1]])) if 0<i<len(cols)-1 else float('nan')
p_sp=float((adj>=dmin).mean())
print('adjacent |dz| bg 95th',round(bg95,2),'n separable in region',nsep,'of',len(sep),'best col refA',int(pA[bestc]),'dmin',round(dmin,2),'p',p_sp)
json.dump({'enrichment':enr,'granularity':gr,'single_position':{'bg_q95_adjacent_dz':bg95,
   'n_separable':nsep,'n_tested':len(sep),'best_col_refA':int(pA[bestc]),'dmin':float(dmin),'p_value':p_sp,
   'detail':sep}},open('out/analysis.json','w'),indent=1)
