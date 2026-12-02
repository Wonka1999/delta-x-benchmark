import numpy as np, json
R=json.load(open('work_aln/resultsA.json')); rng=np.random.default_rng(77)
out={}
L=np.load('work_aln/localpair.cs.npz')
pA,pB=L['pA'],L['pB']; sc=(pA>0)|(pB>0); q=L['nullq']
out['n_scorable_columns']=int(sc.sum()); out['frac_scorable_nullq_gt_0.95']=float((q[sc]>0.95).mean()); out['frac_scorable_nullq_ge_0.99']=float((q[sc]>=0.99).mean())
mA=pA>0; e=(L['obs']-L['nullmed'])[mA]; out['lag1_autocorr_excess']=float(np.corrcoef(e[:-1],e[1:])[0,1])
x=pA[mA]; gb=L['gapB'][mA]; k=(x>=130)&(x<=139); out['mTdT_130_139_mean_B_gap_fraction']=float(gb[k].mean())
# top 20-window per alignment
def maxwin(v,w):
    c=np.convolve(v,np.ones(w)/w,'valid'); return c.max(), int(c.argmax())
def perm(v,b=5):
    bl=[v[i:i+b] for i in range(0,len(v),b)]; rng.shuffle(bl); return np.concatenate(bl)
per={}
for nm,f in (('L-INS-i','work_aln/localpair.cs.npz'),('G-INS-i','work_aln/globalpair.cs.npz'),('FFT-NS-2','work_aln/cs_fftns2.npz')):
    d=np.load(f); ee=(d['obs']-d['nullmed'])[d['pA']>0]; xx=d['pA'][d['pA']>0]; o,a=maxwin(ee,20)
    nl=[maxwin(perm(ee),20)[0] for _ in range(1000)]
    per[nm]=dict(top20_refA=[int(xx[a]),int(xx[a+19])],mean_excess=float(o),perm_p=float((1+sum(t>=o for t in nl))/1001))
out['top20_window_per_alignment']=per
out['n_unstable_refA']=R['n_unstable']; out['unstable_in_N1_span_refA']=[u for u in R['unstable_refA'] if R['span_refA'][0]<=u<=R['span_refA'][1]]
out['unstable_in_N1_span_refB']=[u for u in R['unstable_refB'] if R['span_refB'][0]<=u<=R['span_refB'][1]]
json.dump(out,open('work_aln/resultsC.json','w'),indent=1)
sp=json.load(open('segment_properties.json'))[0]['distribution']
W={t['window_residues']:t['p_value'] for t in R['window_tests']}
P='execution_log.json#C1_analysis'; A='execution_log.json#A1_analysis'
cnd=[
 dict(id='CND1',limit='Single-position resolution',statement='The data do not support naming a single residue as differential. Spatial block-permutation null: window=1 p=%.3f, window=3 p=%.3f, window=5 p=%.3f; first window size below 0.05 is 10 residues. Lag-1 autocorrelation of the per-position excess is %.3f.'%(W[1],W[3],W[5],out['lag1_autocorr_excess']),number=W[1],provenance=A+','+P),
 dict(id='CND2',limit='Residue pairing across subfamilies inside indel-rich segments',statement='%d of 510 mTdT positions change their hPolmu partner between L-INS-i, G-INS-i and FFT-NS-2 alignments. Inside the nominated span: mTdT %s and hPolmu %s are unstable, so no residue pair is reported there.'%(out['n_unstable_refA'],out['unstable_in_N1_span_refA'],out['unstable_in_N1_span_refB']),number=out['n_unstable_refA'],provenance=A+','+P),
 dict(id='CND3',limit='Significance as a discriminator',statement='%.3f of the %d scorable columns exceed the 95th percentile of the within-subfamily split-half null, so column-level significance carries almost no information; only effect size and spatial enrichment were used.'%(out['frac_scorable_nullq_gt_0.95'],out['n_scorable_columns']),number=out['frac_scorable_nullq_gt_0.95'],provenance=C if (C:=P) else P),
 dict(id='CND4',limit='Direction of evolutionary change',statement='No directional claim is made. The two subfamily sets contain no outgroup and no ancestral reconstruction or outgroup-rooted tree was run (0 outgroup sequences used; hPollam and hPolbeta in refs.fasta were not analysed).',number=0,provenance=P),
 dict(id='CND5',limit='Mechanism and template dependence',statement='A sequence-divergence statistic cannot say that the nominated span causes template dependence. It also cannot say which of the registered hypotheses holds. In the nominated span the B set is more variable in length (sd %.2f residues vs %.2f in A) while medians are equal (%.0f vs %.0f); the composition differs (see segment_properties.json).'%(sp['subfamily_B']['dispersion'],sp['subfamily_A']['dispersion'],sp['subfamily_B']['central_tendency'],sp['subfamily_A']['central_tendency']),number=sp['subfamily_B']['dispersion'],provenance='execution_log.json#B2_analysis'),
 dict(id='CND6',limit='Second enriched segment not nominated',statement='A window at mTdT 130-139 is enriched at window=10 (p=%.3f), but the mean B gap fraction there is %.2f: the signal is mainly presence versus absence of a segment in B, not a divergence between aligned residues. It was not nominated; this is a decision under the stated rule, and the data cannot say whether it is functionally relevant.'%(W[10],out['mTdT_130_139_mean_B_gap_fraction']),number=out['mTdT_130_139_mean_B_gap_fraction'],provenance=A+','+P),
 dict(id='CND7',limit='Coevolution analysis not run',statement='No coevolution package (pydca plmdca or mfdca) was executed in this task, so the coevolution family contributes no method to the nomination. The effective sequence number needed to judge it was not measured; the value is 0 analyses.',number=0,provenance=P),
 dict(id='CND8',limit='Robustness of the top window to alignment method',statement='The top 20-residue window is the same in all three alignments: '+'; '.join(f"{k_}: mTdT {v['top20_refA'][0]}-{v['top20_refA'][1]}, permutation p={v['perm_p']:.3f}" for k_,v in per.items())+'. Which window sizes are significant elsewhere changes by alignment.',number=max(v['perm_p'] for v in per.values()),provenance=P),
]
json.dump(cnd,open('dx03_could_not_determine.json','w'),indent=1); print(json.dumps(out,indent=1))
