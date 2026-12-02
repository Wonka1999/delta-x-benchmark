import json, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from Bio.PDB import PDBParser, NeighborSearch
rows=pd.read_csv('superposition.tsv',sep='\t'); rows['a']=pd.to_numeric(rows.refA_position_mTdT_P09838,errors='coerce'); rows['b']=pd.to_numeric(rows.refB_position_hPolmu_Q9NP87,errors='coerce')
P=json.load(open('pdb/parsed.json')); RM=json.load(open('chains/resmap.json'))
NA={'DA','DC','DG','DT','DU','A','C','G','U','DI'}
def resdist(pid):
    st=PDBParser(QUIET=True).get_structure(pid,f'pdb/{pid}.pdb')[0]
    na=[a for r in st.get_residues() if r.get_resname().strip() in NA for a in r]
    ns=NeighborSearch(na); out={}
    prot=st['A']; rr={(v[0],v[1]):v[3] for v in RM[f'{pid}_A']}
    for r in prot:
        k=(r.id[1],r.id[2].strip())
        if k in rr and rr[k] is not None:
            dmin=min(min(np.linalg.norm(a.coord-b.coord) for b in na) for a in r) if na else None
            out[rr[k]]=float(dmin)
    return out,len(na)
dT,nT=resdist('4I27'); dM,nM=resdist('4M04')
cross=rows[rows.pair_class=='cross_subfamily']; ntd=rows[rows.pair_class=='same_protein_TdT']
npm=rows[rows.pair_class.str.startswith('same_protein_Polmu')]
A2B={int(a):int(b) for a,b in zip(rows.a.dropna(),rows.b.dropna()) if False}
# frame map from cross rows
mp=cross.dropna(subset=['a','b']).drop_duplicates(['a']).set_index('a').b.astype(int).to_dict()
def wmean(df,col,lo,hi):
    g=df[(df[col]>=lo)&(df[col]<=hi)]
    return g.groupby('pair_id').deviation_angstrom.mean()
cm=cross.groupby('a').deviation_angstrom.mean()
res=[]; W=15
for s in range(130,511-W):
    e=s+W-1; c=wmean(cross,'a',s,e)
    if len(c)<4: continue
    bs=[mp[x] for x in range(s,e+1) if x in mp]
    nt=wmean(ntd,'a',s,e); npl=wmean(npm,'b',min(bs),max(bs)) if bs else pd.Series(dtype=float)
    dd=[dT[x] for x in range(s,e+1) if x in dT]; db=[dM[x] for x in bs if x in dM]
    res.append(dict(start=s,end=e,b_start=min(bs) if bs else None,b_end=max(bs) if bs else None,cross_mean=float(c.mean()),n_cross=len(c),
        null_tdt_mean=float(nt.mean()) if len(nt) else None,null_tdt_max=float(nt.max()) if len(nt) else None,null_polmu_mean=float(npl.mean()) if len(npl) else None,null_polmu_max=float(npl.max()) if len(npl) else None,
        dist_tdt=min(dd) if dd else None,dist_polmu=min(db) if db else None,frac_res_tdt=len(dd)/W))
df=pd.DataFrame(res); df.to_csv('sup/window_screen.tsv',sep='\t',index=False)
top=[];used=[]
for _,r in df.sort_values('cross_mean',ascending=False).iterrows():
    if all(abs(r.start-u)>=W for u in used): used.append(r.start); top.append(r)
    if len(top)==10: break
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
print(pd.DataFrame(top)[['start','end','b_start','b_end','cross_mean','null_tdt_mean','null_tdt_max','null_polmu_mean','null_polmu_max','dist_tdt','dist_polmu','frac_res_tdt']].round(2).to_string())
print('NA atoms',nT,nM); print('median cross dev',float(cross.deviation_angstrom.median()),'median null tdt',float(ntd.deviation_angstrom.median()),'median null polmu',float(npm.deviation_angstrom.median()))
json.dump(dict(dT=dT,dM=dM),open('sup/res_dist.json','w'))
