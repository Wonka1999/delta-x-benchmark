import sys,json,numpy as np,pandas as pd
T=sys.argv[1]; SEED=20261202; NP=5000; W=15
c=pd.read_csv(f'out/colfeat_{T}.tsv',sep='\t')
dif=(c.occA-c.occB).abs().values; ra=c.refA_pos.values
nres=ra.max(); D=np.zeros(nres)       # per refA residue: own column + following insertion columns
cur=-1
for j in range(len(c)):
    if ra[j]>0: cur=ra[j]-1
    if cur>=0: D[cur]+=dif[j]
rng=np.random.default_rng(SEED); perms=[rng.permutation(nres) for _ in range(NP)]
def wmean(v,w):
    cs=np.concatenate([[0],np.cumsum(v)]); return (cs[w:]-cs[:-w])/w
obs=wmean(D,W); mx=np.array([wmean(D[p],W).max() for p in perms]); thr=float(np.quantile(mx,0.95))
runs=[];i=0
while i<len(obs):
    if obs[i]>=thr:
        j=i
        while j+1<len(obs) and obs[j+1]>=thr:j+=1
        seg=obs[i:j+1]
        runs.append({'refA_start':i+1,'refA_end':j+W,'peak_value':float(seg.max()),'p_value':float(((mx>=seg.max()).sum()+1)/(NP+1))}); i=j+1
    else:i+=1
runs.sort(key=lambda r:-r['peak_value'])
json.dump({'T':T,'window':W,'thr_q95_of_max':thr,'genome_median':float(np.median(D)),'windows_returned':runs},open(f'out/occ_{T}.json','w'),indent=1)
pd.DataFrame({'refA_pos':np.arange(1,nres+1),'occ_diff_sum':D}).to_csv(f'out/occ_{T}.tsv',sep='\t',index=False)
print('thr',round(thr,3),'median',float(np.median(D)))
for r in runs: print(r)
