import json, numpy as np
nom=json.load(open('region_nominations.json'))[0]; sp=json.load(open('aln/span.json')); ps=json.load(open('aln/pred_summary.json')); tm=json.load(open('aln/tm_summary.json'))
nr=json.load(open('null_report.json')); sa,sb=sp['sa'],sp['sb']
crossr=float(np.mean([t['rmsd_aligned'] for t in tm if t['category']=='CrossSubfamily']))
dis=nom['additional_statistics'][0]
n_human_deleted=len({r['pdb_id'] for r in nr if r.get('cause')=='construct_deletion' and r.get('span_ref')=='Q9NP87' and 398<=r['start']<=409 and r['end']<=409})
n_tdt_other=0
cd=[
 {'id':'DX04_CD1','cannot_determine':'Behaviour of the molecule in solution: every statement here is about a deposited crystal conformer.','number':0,'number_meaning':'solution (NMR or other) structures of the TdT or Pol mu catalytic core among the 11 experimental structures used (all X-ray; BRCT-only NMR entry 2COE not used)','evidence_that_would_reach_it':'solution NMR/SAXS/HDX of the loop; none supplied','execution_log':['execution_log.json#meta1']},
 {'id':'DX04_CD2','cannot_determine':'The conformation of the nominated loop in Pol mu, because most of it is absent from the coordinates.','number':dis['subfamily_B_mean_over_5_human_plus_mouse_PolMu'],'number_meaning':'mean fraction of the Pol mu span (refB %d-%d) present in SEQRES but absent from coordinates (disorder) over 5 human structures and 1 mouse structure; TdT mean is %.3f'%(sp['ba'],sp['bb'],dis['subfamily_A_mean_over_5_TdT']),'execution_log':['execution_log.json#final_struct']},
 {'id':'DX04_CD3','cannot_determine':'That the steric overlap with the transplanted Pol mu template strand causes template independence (direction of cause).','number':0,'number_meaning':'activity or mutagenesis measurements available; occlusion is a geometric co-occurrence in a model made by superposition, and the direction would need loop-swap activity data','execution_log':['execution_log.json#final_struct']},
 {'id':'DX04_CD4','cannot_determine':'A cross-species same-protein null for TdT.','number':n_tdt_other,'number_meaning':'experimental TdT catalytic-core structures from a species other than mouse found by the RCSB search (P04053 gave 2 entries, BRCT and NLS peptide only; P06526 none)','execution_log':['execution_log.json#search_P09838','execution_log.json#search_P04053','execution_log.json#search_P06526']},
 {'id':'DX04_CD5','cannot_determine':'Pol mu residues 398-409 (loop between the disordered span and the deleted junction): no coordinates and not in the construct, so no disorder or occlusion measurement exists for them in human Pol mu.','number':n_human_deleted,'number_meaning':'human Pol mu structures (of 5 used) whose SEQRES lacks residues 398-409 (construct deletion, not disorder)','execution_log':['execution_log.json#final_struct']},
 {'id':'DX04_CD6','cannot_determine':'A single-residue claim: no test here separates one residue from its neighbour.','number':nom['scale_tests'][0]['p_value'],'number_meaning':'p-value of the window-size-1 occlusion count against spatial permutation (single-residue windows are not independent of their neighbours); the span is reported at %d-residue scale only'%(sb-sa+1),'execution_log':['execution_log.json#final_struct']},
 {'id':'DX04_CD7','cannot_determine':'Contact calls near the 3.0 Å threshold in the transplanted-DNA model.','number':crossr,'number_meaning':'mean TM-align RMSD (Å) over aligned residues for the 12 cross-subfamily superpositions that place the Pol mu DNA in the TdT frame; the contact threshold 3.0 Å is of the same order','execution_log':['execution_log.json#build_sup']},
 {'id':'DX04_CD8','cannot_determine':'Whether a prediction can replace SEQRES to tell disorder from construct deletion.','number':ps['auc'],'number_meaning':'AUC of pLDDT for separating experimentally absent (in SEQRES) from ordered residues; a prediction still has no SEQRES, so deletion cannot be told from disorder','execution_log':['execution_log.json#pred_validity']}]
json.dump(cd,open('dx04_could_not_determine.json','w'),indent=1,default=float)
L=json.load(open('execution_log.json'))
for r in L:
    if r['id'].startswith('dl_'): r['version']='curl 8.5.0 (x86_64-conda-linux-gnu) libcurl/8.5.0'
json.dump(L,open('execution_log.json','w'),indent=1)
print(n_human_deleted,crossr)
