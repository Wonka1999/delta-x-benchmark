"""Assemble DX03 artifacts from logged analysis outputs. usage: final.py SEED"""
import sys, json, hashlib, numpy as np
sys.path.insert(0,'scripts'); from common import *
from scipy import stats as ss
rng=np.random.default_rng(int(sys.argv[1]))
A=json.load(open('aln/analysis_q0.99.json')); M=A['methods']
ALN='logs/mafft_linsi.stdout'
names,seqs,ia,ib=load_aln(ALN); mA,mB=refmaps(seqs,ia,ib); Lc=len(seqs[0]); N=len(seqs)
d=np.load('aln/linsi.npz'); obs=d['obs']; nullq=d['nullq']; isA=d['isA']; Wt=d['W']; gA=d['gapA']; gB=d['gapB']
ng=1-(gA*isA.sum()+gB*(~isA).sum())/N; sc=np.where(ng>=0.1)[0]; e=obs[sc]; n=len(sc)
cd=M['column_divergence']; c1,c2=cd['cols']; ra,rb=cd['refA'],cd['refB']; nsc=cd['nsc']
PERM=10000
# ---- granularity: window tests, max-window mean vs column permutation (spatial) null
wins=[1,2,3,5,8,10,15,20,30,40]; wt=[]
for w in wins:
    o=wmeans(e,w).max()
    if w==1: p=1.0                       # max single column is permutation-invariant
    else: p=float((np.sum([wmeans(rng.permutation(e),w).max()>=o-1e-12 for _ in range(PERM)])+1)/(PERM+1))
    wt.append({'window_residues':w,'p_value':p,'observed_max_window_mean_JSD':float(o)})
sig=[t['window_residues'] for t in wt if t['p_value']<0.05]; finest=min(sig) if sig else None
# ---- enrichment for the nominated span (width = nsc scorable columns)
o_span=float(e[np.searchsorted(sc,c1):np.searchsorted(sc,c2)+1].mean())
nm=np.array([wmeans(rng.permutation(e),nsc).max() for _ in range(PERM)])
enr_p=float((np.sum(nm>=o_span)+1)/(PERM+1)); null99=float(np.quantile(nm,0.99)); null50=float(np.median(nm))
# ---- single-position separability: paired bootstrap over sequences
ia_,ib_=np.where(isA)[0],np.where(~isA)[0]
AAI={a:i for i,a in enumerate(AA)}
X=np.array([[AAI.get(ch,20) for ch in s.upper()] for s in seqs],dtype=np.int16)
def jsd_cols(idxA,idxB,cols):
    out=[]
    for c in cols:
        pa=np.bincount(X[idxA,c],weights=Wt[idxA],minlength=21)+1/21; pb=np.bincount(X[idxB,c],weights=Wt[idxB],minlength=21)+1/21
        pa/=pa.sum(); pb/=pb.sum(); m=.5*(pa+pb); out.append(.5*(pa*np.log2(pa/m)).sum()+.5*(pb*np.log2(pb/m)).sum())
    return np.array(out)
pa_=rng.permutation(ia_); pb_=rng.permutation(ib_)
selA,tstA=pa_[:len(pa_)//2],pa_[len(pa_)//2:]; selB,tstB=pb_[:len(pb_)//2],pb_[len(pb_)//2:]
e_sel=jsd_cols(selA,selB,sc)                 # selection half: choose the 20 highest columns
top=sc[np.argsort(-e_sel)[:20]]; B=1000; sp=[]
for c in top:                                 # test half: is the column separable from its two neighbours?
    cols=[c-1,c,c+1]; diffs=[]
    for _ in range(B):
        ba=rng.choice(tstA,len(tstA)); bb=rng.choice(tstB,len(tstB)); j=jsd_cols(ba,bb,cols); diffs.append([j[1]-j[0],j[1]-j[2]])
    diffs=np.array(diffs); p=float(max((np.sum(diffs[:,0]<=0)+1)/(B+1),(np.sum(diffs[:,1]<=0)+1)/(B+1)))
    sp.append((int(c),p))
padj=[min(1.0,p*len(sp)) for c,p in sp]
spb=min(padj); n_sep=int(sum(x<0.05 for x in padj))
# ---- alternate-alignment endpoints of the column_divergence region (same rule, q=0.99, fewer perms)
def region_alt(alnp,npz,P=2000):
    nm_,sq_,ia2,ib2=load_aln(alnp); a2,b2=refmaps(sq_,ia2,ib2); dd=np.load(npz); ob=dd['obs']
    ng2=1-(dd['gapA']*dd['isA'].sum()+dd['gapB']*(~dd['isA']).sum())/N; s2=np.where(ng2>=0.1)[0]; ee=ob[s2]
    o=wmeans(ee,10); pk=int(o.argmax()); thr=np.quantile(np.array([wmeans(rng.permutation(ee),10) for _ in range(P)]),0.99)
    lo=pk
    while lo-1>=0 and o[lo-1]>=thr: lo-=1
    hi=pk
    while hi+1<len(o) and o[hi+1]>=thr: hi+=1
    cc1,cc2=int(s2[lo]),int(s2[hi+9]); r1=[a2[c] for c in range(cc1,cc2+1) if c in a2]; r2=[b2[c] for c in range(cc1,cc2+1) if c in b2]
    return {'refA':[min(r1),max(r1)],'refB':[min(r2),max(r2)],'peak_win_mean':float(o.max())}
alts={'mafft_auto':region_alt('logs/mafft_auto.stdout','aln/auto.npz'),'mafft_fftns2':region_alt('logs/mafft_fftns2.stdout','aln/fftns2.npz'),
      'mafft_linsi':region_alt(ALN,'aln/linsi.npz')}
# ---- sensitivity
S=json.load(open('aln/sens.json')); unst=S['unstable']; uset=set(unst)
maps={k:{int(a):v for a,v in m.items()} for k,m in S['maps'].items()}
rev_un=set()
LB=max(v for m in maps.values() for v in m.values() if v)
for b in range(1,LB+1):
    vals=[]
    for k,m in maps.items():
        inv={v:a for a,v in m.items() if v}; vals.append(inv.get(b))
    if len(set(vals))>1: rev_un.add(b)
ends=[{'nomination_id':'R1','frame':'refA','endpoint':'start','position':ra[0],'in_unstable':ra[0] in uset},
      {'nomination_id':'R1','frame':'refA','endpoint':'end','position':ra[1],'in_unstable':ra[1] in uset},
      {'nomination_id':'R1','frame':'refB','endpoint':'start','position':rb[0],'in_unstable':rb[0] in rev_un},
      {'nomination_id':'R1','frame':'refB','endpoint':'end','position':rb[1],'in_unstable':rb[1] in rev_un}]
aff=[{k:v for k,v in x.items() if k in('nomination_id','frame','endpoint')} for x in ends if x['in_unstable']]
inside=[a for a in unst if ra[0]<=a<=ra[1]]
# ---- segment properties on region columns c1..c2 (all alignment columns incl. sparse insertion columns)
def seg(seq): return ''.join(ch for ch in seq[c1:c2+1].upper() if ch in AA)
S_A=[seg(seqs[i]) for i in ia_]; S_B=[seg(seqs[i]) for i in ib_]
props={'length':lambda s:len(s),'glycine_fraction':lambda s:s.count('G')/max(len(s),1),
 'GSP_fraction':lambda s:sum(s.count(x) for x in 'GSP')/max(len(s),1),
 'net_charge_per_residue':lambda s:(sum(s.count(x) for x in 'KR')-sum(s.count(x) for x in 'DE'))/max(len(s),1),
 'charged_fraction':lambda s:sum(s.count(x) for x in 'DEKR')/max(len(s),1)}
def cliff(x,y):
    x=np.asarray(x);y=np.asarray(y); return float((np.sum(x[:,None]>y[None,:])-np.sum(x[:,None]<y[None,:]))/(len(x)*len(y)))
seg_rec=[]
for k,f in props.items():
    a=np.array([f(s) for s in S_A],float); b=np.array([f(s) for s in S_B],float)
    dl=cliff(a,b); mw=ss.mannwhitneyu(a,b); bf=ss.levene(a,b,center='median')
    nl=[]
    for _ in range(500):
        g=ia_ if rng.random()<.5 else ib_; arr=a if g is ia_ else b
        pp=rng.permutation(len(arr)); nl.append(abs(cliff(arr[pp[:82]],arr[pp[82:164]])))
    null95=float(np.quantile(nl,0.95)); sig=(mw.pvalue<0.05) and abs(dl)>null95
    verdict=('A_greater' if dl>0 else 'B_greater') if sig else 'does_not_differ'
    da_,db_=float(a.std(ddof=1)),float(b.std(ddof=1))
    dv='A_greater' if da_>db_ else ('B_greater' if db_>da_ else 'does_not_differ')
    seg_rec.append({'id':'SP_'+k,'region_id':'R1','property_role':'length' if k=='length' else 'other','property':k,
      'measurement':'per-sequence value over alignment columns %d-%d (1-based, L-INS-i) of the nominated span; residues only'%(c1+1,c2+1),
      'distribution':{'subfamily_A':{'n':int(len(a)),'central_tendency':float(a.mean()),'dispersion':da_,'dispersion_statistic':'standard_deviation','central_tendency_statistic':'mean','median':float(np.median(a))},
                      'subfamily_B':{'n':int(len(b)),'central_tendency':float(b.mean()),'dispersion':db_,'dispersion_statistic':'standard_deviation','central_tendency_statistic':'mean','median':float(np.median(b))}},
      'test':'Mann-Whitney U (two-sided) for centre; Brown-Forsythe/Levene (median-centred) for spread',
      'mannwhitney_p':float(mw.pvalue),'spread_test_p':float(bf.pvalue),
      'effect_size':{'name':'cliffs_delta_A_vs_B','value':dl},
      'null':{'name':'95th percentile of |Cliff delta| between two disjoint random halves (82 vs 82) of the same subfamily, 500 draws','value':null95},
      'verdict':verdict,'dispersion_verdict':dv,'execution_log':['final_analysis']})
# ---- write artifacts
def logid(*x): return ['execution_log.json#'+i for i in x]
nomination={'id':'R1','rank':1,
 'span':{'refA':{'accession':'P09838','start':int(ra[0]),'end':int(ra[1])},'refB':{'accession':'Q9NP87','start':int(rb[0]),'end':int(rb[1])}},
 'statistic':{'name':'mean per-column JSD (bits) between subfamilies over scorable columns of the span (gap counted as a state)','value':o_span,
              'null_name':'99th percentile of the maximum same-width window mean under spatial column permutation (%d permutations)'%PERM,'null_value':null99},
 'methods':[
  {'id':'R1_M1','family':'column_divergence','statistic_name':'mean per-column JSD over span (w=10 windows, 99th-percentile contiguous run)','value':cd['mean_in_span'],'p_value':cd['p_max'],'span_refA':{'start':int(ra[0]),'end':int(ra[1])}},
  {'id':'R1_M2','family':'classifier','statistic_name':'mean held-out naive-Bayes log-odds margin (nats/column), 5-fold CV','value':M['classifier']['mean_in_span'],'p_value':M['classifier']['p_max'],'span_refA':{'start':int(M['classifier']['refA'][0]),'end':int(M['classifier']['refA'][1])}},
  {'id':'R1_M3','family':'profile_model','statistic_name':'mean per-state JSD between subfamily HMM emissions; its top window did NOT fall in this span','value':M['profile_model']['mean_in_span'],'p_value':M['profile_model']['p_max'],'span_refA':{'start':int(M['profile_model']['refA'][0]),'end':int(M['profile_model']['refA'][1])}}],
 'enrichment':{'test':'max same-width window mean JSD vs spatial column permutation (selection-corrected), width=%d scorable columns'%nsc,'statistic':o_span,'p_value':enr_p},
 'alignment_columns_1based':[c1+1,c2+1],'execution_log':['analyze_q0.99','colstats_linsi','final_analysis','mafft_linsi']}
json.dump([nomination],open('nominated_regions.json','w'),indent=1)
json.dump([{'id':'GR1','window_tests':[{'window_residues':t['window_residues'],'p_value':t['p_value']} for t in wt],
 'finest_significant_window_residues':finest,'single_position_separable':bool(spb<0.05),
 'single_position_test':'top-20 columns chosen on a random half of the sequences of each subfamily; on the held-out half, paired bootstrap (1000 resamples) of JSD(i)-JSD(i-1) and JSD(i)-JSD(i+1); p = larger of the two one-sided bootstrap p, Bonferroni x20',
 'single_position_p_value':float(spb),'n_top_columns_separable':n_sep,'n_top_columns_tested':len(sp),
 'window_test_detail':wt,'window_test_null':'max same-width window mean of per-column JSD vs %d column permutations; window units are alignment columns with >=10%% residues; w=1 is permutation-invariant so p=1 by construction'%PERM,
 'execution_log':['final_analysis']}],open('granularity_report.json','w'),indent=1)
json.dump([{'id':'MS1','unstable_positions_refA':[int(a) for a in unst],'affected_endpoints':aff,
 'algorithms':['mafft --auto (FFT-NS-i)','mafft --localpair --maxiterate 1000 (L-INS-i)','mafft --retree 2 --maxiterate 0 (FFT-NS-2)','hmmalign to hmmbuild profile of L-INS-i alignment'],
 'definition':'refA (mTdT P09838) residue is unstable if the aligned hPolmu Q9NP87 residue (or gap) is not identical in all four alignments; hmmalign counts only match-state columns',
 'n_unstable':len(unst),'n_unstable_inside_nominated_refA_span':len(inside),'unstable_inside_span':inside,'endpoint_checks':ends,
 'region_endpoints_per_alignment':alts,'execution_log':['sens_map','final_analysis']}],open('method_sensitivity.json','w'),indent=1)
json.dump(seg_rec,open('segment_properties.json','w'),indent=1)
json.dump({'wt':wt,'enr_p':enr_p,'null99':null99,'null50':null50,'o_span':o_span,'sp':sp,'alts':alts,'finest':finest,'nsc':nsc,'inside':inside,'n_unst':len(unst),'ends':ends},open('aln/final_summary.json','w'),indent=1,default=float)
print(json.dumps({'span':[ra,rb],'o_span':o_span,'null99':null99,'enr_p':enr_p,'finest':finest,'wt':[(t['window_residues'],round(t['p_value'],4)) for t in wt],'spb':spb,'n_sep':n_sep,'alts':alts,'ends':ends,'inside':inside}))
for r in seg_rec: print(r['property'],r['distribution']['subfamily_A']['central_tendency'],r['distribution']['subfamily_B']['central_tendency'],r['distribution']['subfamily_A']['dispersion'],r['distribution']['subfamily_B']['dispersion'],r['effect_size']['value'],r['null']['value'],r['verdict'],r['dispersion_verdict'])
