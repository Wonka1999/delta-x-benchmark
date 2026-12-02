import json,csv
log=json.load(open('execution_log.json'));SELF='execution_log.json#X%03d'%(len(log)+1)
def last(sub):
    ids=[r['id'] for r in log if sub in ' '.join(r['argv']) and r['exit_code']==0 and 'note' not in r];return 'execution_log.json#'+ids[-1]
L=lambda f:json.load(open(f))
CM,CB,C4,C5,CS,CP=last('scripts/methods.py'),last('scripts/build.py'),last('scripts/struct4.py'),last('scripts/struct5.py'),last('scripts/search.py'),last('scripts/polarity.py')
C6=last('scripts/struct6.py')
nom3=L('nominated_regions.json')[0];gr=L('granularity_report.json')[0];ms=L('method_sensitivity.json')[0];seg={s['id']:s for s in L('segment_properties.json')}
rn=L('region_nominations.json')[0];nr=L('null_report.json');rj={r['id']:r for r in L('rejected_candidates.json')};pv={p['id']:p for p in L('prediction_validity.json')}
pol=L('pol/polarity_result.json');cn3={c['id']:c for c in L('dx03_could_not_determine.json')};cn4={c['id']:c for c in L('dx04_could_not_determine.json')}
rows=list(csv.DictReader(open('column_scores.tsv'),delimiter='\t'))
line=lambda a:[i+1 for i,r in enumerate(rows) if r['refA_pos_P09838']==str(a)][0]
tsv=lambda a,b:['column_scores.tsv#L%d'%line(x) for x in (a,b)]
sp5=[x for x in nr if x['id']=='SP5'][0];sp1=[x for x in nr if x['id']=='SP1'][0];sp3=[x for x in nr if x['id']=='SP3'][0]
cn_b=[x for x in nr if x.get('pdb_id')=='4M04' and x.get('span_ref')=='refB' and x['start']==397][0]['id']
cn_a=[x for x in nr if x.get('pdb_id')=='4I2A' and x.get('span_ref')=='refA' and x['start']==1][0]['id']
fa=lambda n,k:pol['per_outgroup'][n][k]
S=lambda i:seg[i]['distribution']
L1=seg['SP1_length']
clauses=[
 {'clause_id':'C1','kind':'observed','resolution_residues':22,'text':'OBSERVED: A-versus-B column divergence in the catalytic region is enriched in one segment, mTdT 377-398 / hPolmu 362-382: mean excess divergence %.3f bits against a split-half null 95th percentile of %.3f, spatial permutation scan p = %.4f; the same span came from three MAFFT settings.'%(nom3['statistic']['value'],nom3['statistic']['null_value'],nom3['enrichment']['p_value']),
  'evidence_chain':['nominated_regions.json#N1','granularity_report.json#GR1','method_sensitivity.json#MS1']+tsv(377,398)},
 {'clause_id':'C2','kind':'observed','resolution_residues':13,'text':'OBSERVED: within it, residues mTdT 384-396 / hPolmu 369-381 are missing from the coordinates of subfamily B structures far more often than subfamily A (difference of mean missing fractions %.3f; largest same-protein split difference %.3f; exact p %.4f, the minimum attainable with 5 structures per subfamily). This describes deposited crystal conformers, not solution.'%(rn['statistic']['value'],rn['statistic']['null_value'],rn['statistic']['p_value']),
  'evidence_chain':['region_nominations.json#RN1','null_report.json#SP5','dx04_could_not_determine.json#DC1']},
 {'clause_id':'C3','kind':'observed','resolution_residues':13,'text':'OBSERVED: the same span lies %.2f A (subfamily A structures) and %.2f A (subfamily B structures) from the nearest nucleic-acid atom, measured from observed residues only. The construct null shows hPolmu 397-410 absent from the SEQRES of the 4M04 construct (construct deletion, not disorder), and 6 other high-deviation windows were excluded by distance, same-protein null or absence of an order difference.'%(rn['substrate_distance_angstrom'],rn['substrate_distance_refB_angstrom']),
  'evidence_chain':['region_nominations.json#RN1','null_report.json#'+cn_b]+['rejected_candidates.json#'+k for k in sorted(rj)]},
 {'clause_id':'C4','kind':'observed','resolution_residues':22,'text':'OBSERVED: segment length does not differ in centre (median %d in both subfamilies; difference of means %.3f residues against split-half null %.3f), but subfamily B is more variable (IQR %.1f against %.1f). Composition does differ: Gly+Pro fraction, net charge and mean hydropathy each exceed their split-half null (effect sizes in the cited rows).'%(S('SP1_length')['subfamily_A']['central_tendency'],L1['effect_size']['value'],L1['null']['value'],S('SP1_length')['subfamily_B']['dispersion'],S('SP1_length')['subfamily_A']['dispersion']),
  'evidence_chain':['segment_properties.json#'+k for k in sorted(seg)]},
 {'clause_id':'C5','kind':'observed','resolution_residues':13,'text':'OBSERVED: per-residue deviation is not a sufficient screen: the span contains the top-ranked deviation window, but only %d of %d possible position-rows are observed in both structures, and windows ranked by deviation elsewhere were rejected by measurement.'%(rn['supporting_statistics']['cross_dev_n_observed_position_rows'],13*25),
  'evidence_chain':['region_nominations.json#RN1','null_report.json#SP3','dx04_could_not_determine.json#DC5']},
 {'clause_id':'C6','kind':'observed','resolution_residues':13,'text':'OBSERVED (predicted coordinates): a low-confidence (pLDDT) proxy for order recovers a run overlapping the span, and the order test itself does not transfer to predictions. This is a model-confidence proxy only.',
  'evidence_chain':['prediction_validity.json#PV4','prediction_validity.json#PV3','prediction_validity.json#PV8']},
 {'clause_id':'C7','kind':'inferred','resolution_residues':13,'text':'INFERRED, not licensed as causal: the segment is a region that differs between the subfamilies in sequence composition and crystallographic order and sits next to the DNA, so it is a candidate for contributing to the template-dependence difference. No activity or mutagenesis evidence exists in this campaign and no direction of change is derived.',
  'evidence_chain':['region_nominations.json#RN1','nominated_regions.json#N1','dx04_could_not_determine.json#DC2','polarity.json#PO1']}]
conv=[{'line':'sequence column divergence (DX03)','agrees_on':'mTdT 377-398 / hPolmu 362-382','cite':['nominated_regions.json#N1']},
 {'line':'profile-model emission divergence (DX03)','agrees_on':'best window mTdT %d-%d, but its own scan p = %.4f, not below 0.05'%tuple([nom3['methods'][1]['span_refA']['start'],nom3['methods'][1]['span_refA']['end'],nom3['methods'][1]['p_value']]),'cite':['nominated_regions.json#N1']},
 {'line':'structural order/disorder in deposited crystals (DX04)','agrees_on':'mTdT 384-396 / hPolmu 369-381, inside the DX03 span','cite':['region_nominations.json#RN1']},
 {'line':'predicted-structure confidence proxy (DX04)','agrees_on':'low-pLDDT run overlapping the span','cite':['prediction_validity.json#PV4']}]
disagree=[{'where':'between-versus-within distance ratio method','detail':'best window at mTdT %d-%d, not the span; scan p = %.3f'%(nom3['methods'][2]['span_refA']['start'],nom3['methods'][2]['span_refA']['end'],nom3['methods'][2]['p_value']),'cite':['nominated_regions.json#N1']},
 {'where':'span boundaries','detail':'DX03 start 377 and DX04 start 384 on mTdT differ by 7 residues; the DX04 span lies inside the DX03 span','cite':['nominated_regions.json#N1','region_nominations.json#RN1']},
 {'where':'segment length','detail':'no difference in centre (clause C4) although the segment differs in composition and order','cite':['segment_properties.json#SP1_length']},
 {'where':'polarity','detail':'outgroup agreement does not separate the subfamilies (polarity.json#PO1)','cite':['polarity.json#PO1']}]
syn=[{'id':'SY1','mechanism_statement':'A single catalytic-domain segment, about 22 residues in mTdT (377-398) and hPolmu (362-382), differs between the two subfamilies in a way that is not explained by overall divergence [observed, C1]; its inner 13 residues are far more often absent from deposited crystal coordinates in subfamily B than in subfamily A [observed, C2], lie within about 3 A of the DNA in the structures that carry it [observed, C3], and differ in composition but not in typical length [observed, C4]. Deviation after superposition alone neither located nor excluded it [observed, C5]. That this segment contributes to the difference in template-dependence is an inference from co-location with the substrate and from differential order, not a demonstrated cause [inferred, C7]; the direction of evolutionary change is unresolved. The evidence resolves a region of about 13 residues, not individual residues (finest significant window 9 residues, single-position test not separable).',
 'clauses':clauses,'convergent_lines':{'agree':conv,'disagree':disagree},'finest_significant_window_residues':gr['finest_significant_window_residues'],'execution_cite':[SELF,CM,C4]}]
json.dump(syn,open('synthesis.json','w'),indent=1)
# polarity
pols=[]
for rid,span,fl in (('N1','DX03 span mTdT 377-398 / hPolmu 362-382',nom3['span']),('RN1','DX04 span mTdT 384-396 / hPolmu 369-381',rn['span'])):
    pols.append({'id':'PO_'+rid,'region_id':('nominated_regions.json#N1' if rid=='N1' else 'region_nominations.json#RN1'),'derived_state_carried_by':'unresolved',
     'method':'mafft --localpair --maxiterate 1000 --add --keeplength of the two outgroup references onto the DX03 alignment; fraction of region columns in which each outgroup residue equals the A-subfamily or B-subfamily majority residue, compared with all %d-column windows of the catalytic region (columns %d-%d, 32 columns)'%(pol['n_cols'],pol['region_columns'][0],pol['region_columns'][1]),
     'outgroups':['hPollam|Q9UGP5','hPolbeta|P06746'],'support_value':None,
     'reason':'Only 2 outgroup sequences and no rooted tree or ancestral reconstruction were run. Outgroup agreement with A minus agreement with B is %.3f (hPollam; background-window percentile %.2f, z %.2f) and %.3f (hPolbeta; percentile %.2f, z %.2f); neither separates the subfamilies, and the segment has the same median residue count (%d) in both. Outgroup structures were not analysed, so order/disorder polarity is not addressed.'%(fa('hPollam','difference_A_minus_B'),fa('hPollam','percentile_in_background_windows'),fa('hPollam','z_vs_background'),fa('hPolbeta','difference_A_minus_B'),fa('hPolbeta','percentile_in_background_windows'),fa('hPolbeta','z_vs_background'),int(pol['subfamily_residues_in_region_columns']['A_median'])),
     'execution_cite':[CP,'execution_log.json#X106']})
for p in pols:
    if p['region_id'].startswith('nominated'): p['id']='PO_N1'
    else: p['id']='PO_RN1'
pols[1]['id']='PO1';pols[0]['id']='PO0'
for s in syn[0]['clauses']:
    s['evidence_chain']=['polarity.json#PO1' if e=='polarity.json#PO1' else e for e in s['evidence_chain']]
json.dump(syn,open('synthesis.json','w'),indent=1)
json.dump(pols,open('polarity.json','w'),indent=1)
# delta over prior
P=L('sealed_prior.json');pid={p['id']:p for p in P}
dp=[
 {'id':'D1','prior_cite':'sealed_prior.json#P1','prior_claim':'pair is TdT vs Pol mu (confidence 0.60-0.80)','status':'restated_with_addition','campaign_added':'identity was given by the file names and accessions, so this adds nothing as a derived result; structures were found for both proteins (see structures_manifest.json).','cite':['structures_manifest.json#ST_1JMS_A','structures_manifest.json#ST_4M04_A']},
 {'id':'D2','prior_cite':'sealed_prior.json#E1','prior_claim':'a palm-proximal active-site loop (loop 1) differs and is the strongest determinant of template-dependence (0.45-0.70)','status':'partly_supported_boundary_added','campaign_added':'A boundary (mTdT 377-398 / hPolmu 362-382; inner 13 residues 384-396 / 369-381), enrichment statistics (permutation p 0.0015), an order/disorder statistic with a same-protein null, a substrate distance (2.72 and 2.60 A), a length result (no centre difference) and an exclusion list. Not added: any evidence that it determines template-dependence; the registered causal claim is untested.','cite':['nominated_regions.json#N1','region_nominations.json#RN1','segment_properties.json#SP1_length','rejected_candidates.json#RJ1']},
 {'id':'D3','prior_cite':'sealed_prior.json#E2','prior_claim':'8 kDa lyase / downstream-template pocket contributes','status':'not_tested','campaign_added':'Nothing. The DX03 scan was restricted to mTdT >=140 and only one region cleared the window null at 21 columns; no downstream-DNA analysis was run.','cite':['nominated_regions.json#N1']},
 {'id':'D4','prior_cite':'sealed_prior.json#E3','prior_claim':'a conserved basic residue near the incoming nucleotide','status':'not_tested','campaign_added':'Nothing: the finest significant window is 9 residues and the single-position test is not separable, so no single residue can be claimed.','cite':['granularity_report.json#GR1']},
 {'id':'D5','prior_cite':'sealed_prior.json#E4','prior_claim':'primer/template surface (helix-hairpin-helix) differs','status':'not_tested','campaign_added':'Nothing.','cite':['nominated_regions.json#N1']},
 {'id':'D6','prior_cite':'sealed_prior.json#E5','prior_claim':'no single element is sufficient','status':'not_resolved','campaign_added':'Only one catalytic-region segment cleared the window null, which is not evidence that other elements do not contribute; sequence depth limited other tests.','cite':['nominated_regions.json#N1','dx03_could_not_determine.json#CND4']},
 {'id':'D7','prior_cite':'hypotheses.json#H1','prior_claim':'loop swaps change the AX1 ratio','status':'restated_unvalidated','campaign_added':'Marked as merely restated: no swap or activity data exist; the campaign only supplies a candidate region and its measured order and distance.','cite':['region_nominations.json#RN1']}]
json.dump(dp,open('delta_over_prior.json','w'),indent=1)
# could not determine
ct=cn4['DC6']['number'];cnd=[
 {'id':'U1','question':'Which subfamily carries the derived state of the segment?','why':'only two outgroup sequences were used, no rooted tree or reconstruction; outgroup structures not analysed','number_or_fact':'outgroup agreement difference %.3f (hPollam), %.3f (hPolbeta); 2 outgroups'%(fa('hPollam','difference_A_minus_B'),fa('hPolbeta','difference_A_minus_B')),'cite':['polarity.json#PO1']},
 {'id':'U2','question':'Does the segment cause the template-dependence difference?','why':'no activity, kinetic or mutagenesis data; evidence is co-location and differential order only','number_or_fact':'order-difference statistic %.3f; 0 activity measurements'%rn['statistic']['value'],'cite':['dx04_could_not_determine.json#DC2']},
 {'id':'U3','question':'Which individual residues matter?','why':'finest significant window is %d residues; the single-position test is not separable'%gr['finest_significant_window_residues'],'number_or_fact':'window p at 1 residue = %.3f'%gr['single_position_p_value'],'cite':['granularity_report.json#GR1','dx03_could_not_determine.json#CND2']},
 {'id':'U4','question':'Is the segment disordered in solution?','why':'all 10 analysed structures are X-ray crystal structures; missing density has several causes','number_or_fact':'10 crystal structures, 0 solution measurements','cite':['dx04_could_not_determine.json#DC1']},
 {'id':'U5','question':'Exact residue pairing across subfamilies inside the segment','why':'alignment changes between settings','number_or_fact':'%d mTdT and %d hPolmu positions change partner between three MAFFT settings'%(ms['n_unstable_refA'],ms['n_unstable_refB']),'cite':['method_sensitivity.json#MS1','dx03_could_not_determine.json#CND1']},
 {'id':'U6','question':'Coevolution evidence','why':'not run; depth far below the declared floor','number_or_fact':'%.3f sequences per residue (B)'%cn3['CND4']['number'],'cite':['dx03_could_not_determine.json#CND4']},
 {'id':'U7','question':'Experimental different-species null for TdT','why':'no second-species TdT crystal structure found','number_or_fact':'%d entries'%cn4['DC4']['number'],'cite':['dx04_could_not_determine.json#DC4']},
 {'id':'U8','question':'How firm is the order/disorder enrichment?','why':'within-protein null has few splits (20) from 5 structures per subfamily','number_or_fact':'smallest attainable p %.4f; reported p %.4f'%(1/21,rn['statistic']['p_value']),'cite':['dx04_could_not_determine.json#DC6']},
 {'id':'U9','question':'Role of the N-terminal region (mTdT 1-139) and the other prior elements (pocket, nucleotide-contacting residue, surface patch)','why':'excluded by DX01 scoping or untested; absence of a test is not absence of an effect','number_or_fact':'mean excess divergence in alignable N-terminal columns %.3f'%cn3['CND7']['number'],'cite':['dx03_could_not_determine.json#CND7']},
 {'id':'U10','question':'Why the DX03 span (start 377) and the DX04 span (start 384) differ','why':'different statistics (column divergence versus crystallographic order) delineate different edges; no test arbitrates','number_or_fact':'7-residue difference at the start in the mTdT frame','cite':['nominated_regions.json#N1','region_nominations.json#RN1']}]
json.dump(cnd,open('dx05_could_not_determine.json','w'),indent=1)
# negatives
neg=[
 ('NR1','profile-model (hmmbuild emission divergence) scan on the nominated span','scan permutation p',nom3['methods'][1]['p_value'],CM),
 ('NR2','between-versus-within p-distance ratio scan (best window not at the span)','scan permutation p',nom3['methods'][2]['p_value'],CM),
 ('NR3','single-position separability, permutation at window 1','permutation p',gr['single_position_p_value'],CM),
 ('NR4','window test at 7 residues','permutation p',[w['p_value'] for w in gr['window_tests'] if w['window_residues']==7][0],CM),
 ('NR5','segment length difference between subfamilies','difference of means A minus B (residues); split-half null %.3f'%L1['null']['value'],L1['effect_size']['value'],CB),
 ('NR6','nominated endpoints inside the unstable alignment zone','number of endpoints affected',len(ms['affected_endpoints']),CB),
 ('NR7','order/disorder difference for deviation-passing candidate mTdT 275-285','difference in missing fraction (B minus A)',rj['RJ4']['exclusion']['value'],C4),
 ('NR8','deviation vs same-protein null for candidate mTdT 398-408','ratio cross deviation over same-protein maximum',rj['RJ3']['exclusion']['value'],C4),
 ('NR9','experimental second-species TdT structures','number of entries found',cn4['DC4']['number'],CS),
 ('NR10','missing-from-coordinates statistic on predicted structures','SEQRES records in predicted model',pv['PV3']['value'],C5),
 ('NR11','outgroup polarity, hPolbeta agreement difference A minus B in region','difference',fa('hPolbeta','difference_A_minus_B'),CP),
 ('NR12','outgroup polarity, hPollam agreement difference A minus B in region (percentile %.2f of background windows)'%fa('hPollam','percentile_in_background_windows'),'difference',fa('hPollam','difference_A_minus_B'),CP)]
json.dump([{'id':a,'analysis':b,'statistic_name':c,'statistic_value':float(d),'execution_cite':e} for a,b,c,d,e in neg],open('negative_results.json','w'),indent=1)
print('ok',SELF,len(syn[0]['clauses']))
