import sys,json,numpy as np
sys.path.insert(0,'scripts')
from common import *
names,grp,mat,d=load('pol/linsi_plus_out.fasta')
ia,ib=refrows(names);pa,pb=refpos(mat[ia]),refpos(mat[ib])
oi={n:[i for i,x in enumerate(names) if x=='OUT|'+n][0] for n in ('hPollam','hPolbeta')}
A=mat[grp=='A'];B=mat[grp=='B']
maj=lambda G:np.array([np.bincount(G[:,j],minlength=21).argmax() for j in range(G.shape[1])])
mA,mB=maj(A),maj(B)
c0=int(np.where(pa==384)[0][0]);c1=int(np.where(pa==396)[0][0]);cb0=int(np.where(pb==369)[0][0]);cb1=int(np.where(pb==381)[0][0])
lo,hi=min(c0,c1,cb0,cb1),max(c0,c1,cb0,cb1);reg=np.arange(lo,hi+1)
gA=(A==20).mean(0);gB=(B==20).mean(0);sc=((np.maximum(1-gA,1-gB)>=0.25)|(pa>0)|(pb>0));first=np.where(pa>=140)[0][0]
cols=np.array([j for j in np.where(sc)[0] if j>=first]);W=len(reg)
out={'region_columns':[int(lo),int(hi)],'n_cols':int(W),'n_background_columns':int(len(cols)),'per_outgroup':{}}
for n,i in oi.items():
    o=mat[i]
    stat=lambda cs:(float((o[cs]==mA[cs]).mean()),float((o[cs]==mB[cs]).mean()))
    fa,fb=stat(reg)
    # background: all windows of W consecutive scorable columns
    diffs=[];fas=[];fbs=[]
    for k in range(0,len(cols)-W+1):
        cs=cols[k:k+W];a,b=stat(cs);diffs.append(a-b);fas.append(a);fbs.append(b)
    diffs=np.array(diffs);dr=fa-fb
    nres=int((o[reg]!=20).sum())
    out['per_outgroup'][n]={'frac_columns_equal_to_A_majority':fa,'frac_columns_equal_to_B_majority':fb,'difference_A_minus_B':dr,'background_window_median_difference':float(np.median(diffs)),
      'background_window_sd_difference':float(diffs.std()),'z_vs_background':float((dr-diffs.mean())/diffs.std()),'percentile_in_background_windows':float((diffs<dr).mean()),'outgroup_residues_in_region_columns':nres}
nA=[int((A[k,reg]!=20).sum()) for k in range(len(A))];nB=[int((B[k,reg]!=20).sum()) for k in range(len(B))]
out['subfamily_residues_in_region_columns']={'A_median':float(np.median(nA)),'B_median':float(np.median(nB))}
json.dump(out,open('pol/polarity_result.json','w'),indent=1);print(json.dumps(out,indent=1))
