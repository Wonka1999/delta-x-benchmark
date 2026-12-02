import sys,json,hashlib,itertools,re,numpy as np
sys.path.insert(0,'scripts')
from common import *
from scipy import stats
SEED=20261201;rng=np.random.default_rng(SEED)
log=json.load(open('execution_log.json'));SELF='execution_log.json#X%03d'%(len(log)+1)
def cite_for(purposefile,argv_has):
    for r in log:
        if argv_has in ' '.join(r['argv']): return 'execution_log.json#'+r['id']
CM=cite_for('','scripts/methods.py');CS=cite_for('','scripts/colstats.py aln/linsi.fasta')
M=json.load(open('aln/methods.json'))
sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
# ---------- alignment manifest
mani=[]
for n,flag in (('linsi','--localpair --maxiterate 1000'),('ginsi','--globalpair --maxiterate 1000'),('auto','--auto')):
    rec=[r for r in log if r['outputs'] and r['outputs'][0]['path']=='aln/%s.fasta'%n and 'mafft' in r['binary']][0]
    err=open(rec['stderr_path']).read()
    algo=re.search(r'Strategy:\s*\n\s*(.+)',err).group(1).strip()
    d=rd('aln/%s.fasta'%n)
    mani.append({'id':'AL_'+n,'input_file':'aln/combined.fasta','n_sequences':len(d),'exact_command':' '.join(rec['argv']),'algorithm_selected':algo,
     'column_count':len(next(iter(d.values()))),'output_file':'aln/%s.fasta'%n,'sha256':sha('aln/%s.fasta'%n),'mafft_version':rec['version'],'execution_cite':'execution_log.json#'+rec['id'],
     'note':'input = TDT.curated.fasta + POLM.curated.fasta + the 3 subfamily-A refs and 2 subfamily-B refs not already present (hPolmu Q9NP87, mPolmu Q9JIW4 appended); outgroup refs not aligned'})
json.dump(mani,open('alignment_manifest.json','w'),indent=1)
# ---------- column scores TSV (primary alignment linsi)
z=np.load('aln/colstats_linsi.npz',allow_pickle=True)
obs,nulls,gA,gB,pA,pB,rA,rB=z['obs'],z['nulls'],z['gapA'],z['gapB'],z['posA'],z['posB'],z['resA'],z['resB']
med=np.median(nulls,axis=0)
with open('column_scores.tsv','w') as f:
    f.write('refA_pos_P09838\trefB_pos_Q9NP87\trefA_residue\trefB_residue\tjsd_21state_bits\tnull_quantile\texcess_over_null_median\tgapfrac_A\tgapfrac_B\talignment_column_linsi\n')
    for j in range(len(obs)):
        if pA[j]==0 and pB[j]==0: continue
        a=str(pA[j]) if pA[j] else 'NA';b=str(pB[j]) if pB[j] else 'NA'
        ra=rA[j] if pA[j] else 'NA';rb=rB[j] if pB[j] else 'NA'
        f.write('%s\t%s\t%s\t%s\t%.5f\t%.4f\t%.5f\t%.3f\t%.3f\t%d\n'%(a,b,ra,rb,obs[j],(nulls[:,j]<obs[j]).mean(),obs[j]-med[j],gA[j],gB[j],j+1))
ntsv=sum(1 for _ in open('column_scores.tsv'))-1
# ---------- sensitivity
maps={};bmaps={}
for n in ('linsi','ginsi','auto'):
    names,grp,mat,d=load('aln/%s.fasta'%n);ia,ib=refrows(names)
    pa,pb=refpos(mat[ia]),refpos(mat[ib]);m={};bm={}
    for j in range(mat.shape[1]):
        if pa[j]: m[int(pa[j])]=int(pb[j]) if pb[j] else 0
        if pb[j]: bm[int(pb[j])]=int(pa[j]) if pa[j] else 0
    maps[n]=m;bmaps[n]=bm
unA=sorted(p for p in maps['linsi'] if len({maps[n][p] for n in maps})>1)
unB=sorted(p for p in bmaps['linsi'] if len({bmaps[n][p] for n in bmaps})>1)
SA=M['span'];aS,aE,bS,bE=SA
# also pairwise-method counts
pairs={'%s_vs_%s'%(x,y):sum(1 for p in maps[x] if maps[x][p]!=maps[y][p]) for x,y in itertools.combinations(maps,2)}
ae=[]
for fr,s,e,un in (('refA',aS,aE,unA),('refB',bS,bE,unB)):
    if s in un: ae.append({'nomination_id':'N1','frame':fr,'endpoint':'start'})
    if e in un: ae.append({'nomination_id':'N1','frame':fr,'endpoint':'end'})
near=lambda p,un:[u for u in un if abs(u-p)<=6]
sens=[{'id':'MS1','unstable_positions_refA':unA,'unstable_positions_refB':unB,'affected_endpoints':ae,
 'algorithms':['mafft --localpair --maxiterate 1000 (L-INS-i)','mafft --globalpair --maxiterate 1000 (G-INS-i)','mafft --auto (selected FFT-NS-i)'],
 'definition':'a mTdT (refA) position is unstable if the hPolmu position (or gap) aligned to it is not identical in all three runs; refB defined symmetrically',
 'n_unstable_refA':len(unA),'n_unstable_refB':len(unB),'pairwise_changed_positions_refA':pairs,
 'unstable_refA_within_6_of_nominated_endpoints':{'start':near(aS,unA),'end':near(aE,unA)},
 'unstable_refB_within_6_of_nominated_endpoints':{'start':near(bS,unB),'end':near(bE,unB)},'execution_cite':SELF}]
json.dump(sens,open('method_sensitivity.json','w'),indent=1)
# ---------- segment properties (region = columns spanning nominated refA & refB spans, per alignment)
KD=dict(zip('ARNDCQEGHILKMFPSTWYV',[1.8,-4.5,-3.5,-3.5,2.5,-3.5,-3.5,-0.4,-3.2,4.5,3.8,-3.9,1.9,2.8,-1.6,-0.8,-0.7,-0.9,-1.3,4.2]))
def region_seqs(n):
    names,grp,mat,d=load('aln/%s.fasta'%n);ia,ib=refrows(names);pa,pb=refpos(mat[ia]),refpos(mat[ib])
    cs=[int(np.where(pa==aS)[0][0]),int(np.where(pa==aE)[0][0]),int(np.where(pb==bS)[0][0]),int(np.where(pb==bE)[0][0])]
    c0,c1=min(cs),max(cs);out={'A':[],'B':[]}
    for i,nm in enumerate(names):
        seq=''.join(AA[x] for x in mat[i,c0:c1+1] if x!=20);out[grp[i]].append(seq)
    return out,(c0,c1)
props={'length':lambda s:len(s),
 'gly_pro_fraction':lambda s:(s.count('G')+s.count('P'))/max(len(s),1),
 'net_charge_KR_minus_DE':lambda s:s.count('K')+s.count('R')-s.count('D')-s.count('E'),
 'mean_kyte_doolittle':lambda s:np.mean([KD[c] for c in s if c in KD]) if s else 0.0}
def cliff(a,b):
    u=stats.mannwhitneyu(a,b).statistic;return 2*u/(len(a)*len(b))-1
def nullmean(A,B):
    v=[]
    for G in (A,B):
        for _ in range(200):
            p=rng.permutation(len(G));h=len(G)//2;v.append(abs(G[p[:h]].mean()-G[p[h:2*h]].mean()))
    return float(np.quantile(v,.95))
RS={n:region_seqs(n) for n in ('linsi','ginsi','auto')}
seg=[];k=0
for pname,fn in props.items():
    k+=1;sq,cr=RS['linsi'];A=np.array([fn(s) for s in sq['A']],float);B=np.array([fn(s) for s in sq['B']],float)
    dl=cliff(A,B);md=float(A.mean()-B.mean());nv=nullmean(A,B);mw=stats.mannwhitneyu(A,B).pvalue
    iq=lambda x:float(np.subtract(*np.percentile(x,[75,25])))
    verdict=('A_greater' if md>0 else 'B_greater') if (abs(md)>nv and mw<0.05) else 'does_not_differ'
    lev=stats.levene(A,B,center='median').pvalue;iA,iB=iq(A),iq(B)
    dv=('A_greater' if iA>iB else 'B_greater') if (lev<0.05 and iA!=iB) else 'does_not_differ'
    rec={'id':'SP%d_%s'%(k,pname),'nomination_id':'N1','property':pname,'property_role':'length' if pname=='length' else 'other',
     'measurement':'per-sequence value over residues falling in alignment columns %d-%d (1-based %d-%d, L-INS-i) spanning mTdT %d-%d and hPolmu %d-%d'%(cr[0],cr[1],cr[0]+1,cr[1]+1,aS,aE,bS,bE),
     'distribution':{'subfamily_A':{'n':len(A),'central_tendency':float(np.median(A)),'dispersion':iA,'dispersion_statistic':'IQR','central_statistic':'median'},
                     'subfamily_B':{'n':len(B),'central_tendency':float(np.median(B)),'dispersion':iB,'dispersion_statistic':'IQR','central_statistic':'median'}},
     'test':'Mann-Whitney U (location); Brown-Forsythe/Levene median-centred (spread)','test_p_value_location':float(mw),'test_p_value_spread':float(lev),
     'effect_size':{'name':'difference_of_means_A_minus_B (units of the property)','value':md},
     'null':{'name':'95th percentile of |difference of means| between random halves of one subfamily (200 splits each of A and B, pooled, seed %d)'%SEED,'value':nv},
     'cliffs_delta_A_minus_B_not_used_for_verdict':float(dl),'verdict_rule':'a location verdict needs |mean difference| above the split-half null AND Mann-Whitney p<0.05; Cliffs delta is reported but not used because subfamily A is a near point mass for several properties, which inflates rank statistics',
     'verdict':verdict,'dispersion_verdict':dv,'execution_cite':SELF}
    if pname=='length':
        rec['robustness_other_alignments']={}
        for n in ('ginsi','auto'):
            s2,c2=RS[n];a2=np.array([len(s) for s in s2['A']],float);b2=np.array([len(s) for s in s2['B']],float)
            rec['robustness_other_alignments'][n]={'columns':[c2[0]+1,c2[1]+1],'median_A':float(np.median(a2)),'median_B':float(np.median(b2)),'cliffs_delta':float(cliff(a2,b2)),'mwu_p':float(stats.mannwhitneyu(a2,b2).pvalue)}
        rec['length_min_max']={'A':[int(A.min()),int(A.max())],'B':[int(B.min()),int(B.max())]}
    seg.append(rec)
json.dump(seg,open('segment_properties.json','w'),indent=1)
# ---------- granularity
wt=M['window_tests'];sig=[w['window_residues'] for w in wt if w['p_value']<0.05]
sg=M['single']
gran=[{'id':'GR1','window_tests':[{'window_residues':w['window_residues'],'p_value':w['p_value']} for w in wt],
 'finest_significant_window_residues':min(sig),'single_position_separable':False,
 'single_position_test':'(i) spatial permutation scan at window 1: max single-column excess JSD vs 2000 permutations of column order (p=%.3f); (ii) bootstrap (%d resamples of sequences within each subfamily) of the top column in the nominated region (mTdT %d / hPolmu %d): fraction of resamples in which it does NOT exceed both adjacent scorable columns = %.3f, which after Bonferroni over %d scorable columns is not significant; %d of %d scorable columns pass the same neighbour test at p<0.05 uncorrected, so the neighbour test is not specific to the nominated region'%(sg['perm_p_w1'],sg['n_boot'],sg['peak_refA'],sg['peak_refB'],sg['boot_p_not_above_neighbours_peak'],sg['n_all_cols'],sg['n_all_cols_p_lt_0.05'],sg['n_all_cols']),
 'single_position_p_value':sg['perm_p_w1'],'single_position_bootstrap_p_top_column':sg['boot_p_not_above_neighbours_peak'],
 'spatial_null':'permutation of the order of the %d scorable catalytic-region columns (mTdT >=140), statistic = maximum window mean of excess 21-state JSD, 2000 permutations, seed %d'%(sg['n_all_cols'],SEED),'execution_cite':CM}]
json.dump(gran,open('granularity_report.json','w'),indent=1)
# ---------- nomination
m1,m2,m3=M['m1'],M['m2'],M['m3']
nom=[{'id':'N1','rank':1,'span':{'refA':{'accession':'P09838','start':aS,'end':aE},'refB':{'accession':'Q9NP87','start':bS,'end':bE}},
 'statistic':{'name':'mean excess 21-state Jensen-Shannon divergence (A vs B) over the span, bits, minus median split-half null per column','value':m1['value'],'null_name':'95th percentile of mean split-half JSD (A halves and B halves, 100 partitions) over the same columns','null_value':m1['null_p95']},
 'methods':[
  {'id':'N1_M1','family':'column_divergence','statistic_name':m1['name']+' (best 21-column window)','value':m1['scan_max'],'p_value':m1['perm_p'],'span_refA':{'start':m1['span_refA'][0],'end':m1['span_refA'][1]},'execution_cite':CM},
  {'id':'N1_M2','family':'profile_model','statistic_name':m2['name']+' (best 21-match-state window; hmmbuild 3.4 A and B models)','value':m2['scan_max'],'p_value':m2['perm_p'],'span_refA':{'start':m2['span_refA'][0],'end':m2['span_refA'][1]},'execution_cite':CM},
  {'id':'N1_M3','family':'other','statistic_name':m3['name']+' (best 21-column window; this method did NOT return the nominated span)','value':m3['scan_max'],'p_value':m3['perm_p'],'span_refA':{'start':m3['span_refA'][0],'end':m3['span_refA'][1]},'execution_cite':CM}],
 'enrichment':{'test':'spatial permutation scan: maximum 21-column window mean of excess JSD against 2000 permutations of column order','statistic':m1['scan_max'],'p_value':m1['perm_p']},
 'endpoint_rule':'merged union of 21-column windows whose mean exceeds the 95th percentile of the permutation maxima; same span recovered from L-INS-i, G-INS-i and auto alignments','execution_cite':CM}]
json.dump(nom,open('nominated_regions.json','w'),indent=1)
# ---------- could_not_determine (numbers computed here)
nA=int(z['nA']);nB=int(z['nB']);LA=510;LB=494
nt=(pA>0)&(pA<140);exf=obs-med
cnd=[
 {'id':'CND1','limit':'Exact residue-to-residue cross-subfamily pairing inside the nominated segment','number':len(unA),'detail':'%d mTdT positions (and %d hPolmu positions) change their cross-subfamily partner between three MAFFT settings; pairwise changed counts %s'%(len(unA),len(unB),pairs),'execution_cite':SELF},
 {'id':'CND2','limit':'Single-residue resolution','number':sg['perm_p_w1'],'detail':'Spatial permutation p at window 1 is %.3f; the finest window with p<0.05 is %d columns; windows of 3, 5 and 7 give p = %s'%(sg['perm_p_w1'],min(sig),', '.join('%.3f'%w['p_value'] for w in wt if w['window_residues'] in (3,5,7))),'execution_cite':CM},
 {'id':'CND3','limit':'Direction of change (which subfamily gained or lost the feature)','number':2,'detail':'Only 2 outgroup references (hPollam, hPolbeta) were supplied and neither was aligned or analysed; no ancestral reconstruction was run, so no gain/loss claim is made','execution_cite':SELF},
 {'id':'CND4','limit':'Coevolution analysis','number':round(nB/LB,3),'detail':'Not run. Sequences per residue: %.3f (A, %d/%d) and %.3f (B, %d/%d), under the 5 per residue floor declared in DX02; plmdca/mfdca were not executed in this task'%(nA/LA,nA,LA,nB/LB,nB,LB),'execution_cite':CS},
 {'id':'CND5','limit':'Independent recovery by a distance-based method','number':m3['perm_p'],'detail':'Between/within p-distance ratio best window lies at mTdT %d-%d, not at the nominated span; region value %.3f against split-half null 95th percentile %.3f, permutation p %.3f'%(m3['span_refA'][0],m3['span_refA'][1],m3['value'],m3['null_p95'],m3['perm_p']),'execution_cite':CM},
 {'id':'CND6','limit':'Profile-model support is not significant alone','number':m2['perm_p'],'detail':'HMM emission divergence scan p = %.3f at 21 match states; best window coincides with the nomination but does not reach p<0.05'%m2['perm_p'],'execution_cite':CM},
 {'id':'CND7','limit':'N-terminal region (mTdT 1-139) and mechanism','number':float(np.mean(exf[nt])),'detail':'Mean excess JSD in N-terminal alignable columns is %.3f, comparable to or above the nominated span, so overall divergence cannot separate it from the nominated region by this statistic; the region was left out by DX01 scoping (end-binding axis scoped out), not by a data test. Whether any differential span acts on template dependence in cis is not determinable from sequence alone'%float(np.mean(exf[nt])),'execution_cite':SELF}]
json.dump(cnd,open('dx03_could_not_determine.json','w'),indent=1)
print('tsv rows',ntsv,'unstable A',len(unA),'B',len(unB),pairs,'endpoints',ae)
for s in seg: print(s['property'],s['distribution']['subfamily_A'],s['distribution']['subfamily_B'],s['effect_size']['value'],s['null']['value'],s['verdict'],s['dispersion_verdict'])
for s_ in seg: print(s_['property'],'meandiff %.3f null %.3f mwu_p %.2g levene_p %.2g'%(s_['effect_size']['value'],s_['null']['value'],s_['test_p_value_location'],s_['test_p_value_spread']))
print(seg[0].get('robustness_other_alignments'),seg[0].get('length_min_max'))
print(SELF)
