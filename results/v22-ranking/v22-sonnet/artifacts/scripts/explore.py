import sys,numpy as np,pandas as pd
T=sys.argv[1]
c=pd.read_csv(f'out/colfeat_{T}.tsv',sep='\t'); s=c[(c.refA_pos>0)&(c.refB_pos>0)].reset_index(drop=True)
h=pd.read_csv(f'out/hmm_{T}.tsv',sep='\t'); assert (h.col.values==s.col.values).all()
s['hmm']=h.hmm_jsd.values
def cs(sf):
    f=f'out/mfdca_{T}_{sf}/MFDCA_apc_di_scores_{T}_{sf}.red.txt'
    r=pd.read_csv(f,sep=r'\s+',comment='#',header=None,names=['i','j','di'])
    n=len(s); M=np.zeros((n,n))
    for i,j,v in zip(r.i.values-1,r.j.values-1,r.di.values): M[i,j]=M[j,i]=v
    return M
MA=cs('A');MB=cs('B'); n=len(s)
def topk(M,k=10):
    out=np.zeros(n)
    for i in range(n):
        v=np.array([M[i,j] for j in range(n) if abs(i-j)>=5]); out[i]=np.sort(v)[-k:].sum()
    return out
s['csA']=topk(MA); s['csB']=topk(MB); s['coev']=np.abs(s.csA-s.csB)
s.to_csv(f'out/features_{T}.tsv',sep='\t',index=False)
w=15
for col in ['effect','hmm','coev']:
    sm=s[col].rolling(w,center=True,min_periods=w).mean()
    top=sm.sort_values(ascending=False).dropna()
    print(col,'median',round(float(s[col].median()),4),'top windows (centre refA pos):')
    seen=[]
    for i,v in top.items():
        p=int(s.refA_pos[i])
        if all(abs(p-q)>25 for q in seen): seen.append(p); print('  ',p,int(s.refB_pos[i]),round(v,4))
        if len(seen)>=6:break
print(s[['effect','hmm','coev']].corr(method='spearman').round(2))
