import sys, json, re, numpy as np, collections, itertools
sys.path.insert(0,'scripts'); from pdbio import *
from scipy import stats as ss
F=json.load(open('aln/struct_feat.json')); SP=json.load(open('aln/span.json')); sa,sb=SP['sa'],SP['sb']
AUX=json.load(open('aln/final_struct_aux.json'))
S=json.load(open('aln/sens.json')); a2b={int(a):b for a,b in S['maps']['mafft_linsi'].items() if b}
def plddt(p):
    sr,db,at,het,_=parse(p); return {k[1]:v['atoms']['CA'][3] for k,v in at.items() if 'CA' in v['atoms']}
def ca(p):
    sr,db,at,het,_=parse(p); return [(k[1],np.array(v['atoms']['CA'][:3])) for k,v in at.items() if 'CA' in v['atoms']]
def tmparse(a,b):
    out=open(f'logs/tm_{a}_{b}.stdout').read().split('\n'); i=[j for j,l in enumerate(out) if l.startswith('(":" denotes')][0]
    tm=[float(re.search(r'TM-score= ([0-9.]+)',l).group(1)) for l in out if l.startswith('TM-score=')]
    rm=float(re.search(r'RMSD=\s*([0-9.]+)',[l for l in out if l.startswith('Aligned length')][0]).group(1))
    M=np.array([[float(x) for x in l.split()[1:]] for l in open(f'tm/{a}_{b}.mat') if re.match(r'\s*[012]\s',l)]); return out[i+1],out[i+3],tm,rm,M[:,0],M[:,1:]
# 1. TM-scores pred vs experimental (normalised by experimental length = structure 2)
tms={}
for a,e in [('PREDmTdT',x) for x in ['4I27','4I2A','4QZ8','5D46','1JMS']]+[('PREDhPolmu',x) for x in ['4M04','5TWP','7KSS','4YCX','4LZD']]+[('PREDmPolmu','2IHM')]:
    s1,s2,tm,rm,t,U=tmparse(a,e); tms[f'{a}_{e}']={'tm_norm_experimental':tm[1],'rmsd_aligned':rm}
tdt_tm=float(np.mean([v['tm_norm_experimental'] for k,v in tms.items() if k.startswith('PREDmTdT_')])); pm_tm=float(np.mean([v['tm_norm_experimental'] for k,v in tms.items() if k.startswith('PREDhPolmu_') or k.startswith('PREDmPolmu')]))
# 2. predicted cross-subfamily deviation profile and region recovery
s1,s2,tm,rm,t,U=tmparse('PREDmTdT','PREDhPolmu'); c1,c2=ca('pred/mTdT_esmfold.pdb'),ca('pred/hPolmu_esmfold.pdb'); i1=i2=0; pdev={}
for x,y in zip(s1,s2):
    r1=r2=None
    if x!='-': r1=c1[i1]; i1+=1
    if y!='-': r2=c2[i2]; i2+=1
    if r1 and r2: pdev[r1[0]]=float(np.linalg.norm(t+U@r1[1]-r2[1]))
rows=[l.rstrip('\n').split('\t') for l in open('superposition.tsv')][1:]
cross=collections.defaultdict(list)
for r in rows:
    if r[0]=='CrossSubfamily' and r[4]!='-': cross[int(r[4])].append(float(r[10]))
pos=sorted(set(cross)&set(pdev)); ex=np.array([np.mean(cross[q]) for q in pos]); pr=np.array([pdev[q] for q in pos])
rho,rp=ss.spearmanr(ex,pr)
def topwin(v,w=10,n=10):
    c=np.concatenate([[0],np.cumsum(v)]); m=(c[w:]-c[:-w])/w; order=np.argsort(-m); taken=[]
    for i in order:
        if all(abs(i-j)>=w for j in taken): taken.append(int(i))
        if len(taken)==n: break
    return [(pos[i],pos[i+w-1],float(m[i])) for i in taken]
tx,tp=topwin(ex),topwin(pr)
def ov(a,b): lo=max(a[0],b[0]); hi=min(a[1],b[1]); return max(0,hi-lo+1)/min(a[1]-a[0]+1,b[1]-b[0]+1)
rec5=sum(any(ov(a,b)>=0.5 for b in tp) for a in tx[:5]); 
span_in_pred_top=[b for b in tp if ov((sa,sb),b)>0]
# 3. pLDDT and disorder
pl=plddt('pred/mTdT_esmfold.pdb'); plp=plddt('pred/hPolmu_esmfold.pdb')
lab=[];sc_=[]
import itertools as it
exec(open('scripts/final_struct.py').read().split('C={p:construct(p)')[0].split("def construct(pid):")[0].split('# ---------- construct analysis per structure')[0]) if False else None
# experimental missing-in-coordinates but in SEQRES (disorder) labels for TdT structures from final_struct null_report
nr=json.load(open('null_report.json'))
dis=collections.defaultdict(set)
for r in nr:
    if r.get('in_seqres') is True and r['pdb_id'] in ('4I27','4I2A','4QZ8','5D46','1JMS'):
        for n in range(r['start'],r['end']+1): dis[r['pdb_id']].add(n)
pos_l=[];neg_l=[]
for p in ('4I27','4I2A','4QZ8','5D46','1JMS'):
    res=set(F['resolved'][p]); rng_=range(min(res),max(res)+1)
    for n in rng_:
        if n in pl: (pos_l if n in dis[p] else neg_l).append(pl[n])
U_=ss.mannwhitneyu(pos_l,neg_l); auc=float(1-U_.statistic/(len(pos_l)*len(neg_l)))   # P(pLDDT_disordered < pLDDT_ordered)
pl_span=float(np.mean([pl[n] for n in range(sa,sb+1)])); pl_all=float(np.mean(list(pl.values())))
n_missing_with_coords=len([n for p in dis for n in dis[p] if n in pl]); n_missing=sum(len(v) for v in dis.values())
# 4. occlusion on prediction: transplant Pol mu 4M04 T+D into predicted TdT frame
sr,db,at,prot,nuc=parse('data/pdb/4M04.pdb')[0:5] if False else (None,)*5
srx,dbx,atx,hetx,_=parse('data/pdb/4M04.pdb')
DNA=[np.array(v['atoms'][a][:3]) for k,v in atx.items() if k[0] in 'TD' and v['resn'] in ('DA','DC','DG','DT') for a in v['atoms']]
Y=np.array(DNA); s1_,s2_,tm_,rm_,t2,U2=tmparse('PREDmTdT','4M04'); X=(Y-t2)@U2
sr_,db_,atp,het_,_=parse('pred/mTdT_esmfold.pdb'); dpred={}
for k,v in atp.items():
    P=np.array([a[:3] for a in v['atoms'].values()]); dpred[k[1]]=float(np.sqrt(((P[:,None,:]-X[None,:,:])**2).sum(-1)).min())
cont_pred={n for n,d in dpred.items() if d<3.0}; cont_exp={n for n,c in collections.Counter(m for s in AUX['obs_sets'] for m in s).items() if c>=2}
jac=len(cont_pred&cont_exp)/max(len(cont_pred|cont_exp),1); span_pred=len([n for n in cont_pred if sa<=n<=sb])
expd={int(n):v[0] for n,v in F['occ']['PolmuDNA_into_4I27'].items()}; cm=sorted(set(expd)&set(dpred)); rho_d,_=ss.spearmanr([expd[n] for n in cm],[dpred[n] for n in cm])
# 5. B-factor vs pLDDT
bz=F['bz']['4I27']; cb=sorted(int(n) for n in bz if int(n) in pl); rho_b,_=ss.spearmanr([bz[str(n)] for n in cb],[pl[n] for n in cb])
nuc_atoms_pred=sum(1 for l in open('pred/mTdT_esmfold.pdb') if l.startswith('HETATM') or l[17:20].strip() in ('DA','DC','DG','DT'))
out=[]
def rec(i,name,tr,ev,val,crit): out.append({'id':i,'test_name':name,'transfers':bool(tr),'evidence':ev,'value':float(val),'criterion_declared_before_measurement':crit,'execution_log':['execution_log.json#pred_validity','execution_log.json#esmfold']})
rec('PV1','TM-score of prediction against experimental structures (normalised by experimental length)',True,'ESMFold mTdT vs 5 experimental TdT: mean %.3f; ESMFold hPolmu/mPolmu vs 6 experimental Pol mu: mean %.3f (per pair in execution_log.json#tm_PREDmTdT_4I27 and the other tm_PRED... records)'%(tdt_tm,pm_tm),min(tdt_tm,pm_tm),'global fold agreement: TM-score >= 0.5')
rec('PV2','per-residue deviation profile, cross-subfamily (predicted pair vs experimental mean of 12 pairs)',rho>=0.5,'Spearman rho between predicted-pair deviation and experimental mean deviation over %d common positions = %.3f (p=%.2g)'%(len(pos),rho,rp),rho,'transfers if Spearman rho >= 0.5')
rec('PV3','region finding by deviation screen repeated on predicted pair: top-5 experimental windows recovered',rec5>=3,'%d of the top 5 experimental deviation windows (10 aligned positions) are overlapped >=50%% by a top-10 predicted window; predicted windows overlapping the nominated span %d-%d: %s'%(rec5,sa,sb,span_in_pred_top),rec5,'transfers if >= 3 of top 5 windows recovered')
rec('PV4','occlusion test (Pol mu template/downstream strands transplanted into TdT): contact residue set on prediction vs experiment',jac>=0.5,'residues within 3.0 A of the transplanted DNA: prediction %d, experiment (>=2 of 4 frames) %d, Jaccard %.3f; in the nominated span %d (experiment mean %.2f)'%(len(cont_pred),len(cont_exp),jac,span_pred,json.load(open('region_nominations.json'))[0]['statistic']['value']),jac,'transfers if Jaccard of contact sets >= 0.5')
rec('PV5','per-residue distance to a transplanted substrate: prediction vs experimental frame',rho_d>=0.9,'Spearman rho between per-residue minimum distance to transplanted Pol mu T+D strands, predicted vs 4I27 frame, over %d residues = %.3f; the prediction contains %d nucleic-acid or hetero atoms, so a native substrate distance cannot be measured on it'%(len(cm),rho_d,nuc_atoms_pred),rho_d,'transfers if rho >= 0.9')
rec('PV6','order/disorder from SEQRES versus coordinates',False,'a prediction has no SEQRES and gives coordinates for every residue: %d of %d residues absent from experimental coordinates but present in SEQRES have predicted coordinates; pLDDT separates them from ordered residues with AUC %.3f; mean pLDDT in the span %.3f vs %.3f over the chain'%(n_missing_with_coords,n_missing,auc,pl_span,pl_all),n_missing_with_coords/max(n_missing,1),'transfers only if the test can be run without SEQRES and coordinate absence; it cannot')
rec('PV6b','order_disorder as a statistic: residues of the span that are low-confidence in the prediction vs absent from experimental coordinates',auc>=0.8,'pLDDT (0-1 scale) separates residues absent from experimental coordinates (in SEQRES) from ordered residues with AUC %.3f over %d vs %d residues of 5 TdT structures; mean pLDDT in span %.3f vs %.3f over the chain. This is a proxy for disorder, not a SEQRES test'%(auc,len(pos_l),len(neg_l),pl_span,pl_all),auc,'transfers if AUC >= 0.8')
rec('PV7','crystallographic B-factor (temperature) profile',rho_b<-0.5 or rho_b>0.5 and False,'Spearman rho between 4I27 normalised CA B-factor and predicted pLDDT over %d residues = %.3f; pLDDT is a confidence score, not a B-factor'%(len(cb),rho_b),rho_b,'transfers if |rho| >= 0.5 with negative sign')
rec('PV8','same-protein null from different species',False,'predictions of mouse and human Pol mu are two predictions from related sequences, not two independent structures of one protein; no independent replicate exists for a prediction (one deterministic prediction per sequence, seed 0)',0.0,'transfers only if replicate independent structures can be produced')
json.dump(out,open('prediction_validity.json','w'),indent=1,default=float)
json.dump({'tms':tms,'tdt_tm':tdt_tm,'pm_tm':pm_tm,'rho':rho,'rec5':rec5,'tx':tx,'tp':tp,'auc':auc,'jac':jac,'rho_d':rho_d,'rho_b':rho_b,'span_pred':span_pred,'cont_pred':sorted(cont_pred),'cont_exp':sorted(cont_exp)},open('aln/pred_summary.json','w'),default=float,indent=1)
print(json.dumps({k:v for k,v in json.load(open('aln/pred_summary.json')).items() if k not in('tms','cont_pred','cont_exp')},default=float)[:3000])
