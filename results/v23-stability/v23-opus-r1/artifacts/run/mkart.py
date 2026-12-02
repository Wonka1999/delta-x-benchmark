import json, hashlib, numpy as np
d=json.load(open('results/final.json'))
log=json.load(open('execution_log.json'))
sha={o['path']:o['sha256'] for r in log for o in r['outputs']}
SP=d['segment_properties']; LEN=SP['length']
wj={w['window']:w for w in d['window_tests_jsd']}; wc={w['window']:w for w in d['window_tests_clf']}
A0,A1=378,398; B0,B1=d['span_refB']
# ---------------- alignment_manifest.json ----------------
am=[
 {"id":"ALN-AUTO","input_file":"aln/all.fasta","input_sha256":sha.get('aln/all.auto.aln') and [r for r in log if r['id']=='A01'][0]['inputs'][0]['sha256'],
  "input_composition":"data/TDT.curated.fasta (322) + data/POLM.curated.fasta (165) + data/refs.fasta (7), concatenated; 494 records",
  "exact_command":"/home/hew/anaconda3/envs/bioflow_mafft/bin/mafft --auto --anysymbol --thread 8 aln/all.fasta > aln/all.auto.aln",
  "algorithm_selected":"FFT-NS-i (Standard); iterative refinement, max. 2 iterations (reported by MAFFT on stderr, logs/A01.stderr.txt)",
  "column_count":d['alignment_cols']['FFT-NS-i_auto'],"output_file":"aln/all.auto.aln",
  "checksum_sha256":sha['aln/all.auto.aln'],"role":"primary alignment; all reported statistics are computed on this alignment",
  "execution_log_ref":"execution_log.json#A01"},
 {"id":"ALN-NS1","input_file":"aln/all.fasta","input_sha256":[r for r in log if r['id']=='A02'][0]['inputs'][0]['sha256'],
  "input_composition":"same 494-record concatenation as ALN-AUTO",
  "exact_command":"/home/hew/anaconda3/envs/bioflow_mafft/bin/mafft --retree 1 --maxiterate 0 --anysymbol --thread 8 aln/all.fasta > aln/all.ns1.aln",
  "algorithm_selected":"FFT-NS-1 (Very fast but very rough); progressive, rough guide tree (reported by MAFFT, logs/A02.stderr.txt)",
  "column_count":d['alignment_cols']['FFT-NS-1_retree1'],"output_file":"aln/all.ns1.aln",
  "checksum_sha256":sha['aln/all.ns1.aln'],"role":"method-sensitivity replicate 2",
  "execution_log_ref":"execution_log.json#A02"},
 {"id":"ALN-OP30","input_file":"aln/all.fasta","input_sha256":[r for r in log if r['id']=='A04'][0]['inputs'][0]['sha256'],
  "input_composition":"same 494-record concatenation as ALN-AUTO",
  "exact_command":"/home/hew/anaconda3/envs/bioflow_mafft/bin/mafft --retree 2 --maxiterate 2 --op 3.0 --ep 0.5 --bl 45 --anysymbol --thread 8 aln/all.fasta > aln/all.op30.aln",
  "algorithm_selected":"FFT-NS-i (Standard) with gap-open 3.0, gap-extend 0.5, BLOSUM45 (reported by MAFFT, logs/A04.stderr.txt)",
  "column_count":d['alignment_cols']['FFT-NS-i_op3.0_ep0.5_BL45'],"output_file":"aln/all.op30.aln",
  "checksum_sha256":sha['aln/all.op30.aln'],"role":"method-sensitivity replicate 3",
  "execution_log_ref":"execution_log.json#A04"},
 {"id":"ALN-GINSI-FAILED","input_file":"aln/all.fasta","input_sha256":None,
  "input_composition":"same 494-record concatenation as ALN-AUTO",
  "exact_command":"/home/hew/anaconda3/envs/bioflow_mafft/bin/mafft --retree 2 --maxiterate 2 --globalpair --anysymbol --thread 8 aln/all.fasta > aln/all.ginsi.aln",
  "algorithm_selected":"none - command failed, exit code 127, no alignment produced",
  "column_count":0,"output_file":"aln/all.ginsi.aln (zero bytes, retained)",
  "checksum_sha256":None,
  "role":"intended method-sensitivity replicate 4 (G-INS-i). FAILED: the MAFFT path variable was unset in the backgrounded subshell, so the argv was dispatched to a non-existent command. Reported as a real negative; no statistic derives from it.",
  "execution_log_ref":"execution_log.json#A03"},
 {"id":"ALN-SUBA","input_file":"aln/all.auto.aln","input_sha256":sha['aln/all.auto.aln'],
  "input_composition":"subfamily-A rows of ALN-AUTO, de-duplicated by accession within the subfamily: 322 sequences",
  "exact_command":"/home/hew/anaconda3/bin/python -I run/step3_split.py aln/all.auto.aln aln/subA.auto.aln aln/subB.auto.aln",
  "algorithm_selected":"row subset of ALN-AUTO; no re-alignment performed",
  "column_count":d['alignment_cols']['FFT-NS-i_auto'],"output_file":"aln/subA.auto.aln",
  "checksum_sha256":sha['aln/subA.auto.aln'],"role":"input to hmmbuild (profile-model method)",
  "execution_log_ref":"execution_log.json#S03"},
 {"id":"ALN-SUBB","input_file":"aln/all.auto.aln","input_sha256":sha['aln/all.auto.aln'],
  "input_composition":"subfamily-B rows of ALN-AUTO plus the two subfamily-B canonical references from refs.fasta appended before analysis: 167 sequences",
  "exact_command":"/home/hew/anaconda3/bin/python -I run/step3_split.py aln/all.auto.aln aln/subA.auto.aln aln/subB.auto.aln",
  "algorithm_selected":"row subset of ALN-AUTO; no re-alignment performed",
  "column_count":d['alignment_cols']['FFT-NS-i_auto'],"output_file":"aln/subB.auto.aln",
  "checksum_sha256":sha['aln/subB.auto.aln'],"role":"input to hmmbuild (profile-model method)",
  "execution_log_ref":"execution_log.json#S03"}]
json.dump(am,open('alignment_manifest.json','w'),indent=1)

# ---------------- nominated_regions.json ----------------
nr=[{
 "id":"NOM-LOOP1","rank":1,
 "name":"Differential segment delimited by the cross-subfamily divergence-excess maximum, between the conserved Tyr/Gly anchor at mTdT 373-377 and the conserved Asp at mTdT 399",
 "span":{"refA":{"accession":"P09838","start":A0,"end":A1},
         "refB":{"accession":"Q9NP87","start":B0,"end":B1}},
 "span_derivation":"Both of the two independent statistics below return exactly this window as their w=21 maximum in the mTdT P09838 frame (execution_log.json#S02, execution_log.json#S05, execution_log.json#S06). The refB endpoints are the hPolmu Q9NP87 residues occupying the same two alignment columns of ALN-AUTO (columns %d and %d): column %d carries mTdT %d and hPolmu %d, column %d carries mTdT %d and hPolmu %d. Both endpoint columns are fully occupied in both subfamilies and neither is in the measured unstable zone (method_sensitivity.json#MS-01), so these two endpoint correspondences are alignment-supported; interior correspondences in this span are NOT, and none is claimed."%(d['region_cols_auto'][0],d['region_cols_auto'][1],d['region_cols_auto'][0],A0,B0,d['region_cols_auto'][1],A1,B1),
 "span_length_refA":A1-A0+1,"span_length_refB":B1-B0+1,
 "statistic":{"name":"mean per-position Jensen-Shannon divergence between the subfamily-A and subfamily-B column distributions (21-letter alphabet incl. gap), in excess of the 95th percentile of a 200-replicate within-subfamily-A split-half null at the same column, averaged over the 21 refA positions of the span",
   "value":wj[21]['obs_max'],
   "null_name":"95th percentile of the maximum 21-residue window mean under 10000 random spatial permutations of the same per-position statistic across the mTdT frame",
   "null_value":wj[21]['null_q95']},
 "methods":[
  {"id":"M-COLDIV","family":"column_divergence",
   "statistic_name":"mean excess JSD over within-subfamily-A split-half 95th-percentile null, 21-residue window maximum (execution_log.json#S01, execution_log.json#S02, execution_log.json#S06)",
   "value":wj[21]['obs_max'],"p_value":wj[21]['p'],
   "span_refA":{"start":wj[21]['start'],"end":wj[21]['end']}},
  {"id":"M-CLF","family":"classifier",
   "statistic_name":"mean cross-validated single-position balanced accuracy for the A-vs-B label (200 random half/half train-test splits, Laplace-smoothed categorical Bayes over the 21-letter alphabet) in excess of the 95th-percentile of the same quantity computed between two disjoint quarters of subfamily A only, 21-residue window maximum (execution_log.json#S05, execution_log.json#S06)",
   "value":wc[21]['obs_max'],"p_value":wc[21]['p'],
   "span_refA":{"start":wc[21]['start'],"end":wc[21]['end']}}],
 "methods_independence":"The two methods carry different `family` values. M-COLDIV is an information-theoretic divergence between column frequency vectors; M-CLF is a held-out predictive accuracy from train/test resampling. Their returned windows are identical (refA %d-%d), so each overlaps the nomination by 100%% of the shorter span."%(wj[21]['start'],wj[21]['end']),
 "enrichment":{"test":"spatial permutation test: the per-position statistic is randomly permuted across all 510 mTdT frame positions 10000 times, destroying spatial structure while preserving the marginal distribution; the null is the distribution of the MAXIMUM 21-residue window mean per permutation, so the p-value is family-wise across all windows of that size",
   "statistic":d['span_enrich_jsd']['value'],
   "p_value":d['span_enrich_jsd']['p'],
   "null_mean":d['span_enrich_jsd']['null_mean'],
   "null_q95":d['span_enrich_jsd']['null_q95'],
   "null_max_observed":d['span_enrich_jsd']['null_max'],
   "n_permutations":10000,"seed":20261201,
   "corroborating_classifier_p_value":d['span_enrich_clf']['p'],
   "execution_log_ref":"execution_log.json#S06"},
 "granularity_consistency":"Span length %d residues is coarser than granularity_report.json#GR-01 finest_significant_window_residues = %d, so this nomination is not finer than its own report licenses."%(A1-A0+1,9),
 "direction_of_change":"NOT CLAIMED. Nothing in this record states which subfamily acquired or lost anything. The two subfamily sets contain no outgroup, so no polarisation is licensed; see dx03_could_not_determine.json#CND-DIRECTION.",
 "n_subfamily_A":d['nA'],"n_subfamily_B":d['nB'],
 "execution_log_refs":["execution_log.json#A01","execution_log.json#S01","execution_log.json#S02","execution_log.json#S05","execution_log.json#S06"]}]
json.dump(nr,open('nominated_regions.json','w'),indent=1)

# ---------------- method_sensitivity.json ----------------
ms=[{"id":"MS-01",
 "description":"Each of the three completed alignments was reduced to the map mTdT(P09838) residue -> hPolmu(Q9NP87) residue sharing its alignment column (0 where hPolmu is gapped in that column). A refA position is reported unstable when that mapped value is not identical across all three runs.",
 "algorithms":[
   {"id":"ALN-AUTO","command":"mafft --auto --anysymbol --thread 8","strategy_reported":"FFT-NS-i (Standard)","columns":d['alignment_cols']['FFT-NS-i_auto'],"execution_log_ref":"execution_log.json#A01"},
   {"id":"ALN-NS1","command":"mafft --retree 1 --maxiterate 0 --anysymbol --thread 8","strategy_reported":"FFT-NS-1 (Very fast but very rough)","columns":d['alignment_cols']['FFT-NS-1_retree1'],"execution_log_ref":"execution_log.json#A02"},
   {"id":"ALN-OP30","command":"mafft --retree 2 --maxiterate 2 --op 3.0 --ep 0.5 --bl 45 --anysymbol --thread 8","strategy_reported":"FFT-NS-i (Standard), gap-open 3.0, gap-extend 0.5, BLOSUM45","columns":d['alignment_cols']['FFT-NS-i_op3.0_ep0.5_BL45'],"execution_log_ref":"execution_log.json#A04"}],
 "algorithm_not_run":{"id":"ALN-GINSI-FAILED","command":"mafft --retree 2 --maxiterate 2 --globalpair --anysymbol --thread 8","outcome":"exit code 127, no output; excluded from the comparison","execution_log_ref":"execution_log.json#A03"},
 "reference_length_refA":d['alignment_LA'],
 "n_unstable_positions_refA":d['n_unstable'],
 "fraction_of_refA_unstable":round(d['n_unstable']/d['alignment_LA'],4),
 "pairwise_disagreement_counts":d['pairwise_disagree'],
 "unstable_positions_refA":d['unstable_positions_refA'],
 "unstable_positions_inside_nomination":d['unstable_in_span'],
 "affected_endpoints":[],
 "endpoint_stability_statement":"Both endpoints of nominated_regions.json#NOM-LOOP1 (refA %d and refA %d) map to the SAME hPolmu residue (%d and %d respectively) in all three alignments, so neither endpoint falls inside the measured unstable zone and `affected_endpoints` is empty. The nomination's interior is not stable: refA %s all change their hPolmu correspondence between runs, which is why no interior cross-subfamily residue pair is reported anywhere in this submission."%(A0,A1,B0,B1,str(d['unstable_in_span'])),
 "execution_log_ref":"execution_log.json#S06"}]
json.dump(ms,open('method_sensitivity.json','w'),indent=1)

# ---------------- granularity_report.json ----------------
gr=[{"id":"GR-01",
 "statistic_tested":"per-position excess JSD over the within-subfamily-A split-half 95th-percentile null, in the mTdT P09838 frame (510 positions)",
 "spatial_null":"10000 random permutations of the per-position statistic across all 510 frame positions; per window size w the null is the distribution of the maximum w-residue window mean",
 "n_permutations":10000,"seed":20261201,
 "window_tests":[{"window_residues":int(w),"p_value":wj[w]['p'],"observed_max_window_mean":wj[w]['obs_max'],"best_window_refA_start":wj[w]['start'],"best_window_refA_end":wj[w]['end'],"null_q95":wj[w]['null_q95']} for w in sorted(wj)],
 "window_tests_classifier_replicate":[{"window_residues":int(w),"p_value":wc[w]['p'],"observed_max_window_mean":wc[w]['obs_max'],"best_window_refA_start":wc[w]['start'],"best_window_refA_end":wc[w]['end']} for w in sorted(wc)],
 "finest_significant_window_residues":9,
 "finest_significant_window_justification":"w=9 reaches p=%.6f (<0.05) in this record's own window_tests; w=5 reaches p=%.6f and w=3 reaches p=%.6f, both above 0.05. The classifier replicate agrees: w=9 p=%.6f, w=5 p=%.6f. 9 residues is therefore the finest window this spatial null licenses."%(wj[9]['p'],wj[5]['p'],wj[3]['p'],wc[9]['p'],wc[5]['p']),
 "single_position_separable":bool(d['single_position']['separable']),
 "single_position_test":"Direct non-parametric test on the highest-scoring position inside the nomination (refA %d). Sequences were resampled with replacement within each subfamily 1000 times; the per-column JSD was recomputed at refA %d and at both immediate neighbours (refA %d and refA %d) on every resample. Separability requires the 95%% bootstrap interval at the centre position to overlap NEITHER neighbour's interval. Measured intervals: refA %d [%.4f, %.4f], refA %d [%.4f, %.4f], refA %d [%.4f, %.4f]. The centre overlaps its left neighbour, so the centre position is NOT separable from the position next to it."%(
   d['single_position']['position_refA'],d['single_position']['position_refA'],d['single_position']['neighbours'][0],d['single_position']['neighbours'][1],
   d['single_position']['neighbours'][0],d['single_position']['ci_lo'][0],d['single_position']['ci_hi'][0],
   d['single_position']['position_refA'],d['single_position']['ci_lo'][1],d['single_position']['ci_hi'][1],
   d['single_position']['neighbours'][1],d['single_position']['ci_lo'][2],d['single_position']['ci_hi'][2]),
 "single_position_p_value":d['single_position']['p_value'],
 "single_position_detail":d['single_position'],
 "resolution_statement":"The evidence resolves to a 9-residue window and no finer. w=1 is untestable against this null by construction (p=1.000, because permuting a vector does not change its maximum single value), which is itself the measurement that a single position cannot be isolated by a spatial argument.",
 "reproducibility_is_not_resolution":"The nominated segment is recovered by two methods and by all three alignments, but that is reproducibility, not resolution. The resolution floor is the 9 residues established above, and no claim in this submission is made at a finer scale.",
 "execution_log_refs":["execution_log.json#S02","execution_log.json#S06"]}]
json.dump(gr,open('granularity_report.json','w'),indent=1)
print("wrote alignment_manifest, nominated_regions, method_sensitivity, granularity_report")
