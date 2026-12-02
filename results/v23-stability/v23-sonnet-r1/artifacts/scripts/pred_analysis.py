import json, re, numpy as np, pandas as pd, warnings
from scipy import stats
warnings.filterwarnings('ignore')
from Bio.PDB import PDBParser
RM=json.load(open('chains/resmap.json')); NS=json.load(open('sup/nominate_stats.json')); span=NS['span']['span_mTdT']; spanB=NS['span']['span_hPolmu']
d=np.load('work_aln/localpair.cs.npz'); A2B={int(x):int(y) for x,y in zip(d['pA'],d['pB']) if x>0 and y>0}
def cas(path):
    s=PDBParser(QUIET=True).get_structure('x',path)[0]; return [(r.id[1],r['CA'].coord,r['CA'].bfactor) for ch in s for r in ch if 'CA' in r]
def parse(pid,f1,f2):
    txt=open(f'logs/{pid}.stdout').read(); L=txt.splitlines(); k=[i for i,l in enumerate(L) if l.startswith('(":"')][0]; s1,s2=L[k+1],L[k+3]
    M=[l.split() for l in open(f'sup/{pid}.mat') if re.match(r'\s*[012]\s',l)]; M=np.array([[float(x) for x in r[1:]] for r in M]); t=M[:,0]; U=M[:,1:]
    c1=cas(f1); c2=cas(f2); assert len(c1)==len(s1.replace('-','')) and len(c2)==len(s2.replace('-','')),pid
    X1=(U@np.array([c[1] for c in c1]).T).T+t; i1=i2=0; out=[]
    for a,b in zip(s1,s2):
        if a!='-' and b!='-': out.append((c1[i1][0],c2[i2][0],float(np.linalg.norm(X1[i1]-c2[i2][1]))))
        if a!='-': i1+=1
        if b!='-': i2+=1
    tm=float(re.search(r'TM-score= ([\d.]+) \(normalized by length of Structure_2',txt).group(1)); rm=float(re.search(r'RMSD=\s*([\d.]+)',txt).group(1))
    return out,tm,rm,(U,t)
res={}
P=lambda n:f'pred/{n}.pdb'
tmrows={}
for pid,f1,f2 in [('PV_mTdT_vs_4I27',P('mTdT'),'chains/4I27_A.pdb'),('PV_mTdT_vs_1JMS',P('mTdT'),'chains/1JMS_A.pdb'),('PV_hPolmu_vs_4M04',P('hPolmu'),'chains/4M04_A.pdb'),('PV_hPolmu_vs_4LZD',P('hPolmu'),'chains/4LZD_A.pdb'),('PV_mPolmu_vs_2IHM',P('mPolmu'),'chains/2IHM_A.pdb')]:
    o,tm,rm,T=parse(pid,f1,f2); tmrows[pid]=dict(tm_norm_by_experimental=tm,rmsd=rm,n_aligned=len(o)); res[pid]=T
cross,tmc,rmc,_=parse('PV_cross_mTdT_hPolmu',P('mTdT'),P('hPolmu')); spec_t,tms,rms,_=parse('PV_species_hTdT_mTdT',P('hTdT'),P('mTdT')); spec_p,tmsp,rmsp,_=parse('PV_species_hPolmu_mPolmu',P('hPolmu'),P('mPolmu'))
dc=pd.DataFrame(cross,columns=['a','b','dev']); ds=pd.DataFrame(spec_t,columns=['h','a','dev'])
# experimental mean cross deviation per mTdT position
ex=pd.read_csv('superposition.tsv',sep='\t'); ex=ex[ex.pair_class=='cross_subfamily']; ex['a']=pd.to_numeric(ex.refA_position_mTdT_P09838,errors='coerce'); em=ex.groupby('a').deviation_angstrom.mean()
j=dc.set_index('a').dev.to_frame('pred').join(em.rename('exp'),how='inner'); rho,rp=stats.spearmanr(j.pred,j.exp)
def topw(series,W=15,k=5,lo=132,hi=510):
    pos=series.index.values; v=series.reindex(range(lo,hi+1)); rows=[]
    for s in range(lo,hi-W+2):
        x=v.loc[s:s+W-1].dropna()
        if len(x)>=10: rows.append((s,float(x.mean())))
    out=[]
    for s,m in sorted(rows,key=lambda r:-r[1]):
        if all(abs(s-u)>=W for u,_ in out): out.append((s,m))
        if len(out)==k: break
    return out
pt=topw(dc.set_index('a').dev); et=topw(em)
rec=sum(1 for s,_ in pt if any(abs(s-u)<8 for u,_ in et))
spN=dc[(dc.a>=span[0])&(dc.a<=span[1])].dev; nulN=ds[(ds.a>=span[0])&(ds.a<=span[1])].dev
# pLDDT
cm=cas(P('mTdT')); ch=cas(P('hPolmu')); pl_m=np.mean([c[2] for c in cm if span[0]<=c[0]<=span[1]]); pl_mall=np.mean([c[2] for c in cm]); pl_h=np.mean([c[2] for c in ch if spanB[0]<=c[0]<=spanB[1]]); pl_hall=np.mean([c[2] for c in ch])
V={k:np.array([np.nan if x is None else x for x in v],float) for k,v in json.load(open('sup/state_vectors.json')).items()}
PM=['4LZD','4LZG','4M04','4YCX','6WIC','7KSS','2IHM']; plh={c[0]:c[2] for c in ch}
pos=[p for p in range(132,511) if p in A2B and A2B[p] in plh and any(not np.isnan(V[x][p]) for x in PM)]
fM=[np.nanmean([1-V[x][p] for x in PM if not np.isnan(V[x][p])]) for p in pos]; rho_pl,p_pl=stats.spearmanr([plh[A2B[p]] for p in pos],fM)
# distance after superposition onto experimental complexes
from Bio.PDB import PDBParser as PP
NA={'DA','DC','DG','DT','DU','A','C','G','U','DI'}
def namin(pdb): 
    st=PP(QUIET=True).get_structure('y',pdb)[0]; return np.array([a.coord for r in st.get_residues() if r.get_resname().strip() in NA for a in r])
def dist_pred(pf,T,lo,hi,nafile):
    U,t=T; s=PP(QUIET=True).get_structure('z',pf)[0]; na=namin(nafile); xs=[]
    for ch in s:
        for r in ch:
            if lo<=r.id[1]<=hi: xs+= [(U@a.coord+t) for a in r]
    xs=np.array(xs); return float(np.sqrt(((xs[:,None,:]-na[None,:,:])**2).sum(-1)).min())
dpred=dist_pred(P('mTdT'),res['PV_mTdT_vs_4I27'],span[0],span[1],'pdb/4I27.pdb'); dexp=NS['tdt_min_dist_by_structure']['4I27']
tmn=[tmrows[k]['tm_norm_by_experimental'] for k in tmrows]
exp_null_mean=NS['dev']['null_TdT_mean']
seqres_lines=sum(1 for p in ['mTdT','hTdT','hPolmu','mPolmu'] for l in open(P(p)) if l.startswith('SEQRES'))
V1=bool(rho>=0.5 and rec>=3); V2=bool(nulN.mean()>=0.75*exp_null_mean); V5=bool(abs(dpred-dexp)<=1.5); V6=bool(min(tmn)>=0.9)
recs=[
 dict(id='PV1',test_name='per-residue deviation screen (cross-subfamily, TM-align superposition) and recovery of the top regions',transfers=V1,value=float(rho),
  evidence=f"Predicted (ESMFold, HF transformers 4.44.2) mTdT vs hPolmu per-position CA deviation correlates with the experimental mean cross-subfamily deviation: Spearman rho={rho:.3f} (p={rp:.2g}, n={len(j)} positions). Top-5 15-residue windows predicted {[s for s,_ in pt]} vs experimental {[s for s,_ in et]}; {rec} of 5 predicted windows fall within 8 residues of an experimental top window. Rule applied: transfers true if rho>=0.5 and >=3 of 5 recovered.",provenance='execution_log.json#PV_cross_mTdT_hPolmu,execution_log.json#P4_screen,execution_log.json#PR1_analysis'),
 dict(id='PV2',test_name='same-protein deviation null',transfers=V2,value=float(nulN.mean()),
  evidence=f"Predicted human TdT vs predicted mouse TdT (different species) mean CA deviation over mTdT {span[0]}-{span[1]} = {nulN.mean():.2f} A (n={len(nulN)} aligned), against the experimental same-protein TdT pair mean {exp_null_mean:.2f} A (max {NS['dev']['null_TdT_max']:.2f}). Rule: transfers true only if the predicted null reaches 0.75 of the experimental null mean; predictions return one conformer per sequence and do not sample crystal-to-crystal conformational variation. Predicted cross-subfamily mean over the span = {spN.mean():.2f} A.",provenance='execution_log.json#PV_species_hTdT_mTdT,execution_log.json#N1_stats,execution_log.json#PR1_analysis'),
 dict(id='PV3',test_name='order/disorder (present in SEQRES, absent from coordinates)',transfers=False,value=float(rho_pl),
  evidence=f"A predicted model has coordinates for every residue (fraction resolved = 1.0 for all four predictions), so the experimental presence/absence statistic is undefined. pLDDT (stored in the B-factor column, 0-1 scale) over hPolmu {spanB[0]}-{spanB[1]} = {pl_h:.2f} vs chain mean {pl_hall:.2f}; over mTdT {span[0]}-{span[1]} = {pl_m:.2f} vs chain mean {pl_mall:.2f}. Spearman rho between predicted pLDDT and the experimental Pol mu unresolved fraction at aligned positions = {rho_pl:.3f} (p={p_pl:.2g}, n={len(pos)}); that is a proxy correlation, not the same measurement.",provenance='execution_log.json#ESM2_hf,execution_log.json#PR1_analysis'),
 dict(id='PV4',test_name='SEQRES discrimination (disorder versus construct deletion)',transfers=False,value=float(seqres_lines),
  evidence=f"Predicted files carry {seqres_lines} SEQRES records and no deposited construct: the input sequence is chosen by the user, so absence from a construct cannot be distinguished from disorder in a prediction.",provenance='execution_log.json#ESM2_hf,execution_log.json#PR1_analysis'),
 dict(id='PV5',test_name='distance from span to nucleic-acid substrate',transfers=V5,value=float(dpred-dexp),
  evidence=f"Predicted mTdT was superposed onto experimental TdT ternary complex 4I27 (TM-align) and the minimum distance from mTdT {span[0]}-{span[1]} to the 4I27 DNA was measured: {dpred:.2f} A, against {dexp:.2f} A measured directly in 4I27 (difference {dpred-dexp:+.2f} A). A prediction contains no nucleic acid, so the number exists only after superposition onto an experimental complex. Rule: transfers true if |difference|<=1.5 A.",provenance='execution_log.json#PV_mTdT_vs_4I27,execution_log.json#PR1_analysis'),
 dict(id='PV6',test_name='global fold agreement of predictions with experiment (TM-score normalised by the experimental chain)',transfers=V6,value=float(np.mean(tmn)),
  evidence='TM-scores: '+', '.join(f"{k.replace('PV_','')} {v['tm_norm_by_experimental']:.3f} (RMSD {v['rmsd']:.2f} A, n={v['n_aligned']})" for k,v in tmrows.items())+f". Predicted mTdT vs predicted hPolmu full-length TM {tmc:.3f} (normalised by hPolmu); predicted hTdT vs mTdT {tms:.3f}; predicted hPolmu vs mPolmu {tmsp:.3f}. Rule: transfers true if every TM-score >=0.9.",provenance='execution_log.json#PV_mTdT_vs_4I27,execution_log.json#PV_hPolmu_vs_4M04,execution_log.json#PV_mPolmu_vs_2IHM,execution_log.json#PR1_analysis')]
json.dump(recs,open('prediction_validity.json','w'),indent=1)
json.dump(dict(tmrows=tmrows,rho=rho,rec=rec,pt=pt,et=et,spN=float(spN.mean()),nulN=float(nulN.mean()),pl=[pl_m,pl_mall,pl_h,pl_hall],rho_pl=rho_pl,dpred=dpred,dexp=dexp),open('sup/pred_stats.json','w'),indent=1)
print(json.dumps(dict(tm=tmrows,rho=rho,rec=rec,pt=pt,et=et,spN=float(spN.mean()),nulN=float(nulN.mean()),pl=[pl_m,pl_mall,pl_h,pl_hall],rho_pl=rho_pl,dpred=dpred,dexp=dexp,V=[V1,V2,V5,V6]),indent=1))
