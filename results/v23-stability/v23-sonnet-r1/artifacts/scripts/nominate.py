import json, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from Bio.PDB import PDBParser
from Bio import Align
V={k:np.array([np.nan if x is None else x for x in v],float) for k,v in json.load(open('sup/state_vectors.json')).items()}
TD=['1JMS','4I27','4I2A','4QZ8','5D49']; PM=['4LZD','4LZG','4M04','4YCX','6WIC','7KSS','2IHM']
d=np.load('work_aln/localpair.cs.npz'); A2B={int(x):int(y) for x,y in zip(d['pA'],d['pB']) if x>0 and y>0}
rows=pd.read_csv('superposition.tsv',sep='\t'); rows['a']=pd.to_numeric(rows.refA_position_mTdT_P09838,errors='coerce'); rows['b']=pd.to_numeric(rows.refB_position_hPolmu_Q9NP87,errors='coerce')
# ---- per-position Polmu unresolved fraction -> span
fM=np.array([np.nanmean([1-V[p][i] for p in PM if not np.isnan(V[p][i])]) if any(not np.isnan(V[p][i]) for p in PM) else np.nan for i in range(511)])
fT=np.array([np.nanmean([1-V[p][i] for p in TD if not np.isnan(V[p][i])]) if any(not np.isnan(V[p][i]) for p in TD) else np.nan for i in range(511)])
peak=int(np.nanargmax(np.where((np.arange(511)>=380)&(np.arange(511)<=399),fM,-1)))
s=peak
while s>132 and (np.isnan(fM[s-1]) or fM[s-1]>=0.5): s-=1
e=peak
while e<510 and (np.isnan(fM[e+1]) or fM[e+1]>=0.5): e+=1
while np.isnan(fM[s]) or fM[s]<0.5: s+=1
while np.isnan(fM[e]) or fM[e]<0.5: e-=1
span=(s,e); bpos=[A2B[x] for x in range(s,e+1) if x in A2B]; spanB=(min(bpos),max(bpos))
def dis(u,v,lo,hi):
    sl=slice(lo,hi+1); m=~np.isnan(u[sl])&~np.isnan(v[sl]); return float((u[sl][m]!=v[sl][m]).mean()) if m.sum()>=8 else np.nan
cr=[dis(V[t],V[p],s,e) for t in TD for p in PM]; nt=[dis(V[x],V[y],s,e) for i,x in enumerate(TD) for y in TD[i+1:]]; npl=[dis(V[x],V[y],s,e) for i,x in enumerate(PM) for y in PM[i+1:]]
nul=[x for x in nt+npl if not np.isnan(x)]; cm=float(np.nanmean(cr)); pemp=(1+sum(x>=cm for x in nul))/(len(nul)+1)
span_stats=dict(span_mTdT=span,span_hPolmu=spanB,cross_disagree_mean=cm,n_cross=int(np.sum(~np.isnan(cr))),null_max=max(nul),null_mean=float(np.mean(nul)),n_null=len(nul),p_emp=pemp,
  unres_frac_Polmu=float(np.nanmean(fM[s:e+1])),unres_frac_TdT=float(np.nanmean(fT[s:e+1])),per_structure_unresolved_fraction={p:float(np.nanmean(1-V[p][s:e+1])) for p in TD+PM},
  null_by_class=dict(TdT_pairs=[float(x) for x in nt],Polmu_pairs=[float(x) for x in npl]))
# ---- deviation of the exact span vs nulls
def wmean(df,col,lo,hi):
    g=df[(df[col]>=lo)&(df[col]<=hi)]; return g.groupby('pair_id').deviation_angstrom.mean()
cross=rows[rows.pair_class=='cross_subfamily']; ntd=rows[rows.pair_class=='same_protein_TdT']; npm=rows[rows.pair_class.str.startswith('same_protein_Polmu')]
npm_sp=rows[rows.pair_class=='same_protein_Polmu_cross_species']
c=wmean(cross,'a',s,e); a_=wmean(ntd,'a',s,e); b_=wmean(npm,'b',spanB[0],spanB[1]); sp_=wmean(npm_sp,'b',spanB[0],spanB[1])
dev=dict(cross_mean=float(c.mean()),n_pairs_cross=len(c),null_TdT_mean=float(a_.mean()),null_TdT_max=float(a_.max()),n_TdT=len(a_),null_Polmu_mean=float(b_.mean()),null_Polmu_max=float(b_.max()),n_Polmu=len(b_),null_Polmu_species_mean=float(sp_.mean()),null_Polmu_species_max=float(sp_.max()),n_species=len(sp_),
  n_aligned_positions_cross=int(len(cross[(cross.a>=s)&(cross.a<=e)])),per_pair_TdT={k:float(v) for k,v in a_.items()},per_pair_Polmu={k:float(v) for k,v in b_.items()})
# ---- distances to NA, all structures, native numbering -> mTdT / hPolmu frames
NA={'DA','DC','DG','DT','DU','A','C','G','U','DI'}; RM=json.load(open('chains/resmap.json'))
def rd(p):
    n=[];s_=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s_.append('')
        elif l: s_[-1]+=l
    return dict(zip(n,s_))
refs=rd('data/refs.fasta'); al=Align.PairwiseAligner(); al.mode='global'; al.match_score=2; al.mismatch_score=-1; al.open_gap_score=-6; al.extend_gap_score=-1
aa=al.align(refs['mPolmu|Q9JIW4'],refs['hPolmu|Q9NP87'])[0]; m2h={}
for (s1,e1),(s2,e2) in zip(*aa.aligned):
    for k in range(e1-s1): m2h[s1+k+1]=s2+k+1
def dists(pid):
    st=PDBParser(QUIET=True).get_structure(pid,f'pdb/{pid}.pdb')[0]
    na=np.array([a.coord for r in st.get_residues() if r.get_resname().strip() in NA for a in r])
    if len(na)==0: return None
    out={}; rr={(v[0],v[1]):v[3] for v in RM[f'{pid}_A']}
    for r in st['A']:
        k=(r.id[1],r.id[2].strip())
        if k in rr and rr[k] is not None:
            xyz=np.array([a.coord for a in r]); dm=np.sqrt(((xyz[:,None,:]-na[None,:,:])**2).sum(-1)).min()
            p=rr[k]; p=m2h.get(p) if pid=='2IHM' else p
            if p: out[p]=float(dm)
    return out
DD={pid:dists(pid) for pid in TD+PM}
tdt_d={p:min(v[x] for x in range(s,e+1) if x in v) for p,v in DD.items() if p in TD and v}
# Polmu: span residues resolved? else flanks
pm_flank={}
for p in PM:
    v=DD[p]; 
    if not v: continue
    inside=[v[x] for x in range(spanB[0],spanB[1]+1) if x in v]
    left=max([x for x in v if x<spanB[0]],default=None); right=min([x for x in v if x>spanB[1]],default=None)
    pm_flank[p]=dict(inside_min=min(inside) if inside else None,n_inside_resolved=len(inside),left_anchor=left,left_d=v.get(left),right_anchor=right,right_d=v.get(right))
json.dump(dict(span=span_stats,dev=dev,tdt_min_dist_by_structure=tdt_d,polmu_flank=pm_flank,DD=DD),open('sup/nominate_stats.json','w'),indent=1)
print(json.dumps(dict(span=span_stats,dev=dev,tdt=tdt_d,pm=pm_flank),indent=1)[:6000])
