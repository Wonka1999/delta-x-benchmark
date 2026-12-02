import json,numpy as np,sys
rng=np.random.default_rng(int(sys.argv[1]))
S=json.load(open('struct/seqres.json'))
tdt=['4I27','4QZ8','5D46']; pm=['4M04','5TWP']; pm_m=['2IHM']
def profile(entries,lo,hi):
    # fraction of entries in which each position is in SEQRES but unobserved
    prof={}
    for p in range(lo,hi+1):
        n=0;miss=0
        for e in entries:
            s=S[e]; a,b=s['seqres_pdbnum_range']
            if not (a<=p<=b): continue
            if p in s['missing_from_seqres_within_range']: continue
            n+=1
            if p in s['in_seqres_not_in_coords']: miss+=1
        prof[p]=(miss/n if n else None,n)
    return prof
res={}
for nm,ent,lo,hi,span in [('TdT_P09838',tdt,149,510,(378,397)),
                          ('hPolmu_Q9NP87',pm,138,494,(363,381)),
                          ('mPolmu_Q9JIW4',pm_m,137,496,(363,381))]:
    pr=profile(ent,lo,hi)
    vals={p:v[0] for p,v in pr.items() if v[0] is not None}
    sp=[vals[p] for p in range(span[0],span[1]+1) if p in vals]
    allv=np.array(list(vals.values())); W=len(sp)
    ks=sorted(vals); arr=np.array([vals[k] for k in ks]); cs=np.concatenate([[0],np.cumsum(arr)])
    NS=100000; st=rng.integers(0,len(ks)-W,NS); nullm=(cs[st+W]-cs[st])/W
    o=float(np.mean(sp)); p=float(max((nullm>=o).sum()/NS,1/NS))
    res[nm]=dict(n_entries=len(ent),span=list(span),window=W,
      observed_mean_unobserved_fraction=o,protein_wide_mean=float(allv.mean()),
      null_mean=float(nullm.mean()),null_q95=float(np.quantile(nullm,0.95)),p_value=p,n_perm=NS,
      per_position={str(k):vals[k] for k in range(span[0],span[1]+1) if k in vals})
    print(nm,'span mean unobserved frac %.3f'%o,'protein-wide %.3f'%allv.mean(),
          'null q95 %.3f'%np.quantile(nullm,0.95),'p',p)
json.dump(res,open('struct/disorder.json','w'),indent=1)
