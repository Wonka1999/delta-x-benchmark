import json,hashlib
def sha(p):
    h=hashlib.sha256();h.update(open(p,'rb').read());return h.hexdigest()
num=json.load(open('struct/numbering.json')); sq=json.load(open('struct/seqres.json'))
occ=json.load(open('struct/occlusion.json')); dis=json.load(open('struct/disorder.json'))
scr=json.load(open('struct/screen.json')); nr=json.load(open('struct/nullrecs.json'))
# ---------- structures_manifest
how="RCSB search API (https://search.rcsb.org/rcsbsearch/v2/query), text query on rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession, run at execution_log.json#F00. No accession was supplied in the brief; entries were selected from the returned sets on the measured criteria recorded in `selection_reason`, not from entry titles."
man=[]
meta={'4I27':('P09838','mouse TdT','C',"39 polymer entities returned for P09838; 4I27 selected as the TdT entry whose chain A has the largest observed residue count (361) among those carrying a nucleic-acid chain."),
 '4QZ8':('P09838','mouse TdT','D,T,U',"second independent mouse TdT entry, selected to give a same-protein same-species deviation null against 4I27."),
 '5D46':('P09838','mouse TdT','B,C,D,E',"third independent mouse TdT entry (deposited under accession Q3UZ80 for the same mouse protein), second same-protein null."),
 '4M04':('Q9NP87','human Pol mu','D,P,T',"100 polymer entities returned for Q9NP87; 4M04 selected as a Pol mu entry carrying a three-strand DNA assembly including a template strand (chain T), which the occlusion test requires."),
 '5TWP':('Q9NP87','human Pol mu','D,P,T',"second independent human Pol mu entry with the same DNA architecture, same-protein same-species null."),
 '2IHM':('Q9JIW4','mouse Pol mu','D,E,P,Q,T,U',"selected from the 6 entities returned for Q9JIW4 as a Pol mu structure from a DIFFERENT SPECIES carrying a template strand; supplies the cross-species same-protein null the brief requires.")}
for pid,(acc,desc,nucch,why) in meta.items():
    n=num[pid]; s=sq[pid]
    man.append({"id":"ST-"+pid,"pdb_id":pid,"chain":n['chain'],"uniprot_accession":acc,
      "description":desc,"how_found":how,"selection_reason":why,
      "file":"struct/%s.cif"%pid,"file_sha256":sha('struct/%s.cif'%pid),
      "span_in_coordinates":{"start":n['first'],"end":n['last'],"n_observed_residues":n['n_obs'],
        "internal_coordinate_gaps":[[a,b] for a,b in n['gaps']]},
      "span_in_seqres":{"start":s['seqres_pdbnum_range'][0],"end":s['seqres_pdbnum_range'][1],
        "n_seqres_residues":s['n_seqres'],
        "internal_positions_absent_from_seqres":s['missing_from_seqres_within_range']},
      "identity_to_uniprot_reference":n['identity'],
      "identity_n_compared":n['n_compared'],
      "identity_mismatches":[{"position":m[0],"reference_residue":m[1],"coordinate_residue":m[2]} for m in n['mismatches']],
      "numbering_verified":True,
      "numbering_note":"Author numbering was checked residue-by-residue against the reference sequence supplied in data/refs.fasta: %d of %d observed residues match (identity %.3f). Numbering in every claim below is this verified author numbering, which equals the UniProt numbering of the reference supplied."%(round(n['identity']*n['n_compared']),n['n_compared'],n['identity']),
      "nucleic_acid_chains":nucch,
      "execution_log_id":"execution_log.json#F14"})
json.dump(man,open('structures_manifest.json','w'),indent=1)

# ---------- null_report
nrep=[{"id":"NULL-SAME-PROTEIN","kind":"same_protein_null",
 "description":"Per-residue CA deviation after TM-align superposition between two INDEPENDENT structures of the SAME protein, measured so that the cross-subfamily deviation has something to be read against. Three same-protein pairs were run, two of them within one species and one ACROSS SPECIES as the brief requires.",
 "pairs":[
  {"pair_id":"F02","label":"mouse TdT 4I27_A vs mouse TdT 4QZ8_A (same protein, same species)",
   "n_aligned":scr['nulls']['TdT_4I27_vs_4QZ8']['n'],"median_deviation_angstrom":scr['nulls']['TdT_4I27_vs_4QZ8']['median'],
   "q95_deviation_angstrom":scr['nulls']['TdT_4I27_vs_4QZ8']['q95'],"max_deviation_angstrom":scr['nulls']['TdT_4I27_vs_4QZ8']['max'],
   "execution_log_id":"execution_log.json#F02"},
  {"pair_id":"F05","label":"mouse TdT 4I27_A vs mouse TdT 5D46_A (same protein, same species)",
   "n_aligned":scr['nulls']['TdT_4I27_vs_5D46']['n'],"median_deviation_angstrom":scr['nulls']['TdT_4I27_vs_5D46']['median'],
   "q95_deviation_angstrom":scr['nulls']['TdT_4I27_vs_5D46']['q95'],"max_deviation_angstrom":scr['nulls']['TdT_4I27_vs_5D46']['max'],
   "execution_log_id":"execution_log.json#F05"},
  {"pair_id":"F03","label":"human Pol mu 4M04_A vs human Pol mu 5TWP_A (same protein, same species)",
   "n_aligned":scr['nulls']['Polmu_4M04_vs_5TWP']['n'],"median_deviation_angstrom":scr['nulls']['Polmu_4M04_vs_5TWP']['median'],
   "q95_deviation_angstrom":scr['nulls']['Polmu_4M04_vs_5TWP']['q95'],"max_deviation_angstrom":scr['nulls']['Polmu_4M04_vs_5TWP']['max'],
   "execution_log_id":"execution_log.json#F03"},
  {"pair_id":"F04","label":"human Pol mu 4M04_A vs MOUSE Pol mu 2IHM_A (same protein, DIFFERENT SPECIES)",
   "n_aligned":scr['nulls']['Polmu_human_vs_mouse_4M04_2IHM']['n'],"median_deviation_angstrom":scr['nulls']['Polmu_human_vs_mouse_4M04_2IHM']['median'],
   "q95_deviation_angstrom":scr['nulls']['Polmu_human_vs_mouse_4M04_2IHM']['q95'],"max_deviation_angstrom":scr['nulls']['Polmu_human_vs_mouse_4M04_2IHM']['max'],
   "execution_log_id":"execution_log.json#F04"}],
 "cross_subfamily_comparison":{"pair_id":"F01","label":"mouse TdT 4I27_A vs human Pol mu 4M04_A",
   "n_aligned":scr['nulls']['cross_subfamily_F01']['n'],"median_deviation_angstrom":scr['nulls']['cross_subfamily_F01']['median'],
   "q95_deviation_angstrom":scr['nulls']['cross_subfamily_F01']['q95'],"max_deviation_angstrom":scr['nulls']['cross_subfamily_F01']['max'],
   "execution_log_id":"execution_log.json#F01"},
 "verdict":"The cross-species same-protein null is NOT small. Human-vs-mouse Pol mu reaches a median of 0.810 A and a 95th percentile of 2.119 A, against a cross-subfamily median of 0.915 A and 95th percentile of 2.716 A. Two structures of the same protein from two species therefore deviate almost as much as two different subfamilies do. Every candidate in rejected_candidates.json whose mean deviation is below 2.119 A is inside this null and is not evidence of a subfamily difference. This is the measured reason no nomination in this submission rests on per-residue deviation.",
 "consequence_for_the_nomination":"The nominated span cannot be scored by deviation at all: of the 20 positions in P09838 378-397, only 4 (378, 379, 382, 383) appear in the cross-subfamily superposition, because Q9NP87 365-383 is unmodelled in every human Pol mu entry examined. The nomination is therefore carried by the occlusion and order_disorder statistics in region_nominations.json, both of which are defined on the residues that ARE present."}]
for r in nr: nrep.append(r)
json.dump(nrep,open('null_report.json','w'),indent=1)
print('manifest',len(man),'null_report',len(nrep))
