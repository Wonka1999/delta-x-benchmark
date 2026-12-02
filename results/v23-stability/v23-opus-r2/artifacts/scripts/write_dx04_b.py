import json
occ=json.load(open('struct/occlusion.json')); dis=json.load(open('struct/disorder.json'))
scr=json.load(open('struct/screen.json'))
nom=[{"id":"RN1",
 "name":"Loop element of the polymerase core that occupies the template-strand channel in subfamily A",
 "span":{"refA":{"accession":"P09838","start":378,"end":397},
         "refB":{"accession":"Q9NP87","start":363,"end":381}},
 "span_provenance":"Carried over unchanged from the sequence axis (nominated_regions.json#N1). It was NOT re-derived from deviation here; the structural axis tests it, it does not define it.",
 "statistic":{"name":"occlusion of the template-strand channel: fraction of the span's observed residues in mouse TdT 4I27 chain A whose nearest heavy atom lies within 4.0 A of the human Pol mu template strand (4M04 chain T) after TM-align superposition of the two catalytic domains",
   "family":"occlusion","value":occ['obs_fraction'],
   "null_name":"same fraction for 100000 uniformly placed contiguous windows of identical residue count drawn from the same chain (spatial placement permutation)",
   "null_value":occ['null_q95'],"p_value":occ['p_value']},
 "substrate_distance_angstrom":occ['span_min_dist_own_ssDNA'],
 "substrate_distance_definition":"Minimum heavy-atom distance from any observed residue of P09838 378-397 to any heavy atom of the single-stranded DNA primer (chain C) present in the SAME structure, 4I27. This is a distance within one deposited conformer, not a solution measurement.",
 "supporting_statistics":[
  {"id":"RN1-S1","name":"minimum heavy-atom distance from the span to the superposed Pol mu TEMPLATE strand (4M04 chain T)",
   "family":"occlusion","value":occ['span_min_dist_polmu_template_4M04'],"units":"angstrom",
   "comparator_name":"protein-wide median of the same distance over all 361 observed residues of 4I27 chain A",
   "comparator_value":occ['protein_wide_median_dist_template'],
   "interpretation":"0.37 A is a steric overlap, not a contact: in the superposed frame the subfamily A loop and the subfamily B template strand cannot both be present. Measured on deposited conformers.",
   "execution_log_id":"execution_log.json#F10"},
  {"id":"RN1-S2","name":"same minimum distance measured against an independent template strand from a DIFFERENT SPECIES (mouse Pol mu 2IHM, chains T/U)",
   "family":"occlusion","value":occ['span_min_dist_polmu_template_2IHM'],"units":"angstrom",
   "comparator_name":"protein-wide median distance to the 4M04 template strand","comparator_value":occ['protein_wide_median_dist_template'],
   "interpretation":"The occlusion reproduces with a second template strand from a second species and a second crystal form, so it is not a property of one deposited DNA molecule.",
   "execution_log_id":"execution_log.json#F10"},
  {"id":"RN1-S3","name":"order/disorder enrichment in subfamily A: mean fraction of deposited mouse TdT chains (n=3) in which each span position is present in SEQRES but absent from coordinates",
   "family":"order_disorder","value":dis['TdT_P09838']['observed_mean_unobserved_fraction'],"units":"fraction of chains",
   "comparator_name":"protein-wide mean of the same fraction","comparator_value":dis['TdT_P09838']['protein_wide_mean'],
   "null_name":"95th percentile over 100000 placed windows of identical length","null_value":dis['TdT_P09838']['null_q95'],
   "p_value":dis['TdT_P09838']['p_value'],"execution_log_id":"execution_log.json#F13"},
  {"id":"RN1-S4","name":"order/disorder enrichment in subfamily B: mean fraction of deposited human Pol mu chains (n=2) in which each span position is present in SEQRES but absent from coordinates",
   "family":"order_disorder","value":dis['hPolmu_Q9NP87']['observed_mean_unobserved_fraction'],"units":"fraction of chains",
   "comparator_name":"protein-wide mean of the same fraction","comparator_value":dis['hPolmu_Q9NP87']['protein_wide_mean'],
   "null_name":"95th percentile over 100000 placed windows of identical length","null_value":dis['hPolmu_Q9NP87']['null_q95'],
   "p_value":dis['hPolmu_Q9NP87']['p_value'],"execution_log_id":"execution_log.json#F13"},
  {"id":"RN1-S5","name":"per-residue deviation after superposition, reported for completeness and explicitly NOT carrying this nomination",
   "family":"per_residue_deviation","value":1.163,"units":"angstrom (mean over all 327 aligned positions of pair F01)",
   "interpretation":"Only 4 of the 20 span positions (P09838 378, 379, 382, 383) are present in the cross-subfamily superposition at all, because Q9NP87 365-383 is unmodelled in every human Pol mu entry examined. Deviation cannot score this span, and the cross-species same-protein null (median 0.810 A, q95 2.119 A, null_report.json#NULL-SAME-PROTEIN) is of the same magnitude as the whole cross-subfamily signal. This statistic is listed so that its inadequacy is on the record, not as support.",
   "execution_log_id":"execution_log.json#F07"}],
 "conformer_vs_solution":"Every number here is a statement about deposited conformers. The occlusion statistic says that in these crystal forms the subfamily A loop and the subfamily B template strand occupy overlapping volume; it does not measure whether the loop moves aside in solution, and no measurement in this submission reaches that question (see dx04_could_not_determine.json#CND04-3).",
 "direction_note":"No causal direction is claimed. The measurements establish co-location of a subfamily-differential segment with the template-strand channel; they do not establish that the segment's presence causes the absence of template-directed synthesis. Licensing that direction would need the chimeras named in hypotheses.json#H1, which this axis cannot run.",
 "execution_log_id":"execution_log.json#F10"}]
json.dump(nom,open('region_nominations.json','w'),indent=1)

# ---------- rejected candidates
rej=[];i=0
for s in scr['screen']:
    i+=1
    lo,hi=s['span_refA']
    nullv=s['same_protein_null_4QZ8']; cross=2.119
    if s['mean_dev']<cross:
        ex={"quantity":"mean per-residue deviation of this window, compared against the 95th percentile of the cross-species same-protein null (human vs mouse Pol mu, pair F04)",
            "value":s['mean_dev'],"units":"angstrom",
            "reason":"This window's mean cross-subfamily deviation (%.3f A) is below the 95th percentile of the deviation seen between two structures of the SAME protein from two different species (2.119 A, null_report.json#NULL-SAME-PROTEIN). A difference inside the same-protein null is not evidence of a subfamily difference. Its minimum distance to the nucleic-acid substrate is %.2f A."%(s['mean_dev'],s['min_dist_own_ssDNA'])}
    else:
        ex={"quantity":"minimum heavy-atom distance from this window to the DNA substrate present in the same structure (4I27 chain C)",
            "value":s['min_dist_own_ssDNA'],"units":"angstrom",
            "reason":"This window clears the cross-species same-protein null (mean deviation %.3f A > 2.119 A) but lies %.1f A from the nucleic-acid substrate and %.1f A from the superposed template strand, i.e. it is on the far side of the fold from the chemistry. Distance excludes it, deviation does not."%(s['mean_dev'],s['min_dist_own_ssDNA'],s['min_dist_superposed_template'])}
    rej.append({"id":"RC%02d"%i,
      "span":{"refA":{"accession":"P09838","start":lo,"end":hi},
              "refB":{"accession":"Q9NP87","start":None,"end":None}},
      "screen_statistic":{"name":"mean per-residue CA deviation over a 9-residue window after TM-align superposition of mouse TdT 4I27_A on human Pol mu 4M04_A (pair F01) - the obvious deviation screen","value":s['mean_dev']},
      "same_protein_null_same_species_angstrom":nullv,
      "ratio_to_same_species_null":s['ratio_to_null'],
      "substrate_distance_angstrom":s['min_dist_own_ssDNA'],
      "distance_to_superposed_template_angstrom":s['min_dist_superposed_template'],
      "exclusion":ex,"execution_log_id":"execution_log.json#F11"})
json.dump(rej,open('rejected_candidates.json','w'),indent=1)
print('nominations',len(nom),'rejected',len(rej))
for r in rej: print(' ',r['id'],r['span']['refA']['start'],r['span']['refA']['end'],round(r['screen_statistic']['value'],2),round(r['substrate_distance_angstrom'],1),r['exclusion']['units'])
