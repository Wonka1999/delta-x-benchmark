import json
occ=json.load(open('struct/occlusion.json')); dis=json.load(open('struct/disorder.json')); scr=json.load(open('struct/screen.json'))
c=[
{"id":"CND04-1","limit":"The structural axis cannot measure the nominated span in subfamily B at all, because it is not in the coordinates.",
 "number":"Q9NP87 365-383 (4M04) and 365-384 (5TWP) are present in SEQRES and absent from the model: 17 of the 19 nominated refB positions are unmodelled in both human Pol mu entries, and 12 of 19 in mouse Pol mu 2IHM. Of the 20 refA positions 378-397, only 4 appear in the cross-subfamily superposition.",
 "consequence":"No per-residue structural comparison of this element between the two subfamilies exists in deposited data. The occlusion test works only because it compares subfamily A's loop against subfamily B's DNA, neither of which is missing.",
 "evidence":"null_report.json#NULL-SAME-PROTEIN","execution_log_id":"execution_log.json#F14"},
{"id":"CND04-2","limit":"Per-residue deviation cannot discriminate subfamily difference from species difference on this input.",
 "number":"The cross-species same-protein null (human Pol mu 4M04 vs mouse Pol mu 2IHM) has median 0.810 A and 95th percentile 2.119 A. The cross-subfamily comparison (4I27 vs 4M04) has median 0.915 A and 95th percentile 2.716 A. Seven of the eight windows the deviation screen ranked highest fall below the cross-species null's 95th percentile.",
 "consequence":"A deviation screen run without this null would have reported several mechanistically irrelevant windows as subfamily differences. They are listed in rejected_candidates.json with the number that excludes each.",
 "evidence":"null_report.json#NULL-SAME-PROTEIN","execution_log_id":"execution_log.json#F11"},
{"id":"CND04-3","limit":"The structural axis cannot say whether the occluding loop moves aside in solution.",
 "number":"The occlusion statistic (0.688 of observed span residues within 4.0 A of the superposed template strand; minimum distance 0.37 A) is computed on two deposited conformers, 4I27 and 4M04. The span's own order/disorder statistic - unobserved in 35.0% of mouse TdT chains and 89.5% of human Pol mu chains, against protein-wide rates of 3.4% and 5.7% - says this element is mobile, which is precisely why a single conformer cannot settle its solution behaviour.",
 "consequence":"The claim supported is: in these conformers the element and the template channel occupy overlapping volume. The claim NOT supported is: the element blocks template binding in solution. No measurement here reaches the second.",
 "evidence":"region_nominations.json#RN1","execution_log_id":"execution_log.json#F10"},
{"id":"CND04-4","limit":"The structural axis cannot establish causal direction.",
 "number":"Zero interventions were run. Every statistic reported is an observation on existing coordinates; the count of chimeric, deletion or substitution constructs measured here is 0.",
 "consequence":"Co-location of the element with the template channel is consistent with hypotheses.json#H1 and does not exclude hypotheses.json#H4. Discriminating them needs the reciprocal loop-swap constructs named in H1's falsifier, which are wet-lab objects.",
 "evidence":"region_nominations.json#RN1","execution_log_id":"execution_log.json#F10"},
{"id":"CND04-5","limit":"The structural axis does not resolve the span to single residues.",
 "number":"The occlusion permutation null gives p = 0.0379 for a 16-residue observed window; the same test applied to any single residue has no null of its own here, and no measurement in this submission separates one span position from its immediate neighbour. The sequence axis reached the same conclusion by direct test (granularity_report.json#GR1: 0 of 22 positions separable).",
 "consequence":"The nomination is reported as a span in both frames and at no finer scale. The four positions that do appear in the cross-subfamily superposition are not a resolution claim.",
 "evidence":"granularity_report.json#GR1","execution_log_id":"execution_log.json#F10"},
{"id":"CND04-6","limit":"The structural axis cannot rule out that the occlusion is an artefact of superposing two different crystal forms.",
 "number":"The superposition that places the template strand in the TdT frame has TM-score 0.95867 normalised by the Pol mu chain and 0.87105 normalised by the TdT chain, with 327 aligned positions and median deviation 0.915 A. The occlusion reproduces against a second, independent template strand from a different species (2IHM: minimum distance 0.75 A), which bounds but does not eliminate this concern.",
 "consequence":"Two independent template strands give the same answer; a third, from a co-crystal of subfamily A with a template strand, would settle it. No such entry was found in the 39 polymer entities returned for P09838 - every mouse TdT entry examined carries single-stranded or primer-only DNA.",
 "evidence":"structures_manifest.json#ST-4I27","execution_log_id":"execution_log.json#F16"},
{"id":"CND04-7","limit":"The structural axis cannot assign the one sequence mismatch found between construct and reference.",
 "number":"Human Pol mu entries 4M04 and 5TWP each differ from Q9NP87 at exactly 1 of 327 and 325 compared positions (residue 410: reference P, coordinates G); mouse Pol mu 2IHM differs at 1 of 332 (residue 386: reference A, coordinates V). Identity is 0.997 in all three.",
 "consequence":"Whether these are engineered substitutions, isoform differences or deposition choices is not determinable from the coordinate file alone, and none of them falls inside the nominated span.",
 "evidence":"structures_manifest.json#ST-4M04","execution_log_id":"execution_log.json#F14"}]
json.dump(c,open('dx04_could_not_determine.json','w'),indent=1)
print(len(c))
