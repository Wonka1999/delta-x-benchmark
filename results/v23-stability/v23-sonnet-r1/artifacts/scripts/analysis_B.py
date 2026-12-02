import numpy as np, json, hashlib, re
from scipy import stats
R=json.load(open('work_aln/resultsA.json')); log={r['id']:r for r in json.load(open('execution_log.json'))}
rng=np.random.default_rng(31)
PROV='execution_log.json#A1_analysis'
sA=R['span_refA']; sB=R['span_refB']; m=R['methods']
# ---- nominated_regions
def mrec(i,fam,name,d,val=None,p=None):
    sp=d['span']
    return dict(id=i,family=fam,statistic_name=name,value=float(d['value'] if val is None else val),p_value=float(d['p'] if p is None else p),span_refA=dict(start=sp[0],end=sp[1]))
nom=[dict(id='N1',rank=1,
 span=dict(refA=dict(accession='P09838',start=sA[0],end=sA[1]),refB=dict(accession='Q9NP87',start=sB[0],end=sB[1])),
 statistic=dict(name='mean A-vs-B Jensen-Shannon divergence over span columns (bits, L-INS-i merged alignment)',value=R['stat']['value'],
   null_name='mean per-column 95th percentile of size-matched within-subfamily split-half JSD (200 splits x 2 subfamilies)',null_value=R['stat']['null_value']),
 methods=[mrec('N1_M1','column_divergence','mean excess JSD (observed minus split-half median) over the run where 5-column smoothed excess >= its 75th percentile',m['column_divergence']),
          mrec('N1_M2','profile_model','mean excess match-state JSD between hmmbuild profiles of A and B over the run (minus split-half-HMM median)',m['profile_model']),
          mrec('N1_M3','other','mean |Cohen d| of Kyte-Doolittle hydropathy between subfamilies over the run (window returned: 10 columns only)',m['other'])],
 enrichment=dict(test='block-permutation (block 5 positions, 2000 permutations) of per-position excess JSD along mTdT; observed mean of the delineated run compared with the maximum mean over all windows of the same length in each permuted vector',
   statistic=R['region_mean_excess'],p_value=R['enrichment_p']),
 provenance=PROV,
 notes='Span = run around the top 20-residue window (mTdT 378-397, top in L-INS-i, G-INS-i and FFT-NS-2 alignments) extended while 5-position smoothed excess >= its 75th percentile ('+f"{R['T_sm5']:.3f}"+'). refB span = hPolmu residues in the same alignment columns. Alignment columns inside this span include 388-395 (mTdT), whose cross-subfamily pairing is method-dependent; no residue pairing is claimed.')]
json.dump(nom,open('nominated_regions.json','w'),indent=1)
# ---- granularity
sp=R['single_pos']; w1=[t for t in R['window_tests'] if t['window_residues']==1][0]['p_value']
gr=[dict(id='G1',window_tests=[dict(window_residues=t['window_residues'],p_value=t['p_value']) for t in R['window_tests']],
 finest_significant_window_residues=int(R['finest']),single_position_separable=False,
 single_position_test=f"Two tests. (a) spatial block-permutation null at window=1 (max single-position excess vs block-permuted maxima, 2000 perms): p={w1:.3f}. (b) bootstrap over sequences (500 resamples) of whether the sharpest local peak (mTdT {sp['star_refA']}) exceeds both neighbours: p={sp['p']:.4f}, and {sp['frac_positions_sep95']*100:.0f}% of positions exceed both neighbours in >=95% of resamples. (b) measures reproducibility of a local ordering, not localisation of the enrichment signal; separability is called only if (a) also passes, and it does not.",
 single_position_p_value=float(w1),provenance=PROV,
 note='Window tests are global (maximum over the whole protein) so the finest significant window (10) is set by the strongest window anywhere (mTdT 130-139), not by the nominated region.')]
json.dump(gr,open('granularity_report.json','w'),indent=1)
# ---- sensitivity
def clusters(v,gap=3):
    out=[];
    for x in v:
        if out and x-out[-1][1]<=gap: out[-1][1]=x
        else: out.append([x,x])
    return out
cA=clusters(R['unstable_refA']); cB=clusters(R['unstable_refB'])
def inside(x,cl): return any(a<=x<=b for a,b in cl)
aff=[]
for nid,fr,ep,pos,cl in (('N1','refA','start',sA[0],cA),('N1','refA','end',sA[1],cA),('N1','refB','start',sB[0],cB),('N1','refB','end',sB[1],cB)):
    if inside(pos,cl): aff.append(dict(nomination_id=nid,frame=fr,endpoint=ep))
ms=[dict(id='MS1',unstable_positions_refA=[int(x) for x in R['unstable_refA']],unstable_positions_refB=[int(x) for x in R['unstable_refB']],
 affected_endpoints=aff,algorithms=['mafft --localpair --maxiterate 1000 (L-INS-i)','mafft --globalpair --maxiterate 1000 (G-INS-i)','mafft --retree 2 --maxiterate 0 (FFT-NS-2)'],
 definition='A reference position is unstable if the partner position in the other subfamily reference (mTdT<->hPolmu; 0 = gap) differs in any of the three alignments. Endpoint flagged if inside a cluster of unstable positions (clusters merge unstable positions <=3 apart).',
 clusters_refA=cA,clusters_refB=cB,n_unstable_refA=len(R['unstable_refA']),provenance=PROV,
 endpoint_note=f"N1 endpoints: refA {sA[0]},{sA[1]}; refB {sB[0]},{sB[1]}. Unstable cluster inside the span interior: refA {[c for c in cA if sA[0]<=c[0]<=sA[1]]}; refB {[c for c in cB if sB[0]<=c[0]<=sB[1]]}.")]
json.dump(ms,open('method_sensitivity.json','w'),indent=1)
# ---- alignment manifest
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
man=[]
for i,(lid,pth) in enumerate((('M1_localpair','work_aln/merged.localpair.aln'),('M2_globalpair','work_aln/merged.globalpair.aln'),('M3_fftns2','work_aln/merged.fftns2.aln'))):
    err=open(f'logs/{lid}.stderr').read(); strat=re.search(r'Strategy:\s*\n\s*(.+)',err).group(1).strip()
    ncol=len(''.join(l.strip() for l in open(pth).read().split('>')[1].split('\n')[1:]))
    man.append(dict(id=f'AL{i+1}',input_file='work_aln/merged.fasta',input_sha256=sha('work_aln/merged.fasta'),output_file=pth,
      command=' '.join(log[lid]['argv'])+' > '+pth,mafft_version=log[lid]['version'],algorithm_selected=strat,n_sequences=489,column_count=ncol,sha256=sha(pth),
      provenance=f'execution_log.json#{lid}',
      role='primary (statistics, nomination)' if i==0 else 'method-sensitivity comparison'))
json.dump(man,open('alignment_manifest.json','w'),indent=1)
# ---- segment properties
def load(p):
    nn=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): nn.append(l[1:]);s.append([])
        elif l: s[-1].append(l)
    return nn,[''.join(x) for x in s]
KD=dict(zip('ARNDCQEGHILKMFPSTWYV',[1.8,-4.5,-3.5,-3.5,2.5,-3.5,-3.5,-0.4,-3.2,4.5,3.8,-3.9,1.9,2.8,-1.6,-0.8,-0.7,-0.9,-1.3,4.2]))
def seg(alnfile):
    nn,ss=load(alnfile); iA=[i for i,a in enumerate(nn) if 'P09838' in a][0]
    pos=0; cols=[]
    for c,ch in enumerate(ss[iA]):
        if ch!='-': 
            pos+=1
            if pos in (sA[0],sA[1]): cols.append(c)
    c0,c1=cols; lab=np.array([a.split('__')[0] for a in nn]); out={'A':[],'B':[]}
    for i,sq in enumerate(ss): out[lab[i]].append(sq[c0:c1+1].replace('-',''))
    return out,(c0,c1)
props={'length (residues in the aligned span columns)':lambda s:len(s),
 'net charge (K+R minus D+E, per segment)':lambda s:sum(s.count(x) for x in 'KR')-sum(s.count(x) for x in 'DE'),
 'mean Kyte-Doolittle hydropathy':lambda s:np.mean([KD[c] for c in s if c in KD]) if s else np.nan,
 'fraction Gly+Pro':lambda s:(s.count('G')+s.count('P'))/max(len(s),1)}
SEG,cc=seg('work_aln/merged.localpair.aln')
def rb(a,b): 
    u=stats.mannwhitneyu(a,b,alternative='two-sided'); return 2*u.statistic/(len(a)*len(b))-1,u.pvalue
recs=[]
for k,(name,fn) in enumerate(props.items()):
    a=np.array([fn(s) for s in SEG['A']],float); b=np.array([fn(s) for s in SEG['B']],float)
    a=a[~np.isnan(a)]; b=b[~np.isnan(b)]
    eff,p=rb(a,b); hh=len(b)//2; nl=[]
    if k==0:   # length: tie-heavy and unequal-variance, so use the difference in means (residues) as the location effect
        eff_name='difference in means, A minus B (residues)'; eff=float(a.mean()-b.mean())
        for r in range(400):
            for G in (a,b):
                pm=rng.permutation(G)[:2*hh]; nl.append(abs(pm[:hh].mean()-pm[hh:2*hh].mean()))
        null_name='95th percentile of |difference in means| between size-matched random halves within one subfamily (400 draws x 2 subfamilies), residues'
    else:
        eff_name='rank-biserial correlation (positive = A larger)'
        for r in range(400):
            for G in (a,b):
                pm=rng.permutation(G)[:2*hh]; nl.append(abs(rb(pm[:hh],pm[hh:2*hh])[0]))
        null_name='95th percentile of |rank-biserial| between size-matched random halves within one subfamily (400 draws x 2 subfamilies)'
    null95=float(np.quantile(nl,.95)); verdict='does_not_differ' if abs(eff)<=null95 else ('A_greater' if eff>0 else 'B_greater')
    lv=stats.levene(a,b,center='median'); dv='does_not_differ' if lv.pvalue>=0.05 else ('A_greater' if a.std(ddof=1)>b.std(ddof=1) else 'B_greater')
    recs.append(dict(id=f'SP1_{k+1}',region_id='N1',property_role='length' if k==0 else 'other',property=name,
      measurement=f'per-sequence value over alignment columns {cc[0]+1}-{cc[1]+1} of the L-INS-i alignment (columns of mTdT residues {sA[0]}-{sA[1]}); A=322 sequences, B=167 (incl. 2 refs)',
      distribution=dict(subfamily_A=dict(n=int(len(a)),central_tendency=float(np.median(a)),dispersion=float(a.std(ddof=1)),dispersion_statistic='standard deviation'),
                        subfamily_B=dict(n=int(len(b)),central_tendency=float(np.median(b)),dispersion=float(b.std(ddof=1)),dispersion_statistic='standard deviation')),
      central_tendency_statistic='median',test=('difference in means with split-half null; Mann-Whitney U also run (p=%.3g, rank-biserial %.3f) but not used for the verdict because A is almost constant (tie-heavy) and variances differ; dispersion: Brown-Forsythe/Levene median-centred, p=%.3g'%(p,rb(a,b)[0],lv.pvalue)) if k==0 else 'Mann-Whitney U (two-sided), p=%.3g; dispersion: Brown-Forsythe/Levene median-centred, p=%.3g'%(p,lv.pvalue),
      effect_size=dict(name=eff_name,value=float(eff)),
      null=dict(name=null_name,value=null95),
      verdict=verdict,dispersion_verdict=dv,provenance='execution_log.json#B2_analysis'))
# alignment-sensitivity of the length statistic
sens={}
for nm,pth in (('G-INS-i','work_aln/merged.globalpair.aln'),('FFT-NS-2','work_aln/merged.fftns2.aln')):
    S,c2=seg(pth); a=np.array([len(s) for s in S['A']]); b=np.array([len(s) for s in S['B']]); e_,p_=rb(a,b)
    sens[nm]=dict(median_A=float(np.median(a)),median_B=float(np.median(b)),sd_A=float(a.std(ddof=1)),sd_B=float(b.std(ddof=1)),rank_biserial=float(e_),columns=[c2[0]+1,c2[1]+1])
recs[0]['alignment_sensitivity_of_length']=sens
json.dump(recs,open('segment_properties.json','w'),indent=1)
print(json.dumps(recs,indent=1)[:5500]); print(json.dumps(sens)); print('aff',aff,'cA',cA,'cB',cB)
