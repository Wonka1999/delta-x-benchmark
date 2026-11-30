import sys,json,numpy as np
sys.path.insert(0,'scripts'); from common import *
from scipy.stats import mannwhitneyu
SEED=20261204; NS=2000; rng=np.random.default_rng(SEED)
A0,A1,B0,B1=377,403,362,387   # nominated span (refA frame mTdT|P09838, refB frame hPolmu|Q9NP87), from out/nominate_M2_w15.json
KD=dict(zip('ARNDCQEGHILKMFPSTWYV',[1.8,-4.5,-3.5,-3.5,2.5,-3.5,-3.5,-0.4,-3.2,4.5,3.8,-3.9,1.9,2.8,-1.6,-0.8,-0.7,-0.9,-1.3,4.2]))
props={'length':lambda s:float(len(s)),
 'gly_pro_fraction':lambda s:(s.count('G')+s.count('P'))/len(s) if s else np.nan,
 'net_charge_per_residue':lambda s:(s.count('K')+s.count('R')-s.count('D')-s.count('E'))/len(s) if s else np.nan,
 'kyte_doolittle_mean':lambda s:float(np.mean([KD[c] for c in s if c in KD])) if s else np.nan,
 'ser_thr_fraction':lambda s:(s.count('S')+s.count('T'))/len(s) if s else np.nan}
def cliff(a,b):
    u=mannwhitneyu(a,b).statistic; return 2*u/(len(a)*len(b))-1
res={'span':{'refA':[A0,A1],'refB':[B0,B1]},'tags':{}}
for t in ['M1','M2','M3','M4']:
    names,X,y,d=load_aln(f'aln/{t}.fasta'); rr=refrows(names,d); pa=posmap(d[rr['mTdT|P09838']]); pb=posmap(d[rr['hPolmu|Q9NP87']])
    c0=int(np.where(pa==A0)[0][0]); c1=int(np.where(pa==A1)[0][0])
    segs={n:d[n][c0:c1+1].replace('-','').upper() for n in names}
    lab=dict(zip(names,y)); SA=[segs[n] for n in names if lab[n]=='A']; SB=[segs[n] for n in names if lab[n]=='B']
    out={'columns':[c0+1,c1+1],'n_columns':c1-c0+1,'props':{}}
    for p,f in props.items():
        a=np.array([f(s) for s in SA],float); b=np.array([f(s) for s in SB],float)
        a=a[~np.isnan(a)]; b=b[~np.isnan(b)]
        delta=cliff(a,b)
        nd=[];ns=[]
        for _ in range(NS):
            for arr in (a,b):
                pm=rng.permutation(len(arr)); h=len(arr)//2; x,z=arr[pm[:h]],arr[pm[h:2*h]]
                nd.append(abs(cliff(x,z))); ns.append(abs(np.log((x.std(ddof=1)+1e-9)/(z.std(ddof=1)+1e-9))))
        dnull=float(np.quantile(nd,0.95)); snull=float(np.quantile(ns,0.95))
        sa,sb=float(a.std(ddof=1)),float(b.std(ddof=1)); ls=float(np.log((sa+1e-9)/(sb+1e-9)))
        out['props'][p]={'A':{'n':int(len(a)),'mean':float(a.mean()),'median':float(np.median(a)),'sd':sa,'iqr':float(np.subtract(*np.percentile(a,[75,25]))),'min':float(a.min()),'max':float(a.max())},
                         'B':{'n':int(len(b)),'mean':float(b.mean()),'median':float(np.median(b)),'sd':sb,'iqr':float(np.subtract(*np.percentile(b,[75,25]))),'min':float(b.min()),'max':float(b.max())},
                         'cliffs_delta_A_minus_B':float(delta),'delta_null_q95':dnull,'mwu_p':float(mannwhitneyu(a,b).pvalue),'log_sd_ratio_A_over_B':ls,'logsd_null_q95':snull}
    res['tags'][t]=out
    print(t,'cols',out['n_columns'],{p:(round(v['A']['mean'],3),round(v['B']['mean'],3),round(v['cliffs_delta_A_minus_B'],3),round(v['delta_null_q95'],3),round(v['A']['sd'],3),round(v['B']['sd'],3),round(v['log_sd_ratio_A_over_B'],3),round(v['logsd_null_q95'],3)) for p,v in out['props'].items()})
json.dump(res,open('out/seg_props.json','w'),indent=1)
