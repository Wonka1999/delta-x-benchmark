import json,numpy as np,pandas as pd
mp=json.load(open('out5_map.json')); ent=json.load(open('out5_entries.json')); an=json.load(open('out5_analysis3.json')); pr=json.load(open('out5_pairs.json')); pd_=json.load(open('out5_pred.json'))
sp=pd.read_csv('superposition.tsv',sep='\t')
REFLEN={'mTdT':510,'hPolmu':494,'mPolmu':496,'hTdT':509}; ACC={'mTdT':'P09838','hPolmu':'Q9NP87','mPolmu':'Q9JIW4','hTdT':'P04053'}
used=['4I27_A','4I2E_A','4QZ9_A','1JMS_A','4I2F_A','4M04_A','5TWP_A','4YD1_A','6P1N_A','2IHM_A','2IHM_B','4LZG_A']
def dump(o,f): json.dump(o,open(f,'w'),indent=1)
def runs(ps):
    ps=sorted(ps); r=[]
    for p in ps:
        if r and p==r[-1][1]+1: r[-1][1]=p
        else: r.append([p,p])
    return r
# ---- 1 manifest
man=[]
for sid in used:
    v=mp[sid]; pid,ch=sid.split('_'); e=ent[pid]; co=sorted(v['coord_ref_pos']); sq=sorted(v['seqres_ref_pos'])
    gaps_c=runs([p for p in range(co[0],co[-1]+1) if p not in set(co)]); gaps_s=runs([p for p in range(sq[0],sq[-1]+1) if p not in set(sq)])
    alig=len(sq); ident=(alig-v['n_seqres_mismatch'])/alig
    man.append({'id':'ST_'+sid,'pdb_id':pid,'chain':ch,'how_found':'RCSB Search API v2 (search.rcsb.org) query: polymer entities whose UniProt reference accession is %s, experimental entries; then file download from files.rcsb.org/download/%s.pdb'%(ACC[v['ref']] if v['ref']!='mPolmu' else 'Q9JIW4',pid),
      'search_execution_log_ref':'execution_log.json#P5S_'+ACC[v['ref']],'download_execution_log_ref':'execution_log.json#P5D','mapping_execution_log_ref':'execution_log.json#MP2',
      'protein':{'mTdT':'mouse TdT','hPolmu':'human Pol mu','mPolmu':'mouse Pol mu'}[v['ref']],'uniprot_reference':ACC[v['ref']],'numbering_frame':'refs.fasta %s (%d aa); PDB residue numbers equal this numbering for %d of %d mapped coordinate residues'%(v['ref'],REFLEN[v['ref']],v['numbering_equal_to_ref'],v['n_mapped_coord']),
      'title':e['title'].strip(),'method':e['method'],'resolution_angstrom':e['resolution'],
      'span_in_coordinates':{'start':co[0],'end':co[-1],'n_residues':len(co),'internal_gaps':gaps_c},
      'span_in_seqres':{'start':sq[0],'end':sq[-1],'n_residues_aligned_to_reference':len(sq),'n_seqres_residues_total':v['n_seqres'],'internal_gaps_construct_deletions':gaps_s},
      'identity_to_reference':{'fraction':ident,'n_aligned':alig,'n_mismatch':v['n_seqres_mismatch'],'n_unaligned_tag_residues':v['seqres_len_unaligned']},
      'nucleic_acid_chains':'see struct/%s.json (dna_chains)'%sid,'role':'experimental coordinates used in superposition.tsv'})
for n,nm in [('mTdT','pred_mTdT'),('hPolmu','pred_hPolmu'),('mPolmu','pred_mPolmu'),('hTdT','pred_hTdT')]:
    man.append({'id':'ST_'+nm,'pdb_id':None,'chain':'A','how_found':'ESMFold (facebook/esmfold_v1 via transformers EsmForProteinFolding) on the refs.fasta sequence','search_execution_log_ref':'execution_log.json#ESM3','protein':n,'uniprot_reference':ACC[n],
      'span_in_coordinates':{'start':1,'end':REFLEN[n],'n_residues':REFLEN[n]},'span_in_seqres':{'start':1,'end':REFLEN[n],'note':'no SEQRES record: predicted from the full UniProt-reference sequence in refs.fasta'},'identity_to_reference':{'fraction':1.0,'note':'input sequence is the reference'},'role':'predicted coordinates (prediction_validity.json)'})
man.append({'id':'SCREENED_AND_NOT_USED','how_found':'same RCSB searches','note':'Search hits: P09838 39 entries; P04053 2 entries (2COE NMR BRCT-only; 5W4E importin-NLS peptide, not catalytic domain); P06526 (bovine TdT) no hits (HTTP 204, execution_log.json#P5S_P06526); Q9NP87 129 entries; Q9JIW4 6 entries. 163 X-ray chains were mapped (execution_log.json#MP2). Not used for superposition: TdT/Pol mu loop-1 chimeras 6GO3-6GO7 (construct is not either protein); EM entries 9CQ3, 9I04; NMR BRCT entries; importin complexes; remaining redundant ligand/time-point entries of Pol mu used only for the disorder-occupancy counts.','execution_log_ref':'execution_log.json#MP2'})
dump(man,'structures_manifest.json')
# ---- 3/7 nominations & rejections
C=an['candidates']; dx=[c for c in C if c['source']=='dx03_sequence_region'][0]; od=an['dx03_order_disorder']
dtd={k:v['angstrom'] for k,v in dx['min_dist_TdT'].items()}; best_t=min(dtd,key=dtd.get); dpm={k:v['angstrom'] for k,v in dx['min_dist_Polmu'].items()}; best_p=min(dpm,key=dpm.get)
nom=[{'id':'RN1','span':{'refA':{'accession':'P09838','start':377,'end':403},'refB':{'accession':'Q9NP87','start':362,'end':387}},
 'frames':'refA = mTdT P09838 residue numbering; refB = hPolmu Q9NP87 residue numbering (the DX03 span, nominations/RN1 of nominated_regions.json#N1)',
 'statistic':{'name':'fraction of entries in which a residue present in SEQRES is absent from the coordinates, mean over the human Pol mu span (123 chains at max)','family':'order_disorder','value':od['Polmu']['mean_fraction_absent_from_coordinates_given_in_SEQRES'],
   'null_name':'95th percentile of the same statistic over all same-length windows in the Pol mu catalytic-domain numbering range (%d windows)'%od['Polmu']['null_n_windows'],'null_value':od['Polmu']['null_q95'],'p_value':od['Polmu']['p_scan']},
 'additional_statistics':[
  {'name':'same order_disorder statistic over the mTdT span (30 chains at max; chimeras excluded)','family':'order_disorder','value':od['TdT']['mean_fraction_absent_from_coordinates_given_in_SEQRES'],'null_name':'95th percentile over same-length windows in the TdT catalytic-domain range (%d windows)'%od['TdT']['null_n_windows'],'null_value':od['TdT']['null_q95'],'p_value':od['TdT']['p_scan']},
  {'name':'DX03 per-column JSD effect mapped onto the span (mean over %d scorable positions)'%dx['dx03_effect_n_scorable'],'family':'conservation_mapped','value':dx['dx03_effect_mean'],'null_name':'95th percentile of the maximum same-length window mean after position shuffling (2000 perms)','null_value':dx['dx03_effect_scan_null_q95'],'p_value':dx['dx03_effect_scan_p']},
  {'name':'median over 4 cross-subfamily pairs of mean CA deviation over the span, divided by the largest same-protein pair mean deviation over the span','family':'per_residue_deviation','value':dx['dev_over_same_protein_max'],'null_name':'ratio of 1.0 = deviation as large as the largest same-protein deviation','null_value':1.0,'p_value':None,
   'note':'deviation alone only marginally exceeds the same-protein maximum (mean %.2f A vs %.2f A) and the deviation-screen window 376-384 inside the span does not (ratio %.2f); the nomination does not rest on this number'%(dx['cross_dev_mean'],dx['same_protein_null_max'],[c for c in C if c['refA']==[376,384]][0]['dev_over_same_protein_max'])}],
 'substrate_distance_angstrom':dx['substrate_distance_TdT_min'],
 'substrate_distance_details':{'definition':'minimum heavy-atom distance from any resolved span atom to any nucleic-acid atom in the same coordinate file','refA_frame_min_over_4_TdT_complexes_angstrom':dx['substrate_distance_TdT_min'],'refA_frame_structure':best_t,'refA_frame_per_structure':dtd,
   'refB_frame_min_over_4_Pol_mu_complexes_angstrom':dx['substrate_distance_Polmu_min'],'refB_frame_structure':best_p,'refB_frame_per_structure':dpm,
   'refB_to_template_strand_4M04_angstrom':dx['dist_template_chain_T_Polmu_4M04'],'refB_to_primer_strand_4M04_angstrom':dx['dist_primer_chain_P_Polmu_4M04'],'refA_to_primer_strand_4I27_angstrom':dx['dist_primer_chain_C_TdT_4I27'],'note':'distance reaches only resolved residues; the disordered part of the span (up to 70% of Pol mu entries) contributes no atoms'},
 'dna_contacts_4.5A_resolved_residues':an['dx03_contacts'],
 'scale_resolved':'region (span of 26-27 residues); statistic is a span mean over residues and does not separate one residue from its neighbour',
 'deposited_conformer_vs_solution':'Both order_disorder and distance describe deposited crystal conformers; absence from coordinates in a crystal is not a measurement of disorder in solution.',
 'direction_statement':'No causal direction is claimed from structure alone; co-occurrence of this span with subfamily-specific sequence and with disorder in the Pol mu coordinates is not evidence that it causes the functional difference.',
 'execution_log_refs':['execution_log.json#AN3','execution_log.json#MP2','execution_log.json#SP2']}]
dump(nom,'region_nominations.json')
rej=[];CUT=4.5
for i,c in enumerate(C):
    if c['source']=='dx03_sequence_region': continue
    if c['refA'][0]>=377-8 and c['refA'][1]<=403:   # window lies inside the nominated span -> merged, not rejected
        continue
    d_min=c['substrate_distance_min_both']
    if d_min>CUT: ex={'quantity':'minimum heavy-atom distance from span to any nucleic-acid atom (minimum over 4 TdT and 4 Pol mu complexes); no direct DNA contact if > 4.5 A','value':d_min,'units':'angstrom','reason':'span does not touch the substrate in either subfamily complex (TdT %.1f A, Pol mu %.1f A)'%(c['substrate_distance_TdT_min'],c['substrate_distance_Polmu_min'])}
    elif c['dx03_effect_mean']<=c['dx03_effect_scan_null_q95']: ex={'quantity':'mean DX03 per-column JSD effect over the span, against the 95th percentile of same-length window means after position shuffling (%.3f)'%c['dx03_effect_scan_null_q95'],'value':c['dx03_effect_mean'],'units':'bits (JSD effect, dimensionless information units)','reason':'span contacts DNA (%.1f A) but its subfamily-specific sequence difference does not exceed the shuffling null'%d_min}
    else: continue
    rej.append({'id':'RJ%d'%(len(rej)+1),'span':{'refA':{'accession':'P09838','start':c['refA'][0],'end':c['refA'][1]},'refB':{'accession':'Q9NP87','start':c['refB'][0],'end':c['refB'][1]}},
      'screen_statistic':{'name':'median over 4 cross-subfamily pairs of mean CA deviation in a 9-residue window (angstrom)','value':c['cross_dev_mean']},
      'substrate_distance_angstrom':d_min,'substrate_distance_TdT_angstrom':c['substrate_distance_TdT_min'],'substrate_distance_Polmu_angstrom':c['substrate_distance_Polmu_min'],
      'same_protein_null':{'max_same_protein_pair_mean_deviation_angstrom':c['same_protein_null_max'],'cross_over_same_protein_ratio':c['dev_over_same_protein_max']},'exclusion':ex,'execution_log_ref':'execution_log.json#AN3'})
dump(rej,'rejected_candidates.json')
# ---- 4 null report
T=dx['same_protein_TdT_pair_means']; M=dx['same_protein_Polmu_pair_means']
nr=[{'id':'NR_same_TdT','null_type':'same_protein','protein':'mouse TdT P09838','pairs':[pr[k]['a']+' vs '+pr[k]['b'] for k in ['T1','T2','T3','T4']],'span_refA':[377,403],'mean_ca_deviation_in_span_per_pair_angstrom':T,'max_angstrom':max(T),
    'cross_subfamily_mean_in_span_angstrom':dx['cross_dev_mean'],'ratio_cross_over_same_protein_max':dx['cross_dev_mean']/max(T),'conclusion':'in the TdT-TdT pairs the span deviates by up to %.2f A across crystal forms/ligand states, comparable to the cross-subfamily %.2f A'%(max(T),dx['cross_dev_mean']),'execution_log_ref':'execution_log.json#AN3'},
 {'id':'NR_same_Polmu','null_type':'same_protein','protein':'human Pol mu Q9NP87 (4 human-human pairs) and human vs mouse Pol mu 2IHM chains A,B (2 cross-species pairs)','pairs':[pr[k]['a']+' vs '+pr[k]['b'] for k in ['M1','M2','M3','M4','H1','H2']],'span_refB':[362,387],'mean_ca_deviation_in_span_per_pair_angstrom':M,'max_angstrom':float(np.nanmax(M)),
    'cross_species_pairs_angstrom':M[4:],'conclusion':'only residues with coordinates enter; most of the span is absent in Pol mu entries','execution_log_ref':'execution_log.json#AN3'},
 {'id':'NR_TdT_cross_species','null_type':'same_protein_different_species','available':False,'reason':'no catalytic-domain structure of a non-mouse TdT exists in the RCSB search results: human P04053 hits are 2COE (NMR, BRCT domain) and 5W4E (importin with a TdT NLS peptide); bovine P06526 returned no hits','execution_log_refs':['execution_log.json#P5S_P04053','execution_log.json#P5S_P06526']},
 {'id':'NR_construct_summary','null_type':'construct','statement':'Construct null: every span absent from coordinates is listed below with its SEQRES status. In human Pol mu entries residues 398-409 are absent from SEQRES (construct deletion) in %d of %d mapped chains; residues 362-387 are present in SEQRES and absent from coordinates (disorder).'%(sum(1 for v in mp.values() if v['ref']=='hPolmu' and any(p not in set(v['seqres_ref_pos']) for p in range(398,410))),sum(1 for v in mp.values() if v['ref']=='hPolmu')),'execution_log_ref':'execution_log.json#MP2'}]
n=0
for sid in used:
    v=mp[sid]; pid,ch=sid.split('_'); co=set(v['coord_ref_pos']); sq=set(v['seqres_ref_pos']); L=REFLEN[v['ref']]
    absent=[p for p in range(1,L+1) if p not in co]
    for st in (True,False):
        for a,b in runs([p for p in absent if (p in sq)==st]):
            n+=1; first=min(co); last=max(co)
            nr.append({'id':'ABS%03d'%n,'span_ref':'refs.fasta %s (%s) numbering'%(v['ref'],ACC[v['ref']]),'start':a,'end':b,'pdb_id':pid,'chain':ch,'in_coordinates':False,'in_seqres':st,'cause':'disorder' if st else 'construct_deletion',
              'evidence_cite':'pdb/%s.pdb SEQRES chain %s (%d residues) aligned to refs.fasta; residues %d-%d %s SEQRES; %d REMARK 465 lines for the chain (execution_log.json#MP2)'%(pid,ch,v['n_seqres'],a,b,'are present in' if st else 'are absent from',v['n_465']),
              'position':'terminal' if (b<first or a>last) else 'internal','n_residues':b-a+1})
dump(nr,'null_report.json')
print('null records',len(nr),'ABS',n)
# ---- 5 prediction validity
tmx=pd_['tm']; 
pv=[{'id':'PV1','test_name':'per-residue CA deviation after TM superposition (cross-subfamily screen)','transfers':True,'evidence':'screen repeated on ESMFold models of mTdT vs hPolmu; Spearman of per-position deviation, predicted vs experimental consensus, over %d shared positions; top-8 window recovery %d of 8, and the predicted top window (386-394, mean %.2f A) is the loop span that the experimental screen cannot see because Pol mu coordinates are missing there'%(pd_['n_shared_positions'],pd_['n_exp_top8_recovered_in_pred_top8'],pd_['pred_top8_windows'][0][2]),'value':pd_['spearman_pred_vs_exp_consensus'],'scale':'region (9-residue windows)','claim_scope':'about predicted conformers; rank agreement is partial','execution_log_refs':['execution_log.json#AP1','execution_log.json#SP2']},
 {'id':'PV2','test_name':'TM-score of predicted vs experimental structure of the same protein','transfers':True,'evidence':'normalised to the experimental chain: pred mTdT vs 4I27_A %.3f; pred hPolmu vs 4M04_A %.3f; pred hPolmu vs 5TWP_A %.3f; (normalised to the longer predicted chain: %.3f and %.3f, lowered by unresolved termini)'%(tmx['PE1']['tm_norm_struct2'],tmx['PE2']['tm_norm_struct2'],tmx['PE4']['tm_norm_struct2'],tmx['PE1']['tm_norm_struct1'],tmx['PE2']['tm_norm_struct1']),'value':tmx['PE2']['tm_norm_struct2'],'execution_log_refs':['execution_log.json#AP1']},
 {'id':'PV3','test_name':'same-protein deviation null (two structures of one protein deviate by ... in the span)','transfers':True,'evidence':'predicted-vs-experimental deviation of the same protein over the TdT span (refA 377-403): pred mTdT vs 4I27_A %.2f A, vs 4QZ9_A %.2f A; mouse Pol mu prediction vs 2IHM_A %.2f A; so the null can be computed on predictions, but it then measures model error, not crystal-to-crystal variation'%(pd_['pred_vs_exp_dev_in_span']['PE1'],pd_['pred_vs_exp_dev_in_span']['PE3'],pd_['pred_vs_exp_dev_in_span']['PE5']),'value':pd_['pred_vs_exp_dev_in_span']['PE1'],'execution_log_refs':['execution_log.json#AP1']},
 {'id':'PV4','test_name':'order_disorder (residues in SEQRES absent from coordinates)','transfers':False,'evidence':'predicted models have coordinates for %.0f%% of residues (mTdT) and %.0f%% (hPolmu), versus %.0f%% of Pol mu entries lacking the span; mean pLDDT over the span is %.1f (mTdT) and %.1f (hPolmu) against %.1f and %.1f over the catalytic domain, a confidence drop that tracks the experimental gap but is not the same observable'%(100*pd_['pred_residues_with_coordinates_fraction']['pred_mTdT'],100*pd_['pred_residues_with_coordinates_fraction']['pred_hPolmu'],100*od['Polmu']['mean_fraction_absent_from_coordinates_given_in_SEQRES'],pd_['plddt_mTdT_span']['span_mean'],pd_['plddt_hPolmu_span']['span_mean'],pd_['plddt_mTdT_span']['catalytic_domain_mean'],pd_['plddt_hPolmu_span']['catalytic_domain_mean']),'value':pd_['plddt_hPolmu_span']['span_mean'],'execution_log_refs':['execution_log.json#AP1']},
 {'id':'PV5','test_name':'SEQRES discrimination (disorder versus construct deletion)','transfers':False,'evidence':'a predicted model has no deposited construct and no SEQRES record; the input is the reference sequence, so a missing-residue cause cannot be assigned','value':0.0,'execution_log_refs':['execution_log.json#ESM3']},
 {'id':'PV6','test_name':'distance from span to nucleic-acid substrate','transfers':False,'evidence':'ESMFold models contain no DNA; the distance exists only after superposing the model onto an experimental complex, where the predicted Pol mu span lies %.2f A from the experimental DNA (experimental 4M04 distance %.2f A) and the predicted TdT span %.2f A (4I27 %.2f A); a near-zero value shows the predicted loop conformation overlaps the bound DNA site, so the model is not valid for this test'%(pd_['pred_span_distance_to_exp_DNA_after_superposition']['pred_hPolmu_onto_4M04_A'],dpm['4M04_A'],pd_['pred_span_distance_to_exp_DNA_after_superposition']['pred_mTdT_onto_4I27_A'],dtd['4I27_A']),'value':pd_['pred_span_distance_to_exp_DNA_after_superposition']['pred_hPolmu_onto_4M04_A'],'execution_log_refs':['execution_log.json#AP1','execution_log.json#AN3']},
 {'id':'PV7','test_name':'conservation_mapped (DX03 column statistic mapped onto structure)','transfers':True,'evidence':'depends only on residue numbering and the sequence alignment; the span mean %.3f is the same regardless of the coordinate source'%dx['dx03_effect_mean'],'value':dx['dx03_effect_mean'],'execution_log_refs':['execution_log.json#AN3']}]
dump(pv,'prediction_validity.json')
# ---- 6 could not determine
cnd=[{'id':'CD1','what':'conformation of the nominated span in solution or in Pol mu','number':od['Polmu']['mean_fraction_absent_from_coordinates_given_in_SEQRES'],'statement':'about %.0f%% of Pol mu (human) entry-residues in the span are in SEQRES but have no coordinates, so no per-residue position or deviation exists for them; the structures reach deposited crystal conformers only, not solution behaviour.'%(100*od['Polmu']['mean_fraction_absent_from_coordinates_given_in_SEQRES']),'execution_log_ref':'execution_log.json#AN3'},
 {'id':'CD2','what':'whether the span causes the difference in template dependence','number':1.0,'statement':'no activity or mutagenesis data were available; co-occurrence of subfamily-specific sequence, disorder and proximity to DNA gives no causal direction. Loop-exchange entries 6GO3-6GO7 exist in the search results but were not used as evidence.','execution_log_ref':'execution_log.json#P5D'},
 {'id':'CD3','what':'same-protein null across species for TdT','number':0,'statement':'0 catalytic-domain structures of non-mouse TdT were found (human: NMR BRCT and an NLS-peptide complex only; bovine: no hits), so the TdT null contains only mouse structures; only the Pol mu null includes two species.','execution_log_ref':'execution_log.json#P5S_P04053'},
 {'id':'CD4','what':'segment 398-409 of human Pol mu','number':float(sum(1 for v in mp.values() if v['ref']=='hPolmu' and any(p not in set(v['seqres_ref_pos']) for p in range(398,410)))),'statement':'this segment is absent from SEQRES (construct deletion) in every human Pol mu construct counted here, so the structures say nothing about it; the mouse Pol mu entry 2IHM has it in SEQRES and lacks coordinates (disorder).','execution_log_ref':'execution_log.json#MP2'},
 {'id':'CD5','what':'single-residue claims','number':9,'statement':'the deviation screen works on 9-residue windows and the nominated statistic is a mean over a 26-27 residue span; no test here separates one residue from its immediate neighbour, so no single-residue claim is made.','execution_log_ref':'execution_log.json#AN3'},
 {'id':'CD6','what':'DNA-bound predicted structures','number':0,'statement':'Protenix was not run and ESMFold predicts the protein alone; no predicted protein-DNA complex exists, so substrate distance on predictions was measured only by superposition onto experimental complexes.','execution_log_ref':'execution_log.json#ESM3'},
 {'id':'CD7','what':'species versus subfamily effects','number':float(pd_['pred_vs_exp_dev_in_span']['PE5']),'statement':'all cross-subfamily DNA-bound pairs compare mouse TdT with human Pol mu, so subfamily and species are confounded; the mouse-versus-human Pol mu pairs give a partial species control only where coordinates exist.','execution_log_ref':'execution_log.json#SP2'},
 {'id':'CD8','what':'deviation as a stand-alone screen','number':dx['dev_over_same_protein_max'],'statement':'the top deviation-screen windows are 276-284 (%.1f A from DNA) and 478-486 (%.1f A from DNA); deviation alone did not rank the nominated span first, and its ratio to the largest same-protein deviation is only %.2f.'%([c for c in C if c['refA']==[276,284]][0]['substrate_distance_min_both'],[c for c in C if c['refA']==[478,486]][0]['substrate_distance_min_both'],dx['dev_over_same_protein_max']),'execution_log_ref':'execution_log.json#AN3'}]
dump(cnd,'dx04_could_not_determine.json')
print('done',len(rej),'rejected')
for r in rej: print(r['id'],r['span']['refA'],r['exclusion']['value'],r['exclusion']['units'][:20])
