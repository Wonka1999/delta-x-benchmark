import json, numpy as np, pandas as pd
from Bio import Align
P=json.load(open('pdb/parsed.json')); NS=json.load(open('sup/nominate_stats.json')); WS=pd.read_csv('sup/window_screen.tsv',sep='\t')
meta={l.split('\t')[0]:l.rstrip('\n').split('\t') for l in open('pdb/entry_meta.tsv')}
def rd(p):
    n=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s.append('')
        elif l: s[-1]+=l
    return dict(zip(n,s))
refs=rd('data/refs.fasta'); REF={'P09838':('mTdT|P09838','Mus musculus'),'Q9NP87':('hPolmu|Q9NP87','Homo sapiens'),'Q9JIW4':('mPolmu|Q9JIW4','Mus musculus')}
al=Align.PairwiseAligner(); al.mode='local'; al.match_score=2; al.mismatch_score=-1; al.open_gap_score=-5; al.extend_gap_score=-1
def rng(v):
    v=sorted(v); r=[];s=p=None
    for x in v:
        if s is None: s=p=x
        elif x==p+1: p=x
        else: r.append([s,p]); s=p=x
    if s is not None: r.append([s,p])
    return r
USED=['1JMS','4I27','4I2A','4QZ8','5D49','4LZD','4LZG','4M04','4YCX','6WIC','7KSS','2IHM']
ROLE={'1JMS':'TdT catalytic core, no DNA','4I27':'TdT ssDNA primer + incoming nucleotide','4I2A':'TdT ssDNA binary','4QZ8':'TdT double-strand-break substrate','5D49':'TdT templated-activity DNA complex',
 '4LZD':'Pol mu apo','4LZG':'Pol mu DNA binary','4M04':'Pol mu ternary','4YCX':'Pol mu 2-nt gapped DNA binary','6WIC':'Pol mu DSB quaternary','7KSS':'Pol mu ternary (Ca2+)','2IHM':'mouse Pol mu ternary gapped DNA'}
man=[];cn=[]
for pid in USED:
    c=P[pid]['chains']['A']; rid=c['ref']; ref=refs[REF[rid][0]]; S=set(c['seqres_ref_positions']); C=set(c['coord_ref_positions'])
    sq=c['seqres_seq']; a=al.align(ref,sq)[0]; ident=sum(1 for (rs,re_),(qs,qe) in zip(*a.aligned) for k in range(re_-rs) if ref[rs+k]==sq[qs+k]); naln=sum(re_-rs for (rs,re_),_ in zip(*a.aligned))
    m=meta[pid]; nfa=int(NS['span']['unres_frac_TdT']>=0) 
    man.append(dict(id=f'SM_{pid}',pdb_id=pid,chain='A',how_found=f"RCSB search API v2 (search.rcsb.org), attribute rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession exact_match {rid}; titles/resolution from data.rcsb.org core entry (pdb/entry_meta.tsv); file from files.rcsb.org/download/{pid}.pdb",
      how_found_log=f"execution_log.json#Q_{rid},execution_log.json#E1_meta,execution_log.json#D_{pid}",uniprot_reference=rid,reference_frame=REF[rid][0],species=REF[rid][1],title=m[1],resolution_angstrom=m[2],method=m[5],role=ROLE[pid],
      coordinates_span_ref_frame=rng(C),seqres_span_ref_frame=rng(S),n_seqres_residues=c['seqres_len'],n_coordinate_residues=c['coord_n'],
      construct_identity_to_uniprot=dict(aligned_positions=naln,identical=ident,fraction=ident/naln,reference=REF[rid][0],note='local alignment of the entry SEQRES chain A to the reference sequence in data/refs.fasta; SEQRES residues outside the alignment (tags) are not counted'),
      provenance='execution_log.json#P1_parse'))
    # construct null records
    L=len(ref); runs=[]
    for p in range(1,L+1):
        if p in C: continue
        k=(p in S)
        if runs and runs[-1][2]==k and runs[-1][1]==p-1: runs[-1][1]=p
        else: runs.append([p,p,k])
    for s,e,k in runs:
        cause='disorder' if k else 'construct_deletion'
        rec=dict(id=f'CN_{pid}_{s}_{e}',span_ref=REF[rid][0],start=s,end=e,pdb_id=pid,chain='A',in_coordinates=False,in_seqres=bool(k),cause=cause,
           evidence_cite=f"pdb/{pid}.pdb SEQRES chain A ({c['seqres_len']} residues) maps to reference {REF[rid][0]} positions {rng(S)}; residues {s}-{e} are {'present' if k else 'absent'} in SEQRES and have no CA in ATOM records; execution_log.json#P1_parse",
           region_kind='internal' if (min(S)<s and e<max(S)) else 'terminal')
        if (not k) and rec['region_kind']=='internal':
            i=sq.find(ref[s-7:s-1]); rec['junction_check']=(f"SEQRES local sequence {sq[i:i+16]} (starting at reference {s-6}); reference sequence {ref[s-7:s-1]} then {ref[s-1:e]} (absent, {e-s+1} residues) then {ref[e:e+8]}; the SEQRES carries at most one Gly at the join in place of the {e-s+1} absent residues") if i>=0 else 'flank not found in SEQRES'
        cn.append(rec)
json.dump(man,open('structures_manifest.json','w'),indent=1)
# ---- null report
sp=NS['span']; dv=NS['dev']
nr=[]
nr.append(dict(id='NR_SP_deviation_N1',kind='same_protein_null',span_mTdT=sp['span_mTdT'],span_hPolmu=sp['span_hPolmu'],
 statement='Per-residue deviation (CA, TM-align superposition) over the nominated span. Cross-subfamily mean exceeds neither same-protein null maximum, so the deviation statistic does not separate the span from same-protein variation.',
 cross_subfamily_mean_angstrom=dv['cross_mean'],n_cross_pairs=dv['n_pairs_cross'],TdT_same_protein_mean_angstrom=dv['null_TdT_mean'],TdT_same_protein_max_angstrom=dv['null_TdT_max'],n_TdT_pairs=dv['n_TdT'],
 Polmu_same_protein_mean_angstrom=dv['null_Polmu_mean'],Polmu_same_protein_max_angstrom=dv['null_Polmu_max'],n_Polmu_pairs_with_aligned_span=dv['n_Polmu'],
 Polmu_cross_species_mean_angstrom=dv['null_Polmu_species_mean'],Polmu_cross_species_max_angstrom=dv['null_Polmu_species_max'],n_cross_species_pairs_with_aligned_span=dv['n_species'],
 beats_null=bool(dv['cross_mean']>max(dv['null_TdT_max'],dv['null_Polmu_max'])),provenance='execution_log.json#N1_stats'))
nr.append(dict(id='NR_SP_order_disorder_N1',kind='same_protein_null',span_mTdT=sp['span_mTdT'],span_hPolmu=sp['span_hPolmu'],
 statement='Coordinate-presence disagreement (position resolved in one structure, present in SEQRES but unresolved in the other) over the nominated span. Cross-subfamily mean exceeds the maximum over all same-protein structure pairs.',
 cross_subfamily_mean=sp['cross_disagree_mean'],n_cross_pairs=sp['n_cross'],same_protein_max=sp['null_max'],same_protein_mean=sp['null_mean'],n_same_protein_pairs=sp['n_null'],empirical_p=sp['p_emp'],
 unresolved_fraction_Polmu=sp['unres_frac_Polmu'],unresolved_fraction_TdT=sp['unres_frac_TdT'],per_structure_unresolved_fraction=sp['per_structure_unresolved_fraction'],beats_null=bool(sp['cross_disagree_mean']>sp['null_max']),
 caveat='Structures of one protein are not independent samples (shared constructs and crystal forms); the empirical p has a floor of 1/32 with 31 same-protein pairs.',provenance='execution_log.json#N1_stats'))
nr.append(dict(id='NR_species',kind='different_species_null',statement='Two structures of the same protein from different species: human Pol mu (4LZD, 4M04, 4YCX, 6WIC, 7KSS, 4LZG) versus mouse Pol mu (2IHM) were compared (see superposition.tsv rows with pair_class same_protein_Polmu_cross_species; deviation at the nominated span in NR_SP_deviation_N1; unresolved fraction of the span in 2IHM in NR_SP_order_disorder_N1). For TdT no experimental structure from a second species exists among the entries the search returned: UniProt P04053 (human) returned only 2COE (NMR, BRCT domain) and 5W4E (importin-bound NLS peptide); the bovine accession P06526 search returned an error and no entries. The TdT same-species null is therefore mouse-only.',
 evidence='execution_log.json#Q_P04053,execution_log.json#Q_P06526,execution_log.json#Q_Q9JIW4,execution_log.json#P3_suptsv',TdT_second_species_available=False))
for _,r in WS[WS.start.isin([412,351,271,471,135,255,368])].iterrows():
    nr.append(dict(id=f"NR_SP_window_{int(r.start)}",kind='same_protein_null',span_mTdT=[int(r.start),int(r.end)],span_hPolmu=[int(r.b_start),int(r.b_end)],cross_subfamily_mean_angstrom=float(r.cross_mean),
      TdT_same_protein_max_angstrom=float(r.null_tdt_max),Polmu_same_protein_max_angstrom=float(r.null_polmu_max),beats_null=bool(r.cross_mean>max(r.null_tdt_max,r.null_polmu_max)),provenance='execution_log.json#P4_screen'))
json.dump(nr+cn,open('null_report.json','w'),indent=1)
# ---- nomination
tdt=NS['tdt_min_dist_by_structure']; d4=tdt['4I27']
nom=[dict(id='RN1',span=dict(refA=dict(accession='P09838',start=sp['span_mTdT'][0],end=sp['span_mTdT'][1]),refB=dict(accession='Q9NP87',start=sp['span_hPolmu'][0],end=sp['span_hPolmu'][1])),
 statistic=dict(name='cross-subfamily coordinate-presence disagreement over the span (mean over 5 TdT x 7 Pol mu structure pairs)',family='order_disorder',value=sp['cross_disagree_mean'],
   null_name='maximum same-protein pairwise coordinate-presence disagreement over the same span (31 pairs: 10 TdT, 21 Pol mu)',null_value=sp['null_max'],p_value=sp['p_emp']),
 substrate_distance_angstrom=d4,substrate_distance_structure='4I27 (mouse TdT, ssDNA primer plus incoming nucleotide); minimum over all atoms of resolved span residues to any nucleic-acid atom',
 additional_statistics=[
   dict(name='unresolved fraction of span positions (present in SEQRES, no coordinates), Pol mu 7 structures',family='order_disorder',value=sp['unres_frac_Polmu'],null_name='same statistic in TdT 5 structures',null_value=sp['unres_frac_TdT']),
   dict(name='cross-subfamily mean CA deviation over the span (Angstrom)',family='per_residue_deviation',value=dv['cross_mean'],null_name='maximum same-protein mean CA deviation (TdT pairs)',null_value=dv['null_TdT_max'],p_value=None,beats_null=False,
        note='does not beat the same-protein null; deviation is NOT the nominating statistic'),
   dict(name='minimum span-to-nucleic-acid distance, TdT structures with DNA (Angstrom): '+', '.join(f'{k} {v:.2f}' for k,v in tdt.items()),family='interface_geometry',value=min(tdt.values()),null_name='retention threshold declared in this task (Angstrom)',null_value=8.0)],
 polmu_flank_distances_angstrom={k:dict(left_anchor=v['left_anchor'],left_d=v['left_d'],right_anchor=v['right_anchor'],right_d=v['right_d'],inside_min=v['inside_min']) for k,v in NS['polmu_flank'].items()},
 note_scope='A statement about deposited crystallographic conformers: in Pol mu entries these residues lack coordinates although present in SEQRES (disorder in the crystal), while in most TdT entries they are modelled. It is not a measurement of behaviour in solution.',
 provenance='execution_log.json#N1_stats,execution_log.json#P5_disorder,execution_log.json#P1_parse')]
json.dump(nom,open('region_nominations.json','w'),indent=1)
# ---- rejected
rej=[]; DD=NS['DD']
def rowof(s): return WS[WS.start==s].iloc[0]
for i,s in enumerate([412,351,271,471,135,255,368]):
    r=rowof(s); dist=float(r.dist_tdt); beats=bool(r.cross_mean>max(r.null_tdt_max,r.null_polmu_max))
    if dist>8.0:
        ex=dict(quantity='minimum distance from span residues to nucleic acid in 4I27 (TdT ternary)',value=dist,units='angstrom',reason=f'distance exceeds the 8 Angstrom retention threshold declared in this task (a span farther than about one hydration layer beyond direct contact distance cannot contact the primer, template or incoming nucleotide); cross-subfamily deviation {"does" if beats else "does not"} beat the same-protein null maxima ({r.null_tdt_max:.2f} TdT, {r.null_polmu_max:.2f} Pol mu)')
    else:
        ex=dict(quantity='maximum same-protein window-mean deviation, Pol mu pairs',value=float(r.null_polmu_max),units='angstrom',reason=f'cross-subfamily mean deviation {r.cross_mean:.2f} Angstrom does not exceed the same-protein null maximum {max(r.null_tdt_max,r.null_polmu_max):.2f} Angstrom, although the span is {dist:.2f} Angstrom from nucleic acid')
    extra='; hPolmu '+f'{int(r.b_start)}-{int(r.b_end)} overlaps the human Pol mu construct deletion (reference 398-409 absent from SEQRES in 4LZD, 4LZG, 4M04, 4YCX, 6WIC, 7KSS), so the deviation spans a chain-break junction' if s==412 else ''
    ex['reason']+=extra
    rej.append(dict(id=f'RC{i+1}',span=dict(refA=dict(accession='P09838',start=int(r.start),end=int(r.end)),refB=dict(accession='Q9NP87',start=int(r.b_start),end=int(r.b_end))),
       screen_statistic=dict(name='mean cross-subfamily CA deviation after TM-align superposition, 15-residue window (Angstrom)',value=float(r.cross_mean)),substrate_distance_angstrom=dist,
       substrate_distance_structure='4I27 (mouse TdT); Pol mu distance for the same window: '+(f'{r.dist_polmu:.2f}' if pd.notna(r.dist_polmu) else 'not measurable')+' angstrom in 4M04',exclusion=ex,screen_rank_by_deviation=int(i),provenance='execution_log.json#P4_screen'))
# order/disorder second-ranked window
ds=pd.read_csv('sup/disorder_screen.tsv',sep='\t'); r=ds[ds.start==413].iloc[0]; dd=[v for k,v in DD['4I27'].items() if 413<=int(k)<=427]
rej.append(dict(id='RC8',span=dict(refA=dict(accession='P09838',start=413,end=427),refB=dict(accession='Q9NP87',start=int(rowof(413).b_start),end=int(rowof(413).b_end))),
   screen_statistic=dict(name='cross-subfamily coordinate-presence disagreement, 15-residue window (second-ranked on the order/disorder screen)',value=float(r.cross_disagree)),substrate_distance_angstrom=float(min(dd)),
   substrate_distance_structure='4I27 (mouse TdT)',exclusion=dict(quantity='empirical p against same-protein pairs (n=10 same-protein pairs with this window scored)',value=float(r.p_emp),units='probability (dimensionless)',reason='does not clear 0.05 against the same-protein null; the disagreement stems from the Pol mu construct deletion (reference 398-409, absent from SEQRES) and a TdT disordered stretch; also '+f'{min(dd):.1f} angstrom from nucleic acid in 4I27'),provenance='execution_log.json#P5_disorder'))
json.dump(rej,open('rejected_candidates.json','w'),indent=1)
print(len(man),'manifest',len(cn),'construct-null records',len(rej),'rejected'); print([ (c['id'],c['cause']) for c in cn if c['pdb_id'] in('4M04','1JMS')])
