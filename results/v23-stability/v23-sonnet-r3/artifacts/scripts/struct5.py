import sys,json,pickle,re,numpy as np,pandas as pd
sys.path.insert(0,'scripts')
from slib import *
from scipy import stats
S=pickle.load(open('pdb/structs.pkl','rb'));cm=crossmap();R=refs()
nom=json.load(open('pdb/nom_tmp.json'))[0];SA=(nom['span']['refA']['start'],nom['span']['refA']['end']);SB=(nom['span']['refB']['start'],nom['span']['refB']['end'])
def lp(name):
    ca={};bf={}
    for l in open('pred/%s.pdb'%name):
        if l.startswith('ATOM') and l[12:16]==' CA ':
            r=int(l[22:26]);ca[r]=np.array([float(l[30:38]),float(l[38:46]),float(l[46:54])]);bf[r]=float(l[60:66])
    return {'ca':ca,'bf':bf}
P={n:lp(n) for n in ('mTdT','hTdT','bTdT','hPolmu','mPolmu')}
out={}
def sup(c1,c2,keys):
    p=np.array([c1[a] for a,b in keys]);q=np.array([c2[b] for a,b in keys]);d,core,rms=superpose(p,q);return d,core,rms
W=11
def windows(devs):  # devs: dict a->dev (A frame)
    o={}
    for a0 in range(140,500):
        v=[devs[a] for a in range(a0,a0+W) if a in devs]
        if len(v)>=8: o[a0]=float(np.mean(v))
    return o
# T1 predicted cross-subfamily deviation screen
keys=[(a,cm[a]) for a in P['mTdT']['ca'] if a in cm and cm[a] in P['hPolmu']['ca']]
d,core,rms=sup(P['mTdT']['ca'],P['hPolmu']['ca'],keys);devp={a:float(x) for (a,b),x in zip(keys,d)}
wp=windows(devp);wt=pd.read_csv('pdb/windows.tsv',sep='\t').set_index('a0').cross_mean.to_dict()
common=[a for a in wp if a in wt and not np.isnan(wt[a])]
rho=stats.spearmanr([wp[a] for a in common],[wt[a] for a in common])
top_pred=sorted(wp,key=lambda a:-wp[a])
nonov=[]
for a in top_pred:
    if all(abs(a-b)>=W for b in nonov): nonov.append(a)
    if len(nonov)==5: break
spanwin=[a for a in wp if a<=SA[1] and a+W-1>=SA[0]]
rank_span=min(top_pred.index(a)+1 for a in spanwin)
allnon=[]
for a in top_pred:
    if all(abs(a-b)>=W for b in allnon): allnon.append(a)
rank_nonov=min(i+1 for i,a in enumerate(allnon) if a<=SA[1] and a+W-1>=SA[0])
out['T1']={'pred_cross_core_rmsd':rms,'n_pairs':len(keys),'spearman_window_dev_pred_vs_exp':float(rho.statistic),'spearman_p':float(rho.pvalue),'n_windows':len(common),
 'top5_nonoverlapping_pred_windows_A':[(a,a+W-1,wp[a]) for a in nonov],'best_rank_of_window_overlapping_nominated_span_all_windows':int(rank_span),'rank_among_greedy_nonoverlapping_windows':int(rank_nonov),
 'pred_span_mean_dev':float(np.mean([devp[a] for a in range(SA[0],SA[1]+1) if a in devp])),'median_window_dev_pred':float(np.median(list(wp.values())))}
# T2 same-protein predicted nulls in span
def spandev(n1,n2,frame,span):
    mp=nw(R[n1],R[n2]);k=[(i+1,j+1) for i,j in enumerate(mp) if j>=0 and i+1>=140 and (i+1) in P[n1]['ca'] and (j+1) in P[n2]['ca']]
    d,core,rms=sup(P[n1]['ca'],P[n2]['ca'],k);dev={a:float(x) for (a,b),x in zip(k,d)}
    return float(np.mean([dev[a] for a in range(span[0],span[1]+1) if a in dev])),rms
t2={}
for n1,n2,fr,sp in (('mTdT','hTdT','A',SA),('mTdT','bTdT','A',SA),('hTdT','bTdT','A',SA),('hPolmu','mPolmu','B',SB)):
    v,r=spandev(n1,n2,fr,sp);t2['%s_vs_%s'%(n1,n2)]={'span_mean_dev':v,'core_rmsd':r}
out['T2']=t2
# T3 order/disorder transfer: pLDDT vs experimental missing status
def label_frame(S_,ids,res_iter):
    lab={}
    for a in res_iter:
        f=[(a not in S_[s]['ca']) for s in ids if a in S_[s]['inseq']]
        if f: lab[a]=np.mean(f)
    return lab
labA=label_frame(S,['1JMS','4I27','4I2A','4QZ9','5D49'],range(1,511));labB=label_frame(S,['4M04','4LZD','5TWQ','7KTN','2IHM'],range(1,495))
def auc(lab,bf):
    pos=[1-bf[a]/1.0 for a in lab if lab[a]>=0.5 and a in bf];neg=[1-bf[a] for a in lab if lab[a]<0.5 and a in bf]
    if not pos or not neg: return None,len(pos),len(neg)
    u=stats.mannwhitneyu(pos,neg).statistic;return float(u/(len(pos)*len(neg))),len(pos),len(neg)
aA=auc(labA,P['mTdT']['bf']);aB=auc(labB,P['hPolmu']['bf'])
mA=np.mean([P['mTdT']['bf'][a] for a in range(SA[0],SA[1]+1)]);mB=np.mean([P['hPolmu']['bf'][a] for a in range(SB[0],SB[1]+1)])
# region finding with predicted low-pLDDT: per-position (A frame) low-pLDDT(<0.7) difference B-A smoothed
lowdiff={}
for a in range(140,500):
    b=cm.get(a)
    if b and a in P['mTdT']['bf'] and b in P['hPolmu']['bf']: lowdiff[a]=float(P['hPolmu']['bf'][b]<0.7)-float(P['mTdT']['bf'][a]<0.7)
sm={a:np.mean([lowdiff[x] for x in range(a-3,a+4) if x in lowdiff]) for a in lowdiff}
runs=[]
for a in sorted(sm):
    if sm[a]>=0.5:
        if runs and a==runs[-1][1]+1: runs[-1][1]=a
        else: runs.append([a,a])
out['T3']={'auc_pLDDT_low_predicts_experimental_missing_A':aA,'auc_B':aB,'mean_pLDDT_span_A':float(mA),'mean_pLDDT_span_B':float(mB),'low_pLDDT_difference_runs_ge_0.5':runs,'n_labelled_A':len(labA),'n_labelled_B':len(labB)}
# T4 distance to substrate after superposing the prediction on the experimental complex
def dist_after(pname,sid,span,ref_to_exp):
    keys=[(a,a) for a in P[pname]['ca'] if a in S[sid]['ca']]
    p=np.array([P[pname]['ca'][a] for a,b in keys]);q=np.array([S[sid]['ca'][b] for a,b in keys]);d,core,rms=superpose(p,q)
    idx=np.where(core)[0];Rm,pc,qc=kabsch(p[idx],q[idx])
    # distance of predicted span Calpha to nucleic acid, using final transform (CA only; all predicted residues present)
    X=np.array([P[pname]['ca'][a] for a in range(span[0],span[1]+1)]);Xt=(X-pc)@Rm.T+qc;N=S[sid]['nuc']
    dd=np.sqrt(((Xt[:,None,:]-N[None,:,:])**2).sum(-1)).min()
    # same measure on experimental Calpha of observed span residues
    Y=np.array([S[sid]['ca'][a] for a in range(span[0],span[1]+1) if a in S[sid]['ca']]);de=np.sqrt(((Y[:,None,:]-N[None,:,:])**2).sum(-1)).min() if len(Y) else None
    return float(dd),(float(de) if de is not None else None),rms
out['T4']={'pred_mTdT_on_5D49':dist_after('mTdT','5D49',SA,None),'pred_hPolmu_on_4M04':dist_after('hPolmu','4M04',SB,None),'pred_mTdT_on_4QZ9':dist_after('mTdT','4QZ9',SA,None)}
# T5 SEQRES
out['T5']={'seqres_records_in_pred_mTdT':sum(1 for l in open('pred/mTdT.pdb') if l.startswith('SEQRES')),'seqres_records_in_pred_hPolmu':sum(1 for l in open('pred/hPolmu.pdb') if l.startswith('SEQRES')),'pred_residues_mTdT':len(P['mTdT']['ca']),'pred_residues_hPolmu':len(P['hPolmu']['ca'])}
# TM scores
tm=[]
for f in sorted(__import__('glob').glob('pdb/tm_*__*.txt')):
    t=open(f).read();m=re.findall(r'TM-score= ([0-9.]+) \(normalized by length of Structure_(\d)',t);al=re.search(r'Aligned length=\s*(\d+), RMSD=\s*([0-9.]+)',t)
    tm.append({'file':f,'tm_norm_s1':float(m[0][0]),'tm_norm_s2':float(m[1][0]),'aligned_length':int(al.group(1)),'rmsd':float(al.group(2))})
out['TM']=tm
json.dump(out,open('pdb/pred_results.json','w'),indent=1)
print(json.dumps({k:v for k,v in out.items() if k!='TM'},indent=1))
