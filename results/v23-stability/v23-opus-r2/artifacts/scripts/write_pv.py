import json
po=json.load(open('struct/pred_occl.json')); oc=json.load(open('struct/occlusion.json'))
pv=[
{"id":"PV1","test_name":"global fold recovery: TM-align of the ESMFold model against the experimental chain it models",
 "transfers":True,
 "evidence":"ESMFold model of mTdT|P09838 (510 aa) against 4I27 chain A: TM-score 0.98486 normalised by the experimental chain (361 residues aligned). ESMFold model of hPolmu|Q9NP87 (494 aa) against 4M04 chain A: TM-score 0.98966 normalised by the experimental chain. Both far above the 0.5 same-fold threshold. Normalised by the full-length model instead, the same alignments give 0.69965 and 0.65704, the difference being the N-terminal module and termini that the models build and the crystals do not contain.",
 "value":0.98486,"units":"TM-score normalised by the experimental chain","execution_log_id":"execution_log.json#F21"},
{"id":"PV2","test_name":"occlusion of the template-strand channel by the nominated span (the statistic that carries region_nominations.json#RN1)",
 "transfers":True,
 "evidence":"Repeated end to end on predicted coordinates: the ESMFold model of mTdT was superposed on 4M04 chain A (TM-score 0.96062 normalised by the experimental Pol mu chain), the 4M04 template strand was carried into the predicted frame, and the same 4.0 A occlusion fraction was computed. Predicted 0.700 with minimum distance 0.394 A and permutation p = 0.01623; experimental 0.688 with minimum distance 0.370 A and p = 0.03790. The two agree to 0.012 in fraction and 0.024 A in minimum distance. The predicted model additionally supplies coordinates for P09838 393-396, which are unmodelled in 4I27, and those residues do not change the verdict.",
 "value":0.7,"units":"fraction of span residues within 4.0 A of the superposed template strand","execution_log_id":"execution_log.json#F25"},
{"id":"PV3","test_name":"order/disorder enrichment of the nominated span (supporting statistics RN1-S3 and RN1-S4)",
 "transfers":False,
 "evidence":"This test counts positions that are present in SEQRES and absent from deposited coordinates. A predicted model has no missing residues by construction - the ESMFold models place all 510 and all 494 residues - so the quantity the experimental test measures does not exist on predicted input and cannot be recomputed. The nearest predicted analogue, mean pLDDT, is a different quantity on a different scale: 0.715 over the span against 0.866 over the whole model. It points the same way, but a confidence score is not an occupancy measurement and this submission does not treat the two as interchangeable.",
 "value":0.715,"units":"mean pLDDT over the span (reported as the non-equivalent predicted analogue, not as a transfer)","execution_log_id":"execution_log.json#F25"},
{"id":"PV4","test_name":"cross-subfamily per-residue deviation screen",
 "transfers":False,
 "evidence":"Run on experimental coordinates the TdT-vs-Pol mu pair gives TM-score 0.87105 normalised by the TdT chain with 327 aligned positions. Run on the two predicted models the same comparison gives 0.66686 and 0.68784 - a drop of about 0.20 TM-score units - because the models build the full-length N-terminal module and termini that neither crystal contains, and those regions align poorly and enter the normalisation. A deviation screen run on predicted pairs is therefore dominated by regions absent from every experimental structure. The screen was already excluded as the basis of the nomination on experimental coordinates (null_report.json#NULL-SAME-PROTEIN); on predicted coordinates it is worse, not better.",
 "value":0.66686,"units":"TM-score of the predicted TdT model against the predicted Pol mu model, normalised by the TdT model","execution_log_id":"execution_log.json#F23"},
{"id":"PV5","test_name":"boundary statement: which conclusions the predicted structures are allowed to carry here",
 "transfers":True,
 "evidence":"Only PV1 and PV2 transfer. The nomination in region_nominations.json rests on an experimental measurement (execution_log.json#F10) and uses the predicted models only as an independent check, which agreed to within 0.024 A on the minimum distance. No claim in this submission rests on predicted coordinates alone, and no claim anywhere converts a pLDDT into an occupancy or a deviation.",
 "value":2.0,"units":"count of the five tests above that transfer to predicted coordinates","execution_log_id":"execution_log.json#F25"}]
json.dump(pv,open('prediction_validity.json','w'),indent=1)
print(len(pv))
