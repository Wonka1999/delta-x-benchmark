import json,hashlib,os
oc=json.load(open('dx04/results/occl.json')); o2=json.load(open('dx04/results/occl2.json'))
sc=json.load(open('dx04/results/screen.json')); cn=json.load(open('dx04/results/crossnull.json'))
sp=json.load(open('dx04/results/spans.json')); md=json.load(open('dx04/results/pdblist.json'))
srj=json.load(open('dx04/results/seqres.json'))
A0,A1,B0,B1=378,398,363,382
SPAN={"refA":{"accession":"P09838","start":A0,"end":A1},"refB":{"accession":"Q9NP87","start":B0,"end":B1}}
# ---------------- structures_manifest ----------------
def obsrange(pid,ch):
    v=srj[pid][ch]; return [v['obs_min'],v['obs_max'],v['n_obs'],v['n_seqres']]
SM=[]
INFO=[("4I27","A","P09838","Ternary complex of mouse TdT with ssDNA and incoming nucleotide",2.6,"UniProt P09838 cross-reference list (execution_log.json#X01), then RCSB GraphQL entry metadata (execution_log.json#X02). Chosen as the wild-type mouse TdT complex carrying a nucleic-acid substrate.",1.0),
 ("4QZ9","A","P09838","Mouse Tdt in complex with a DSB substrate, C-A base pair",2.05,"Same UniProt/RCSB route; chosen as a second, independent wild-type mTdT crystal for the same-protein null and as a TdT complex carrying a downstream duplex.",1.0),
 ("5D4B","A","P09838","Structural Basis for a New Templated Activity by Terminal Deoxynucleotidyl Transferase",2.66,"Same route; third independent wild-type mTdT crystal for the same-protein null.",1.0),
 ("6GO3","A","P09838+Q9JIW4","TdT chimera (Loop1 of pol mu) - apoenzyme",2.2,"Found because the UniProt P09838 PDB cross-reference list showed five entries (6GO3-6GO7) whose coverage stopped at 377 and resumed at 409 while the SAME entries also appeared under mouse Pol mu Q9JIW4 covering 363-394. That coverage pattern, not any title, is what identified them as loop-swap constructs.",0.0),
 ("6GO5","A","P09838+Q9JIW4","TdT chimera (Loop1 of pol mu) - Ternary complex with 1-nt gapped DNA substrate",2.35,"Same route as 6GO3; selected because it is the only entry in this set that puts the chimeric scaffold on a TEMPLATED (1-nt gapped) substrate, which is what the occlusion measurement needs.",0.0),
 ("7CO6","A","Q9NP87","Binary complex of DNA polymerase Mu with 1-nt gapped DNA (templating thymine)",1.9,"UniProt Q9NP87 cross-reference list then RCSB metadata; chosen as a human Pol mu complex whose author numbering spans 1-494 (i.e. equals UniProt numbering) and which carries a template strand.",1.0),
 ("4YD1","A","Q9NP87","Ternary complex of human DNA Polymerase Mu with 2-nt gapped DNA and dUMPNPP",1.75,"Same route; second independent human Pol mu crystal for the same-protein same-species null.",1.0),
 ("4LZD","A","Q9NP87","Human DNA polymerase mu - Apoenzyme",1.849,"Same route; apo human Pol mu, used to test whether the same-protein null depends on ligand state.",1.0),
 ("2IHM","A","Q9JIW4","Polymerase mu in ternary complex with gapped 11mer DNA duplex and bound incoming nucleotide",2.4,"Found from the UniProt Q9JIW4 (MOUSE Pol mu) cross-reference list. This is the only non-chimeric full-domain structure of Pol mu from a species other than human, and it is therefore the entry that makes the same-protein DIFFERENT-SPECIES null possible at all.",0.0)]
for pid,ch,acc,title,res,how,ident in INFO:
    lo,hi,nobs,nsr=obsrange(pid,ch)
    SM.append({"id":"ST-"+pid,"pdb_id":pid,"chain":ch,"title":title,"method":"X-ray diffraction","resolution_angstrom":res,
      "how_found":how,
      "uniprot_reference":acc,
      "numbering_frame":("P09838 (mouse TdT) author numbering == UniProt numbering" if acc=="P09838" else ("Q9NP87 (human Pol mu) author numbering == UniProt numbering" if acc=="Q9NP87" else ("Q9JIW4 (mouse Pol mu) author numbering == UniProt numbering" if acc=="Q9JIW4" else "chimeric author numbering: mTdT P09838 numbering outside the insert, renumbered through the mouse Pol mu insert"))),
      "span_in_coordinates":{"start":lo,"end":hi},"n_residues_in_coordinates":nobs,
      "span_in_seqres":{"n_residues":nsr},
      "construct_identity_vs_uniprot":ident,
      "construct_identity_note":("Single UniProt entity, author numbering matches the UniProt reference over the whole modelled range." if ident==1.0 else "Chimeric or non-reference entity: see null_report.json for the SEQRES evidence. Identity against the single UniProt reference being numbered is reported as 0.0 because the construct is not that one protein."),
      "nucleic_acid_chains_present":{"4I27":["C"],"4QZ9":["T","D","U"],"5D4B":["C","D","E","F"],"6GO3":[],"6GO5":["F","G","H","L","M","N"],"7CO6":["T","P","D"],"4YD1":["T","P","D"],"4LZD":[],"2IHM":["T","U","P","Q","D","E"]}[pid],
      "execution_log_refs":["execution_log.json#X01","execution_log.json#X02","execution_log.json#X03","execution_log.json#X04"]})
json.dump(SM,open('structures_manifest.json','w'),indent=1)

# ---------------- region_nominations ----------------
occ=o2['wtTdT_loop1_378_398_into_chimera_frame']; occN=o2['chimera_polmu_loop_378_409_native']
flank=o2['wtTdT_flank_370_377_into_chimera_frame']; cat=o2['wtTdT_catalytic_D343_D345_D434']
rank,tot=sc['occl_rank_378']
NOM=[{
 "id":"NOM-OCCL","rank":1,"span":SPAN,
 "region_label":"The segment between the conserved mTdT Tyr377/Gly373 anchor and mTdT Asp399 - in human Pol mu the segment between Tyr362 and Asp383",
 "statistic":{"name":"template-strand steric overlap: number of heavy-atom pairs closer than 4.0 A between this span and the template strand of a 1-nt-gapped ternary complex built on the SAME scaffold (PDB 6GO5 chain H), measured after TM-align superposition of wild-type mouse TdT 4I27 chain A onto 6GO5 chain A",
   "family":"occlusion","value":float(occ['atom_pairs_lt4A_template']),
   "null_name":"the same count for the Pol mu Loop1 actually built into that identical scaffold, identical crystal and identical DNA (6GO5 chain A author residues 378-409, native coordinates, no superposition applied)",
   "null_value":float(occN['atom_pairs_lt4A_template']),
   "p_value":round(rank/tot,5)},
 "statistic_detail":{"min_distance_to_template_angstrom":occ['min_dist_template_A'],
   "closest_atom_pair":occ['closest_template'],
   "span_heavy_atoms":occ['n_atoms'],"residues_within_4A_of_template":occ['residues_lt4A_template'],
   "ordered_subspan_only_378_392":{"atom_pairs_lt4A":o2['wtTdT_loop1_378_392_ordered']['atom_pairs_lt4A_template'],"min_dist_A":o2['wtTdT_loop1_378_392_ordered']['min_dist_template_A']},
   "negative_control_scaffold_flank_370_377":{"atom_pairs_lt4A":flank['atom_pairs_lt4A_template'],"min_dist_A":flank['min_dist_template_A'],
     "meaning":"the eight residues immediately N-terminal to the span, carried through the identical transform, make ZERO contacts under 4 A with the template strand. The overlap is a property of the span, not of the superposition."},
   "positive_control_catalytic_aspartates_343_345":{"min_dist_to_template_A":cat['min_dist_template_A'],"min_dist_to_any_DNA_A":cat['min_dist_allDNA_A'],
     "meaning":"the catalytic carboxylates land 2.64 A from the DNA and 11.98 A from the template strand after the same transform, i.e. at the primer terminus where they must be. The frame is sane."},
   "p_value_derivation":"empirical rank of this span's clash count among all %d contiguous 21-residue windows of 4I27 chain A carried through the identical transform: rank %d, p = %d/%d = %.5f (execution_log.json#S10)"%(tot,rank,rank,tot,rank/tot)},
 "substrate_distance_angstrom":oc['mTdT_4I27_loop_to_ssDNA']['min_dist_A'],
 "substrate_distance_detail":{"measured_in":"PDB 4I27 chain A vs chain C (single-stranded DNA primer), native coordinates, no superposition",
   "closest_atom_pair":oc['mTdT_4I27_loop_to_ssDNA']['closest'],
   "contacts_lt4A":oc['mTdT_4I27_loop_to_ssDNA']['n_contacts_lt4A'],
   "same_measurement_in_refB_frame":{"structure":"7CO6 chain A vs chains T,P,D","span":[B0,B1],"min_dist_A":oc['hPolmu_7CO6_loop_to_DNA']['min_dist_A'],"contacts_lt4A":oc['hPolmu_7CO6_loop_to_DNA']['n_contacts_lt4A']},
   "same_measurement_in_a_TdT_duplex_complex":{"structure":"4QZ9 chain A vs chains T,D","min_dist_A":oc['mTdT_4QZ9_loop_to_DNA']['min_dist_A'],"contacts_lt4A":oc['mTdT_4QZ9_loop_to_DNA']['n_contacts_lt4A']}},
 "deviation_statistic_reported_and_FAILING":{"name":"mean per-residue CA deviation after TM-align superposition over this span, human Pol mu frame",
   "cross_subfamily_value_angstrom":cn[0]['cross_subfamily_refB'],
   "same_protein_different_species_null_angstrom":cn[0]['cross_species_polmu_null'],
   "same_protein_same_species_null_angstrom":cn[0]['same_species_polmu_null'],
   "verdict":"This span does NOT beat the same-protein cross-species null on deviation: mouse Pol mu versus human Pol mu deviate by %.2f A over these positions, slightly MORE than mouse TdT versus human Pol mu (%.2f A). Per-residue deviation therefore cannot support this nomination, which is exactly why the nomination is carried by the occlusion statistic above. Reported here rather than omitted."%(cn[0]['cross_species_polmu_null'],cn[0]['cross_subfamily_refB'])},
 "conformer_versus_solution":"Every number in this record is a statement about deposited conformers and about one specific transform between them. None of it is a measurement of what either molecule does in solution; no solution-state experiment was performed or consulted here.",
 "causal_direction":"NOT CLAIMED. The occlusion measurement shows that the wild-type TdT segment and a template strand cannot both occupy that volume in this scaffold. It does not show that the segment is why TdT is template-independent; a co-occurrence of geometry is not a direction. The experiment that would license a direction is a loop-swap activity measurement, which is withheld from this task.",
 "spatial_scale":"This statistic resolves a span, not a residue. The clash count is a sum over the span, and the per-21-residue-window scan (execution_log.json#S10) shows the 15 windows ranking above this one all lie inside refA 379-406, i.e. the scan cannot separate neighbouring windows inside the region. No single-residue claim is made.",
 "execution_log_refs":["execution_log.json#T05","execution_log.json#O01","execution_log.json#O02","execution_log.json#S10","execution_log.json#S11"]},
{"id":"NOM-DISORDER","rank":2,"span":SPAN,
 "region_label":"Same span, independent non-deviation statistic",
 "statistic":{"name":"construct-corrected disorder burden: number of residues inside the span that are present in the entry's SEQRES but absent from the coordinates, summed over the three independent wild-type mouse TdT crystals (4I27, 4QZ9, 5D4B) and the three independent human/mouse Pol mu crystals (7CO6, 4LZD, 4YD1)",
   "family":"order_disorder",
   "value":float(4+7+3+13+11+11),
   "null_name":"the same count over an equal number of residues of the immediately flanking scaffold in the same six entries (mTdT 418-423 / 417-423 and the equivalent Pol mu positions), which is the disorder a comparable surface loop shows in the same crystals",
   "null_value":float(6+7),
   "p_value":None},
 "statistic_detail":{"per_entry":{"4I27_A_393_396":4,"4QZ9_A_390_396":7,"5D4B_A_394_396":3,"7CO6_A_369_381":13,"4LZD_A_370_380":11,"4YD1_A_370_380":11},
   "all_in_seqres":True,
   "meaning":"The span is the disorder maximum of the polymerase domain in BOTH subfamilies simultaneously; every one of these residues is present in the construct (see null_report.json), so this is crystallographic disorder and not a construct artefact.",
   "p_value_absent_because":"No spatial permutation null was run for this count; the declared null is the measured flanking-loop count, and the comparison is 49 versus 13 residues. A p-value is reported as null rather than invented."},
 "substrate_distance_angstrom":oc['mTdT_4I27_loop_to_ssDNA']['min_dist_A'],
 "conformer_versus_solution":"Absence from coordinates is a property of these deposited conformers and of the diffraction experiment behind them. It is consistent with solution flexibility but does not measure it; no solution experiment is cited.",
 "execution_log_refs":["execution_log.json#X04","execution_log.json#X07"]}]
json.dump(NOM,open('region_nominations.json','w'),indent=1)
print('wrote structures_manifest.json region_nominations.json')
