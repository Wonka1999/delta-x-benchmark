import json,numpy as np,pandas as pd
from scipy.stats import spearmanr
sp=pd.read_csv('superposition.tsv',sep='\t'); pr=json.load(open('out5_pairs.json')); an=json.load(open('out5_analysis3.json'))
cons=sp[sp.pair_id.isin(['X1','X2','X3','X4'])].groupby('refA_pos_mTdT_P09838').deviation_angstrom.median()
px=sp[sp.pair_id=='PX1'].set_index('refA_pos_mTdT_P09838').deviation_angstrom
sh=cons.index.intersection(px.index)
res={'n_shared_positions':int(len(sh)),'spearman_pred_vs_exp_consensus':float(spearmanr(cons[sh],px[sh]).correlation)}
x1=sp[sp.pair_id=='X1'].set_index('refA_pos_mTdT_P09838').deviation_angstrom; sh1=x1.index.intersection(px.index)
res['spearman_pred_vs_X1']=float(spearmanr(x1[sh1],px[sh1]).correlation); res['median_dev_pred_cross']=float(px.median()); res['median_dev_exp_cross_consensus']=float(cons.median())
def wm(s,w=9):
    idx=np.array(sorted(s.index)); v=s.reindex(idx).values; out={}
    for i in range(len(idx)-w+1):
        if idx[i+w-1]-idx[i]==w-1: out[int(idx[i])]=float(v[i:i+w].mean())
    return out
def topw(s,k=8,w=9):
    taken=[];out=[]
    for st,v in sorted(wm(s,w).items(),key=lambda kv:-kv[1]):
        if any(abs(st-t)<w+3 for t in taken): continue
        taken.append(st); out.append((st,st+w-1,v))
        if len(out)>=k: break
    return out
te=topw(cons); tp=topw(px)
def ov(a,b): return max(0,min(a[1],b[1])-max(a[0],b[0])+1)
rec=[(a[:2],any(ov(a,b)>=0.5*(a[1]-a[0]+1) for b in tp)) for a in te]
res['exp_top8_windows']=[(list(a),bool(f)) for a,f in rec]; res['n_exp_top8_recovered_in_pred_top8']=int(sum(f for _,f in rec)); res['pred_top8_windows']=[list(b[:2])+[b[2]] for b in tp]
# loop1 region
for nm,(lo,hi) in {'dx03_span_refA':(377,403)}.items():
    res['pred_cross_dev_mean_in_span']=float(px.reindex(range(lo,hi+1)).dropna().mean()); res['exp_cross_dev_mean_in_span']=float(cons.reindex(range(lo,hi+1)).dropna().mean())
# pLDDT
for nm,(sid,lo,hi) in {'mTdT_span':('pred_mTdT',377,403),'hPolmu_span':('pred_hPolmu',362,387)}.items():
    p=json.load(open(f'struct/{sid}.json'))['plddt']; allp=[v for k,v in p.items() if 150<=int(k)<=510] if 'mTdT' in sid else [v for k,v in p.items() if 140<=int(k)<=494]
    res['plddt_'+nm]={'span_mean':float(np.mean([p[str(i)] for i in range(lo,hi+1)])),'catalytic_domain_mean':float(np.mean(allp)),'span_min':float(min(p[str(i)] for i in range(lo,hi+1)))}
# TM-scores vs experimental
res['tm']={k:{'a':v['a'],'b':v['b'],'tm_norm_struct1':v['tm_norm_struct1'],'tm_norm_struct2':v['tm_norm_struct2'],'rmsd':v['rmsd_aligned'],'n_aligned':v['n_aligned']} for k,v in pr.items() if k.startswith('P')}
# distance to experimental DNA after superposing predicted onto experimental complex (matrix from TMalign pred->exp)
def apply(matf,xyz):
    m=np.array([[float(x) for x in l.split()[1:]] for l in open(matf).read().split('\n')[2:5]]); return xyz@m[:,1:].T+m[:,0]
def sup_dist(pred,expid,pid,lo,hi):
    P=json.load(open(f'struct/{pred}.json')); E=json.load(open(f'struct/{expid}.json')); dna=np.array([a[4:7] for a in E['dna']],float); best=1e9
    for p in range(lo,hi+1):
        a=P['prot'].get(str(p)); 
        if not a: continue
        xyz=apply(f'pairs/{pid}.mat',np.array([x[1:] for x in a],float)); best=min(best,float(np.linalg.norm(xyz[:,None,:]-dna[None,:,:],axis=2).min()))
    return best
res['pred_span_distance_to_exp_DNA_after_superposition']={'pred_mTdT_onto_4I27_A':sup_dist('pred_mTdT','4I27_A','PE1',377,403),'pred_hPolmu_onto_4M04_A':sup_dist('pred_hPolmu','4M04_A','PE2',362,387)}
# disorder test on predictions: all residues have coordinates
res['pred_residues_with_coordinates_fraction']={'pred_mTdT':len(json.load(open('struct/pred_mTdT.json'))['prot'])/510,'pred_hPolmu':len(json.load(open('struct/pred_hPolmu.json'))['prot'])/494}
# same-protein null on predictions: pred vs experimental same protein at span
for pid in ['PE1','PE2','PE3','PE4','PE5','PE6','PE7']:
    g=sp[sp.pair_id==pid]
    if len(g): res.setdefault('pred_vs_exp_dev_in_span',{})[pid]=float(g[(g.refA_pos_mTdT_P09838>=377)&(g.refA_pos_mTdT_P09838<=403)].deviation_angstrom.mean())
json.dump(res,open('out5_pred.json','w'),indent=1,default=float)
print(json.dumps(res,indent=0,default=float)[:3500])
