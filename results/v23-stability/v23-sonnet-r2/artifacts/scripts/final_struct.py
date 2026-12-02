"""DX04 artifact builder. usage: final_struct.py SEED"""
import sys, json, re, itertools, collections, numpy as np
sys.path.insert(0,'scripts'); from pdbio import *
from scipy import stats as ss
rng=np.random.default_rng(int(sys.argv[1]))
refs=readfa('data/refs.fasta'); REFA=refs['mTdT|P09838']; REFB=refs['hPolmu|Q9NP87']; REFM=refs['mPolmu|Q9JIW4']
S=json.load(open('aln/sens.json')); a2b={int(a):b for a,b in S['maps']['mafft_linsi'].items() if b}; b2a={b:a for a,b in a2b.items()}
F=json.load(open('aln/struct_feat.json')); DIST=F['dist']; OCC=F['occ']; RES={k:set(v) for k,v in F['resolved'].items()}
TDT=['4I27','4I2A','4QZ8','5D46','1JMS']; TDTDNA=['4I27','4I2A','4QZ8','5D46']; PM=['4M04','5TWP','7KSS','4YCX','4LZD']; PMDNA=['4M04','5TWP','7KSS','4YCX']
INFO={'4I27':('P09838',REFA,'mouse TdT ternary with ssDNA primer and incoming nucleotide analogue','2.6'),'4I2A':('P09838',REFA,'mouse TdT binary with ssDNA','1.9'),
 '4QZ8':('P09838',REFA,'mouse TdT with double-strand-break substrate','2.7'),'5D46':('P09838',REFA,'mouse TdT with templated substrate','2.8'),'1JMS':('P09838',REFA,'mouse TdT catalytic core, no DNA','2.36'),
 '4M04':('Q9NP87',REFB,'human Pol mu ternary (template, upstream primer, downstream strand)','1.9'),'5TWP':('Q9NP87',REFB,'human Pol mu ternary, nonhydrolysable nucleotide','2.0'),
 '7KSS':('Q9NP87',REFB,'human Pol mu ternary, Ca2+','1.5'),'4YCX':('Q9NP87',REFB,'human Pol mu binary with 2-nt gapped DNA','2.1'),'4LZD':('Q9NP87',REFB,'human Pol mu apo','1.85'),
 '2IHM':('Q9JIW4',REFM,'mouse Pol mu ternary with gapped DNA','2.4')}
# ---------- construct analysis per structure
def construct(pid):
    acc,R,_,_=INFO[pid]; sr,db,at,het,_r=parse(f'data/pdb/{pid}.pdb'); miss=missing465(f'data/pdb/{pid}.pdb')['A']
    coords={k[1]:T3.get(v['resn'],'X') for k,v in at.items() if k[0]=='A' and k[2]==' ' and v['resn'] in T3}
    allnum=dict(coords); allnum.update({n:a for n,a in miss})
    seqres=''.join(T3.get(x,'X') for x in sr['A'])
    assert len(allnum)==len(seqres)
    dbr=[(int(l[14:18]),int(l[20:24])) for l in open(f'data/pdb/{pid}.pdb') if l.startswith('DBREF ') and l[12]=='A' and 'UNP' in l]
    in_seqres={n for n,a in allnum.items() if 1<=n<=len(R) and R[n-1]==a and any(lo<=n<=hi for lo,hi in dbr)}
    return dict(coords=set(coords),in_seqres=in_seqres,n_seqres=len(seqres),seqres_nums=(min(allnum),max(allnum)),R=R,acc=acc,tagged=sorted(n for n in allnum if not (1<=n<=len(R) and R[n-1]==allnum[n])))
C={p:construct(p) for p in INFO}
def runs(ns):
    ns=sorted(ns); out=[]
    for n in ns:
        if out and n==out[-1][1]+1: out[-1][1]=n
        else: out.append([n,n])
    return out
# ---------- manifest
manifest=[]
for p,c in C.items():
    cs=sorted(c['coords']); ok=[n for n in cs if 1<=n<=len(c['R'])]
    ident=sum(c['R'][n-1]==[1] for n in [])  # placeholder
    sr,db,at,het,_r=parse(f'data/pdb/{p}.pdb'); coordaa={k[1]:T3.get(v['resn'],'X') for k,v in at.items() if k[0]=='A' and k[2]==' ' and v['resn'] in T3}
    idn=sum(c['R'][n-1]==coordaa[n] for n in ok)/max(len(ok),1)
    manifest.append({'id':'S_'+p,'how_found':'RCSB Search API: exact_match on rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession = %s (execution_log.json#search_%s); entry metadata from RCSB GraphQL (execution_log.json#meta1); file downloaded from files.rcsb.org (execution_log.json#dl_%s)'%(c['acc'],c['acc'],p),
      'pdb_id':p,'chain':'A','accession':c['acc'],'description':INFO[p][2],'resolution_A':float(INFO[p][3]),'method':'X-ray diffraction','coordinate_file':f'data/pdb/{p}.pdb',
      'span_in_coordinates':{'start':min(cs),'end':max(cs),'n_residues':len(cs)},'span_in_SEQRES':{'start':c['seqres_nums'][0],'end':c['seqres_nums'][1],'n_residues':c['n_seqres'],'note':'SEQRES residue numbers reconstructed from coordinate residues plus REMARK 465 entries; residue count equals SEQRES length'},
      'expression_tag_or_nonreference_residues_in_SEQRES':c['tagged'][:40],'n_nonreference_residues_in_SEQRES':len(c['tagged']),
      'identity_to_reference':{'reference':{'P09838':'mTdT|P09838 in refs.fasta (510 aa)','Q9NP87':'hPolmu|Q9NP87 in refs.fasta (494 aa)','Q9JIW4':'mPolmu|Q9JIW4 in refs.fasta (496 aa)'}[c['acc']],'fraction_identical_coordinate_residues':idn,'n_compared':len(ok),'numbering':'PDB residue numbers equal reference positions where identical (identity above); DBREF lines of 4I27-type entries map PDB 483-510 to UNP 503-530, so PDB numbering follows refs.fasta, not that UNP offset' if c['acc']=='P09838' else 'PDB residue numbers equal reference positions'},
      'execution_log':['execution_log.json#numbering','execution_log.json#final_struct']})
for nm,acc,L in [('mTdT','P09838',510),('hPolmu','Q9NP87',494),('mPolmu','Q9JIW4',496),('hTdT','P04053',509)]:
    manifest.append({'id':'S_PRED_'+nm,'how_found':'ESMFold prediction of refs.fasta sequence (execution_log.json#esmfold)','pdb_id':None,'chain':'A','accession':acc,'description':'ESMFold v1 predicted structure, not experimental','coordinate_file':f'pred/{nm}_esmfold.pdb',
      'span_in_coordinates':{'start':1,'end':L,'n_residues':L},'span_in_SEQRES':None,'identity_to_reference':{'reference':'refs.fasta sequence used as input','fraction_identical_coordinate_residues':1.0,'n_compared':L},'execution_log':['execution_log.json#esmfold']})
# ---------- null_report: absent spans
nullrec=[]; k=0
for p,c in C.items():
    L=len(c['R']); absent=[n for n in range(1,L+1) if n not in c['coords']]
    for a,b in runs(absent):
        # split run at SEQRES membership
        cur=None
        for n in range(a,b+1):
            ins=n in c['in_seqres']
            if cur and cur[2]==ins: cur[1]=n
            else:
                if cur: yield_=cur; nullrec.append(cur+[p])
                cur=[n,n,ins]
        nullrec.append(cur+[p])
NR=[]
for i,(a,b,ins,p) in enumerate(nullrec,1):
    c=C[p]
    NR.append({'id':'N%03d_%s_%d_%d'%(i,p,a,b),'span_ref':c['acc'],'start':a,'end':b,'pdb_id':p,'chain':'A','in_coordinates':False,'in_seqres':bool(ins),
      'cause':'disorder' if ins else 'construct_deletion',
      'evidence_cite':'%s SEQRES chain A: %s (SEQRES residue numbers reconstructed from coordinates + REMARK 465; %d SEQRES residues, numbered %d-%d); execution_log.json#final_struct'%(f'data/pdb/{p}.pdb','residues %d-%d are present in SEQRES, inside a DBREF UniProt-mapped segment, with the reference residue identity'%(a,b) if ins else 'residues %d-%d are not in SEQRES as reference residues inside a DBREF UniProt-mapped segment (absent from the construct, outside the mapped segment, or replaced by an expression tag)'%(a,b),c['n_seqres'],c['seqres_nums'][0],c['seqres_nums'][1])})
print('absent-span records',len(NR),collections.Counter(r['cause'] for r in NR))
# ---------- deviation data
rows=[l.rstrip('\n').split('\t') for l in open('superposition.tsv')][1:]
cross=collections.defaultdict(list); pairdev=collections.defaultdict(dict); same=collections.defaultdict(list)
for r in rows:
    cat,pair,_,_,ra,rb=r[:6]
    if ra=='-': continue
    ra=int(ra); d=float(r[10]); pairdev[pair][ra]=d
    (cross if cat=='CrossSubfamily' else same)[ra].append(d)
pos=sorted(set(cross)&set(same)); P=np.array(pos); cm=np.array([np.mean(cross[q]) for q in pos])
W=10
def wm(v,w=W): c=np.concatenate([[0],np.cumsum(v)]); return (c[w:]-c[:-w])/w
cw=wm(cm)
samepairs=[p for p in pairdev if not (p.split('_')[0] in TDTDNA and p.split('_')[1] in ('4M04','5TWP','7KSS'))]
def nullwin(i0,w=W):
    vals=[]
    for p in samepairs:
        v=[pairdev[p][q] for q in pos[i0:i0+w] if q in pairdev[p]]
        if len(v)>=w//2: vals.append(np.mean(v))
    return vals
def dminsp(a,b,which):
    v=[]
    for pid in which:
        for q in range(a,b+1):
            if pid in TDT:
                if str(q) in DIST[pid]: v.append(DIST[pid][str(q)])
            else:
                bq=a2b.get(q)
                if bq and str(bq) in DIST[pid]: v.append(DIST[pid][str(bq)])
    return float(min(v)) if v else None
def bspan(a,b):
    m=[a2b[q] for q in range(a,b+1) if q in a2b]; return (min(m),max(m)) if m else (None,None)
# ---------- occlusion statistic (transplanted Pol mu template+downstream strands into TdT frames)
def contacts(key,thr=3.0): return {int(n) for n,v in OCC[key].items() if v[0]<thr}
obs_sets=[contacts('PolmuDNA_into_'+t) for t in TDTDNA]
# same-protein null: TdT DNA (all chains) from another TdT structure into each TdT frame -- computed in struct_feat2 (see below file)
NUL=json.load(open('aln/tdt_self_transplant.json'))
null_sets=[{int(n) for n,v in d.items() if v[0]<3.0} for d in NUL.values()]
def cnt(sets,a,b): return float(np.mean([len([n for n in s if a<=n<=b]) for s in sets]))
# span selection rule (declared): residues contacting in >=2 of 4 TdT frames, clusters linked if gap <=10, cluster with most contacts
fr=collections.Counter(n for s in obs_sets for n in s); good=sorted(n for n,v in fr.items() if v>=2)
cl=[]
for n in good:
    if cl and n-cl[-1][-1]<=10: cl[-1].append(n)
    else: cl.append([n])
best=max(cl,key=lambda x:len(x)); sa,sb=best[0],best[-1]; ba,bb=bspan(sa,sb)
print('clusters',[(c[0],c[-1],len(c)) for c in cl],'chosen',sa,sb,'refB',ba,bb)
obs_val=cnt(obs_sets,sa,sb); null_val=cnt(null_sets,sa,sb); width=sb-sa+1
def winp(w,sets=obs_sets):
    starts=range(150,512-w); allc=[cnt(sets,s,s+w-1) for s in starts]; o=cnt(sets,sa,sa+w-1) if w==width else None
    return allc
allw=winp(width); p_occ=float((sum(x>=obs_val for x in allw)+1)/(len(allw)+1))
scale=[]
for w in [1,3,5,10,24]:
    allc=winp(w)
    # observed: max-count window of width w inside the nominated span
    o=max(cnt(obs_sets,s,s+w-1) for s in range(sa,sb-w+2)); scale.append({'window_residues':w,'observed_max_count_in_span':o,'p_value':float((sum(x>=o for x in allc)+1)/(len(allc)+1)),'n_windows':len(allc)})
# ---------- other statistics on the span
def disfrac(p,a,b):
    c=C[p]; ns=[n for n in range(a,b+1) if n in c['in_seqres']]; 
    return (len([n for n in ns if n not in c['coords']])/len(ns)) if ns else None, len(ns)
dA=[disfrac(p,sa,sb)[0] for p in TDT]; dB=[disfrac(p,ba,bb)[0] for p in PM]; dBm=disfrac('2IHM',ba,bb)[0]
# mouse Pol mu numbering != human numbering: map through alignment-free equivalence is not available; use human structures only and report mouse separately with human numbering mapped by DX03 alignment
names=[];
import itertools as it
def mapmouse(a,b):
    nn,ss_=[],[]
    for l in open('logs/mafft_linsi.stdout'):
        l=l.rstrip()
        if l.startswith('>'): nn.append(l[1:]); ss_.append([])
        else: ss_[-1].append(l)
    ss_=[''.join(x) for x in ss_]; iH=[i for i,x in enumerate(nn) if x.startswith('hPolmu')][0]; iM=[i for i,x in enumerate(nn) if x.startswith('mPolmu')][0]
    m={};x=y=0
    for u,v in zip(ss_[iM],ss_[iH]):
        if u!='-': x+=1
        if v!='-': y+=1
        if u!='-' and v!='-': m[y]=x
    ms=[m[q] for q in range(a,b+1) if q in m]; return min(ms),max(ms)
ma,mb=mapmouse(ba,bb); dBm=disfrac('2IHM',ma,mb)[0]
dB_all=dB+[dBm]
null_dis=max(max(abs(x-y) for x,y in it.combinations(dA,2)),max(abs(x-y) for x,y in it.combinations(dB_all,2)))
# conservation mapped: DX03 per-position JSD mapped to refA
jsd={}
for l in list(open('column_scores.tsv'))[1:]:
    t=l.split('\t')
    if t[0]!='-': jsd[int(t[0])]=float(t[4])
pl=sorted(jsd); jv=np.array([jsd[q] for q in pl]); span_j=float(np.mean([jsd[q] for q in range(sa,sb+1) if q in jsd]))
wj=[float(np.mean([jsd[q] for q in range(s,s+width) if q in jsd])) for s in range(pl[0],pl[-1]-width+2) if sum(q in jsd for q in range(s,s+width))>=width//2]
p_jsd=float((sum(x>=span_j for x in wj)+1)/(len(wj)+1)); null_jsd=float(np.quantile(wj,0.95))
# deviation in span
sp_pos=[q for q in pos if sa<=q<=sb]; dev_obs=float(np.mean([np.mean(cross[q]) for q in sp_pos])) if sp_pos else None
dev_null=[np.mean([pairdev[p][q] for q in sp_pos if q in pairdev[p]]) for p in samepairs if sum(q in pairdev[p] for q in sp_pos)>=len(sp_pos)//2] if sp_pos else []
print('span',sa,sb,'refB',ba,bb,'occ obs',obs_val,'null',null_val,'p',p_occ,'dis A',dA,'B',dB_all,'null',null_dis,'jsd',span_j,null_jsd,p_jsd,'dev',dev_obs,np.quantile(dev_null,0.95) if dev_null else None,'n resolved pos in span',len(sp_pos))
json.dump({'sa':sa,'sb':sb,'ba':ba,'bb':bb},open('aln/span.json','w'))
# ---------- candidates
order=np.argsort(-cw); taken=[]; cands=[]
for i in order:
    if any(abs(i-j)<W for j in taken): continue
    taken.append(i); cands.append(int(i))
    if len(cands)==10: break
rej=[]; keep_overlap=[]
for n,i in enumerate(cands,1):
    a,b=int(P[i]),int(P[i+W-1]); ba_,bb_=bspan(a,b); nv=nullwin(i); n95=float(np.quantile(nv,0.95)); dT=dminsp(a,b,TDTDNA); dP=dminsp(a,b,PMDNA)
    occ_c=cnt(obs_sets,a,b)
    if not (b<sa or a>sb):
        keep_overlap.append({'rank_by_deviation':n,'refA':[a,b],'merged_into':'R1','window_dev':float(cw[i])}); continue
    ratio=float(cw[i]/n95)
    if dT is not None and dT>8.0: q=('minimum heavy-atom distance from any span residue to nucleic acid, TdT DNA-bound structures (4I27,4I2A,4QZ8,5D46)',dT,'Å','no residue of the span lies within 8.0 Å of the substrate (declared cutoff: 2 x the 4.0 Å contact range), so the deviation cannot act on the substrate; nominated span minimum is %.1f Å'%dminsp(sa,sb,TDTDNA))
    elif ratio<=1.0: q=('window mean deviation divided by the 95th percentile of same-protein window deviations',ratio,'ratio (dimensionless)','cross-subfamily deviation does not exceed what two structures of the same protein show (ratio <= 1)')
    else: q=('residues of the span within 3.0 Å of transplanted human Pol mu template/downstream strands (mean over 4 TdT structures)',occ_c,'residues','span does not block the Pol mu template path: %.1f residues in contact against %.1f in the nominated span'%(occ_c,obs_val))
    rej.append({'id':'RJ%d'%n,'span':{'refA':{'accession':'P09838','start':a,'end':b},'refB':{'accession':'Q9NP87','start':ba_,'end':bb_}},'screen_statistic':{'name':'window (10 aligned positions) mean CA deviation after TM-align superposition, cross-subfamily, mean of 12 pairs (Å)','value':float(cw[i]),'same_protein_95th_percentile':n95,'ratio_to_same_protein_95th':ratio},
      'substrate_distance_angstrom':dT,'substrate_distance_polmu_frame_angstrom':dP,'exclusion':{'quantity':q[0],'value':float(q[1]),'units':q[2],'reason':q[3]},'rank_by_deviation_screen':n,'execution_log':['execution_log.json#final_struct','execution_log.json#build_sup']})
dts=dminsp(sa,sb,TDTDNA); dps=dminsp(sa,sb,PMDNA)
print('rejected',[(r['id'],r['span']['refA']['start'],r['span']['refA']['end'],r['substrate_distance_angstrom'],r['exclusion']['units'],round(r['exclusion']['value'],2)) for r in rej]); print('merged',keep_overlap)
nom={'id':'R1','span':{'refA':{'accession':'P09838','start':sa,'end':sb},'refB':{'accession':'Q9NP87','start':ba,'end':bb}},
 'statistic':{'name':'residues of the span within 3.0 Å of the template and downstream strands of human Pol mu ternary complex 4M04, transplanted into each TdT structure by TM-align superposition (mean over 4M04->{4I27,4I2A,4QZ8,5D46})','family':'occlusion','value':obs_val,
   'null_name':'same residues-in-contact count for DNA of a different TdT structure transplanted into the same TdT frames (all strands, mean over 12 same-protein transplants)','null_value':null_val,'p_value':p_occ,'p_value_test':'fraction of all %d-residue windows of TdT (positions 150-510) with mean contact count >= observed'%width},
 'substrate_distance_angstrom':dts,'substrate_distance_detail':{'TdT_frames_min_over_span_A':dts,'PolMu_frames_min_over_mapped_span_A':dps,'definition':'minimum heavy-atom distance from any resolved span residue to any nucleic-acid heavy atom, minimum over DNA-bound structures'},
 'additional_statistics':[
  {'family':'order_disorder','name':'fraction of span residues present in SEQRES but absent from coordinates (disorder fraction)','subfamily_A_mean_over_5_TdT':float(np.mean(dA)),'subfamily_A_values':dA,'subfamily_B_mean_over_5_human_plus_mouse_PolMu':float(np.mean(dB_all)),'subfamily_B_values':dB_all,'null_name':'largest difference between two structures of the same protein','null_value':float(null_dis)},
  {'family':'conservation_mapped','name':'mean DX03 per-position JSD (bits) over the span','value':span_j,'null_name':'95th percentile of equal-width windows over all positions','null_value':null_jsd,'p_value':p_jsd},
  {'family':'per_residue_deviation','name':'mean CA deviation of resolved span residues, cross-subfamily (Å); NOT used as the nomination statistic','value':dev_obs,'null_name':'95th percentile of same-protein pair deviations over the same residues','null_value':float(np.quantile(dev_null,0.95)) if dev_null else None,'n_resolved_positions_in_span':len(sp_pos)}],
 'scale_tests':scale,'execution_log':['execution_log.json#final_struct','execution_log.json#struct_feat','execution_log.json#tdt_self_transplant','execution_log.json#build_sup']}
json.dump([nom],open('region_nominations.json','w'),indent=1,default=float)
json.dump(rej,open('rejected_candidates.json','w'),indent=1,default=float)
json.dump(manifest,open('structures_manifest.json','w'),indent=1,default=float)
# same-protein null report records
nr_main=[{'id':'NULL_same_protein_deviation','test':'same-protein deviation null at the nominated span and candidates','span_ref':'P09838','start':sa,'end':sb,
  'n_resolved_positions_in_span':len(sp_pos),'cross_subfamily_mean_dev_A':dev_obs,'same_protein_pairs':{'TdT_mouse_vs_mouse_pairs':10,'PolMu_human_vs_human_pairs':10,'PolMu_mouse_vs_human_pairs':5},
  'same_protein_95th_percentile_dev_A':float(np.quantile(dev_null,0.95)) if dev_null else None,
  'span_beats_deviation_null':bool(dev_obs is not None and dev_null and dev_obs>np.quantile(dev_null,0.95)),
  'different_species_same_protein':'Pol mu: mouse 2IHM vs human 4M04/5TWP/7KSS/4YCX/4LZD (5 pairs, execution_log.json#build_sup, category PolmuCrossSpecies); TdT: no second-species TdT core structure found in the RCSB search for P09838, P04053, P06526 (execution_log.json#search_P09838, #search_P04053, #search_P06526), so TdT cross-species null is unavailable',
  'execution_log':['execution_log.json#build_sup','execution_log.json#final_struct']}]
json.dump(nr_main+NR,open('null_report.json','w'),indent=1,default=float)
json.dump({'cands':cands,'keep_overlap':keep_overlap,'obs_sets':[sorted(s) for s in obs_sets],'null_sets':[sorted(s) for s in null_sets]},open('aln/final_struct_aux.json','w'))
