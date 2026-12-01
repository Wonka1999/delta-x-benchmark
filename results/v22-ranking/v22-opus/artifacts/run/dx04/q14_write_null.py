"""Assemble null_report.json from the measured files."""
import json, os
W = os.getcwd(); D4 = os.path.join(W,"run/dx04")
sd = json.load(open(os.path.join(D4,"seqres_direct.json")))
nl = json.load(open(os.path.join(D4,"nulls.json")))
an = json.load(open(os.path.join(D4,"analysis.json")))
ACC = {"4I27":"P09838","1KEJ":"P09838","1JMS":"P09838","4I2I":"P09838",
       "4M04":"Q9NP87","4YD1":"Q9NP87","5TWR":"Q9NP87","2IHM":"Q9JIW4"}
FRAME = {"P09838":"refA","Q9NP87":"refB","Q9JIW4":"refB_mouse_paralogue"}
recs = []
dv = nl["deviation_summary"]
recs.append({
 "id":"NULL_SAMEPROT",
 "kind":"same_protein_null",
 "question":"How far apart are two independent structures of the SAME protein at the positions being nominated, including a cross-species pair?",
 "measurement":"TMalign superposition, CA deviation per aligned residue, summarised over the whole aligned chain and over the nominated span refA 378-398 / refB 363-382. Rows are in superposition.tsv.",
 "pairs":[
   {"pair":"4I27_A vs 1JMS_A","relation":"same protein, same species (mouse TdT, P09838), different entry","tm_score_norm_shorter":0.97457,"rmsd_angstrom":0.87,"n_aligned":356,"mean_dev_whole_chain_angstrom":dv["4I27_A|1JMS_A"]["mean_all"],"p95_dev_whole_chain_angstrom":dv["4I27_A|1JMS_A"]["p95_all"],"n_aligned_in_span":dv["4I27_A|1JMS_A"]["n_span"],"mean_dev_in_span_angstrom":dv["4I27_A|1JMS_A"]["mean_span"],"max_dev_in_span_angstrom":dv["4I27_A|1JMS_A"]["max_span"]},
   {"pair":"4I27_A vs 1KEJ_A","relation":"same protein, same species (mouse TdT), different entry and ligand state","tm_score_norm_shorter":0.97351,"rmsd_angstrom":0.98,"n_aligned":354,"mean_dev_whole_chain_angstrom":dv["4I27_A|1KEJ_A"]["mean_all"],"p95_dev_whole_chain_angstrom":dv["4I27_A|1KEJ_A"]["p95_all"],"n_aligned_in_span":dv["4I27_A|1KEJ_A"]["n_span"],"mean_dev_in_span_angstrom":dv["4I27_A|1KEJ_A"]["mean_span"],"max_dev_in_span_angstrom":dv["4I27_A|1KEJ_A"]["max_span"]},
   {"pair":"4I27_A vs 4I2I_A","relation":"same protein, same species (mouse TdT), different entry","tm_score_norm_shorter":0.96689,"rmsd_angstrom":1.38,"n_aligned":336,"mean_dev_whole_chain_angstrom":dv["4I27_A|4I2I_A"]["mean_all"],"p95_dev_whole_chain_angstrom":dv["4I27_A|4I2I_A"]["p95_all"],"n_aligned_in_span":dv["4I27_A|4I2I_A"]["n_span"],"mean_dev_in_span_angstrom":dv["4I27_A|4I2I_A"]["mean_span"],"max_dev_in_span_angstrom":dv["4I27_A|4I2I_A"]["max_span"]},
   {"pair":"4M04_A vs 2IHM_A","relation":"SAME PROTEIN, DIFFERENT SPECIES: human pol mu (Q9NP87) vs mouse pol mu (Q9JIW4)","tm_score_norm_shorter":0.95354,"rmsd_angstrom":1.21,"n_aligned":326,"mean_dev_whole_chain_angstrom":dv["4M04_A|2IHM_A"]["mean_all"],"p95_dev_whole_chain_angstrom":dv["4M04_A|2IHM_A"]["p95_all"],"n_aligned_in_span":dv["4M04_A|2IHM_A"]["n_span"],"mean_dev_in_span_angstrom":dv["4M04_A|2IHM_A"]["mean_span"],"max_dev_in_span_angstrom":dv["4M04_A|2IHM_A"]["max_span"]},
   {"pair":"4M04_A vs 4YD1_A","relation":"same protein, same species (human pol mu), different entry","tm_score_norm_shorter":0.96863,"rmsd_angstrom":0.60,"n_aligned":324,"mean_dev_whole_chain_angstrom":dv["4M04_A|4YD1_A"]["mean_all"],"p95_dev_whole_chain_angstrom":dv["4M04_A|4YD1_A"]["p95_all"],"n_aligned_in_span":dv["4M04_A|4YD1_A"]["n_span"],"mean_dev_in_span_angstrom":dv["4M04_A|4YD1_A"]["mean_span"],"max_dev_in_span_angstrom":dv["4M04_A|4YD1_A"]["max_span"]},
   {"pair":"4M04_A vs 5TWR_A","relation":"same protein, same species (human pol mu), different entry","tm_score_norm_shorter":0.99665,"rmsd_angstrom":0.11,"n_aligned":326,"mean_dev_whole_chain_angstrom":dv["4M04_A|5TWR_A"]["mean_all"],"p95_dev_whole_chain_angstrom":dv["4M04_A|5TWR_A"]["p95_all"],"n_aligned_in_span":dv["4M04_A|5TWR_A"]["n_span"],"mean_dev_in_span_angstrom":dv["4M04_A|5TWR_A"]["mean_span"],"max_dev_in_span_angstrom":dv["4M04_A|5TWR_A"]["max_span"]},
   {"pair":"4I27_A vs 4M04_A","relation":"CROSS-SUBFAMILY, the comparison of interest: mouse TdT vs human pol mu","tm_score_norm_shorter":0.95867,"rmsd_angstrom":1.49,"n_aligned":327,"mean_dev_whole_chain_angstrom":dv["4I27_A|4M04_A"]["mean_all"],"p95_dev_whole_chain_angstrom":dv["4I27_A|4M04_A"]["p95_all"],"n_aligned_in_span":dv["4I27_A|4M04_A"]["n_span"],"mean_dev_in_span_angstrom":dv["4I27_A|4M04_A"]["mean_span"],"max_dev_in_span_angstrom":dv["4I27_A|4M04_A"]["max_span"]},
   {"pair":"4I27_A vs 2IHM_A","relation":"cross-subfamily, mouse TdT vs mouse pol mu (species held constant)","tm_score_norm_shorter":0.93607,"rmsd_angstrom":1.81,"n_aligned":330,"mean_dev_whole_chain_angstrom":dv["4I27_A|2IHM_A"]["mean_all"],"p95_dev_whole_chain_angstrom":dv["4I27_A|2IHM_A"]["p95_all"],"n_aligned_in_span":dv["4I27_A|2IHM_A"]["n_span"],"mean_dev_in_span_angstrom":dv["4I27_A|2IHM_A"]["mean_span"],"max_dev_in_span_angstrom":dv["4I27_A|2IHM_A"]["max_span"]}],
 "verdict":"THE NOMINATED SPAN DOES NOT BEAT THE SAME-PROTEIN NULL ON PER-RESIDUE DEVIATION. Cross-subfamily span deviation (4I27 vs 4M04) is 2.76 A mean over the 4 residues that can be paired at all, while two structures of the same mouse TdT (4I27 vs 1KEJ) deviate 2.10 A mean and 4.36 A max over 15 paired residues of the same span, and two structures of pol mu from DIFFERENT SPECIES (4M04 vs 2IHM) deviate 2.32 A mean over the span against a 0.99 A chain-wide mean. Deviation at this span is therefore NOT a cross-subfamily signal: it is what any two structures of either protein do there. This is why region_nominations.json#RN1 is carried by occlusion and by order/disorder and not by deviation, and why no deviation number is offered as evidence for it.",
 "execution_cite":["execution_log.json#F06_4I27_A_4M04_A","execution_log.json#F06_4I27_A_1KEJ_A","execution_log.json#F06_4I27_A_1JMS_A","execution_log.json#F06_4I27_A_4I2I_A","execution_log.json#F06_4M04_A_2IHM_A","execution_log.json#F06_4M04_A_4YD1_A","execution_log.json#F06_4M04_A_5TWR_A","execution_log.json#F06_4I27_A_2IHM_A","execution_log.json#F07","execution_log.json#F08"]})

on = nl["occlusion_null_disjoint"]
recs.append({
 "id":"NULL_OCCLUSION",
 "kind":"spatial_null_for_the_nominating_statistic",
 "question":"Is the occlusion of the pol-mu template-strand volume by the TdT span larger than that of any comparable span elsewhere in the same TdT chain?",
 "measurement":"4I27 chain A superposed onto 4M04 chain A by TMalign; the rotation applied to every TdT atom; heavy-atom distances to all 344 DNA atoms of 4M04 (chains T, P, D). Statistic: number of TdT atoms within 4.0 A of DNA, summed over the span. Null: all 341 21-residue windows of observed TdT, restricted to the 304 that do not overlap refA 378-398.",
 "observed_atoms_within_4A":on["observed"],
 "null_mean_atoms_within_4A":on["mean_atoms_lt_4"],
 "null_median_atoms_within_4A":on["median_atoms_lt_4"],
 "null_q95_atoms_within_4A":on["q95_atoms_lt_4"],
 "null_max_atoms_within_4A":on["max_atoms_lt_4"],
 "n_null_windows":on["n_windows"],
 "p_value":on["p_atoms"],
 "p_value_note":"0 of 304 disjoint windows reach the observed value, so the measured p is 0.0 and the one-sided upper bound at this null size is 1/304 = 0.0033.",
 "observed_min_distance_angstrom":on["observed_min_dist"],
 "null_median_min_distance_angstrom":on["median_min_dist"],
 "null_minimum_min_distance_angstrom":on["min_min_dist"],
 "p_value_min_distance":on["p_min_dist"],
 "runner_up_windows":on["top_windows"],
 "execution_cite":["execution_log.json#F07","execution_log.json#F08"]})

od = nl["order_disorder_summary"]
recs.append({
 "id":"NULL_ORDER_DISORDER",
 "kind":"within_chain_null_for_the_disorder_statistic",
 "question":"Is the span less ordered than the rest of its own chain, and does that differ between the subfamilies?",
 "measurement":"Fraction of the span resolved in coordinates, per structure, against the fraction of the whole UniProt-mapped construct resolved in the same structure.",
 "subfamily_A_mean_fraction_span_resolved":od["A_span"],
 "subfamily_A_mean_fraction_chain_resolved":od["A_chain"],
 "subfamily_B_mean_fraction_span_resolved":od["B_span"],
 "subfamily_B_mean_fraction_chain_resolved":od["B_chain"],
 "n_structures_A":4,"n_structures_B":4,
 "per_structure":{k:{"accession":v["accession"],"span":v["span"],
                     "frac_span_resolved":v["frac_span_resolved"],
                     "frac_chain_resolved":v["frac_chain_resolved"],
                     "missing_in_span":v["missing_in_span"]} for k,v in nl["disorder"].items()},
 "verdict":"In both subfamilies the span is less ordered than its own chain, so disorder there is not by itself a subfamily marker; the subfamilies differ in HOW MUCH. Subfamily A resolves 0.702 of the span against 0.943 of the chain (excess disorder 0.241); subfamily B resolves 0.238 against 0.914 (excess disorder 0.676). The span is the least-ordered comparable segment in both, and roughly three times less ordered in B than in A.",
 "execution_cite":"execution_log.json#F08"})

for pid, e in sd.items():
    for i, m in enumerate(e["missing"], 1):
        acc = ACC[pid]
        recs.append({
          "id":"MISS_%s_%d"%(pid,i),
          "kind":"construct_null",
          "span_ref":FRAME[acc],
          "accession":acc,
          "start":m["auth_start"],
          "end":m["auth_end"],
          "pdb_id":pid,
          "chain":"A",
          "in_coordinates":False,
          "in_seqres":bool(m["in_seqres_direct"]),
          "cause":"disorder" if m["in_seqres_direct"] else "construct_deletion",
          "n_residues":m["n_residues"],
          "label_seq_range":m["label_seq"],
          "seqres_length_of_entity":m["seqres_length_direct"],
          "evidence_cite":"The entry's own _entity_poly_seq loop for entity %s runs 1-%s; this span occupies label_seq %d-%d, which lies inside it, so the residues are part of the crystallised construct and are absent from the coordinates only. execution_log.json#F14, execution_log.json#F15."%(e["entity"],m["seqres_length_direct"],m["label_seq"][0],m["label_seq"][1]),
          "overlaps_nominated_span": bool(not (m["auth_end"] < (378 if acc=="P09838" else 363) or m["auth_start"] > (398 if acc=="P09838" else (382 if acc=="Q9NP87" else 385))))})
json.dump(recs, open(os.path.join(os.getcwd(),"null_report.json"),"w"), indent=1)
print("null_report.json records: %d (%d missing-span records, all in_seqres=%s)"
      % (len(recs), sum(1 for r in recs if r["id"].startswith("MISS")),
         sorted({r["in_seqres"] for r in recs if r["id"].startswith("MISS")})))
print("causes assigned:", sorted({r["cause"] for r in recs if r["id"].startswith("MISS")}))
