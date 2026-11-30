import sys,json,numpy as np,pandas as pd
T=sys.argv[1]; SEED=20261203; NP=5000; WS=int(sys.argv[2])
s=pd.read_csv(f'out/features_{T}.tsv',sep='\t'); n=len(s)
rng=np.random.default_rng(SEED); perms=[rng.permutation(n) for _ in range(NP)]
def wm(v,w):
    c=np.concatenate([[0],np.cumsum(v)]); return (c[w:]-c[:-w])/w
def smooth(v,w):  # centred, NaN at edges
    out=np.full(len(v),np.nan); m=wm(v,w); h=w//2; out[h:h+len(m)]=m; return out
def fwhm(v,sm,pk):
    med=np.median(v); thr=med+0.5*(np.nanmax(sm[~np.isnan(sm)][:])-med) if pk is None else med+0.5*(sm[pk]-med)
    i=pk
    while i-1>=0 and not np.isnan(sm[i-1]) and sm[i-1]>=thr:i-=1
    j=pk
    while j+1<len(v) and not np.isnan(sm[j+1]) and sm[j+1]>=thr:j+=1
    return i,j,thr
def region(col,pk):
    v=s[col].values; sm=smooth(v,WS); i,j,thr=fwhm(v,sm,pk)
    L=j-i+1; mean=float(v[i:j+1].mean())
    mx=np.array([wm(v[p],L).max() for p in perms]) if L<=n else None
    bg=np.delete(v,np.arange(i,j+1))
    return {'idx':[int(i),int(j)],'n_pos':int(L),'refA':[int(s.refA_pos[i]),int(s.refA_pos[j])],'refB':[int(s.refB_pos[i]),int(s.refB_pos[j])],
      'thr':float(thr),'mean':mean,'background_median':float(np.median(bg)),'background_mean':float(bg.mean()),'null_max_window_mean_median':float(np.median(mx)),'null_max_window_mean_q95':float(np.quantile(mx,0.95)),
      'p_scan':float(((mx>=mean).sum()+1)/(NP+1)),'frac_pos_null_q_ge_0.95':float((s.null_quantile.values[i:j+1]>=0.95).mean())}
out={'T':T,'seed':SEED,'perms':NP,'smooth_window':WS,'candidates':[]}
v=s.effect.values; sm=smooth(v,WS); sm2=sm.copy(); taken=[]
for _ in range(6):
    pk=int(np.nanargmax(sm2)); r=region('effect',pk); r['peak_idx']=pk; r['peak_smoothed']=float(sm[pk]); out['candidates'].append(r)
    lo,hi=max(0,r['idx'][0]-3),min(n,r['idx'][1]+4); sm2[lo:hi]=np.nan
# hmm and coev local peaks
for m,col in [('profile_model','hmm'),('coevolution','coev')]:
    vv=s[col].values; smm=smooth(vv,15); sm3=smm.copy(); lst=[]
    mxn=np.array([wm(vv[p],15).max() for p in perms])
    for k in range(5):
        pk=int(np.nanargmax(sm3)); i,j,thr=fwhm(vv,smm,pk); lo=pk-7
        lst.append({'rank':k+1,'peak_refA':int(s.refA_pos[pk]),'peak_value':float(smm[pk]),'refA':[int(s.refA_pos[i]),int(s.refA_pos[j])],'refB':[int(s.refB_pos[i]),int(s.refB_pos[j])],'idx':[int(i),int(j)],
                    'p_scan':float(((mxn>=smm[pk]).sum()+1)/(NP+1)),'genome_median':float(np.median(vv))})
        sm3[max(0,min(i,pk-12)):min(n,max(j,pk+12)+1)]=np.nan
    out[m]=lst
json.dump(out,open(f'out/nominate_{T}_w{WS}.json','w'),indent=1)
for c in out['candidates']: print('cand A',c['refA'],'B',c['refB'],'n',c['n_pos'],'mean',round(c['mean'],3),'bgmed',round(c['background_median'],3),'p',round(c['p_scan'],4))
for m in ['profile_model','coevolution']:
    for r in out[m]: print(m,r['rank'],r['refA'],r['refB'],round(r['peak_value'],4),'p',round(r['p_scan'],3))
