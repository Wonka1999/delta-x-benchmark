import json,numpy as np,pandas as pd
from scipy.stats import spearmanr
rng=np.random.default_rng(20261207)  # also 20261208 for the candidate effect scan
sp=pd.read_csv('superposition.tsv',sep='\t'); mp=json.load(open('out5_map.json'))
DIST_CUT=10.0; W=9
X=sp[sp.pair_id.isin(['X1','X2','X3','X4'])]
cons=X.groupby('refA_pos_mTdT_P09838').deviation_angstrom.median()
partner=sp[sp.pair_id=='X1'].set_index('refA_pos_mTdT_P09838').refB_pos_hPolmu_Q9NP87
tnull={pid:g.set_index('refA_pos_mTdT_P09838').deviation_angstrom for pid,g in sp[sp.pair_id.isin(['T1','T2','T3','T4'])].groupby('pair_id')}
mnull={pid:g.set_index('refB_pos_hPolmu_Q9NP87').deviation_angstrom for pid,g in sp[sp.pair_id.isin(['M1','M2','M3','M4','H1','H2'])].groupby('pair_id')}
def wm(s,w):
    idx=np.array(sorted(s.index)); v=s.reindex(idx).values; out={}
    for i in range(len(idx)-w+1):
        if idx[i+w-1]-idx[i]==w-1: out[int(idx[i])]=float(v[i:i+w].mean())
    return out
cw=wm(cons,W)
cand=[];taken=[]
for st,v in sorted(cw.items(),key=lambda kv:-kv[1]):
    if any(abs(st-t)<W+3 for t in taken): continue
    taken.append(st); cand.append((st,st+W-1,v))
    if len(cand)>=8: break
dx03=(377,403)
tdt_ids=['4I27_A','4QZ9_A','4I2E_A','4I2F_A']; pm_ids=['4M04_A','5TWP_A','4YD1_A','6P1N_A']
S={k:json.load(open(f'struct/{k}.json')) for k in tdt_ids+pm_ids}
def dists(sid,lo,hi):
    s=S[sid]; dna=np.array([a[4:7] for a in s['dna']],float); best=(np.inf,None); nres=0
    for p in range(lo,hi+1):
        a=s['prot'].get(str(p))
        if not a: continue
        nres+=1; xyz=np.array([x[1:] for x in a],float)
        dm=np.linalg.norm(xyz[:,None,:]-dna[None,:,:],axis=2).min()
        if dm<best[0]: best=(float(dm),p)
    return best[0],best[1],nres
def dist_chain(sid,lo,hi,chains):
    s=S[sid]; dna=np.array([a[4:7] for a in s['dna'] if a[0] in chains],float); best=float('inf')
    if len(dna)==0: return None
    for p in range(lo,hi+1):
        a=s['prot'].get(str(p))
        if not a: continue
        xyz=np.array([x[1:] for x in a],float); best=min(best,float(np.linalg.norm(xyz[:,None,:]-dna[None,:,:],axis=2).min()))
    return best
def contacts(sid,lo,hi,cut=4.5):
    s=S[sid]; dna=np.array([a[4:7] for a in s['dna']],float); n=0;tot=0
    for p in range(lo,hi+1):
        a=s['prot'].get(str(p))
        if not a: continue
        tot+=1; xyz=np.array([x[1:] for x in a],float)
        if (np.linalg.norm(xyz[:,None,:]-dna[None,:,:],axis=2)<=cut).any(): n+=1
    return n,tot
def disorder(refname,excl=()):
    ns={};nd={}
    for k,v in mp.items():
        if v['ref']!=refname or v['pdb'] in excl: continue
        sq=set(v['seqres_ref_pos']); co=set(v['coord_ref_pos'])
        for p in sq: ns[p]=ns.get(p,0)+1; nd[p]=nd.get(p,0)+(0 if p in co else 1)
    return ns,nd
nsT,ndT=disorder('mTdT',excl=('6GO3','6GO4','6GO5','6GO6','6GO7')); nsP,ndP=disorder('hPolmu')
fT={p:ndT[p]/nsT[p] for p in nsT}; fP={p:ndP[p]/nsP[p] for p in nsP}
def span_mean(f,lo,hi):
    v=[f[p] for p in range(lo,hi+1) if p in f]; return (float(np.mean(v)) if v else None),len(v)
def scan_null(f,L,lo,hi):
    ps=sorted(p for p in f if lo<=p<=hi); vals=[]
    for i in range(len(ps)):
        w=ps[i:i+L]
        if len(w)==L and w[-1]-w[0]==L-1: vals.append(np.mean([f[p] for p in w]))
    return np.array(vals)
res={'params':{'window':W,'distance_cut_angstrom':DIST_CUT},'candidates':[]}
allc=[(a,b,v,'deviation_screen') for a,b,v in cand]+[(dx03[0],dx03[1],float(np.mean([cons[p] for p in range(dx03[0],dx03[1]+1) if p in cons.index])),'dx03_sequence_region')]
for lo,hi,v,src in allc:
    pr=[int(partner.get(p)) for p in range(lo,hi+1) if p in partner.index and int(partner.get(p))>0]
    blo,bhi=(min(pr),max(pr)) if pr else (None,None)
    c={'source':src,'refA':[lo,hi],'refB':[blo,bhi],'cross_dev_mean':v,'n_cross_pos':int(sum(1 for p in range(lo,hi+1) if p in cons.index))}
    tm=[]
    for pid in ['T1','T2','T3','T4']:
        x=tnull[pid].reindex(range(lo,hi+1)).dropna(); tm.append(float(x.mean()) if len(x) else float('nan'))
    pm=[]
    if blo is not None:
        for pid in ['M1','M2','M3','M4','H1','H2']:
            x=mnull[pid].reindex(range(blo,bhi+1)).dropna(); pm.append(float(x.mean()) if len(x) else float('nan'))
    c['same_protein_TdT_pair_means']=tm; c['same_protein_Polmu_pair_means']=pm
    c['same_protein_null_max']=float(np.nanmax(tm+pm)); c['dev_over_same_protein_max']=c['cross_dev_mean']/c['same_protein_null_max']
    dt={sid:dists(sid,lo,hi) for sid in tdt_ids}
    c['min_dist_TdT']={k:{'angstrom':v_[0],'residue':v_[1],'n_resolved':v_[2]} for k,v_ in dt.items()}
    c['substrate_distance_TdT_min']=float(min(v_[0] for v_ in dt.values()))
    if blo is not None:
        dp={sid:dists(sid,blo,bhi) for sid in pm_ids}
        c['min_dist_Polmu']={k:{'angstrom':v_[0],'residue':v_[1],'n_resolved':v_[2]} for k,v_ in dp.items()}
        c['substrate_distance_Polmu_min']=float(min(v_[0] for v_ in dp.values()))
    c['substrate_distance_min_both']=float(min([c['substrate_distance_TdT_min']]+([c['substrate_distance_Polmu_min']] if blo is not None else [])))
    c['dist_primer_chain_C_TdT_4I27']=dist_chain('4I27_A',lo,hi,{'C'})
    if blo is not None:
        c['dist_template_chain_T_Polmu_4M04']=dist_chain('4M04_A',blo,bhi,{'T'}); c['dist_primer_chain_P_Polmu_4M04']=dist_chain('4M04_A',blo,bhi,{'P'}); c['dist_downstream_chain_D_Polmu_4M04']=dist_chain('4M04_A',blo,bhi,{'D'})
    ef=pd.read_csv('out/features_M2.tsv',sep='\t'); ev=ef.effect.values; ix=ef.index[(ef.refA_pos>=lo)&(ef.refA_pos<=hi)]
    Lc=len(ix); me=float(ev[ix].mean()) if Lc else None
    pr_=np.random.default_rng(20261208); mx=[]
    for _ in range(2000):
        v_=pr_.permutation(ev); cs=np.concatenate([[0],np.cumsum(v_)]); mx.append(((cs[Lc:]-cs[:-Lc])/Lc).max())
    c['dx03_effect_mean']=me; c['dx03_effect_n_scorable']=Lc; c['dx03_effect_scan_null_q95']=float(np.quantile(mx,0.95)); c['dx03_effect_scan_p']=float(((np.array(mx)>=me).sum()+1)/(len(mx)+1))
    c['disorder_TdT']=span_mean(fT,lo,hi)
    if blo is not None: c['disorder_Polmu']=span_mean(fP,blo,bhi)
    res['candidates'].append(c)
lo,hi=dx03; blo,bhi=362,387; d={}
for name,f,a,b,nsd in [('TdT',fT,lo,hi,nsT),('Polmu',fP,blo,bhi,nsP)]:
    L=b-a+1; m,n=span_mean(f,a,b); nullv=scan_null(f,L,*((int(min(cons.index)),int(max(cons.index))) if name=='TdT' else (int(min(partner[partner>0])),int(max(partner[partner>0])))))
    d[name]={'span':[a,b],'mean_fraction_absent_from_coordinates_given_in_SEQRES':m,'n_positions_in_SEQRES':n,'n_entries_max':max(nsd.values()),'null_n_windows':int(len(nullv)),'null_median':float(np.median(nullv)),'null_q95':float(np.quantile(nullv,0.95)),'p_scan':float((nullv>=m).sum()/len(nullv)) if len(nullv) else None}
res['dx03_order_disorder']=d
res['dx03_contacts']={sid:contacts(sid,lo,hi) for sid in tdt_ids}; res['dx03_contacts'].update({sid:contacts(sid,blo,bhi) for sid in pm_ids})
f=pd.read_csv('out/features_M2.tsv',sep='\t')
def effect_vs_distance(sid,posc):
    s=S[sid]; dna=np.array([a[4:7] for a in s['dna']],float); xs=[];ys=[]
    for _,r in f.iterrows():
        a=s['prot'].get(str(int(r[posc])))
        if not a: continue
        xyz=np.array([x[1:] for x in a],float); xs.append(float(np.linalg.norm(xyz[:,None,:]-dna[None,:,:],axis=2).min())); ys.append(float(r.effect))
    xs=np.array(xs);ys=np.array(ys); rho=spearmanr(xs,ys).correlation
    nul=[spearmanr(xs,rng.permutation(ys)).correlation for _ in range(2000)]
    near=ys[xs<=DIST_CUT]; far=ys[xs>DIST_CUT]
    return {'n':len(xs),'spearman_rho':float(rho),'perm_p_two_sided':float(((np.abs(nul)>=abs(rho)).sum()+1)/(len(nul)+1)),'mean_effect_within_cut':float(near.mean()),'n_within_cut':int(len(near)),'mean_effect_beyond_cut':float(far.mean()),'n_beyond_cut':int(len(far))}
res['effect_vs_distance']={'4QZ9_A_refA':effect_vs_distance('4QZ9_A','refA_pos'),'4M04_A_refB':effect_vs_distance('4M04_A','refB_pos')}
json.dump(res,open('out5_analysis3.json','w'),indent=1,default=float)
for c in res['candidates']:
    print(c['source'],'dxeff',round(c['dx03_effect_mean'],3),round(c['dx03_effect_scan_null_q95'],3),'tmpl',c.get('dist_template_chain_T_Polmu_4M04'),'prim',c.get('dist_primer_chain_P_Polmu_4M04'),c['dist_primer_chain_C_TdT_4I27'],c['refA'],c['refB'],'cross',round(c['cross_dev_mean'],2),'samep_max',round(c['same_protein_null_max'],2),'ratio',round(c['dev_over_same_protein_max'],2),'dist T',round(c['substrate_distance_TdT_min'],1),'dist P',round(c.get('substrate_distance_Polmu_min',-1),1),'dis T/P',c['disorder_TdT'],c.get('disorder_Polmu'))
print(json.dumps(res['dx03_order_disorder'])); print(res['dx03_contacts']); print(res['effect_vs_distance'])
