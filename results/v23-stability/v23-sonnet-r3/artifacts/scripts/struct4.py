import sys,json,pickle,itertools,numpy as np,pandas as pd
sys.path.insert(0,'scripts')
from slib import *
R=refs();S=pickle.load(open('pdb/structs.pkl','rb'));cm=crossmap()
log=json.load(open('execution_log.json'));SELF='execution_log.json#X%03d'%(len(log)+1)
def cite(sub):
    for r in log:
        if sub in ' '.join(r['argv']): return 'execution_log.json#'+r['id']
C_SEARCH=cite('scripts/search.py');C_S1=cite('scripts/struct1.py');C_S2=cite('scripts/struct2.py')
Aset=[('1JMS','A'),('4I27','A'),('4I2A','A'),('4QZ9','A'),('5D49','A')];Bset=[('4M04','A'),('4LZD','A'),('5TWQ','A'),('7KTN','A'),('2IHM','A')]
dl=lambda pid:{'1JMS':'apo (no nucleic acid)','4I27':'with 6-nt DNA','4I2A':'with 5-nt DNA','4QZ9':'with template/primer DNA','5D49':'with template/primer DNA','4M04':'ternary DNA complex','4LZD':'apo (no nucleic acid)','5TWQ':'DNA complex','7KTN':'DNA complex','2IHM':'DNA complex (mouse Pol mu)'}[pid]
def runs(x):
    o=[]
    for v in sorted(x):
        if o and v==o[-1][1]+1: o[-1][1]=v
        else: o.append([v,v])
    return o
def remark465(pid,ch):
    n=0
    for l in open('pdb/%s.pdb'%pid):
        if l.startswith('REMARK 465') and len(l)>19 and l[15]==ch and l[19:].strip().replace('-','').isdigit(): n+=1
    return n
def dbref(pid,ch): return [l.rstrip() for l in open('pdb/%s.pdb'%pid) if l.startswith('DBREF') and l[12]==ch]
# ---------- manifest
man=[]
for grp,lst,ref,acc in (('A',Aset,'mTdT','P09838'),('B',Bset,'hPolmu','Q9NP87')):
    for pid,ch in lst:
        s=S[pid];seq,obs=parse('pdb/%s.pdb'%pid,ch);r=R[ref]
        ms=smooth_runs(nw(seq,r));ident=sum(1 for i,j in enumerate(ms) if j>=0 and seq[i]==r[j])/max(1,sum(1 for j in ms if j>=0))
        man.append({'id':'ST_%s_%s'%(pid,ch),'subfamily':grp,'pdb_id':pid,'chain':ch,'how_found':'RCSB Search API query on reference_sequence_identifiers.database_accession = %s (UniProt), entries then selected for chain-A coordinates with and without nucleic acid; file downloaded from files.rcsb.org (PDB format)'%acc,
         'state':dl(pid),'reference_frame':'%s|%s (refs.fasta numbering)'%(ref,acc),
         'span_in_coordinates_refframe':runs(s['ca'].keys()),'n_ca_in_coordinates':len(s['ca']),
         'author_numbering_first_last':[obs[0][1],obs[-1][1]],
         'span_in_seqres_refframe':runs(s['inseq']),'seqres_length':s['seqlen'],
         'identity_of_seqres_to_reference':round(ident,4),'dbref_records':dbref(pid,ch),
         'numbering_note':'ref-frame positions come from a semi-global alignment of the chain SEQRES and ATOM sequences to refs.fasta (aligned runs shorter than 4 residues discarded as linker/tag), not from author residue numbers',
         'n_nucleic_acid_atoms_in_entry':int(len(s['nuc'])),'execution_cite':[C_SEARCH,SELF]})
json.dump(man,open('structures_manifest.json','w'),indent=1)
# ---------- null_report: construct nulls
nr=[];k=0
for grp,lst,ref in (('refA',Aset,'mTdT'),('refB',Bset,'hPolmu')):
    L=len(R[ref])
    for pid,ch in lst:
        s=S[pid];missing=[p for p in range(1,L+1) if p not in s['ca']]
        # classify
        cls={p:('in_seqres' if p in s['inseq'] else 'not_in_seqres') for p in missing}
        for key,flag in (('in_seqres',True),('not_in_seqres',False)):
            for a,b in runs([p for p in missing if cls[p]==key]):
                k+=1
                nr.append({'id':'CN%03d'%k,'record_type':'construct_null','span_ref':grp,'start':a,'end':b,'pdb_id':pid,'chain':ch,'in_coordinates':False,'in_seqres':flag,
                 'cause':'disorder' if flag else 'construct_deletion',
                 'evidence':'ref-frame positions %d-%d are %s in the SEQRES of %s chain %s (SEQRES length %d, aligned to %s); REMARK 465 lists %d residues for this chain'%(a,b,'present' if flag else 'absent',pid,ch,s['seqlen'],ref,remark465(pid,ch)),'evidence_cite':SELF})
json.dump(nr,open('pdb/construct_nulls.json','w'),indent=1)
# ---------- nomination: order/disorder statistic
Aset_ids=[p for p,_ in Aset];Bset_ids=[p for p,_ in Bset]
def dpos(a):
    b=cm.get(a)
    fa=[(a not in S[s]['ca']) for s in Aset_ids if a in S[s]['inseq']];fb=[(b not in S[s]['ca']) for s in Bset_ids if b in S[s]['inseq']] if b else []
    return (np.mean(fb)-np.mean(fa)) if fa and fb else np.nan
prof={a:dpos(a) for a in range(140,500)}
sm={a:np.nanmean([prof[x] for x in range(a-3,a+4) if x in prof]) for a in prof}
best=max(sm,key=lambda a:(sm[a] if not np.isnan(sm[a]) else -9))
lo=best;hi=best
while lo-1 in sm and sm[lo-1]>=0.5: lo-=1
while hi+1 in sm and sm[hi+1]>=0.5: hi+=1
print('smoothed (7-position) disorder-difference profile: peak',best,round(sm[best],3),'run >=0.5:',lo,hi)
runs05=[]
for a in sorted(sm):
    if sm[a]>=0.5:
        if runs05 and a==runs05[-1][1]+1: runs05[-1][1]=a
        else: runs05.append([a,a])
print('all runs >=0.5',runs05)
SA=(lo,hi);SB=(min(cm[a] for a in range(lo,hi+1) if a in cm),max(cm[a] for a in range(lo,hi+1) if a in cm))
print('nominated span',SA,SB)
ra=list(range(SA[0],SA[1]+1));rb=list(range(SB[0],SB[1]+1))
def disfrac(s,res):
    ins=[r for r in res if r in s['inseq']];return sum(1 for r in ins if r not in s['ca'])/len(ins) if ins else np.nan
dA=np.array([disfrac(S[p],ra) for p,_ in Aset]);dB=np.array([disfrac(S[p],rb) for p,_ in Bset])
obs=float(dB.mean()-dA.mean())
nulld=[]
for G in (dA,dB):
    n=len(G)
    for c in itertools.combinations(range(n),2):
        rest=[i for i in range(n) if i not in c];nulld.append(abs(G[list(c)].mean()-G[rest].mean()))
nulld=np.array(nulld);pval=float((1+(nulld>=abs(obs)).sum())/(len(nulld)+1))
print('disorder fraction A per struct',dA.round(2),'B',dB.round(2),'obs diff',obs,'null max',nulld.max(),'p',pval,'N',len(nulld))
# distances
def mind(st,res):
    P=[(r,x) for r,x in S[st]['prot'] if r in set(res)]
    if not P or len(S[st]['nuc'])==0: return None
    X=np.array([x for r,x in P]);N=S[st]['nuc'];d=np.sqrt(((X[:,None,:]-N[None,:,:])**2).sum(-1)).min(1);return float(d.min()),int(len({r for r,_ in P}))
dsA={p:mind(p,ra) for p in ('4QZ9','5D49','4I27','4I2A')};dsB={p:mind(p,rb) for p in ('4M04','5TWQ','7KTN','2IHM')}
dA_min=min(v[0] for v in dsA.values() if v);dB_min=min(v[0] for v in dsB.values() if v)
print('dist A',dsA,'dist B',dsB)
# deviation in span vs same-protein
df=pd.read_csv('superposition.tsv',sep='\t',na_values=['NA'])
cr=df[(df.pair_type=='cross')&df.refA_pos_P09838.isin(ra)];sa=df[(df.pair_type=='sameA')&df.refA_pos_P09838.isin(ra)];sb=df[(df.pair_type=='sameB')&df.refB_pos_Q9NP87.isin(rb)]
def pm(x): g=x.groupby('pair_id').deviation_angstrom.mean();return g
print('span dev cross pairs mean %.2f (n pos rows %d) sameA max pair mean %.2f sameB max %.2f'%(pm(cr).mean(),len(cr),pm(sa).max(),pm(sb).max()))
# interface contacts + conservation
cs=pd.read_csv('column_scores.tsv',sep='\t',na_values=['NA']);cv=cs[cs.refA_pos_P09838.between(*SA)].excess_over_null_median.mean()
def contacts(st,res):
    if not [1 for r,x in S[st]['prot'] if r in set(res)]: return 0
    P=[(r,x) for r,x in S[st]['prot'] if r in set(res)];X=np.array([x for r,x in P]);N=S[st]['nuc'];d=np.sqrt(((X[:,None,:]-N[None,:,:])**2).sum(-1)).min(1)
    return len({r for (r,_),v in zip(P,d) if v<=4.5})
cA={p:contacts(p,ra) for p in ('4QZ9','5D49')};cB={p:contacts(p,rb) for p in ('4M04','5TWQ','7KTN','2IHM')}
print('contacts',cA,cB,'consv',cv)
nom=[{'id':'RN1','span':{'refA':{'accession':'P09838','start':SA[0],'end':SA[1]},'refB':{'accession':'Q9NP87','start':SB[0],'end':SB[1]}},
 'statistic':{'name':'difference in fraction of SEQRES residues missing from coordinates over the span (subfamily B mean minus subfamily A mean; 5 structures each)','family':'order_disorder','value':obs,
   'null_name':'largest within-protein difference: 2-vs-3 splits of the 5 same-protein structures (10 splits in A, 10 in B, B including a mouse structure)','null_value':float(nulld.max()),'p_value':pval},
 'substrate_distance_angstrom':float(dA_min),'substrate_distance_refB_angstrom':float(dB_min),
 'distance_method':'minimum heavy-atom distance from observed residues of the span to any nucleic-acid atom, over ternary/DNA-bound deposited structures (A: 4QZ9, 5D49, 4I27, 4I2A; B: 4M04, 5TWQ, 7KTN, 2IHM); residues missing from coordinates cannot be measured',
 'per_structure_disorder_fraction':{'subfamily_A':{p:float(v) for (p,_),v in zip(Aset,dA)},'subfamily_B':{p:float(v) for (p,_),v in zip(Bset,dB)}},
 'supporting_statistics':{'dna_contacts_within_4.5A_refA_structures':cA,'dna_contacts_within_4.5A_refB_structures':cB,'mean_excess_JSD_from_DX03_over_span':float(cv),
   'cross_subfamily_deviation_in_span_mean_pair_A':float(pm(cr).mean()),'cross_dev_n_observed_position_rows':int(len(cr)),'same_protein_deviation_max_pair_mean_A':float(pm(sa).max()),'same_protein_deviation_max_pair_mean_B':float(pm(sb).max())},
 'scope':'statement about deposited conformers: the span is missing from the coordinates of subfamily B structures far more often than subfamily A; it does not say the segment is disordered in solution',
 'execution_cite':SELF}]
json.dump(nom,open('pdb/nom_tmp.json','w'),indent=1)
# same-protein null records
sd=[{'id':'SP1','record_type':'same_protein_null','protein':'mTdT (subfamily A)','statistic':'mean Calpha deviation over nominated span refA %d-%d between two independent structures of the same protein (10 pairs among 1JMS,4I27,4I2A,4QZ9,5D49)'%SA,'value_max_pair_mean':float(pm(sa).max()),'value_median_pair_mean':float(pm(sa).median()),'n_pairs':int(pm(sa).shape[0]),'n_position_rows':int(len(sa)),'species':'all mouse','evidence_cite':SELF},
 {'id':'SP2','record_type':'same_protein_null','protein':'hPolmu (subfamily B), including a different-species structure (2IHM mouse vs 4M04/4LZD/5TWQ/7KTN human)','statistic':'mean Calpha deviation over nominated span refB %d-%d between two structures of the same protein (10 pairs)'%SB,'value_max_pair_mean':float(pm(sb).max()),'value_median_pair_mean':float(pm(sb).median()),'n_pairs':int(pm(sb).shape[0]),'n_position_rows':int(len(sb)),'evidence_cite':SELF,
  'cross_species_pairs_only':{k:float(v) for k,v in pm(sb).items() if '2IHM' in k}},
 {'id':'SP3','record_type':'same_protein_null','protein':'cross-subfamily deviation in the nominated span versus the two above','statistic':'mean Calpha deviation over refA %d-%d, 25 cross-subfamily pairs'%SA,'value':float(pm(cr).mean()),'n_position_rows':int(len(cr)),'conclusion':'deviation in the span is %s the largest same-protein value, so deviation alone does %s distinguish a cross-subfamily difference here'%('above' if pm(cr).mean()>max(pm(sa).max(),pm(sb).max()) else 'not above','' if pm(cr).mean()>max(pm(sa).max(),pm(sb).max()) else 'not'),'evidence_cite':SELF},
 {'id':'SP4','record_type':'same_protein_null','protein':'TdT, different species','statistic':'no experimental structure of TdT from a second species was found in the RCSB search (bovine P06526: 0 entries; human P04053 entries are an NMR domain structure and an importin fusion with a peptide); the different-species check for subfamily A is done on predicted structures only, see prediction_validity.json','value':None,'evidence_cite':C_SEARCH},
 {'id':'SP5','record_type':'order_disorder_null','statistic':'largest |difference| of mean disorder fraction between random 2-vs-3 subsets of same-protein structures','value':float(nulld.max()),'n_splits':int(len(nulld)),'observed_cross_subfamily_difference':obs,'p_value':pval,'evidence_cite':SELF}]
json.dump(sd,open('pdb/samepro_nulls.json','w'),indent=1)
# ---------- rejected candidates (top-8 deviation windows not overlapping nominated span)
t=pd.read_csv('pdb/windows.tsv',sep='\t');W=11
sel=[]
for _,r in t.sort_values('cross_mean',ascending=False).iterrows():
    if all(abs(r.a0-s.a0)>=W for s in sel): sel.append(r)
    if len(sel)==8: break
rej=[];i=0
for r in sel:
    if r.a1>=SA[0] and r.a0<=SA[1]: continue
    i+=1;nullmax=max(r.sameA_max if not np.isnan(r.sameA_max) else 0,r.sameB_max if not np.isnan(r.sameB_max) else 0)
    dd=[x for x in (r.distA,r.distB) if x is not None and not np.isnan(x)];dmean=float(np.mean(dd))
    if r.cross_mean<=nullmax: ex={'quantity':'cross-subfamily window deviation divided by largest same-protein window deviation','value':float(r.cross_mean/nullmax),'units':'ratio (dimensionless); at or below 1 means the same protein deviates as much','reason':'does not beat the same-protein null'}
    elif dmean>5.0: ex={'quantity':'mean over the two frames of the minimum heavy-atom distance from the window to the nucleic acid','value':dmean,'units':'angstrom','reason':'farther than the 5.0 angstrom relevance cut-off I set after viewing the window table (not a pre-registered value)'}
    else: ex={'quantity':'difference in fraction of SEQRES residues missing from coordinates (B minus A)','value':float(r.disB-r.disA),'units':'fraction','reason':'passes deviation null and distance cut-off but shows no order/disorder difference between subfamilies (nominated span: %.2f); kept as an unresolved deviation-only signal, not nominated'%obs}
    rej.append({'id':'RJ%d'%i,'span':{'refA':{'accession':'P09838','start':int(r.a0),'end':int(r.a1)},'refB':{'accession':'Q9NP87','start':int(r.b0),'end':int(r.b1)}},
     'screen_statistic':{'name':'mean per-residue Calpha deviation over 11-residue window, 25 cross-subfamily pairs, Angstrom','value':float(r.cross_mean)},
     'screen_rank_by_deviation':int(list(t.sort_values('cross_mean',ascending=False).index).index(r.name)+1),
     'substrate_distance_angstrom':float(r.distA) if not np.isnan(r.distA) else None,'substrate_distance_refB_angstrom':float(r.distB) if not np.isnan(r.distB) else None,
     'same_protein_window_deviation_max':float(nullmax),'exclusion':ex,'execution_cite':[SELF,C_S2]})
json.dump(rej,open('pdb/rej_tmp.json','w'),indent=1)
for x in rej: print(x['id'],x['span']['refA'],x['screen_statistic']['value'],x['substrate_distance_angstrom'],x['substrate_distance_refB_angstrom'],x['exclusion'])
