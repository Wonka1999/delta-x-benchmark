import sys,json,numpy as np,pandas as pd
T=sys.argv[1]; SEED=20261201; NP=5000; W=15
s=pd.read_csv(f'out/features_{T}.tsv',sep='\t'); n=len(s)
rng=np.random.default_rng(SEED)
perms=[rng.permutation(n) for _ in range(NP)]
def wmean(v,w):
    c=np.concatenate([[0],np.cumsum(v)]); return (c[w:]-c[:-w])/w   # window starting at i covers i..i+w-1
def scan(v,w):
    obs=wmean(v,w); mx=np.array([wmean(v[p],w).max() for p in perms]); return obs,mx
res={'T':T,'n_scorable':n}
# granularity on primary statistic
v=s.effect.values; gl=[]
for w in [1,3,5,7,9,11,15,21,31,41,61,91]:
    obs,mx=scan(v,w); p=float(((mx>=obs.max()).sum()+1)/(NP+1)); gl.append({'window_residues':w,'p_value':p,'observed_max_window_mean':float(obs.max()),'null_max_median':float(np.median(mx)),'null_max_q95':float(np.quantile(mx,0.95))})
res['granularity']=gl
# single position: top position contrast vs +-2 neighbours
def contrast(v):
    k=2; out=np.full(len(v),-np.inf)
    for i in range(k,len(v)-k):
        out[i]=v[i]-(v[i-k:i].sum()+v[i+1:i+k+1].sum())/(2*k)
    return out
co=contrast(v); mxc=np.array([contrast(v[p]).max() for p in perms[:2000]])
res['single_position']={'observed_max_contrast':float(co.max()),'refA_pos':int(s.refA_pos[co.argmax()]),'null_max_contrast_median':float(np.median(mxc)),'p_value':float(((mxc>=co.max()).sum()+1)/(len(mxc)+1)),
  'lag1_autocorr_effect':float(np.corrcoef(v[:-1],v[1:])[0,1])}
# per-method scans
meths={'column_divergence':'effect','profile_model':'hmm','coevolution':'coev'}
res['methods']={}
for m,col in meths.items():
    v=s[col].values; obs,mx=scan(v,W); thr=float(np.quantile(mx,0.95))
    runs=[];i=0
    while i<len(obs):
        if obs[i]>=thr:
            j=i
            while j+1<len(obs) and obs[j+1]>=thr:j+=1
            seg=obs[i:j+1]; pk=i+int(seg.argmax())
            runs.append({'idx_start':i,'idx_end':j+W-1,'refA_start':int(s.refA_pos[i]),'refA_end':int(s.refA_pos[j+W-1]),'refB_start':int(s.refB_pos[i]),'refB_end':int(s.refB_pos[j+W-1]),
              'peak_value':float(seg.max()),'p_value':float(((mx>=seg.max()).sum()+1)/(NP+1)),'rank_by_peak':None})
            i=j+1
        else:i+=1
    runs.sort(key=lambda r:-r['peak_value'])
    for k,r in enumerate(runs):r['rank_by_peak']=k+1
    res['methods'][m]={'column':col,'window':W,'null_q95_of_max':thr,'windows_returned':runs,'genome_median':float(np.median(v))}
json.dump(res,open(f'out/analysis_{T}.json','w'),indent=1)
print(json.dumps(res['granularity'],indent=0)[:1500]); print(res['single_position'])
for m,r in res['methods'].items():
    print(m,'thr',round(r['null_q95_of_max'],4),'n windows',len(r['windows_returned']))
    for w in r['windows_returned'][:8]: print('   A',w['refA_start'],w['refA_end'],'B',w['refB_start'],w['refB_end'],round(w['peak_value'],4),w['p_value'],w['rank_by_peak'])
