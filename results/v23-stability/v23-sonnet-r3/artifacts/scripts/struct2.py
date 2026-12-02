import sys,json,pickle,numpy as np,pandas as pd
sys.path.insert(0,'scripts')
from slib import *
S=pickle.load(open('pdb/structs.pkl','rb'));cm=crossmap();inv={b:a for a,b in cm.items()}
df=pd.read_csv('superposition.tsv',sep='\t',na_values=['NA'])
cs=pd.read_csv('column_scores.tsv',sep='\t',na_values=['NA'])
exA=dict(zip(cs['refA_pos_P09838'].dropna().astype(int),cs['excess_over_null_median'][cs['refA_pos_P09838'].notna()]))
W=11
Aset=['1JMS','4I27','4I2A','4QZ9','5D49'];Bset=['4M04','4LZD','5TWQ','7KTN','2IHM']
TA=['4QZ9','5D49'];TB=['4M04','5TWQ','7KTN','2IHM']
cross=df[df.pair_type=='cross'];sA=df[df.pair_type=='sameA'];sB=df[df.pair_type=='sameB']
def dist_to_nuc(st,resis,cut=None):
    P=[(r,x) for r,x in S[st]['prot'] if r in resis]
    if not P or len(S[st]['nuc'])==0: return None
    X=np.array([x for r,x in P]);N=S[st]['nuc']
    d=np.sqrt(((X[:,None,:]-N[None,:,:])**2).sum(-1));per={}
    for (r,_),row in zip(P,d): per[r]=min(per.get(r,1e9),row.min())
    return per
def winstats(a0):
    ra=list(range(a0,a0+W));rb=[cm[a] for a in ra if a in cm]
    o={'a0':a0,'a1':a0+W-1,'b0':min(rb) if rb else None,'b1':max(rb) if rb else None,'n_mapped':len(rb)}
    c=cross[cross.refA_pos_P09838.isin(ra)].groupby('pair_id').deviation_angstrom.mean();o['cross_mean']=float(c.mean()) if len(c) else np.nan
    a=sA[sA.refA_pos_P09838.isin(ra)].groupby('pair_id').deviation_angstrom.mean();b=sB[sB.refB_pos_Q9NP87.isin(rb)].groupby('pair_id').deviation_angstrom.mean()
    o['sameA_max']=float(a.max()) if len(a) else np.nan;o['sameB_max']=float(b.max()) if len(b) else np.nan
    o['sameA_mean']=float(a.mean()) if len(a) else np.nan;o['sameB_mean']=float(b.mean()) if len(b) else np.nan
    # disorder fraction: in SEQRES but unobserved
    def dis(st,res): 
        ins=[r for r in res if r in S[st]['inseq']];
        return sum(1 for r in ins if r not in S[st]['ca'])/len(ins) if ins else np.nan
    o['disA']=float(np.nanmean([dis(s,ra) for s in Aset]));o['disB']=float(np.nanmean([dis(s,rb) for s in Bset])) if rb else np.nan
    dd=[];ct=[]
    for s in TA:
        d=dist_to_nuc(s,set(ra));
        if d: dd.append(min(d.values()));ct.append(sum(1 for v in d.values() if v<=4.5))
    o['distA']=float(min(dd)) if dd else None;o['contactsA']=float(np.mean(ct)) if ct else None
    dd=[];ct=[]
    for s in TB:
        d=dist_to_nuc(s,set(rb))
        if d: dd.append(min(d.values()));ct.append(sum(1 for v in d.values() if v<=4.5))
    o['distB']=float(min(dd)) if dd else None;o['contactsB']=float(np.mean(ct)) if ct else None
    o['consv']=float(np.mean([exA[r] for r in ra if r in exA])) if any(r in exA for r in ra) else np.nan
    return o
rows=[winstats(a0) for a0 in range(140,500) if sum(1 for a in range(a0,a0+W) if a in cm)>=8]
t=pd.DataFrame(rows);t.to_csv('pdb/windows.tsv',sep='\t',index=False)
print('windows',len(t),'cross_mean overall median %.3f p95 %.3f'%(t.cross_mean.median(),t.cross_mean.quantile(.95)))
# greedy non-overlapping top by cross_mean
sel=[];tt=t.sort_values('cross_mean',ascending=False)
for _,r in tt.iterrows():
    if all(abs(r.a0-s.a0)>=W for s in sel): sel.append(r)
    if len(sel)==8: break
pd.set_option('display.width',250);pd.set_option('display.max_columns',30)
print(pd.DataFrame(sel).round(2).to_string())
