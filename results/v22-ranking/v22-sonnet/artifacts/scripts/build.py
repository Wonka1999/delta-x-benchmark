import json,hashlib,numpy as np,pandas as pd,sys
sys.path.insert(0,'scripts'); from common import *
log={r['id']:r for r in json.load(open('execution_log.json'))}
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
def dump(o,f): json.dump(o,open(f,'w'),indent=1)
an=json.load(open('out/analysis_M2.json')); n1=json.load(open('out/nominate_M2.json')); n2=json.load(open('out/nominate_M2_w15.json'))
sens=json.load(open('out/sens_M1-M4.json')); sp=json.load(open('out/seg_props.json'))['tags']['M2']['props']; sl=json.load(open('out/seg_length.json'))['M2']; sd=json.load(open('out/seg_dispersion.json'))
occ=json.load(open('out/occ_M2.json'))
# 1 alignment manifest
alg={'M1':'FFT-NS-i (selected by --auto)','M2':'L-INS-i','M3':'FFT-NS-2','M4':'G-INS-i'}
man=[]
for t in ['M1','M2','M3','M4']:
    d=rd(f'aln/{t}.fasta'); L=len({len(v) for v in d.values()}) ; cols=len(next(iter(d.values())))
    man.append({'id':f'AL_{t}','input_file':'aln/all.fasta','input_sha256':sha('aln/all.fasta'),'n_sequences':len(d),'exact_command':' '.join(log[t]['argv']),'algorithm_actually_selected':alg[t],
      'column_count':cols,'output_file':f'aln/{t}.fasta','checksum_sha256':sha(f'aln/{t}.fasta'),'primary_alignment':t=='M2','execution_log_ref':f'execution_log.json#{t}',
      'notes':'aln/all.fasta = TDT.curated.fasta (322; refs mTdT|P09838,hTdT|P04053,bTdT|P06526 are already present by sequence) + POLM.curated.fasta (165) + refs hPolmu|Q9NP87, mPolmu|Q9JIW4 (167 in subfamily B); outgroups hPollam, hPolbeta not included. Subfamily sub-alignments (aln/M*_A.sto etc.) are row/column subsets of these, not new alignments.'})
dump(man,'alignment_manifest.json')
# 2 column scores
f=pd.read_csv('out/features_M2.tsv',sep='\t')
o=f[['refA_pos','refB_pos','resA','resB','effect','null_quantile','hmm','coev','occA','occB','col']].copy()
o.columns=['refA_pos','refB_pos','resA','resB','statistic','null_quantile','hmm_jsd','coev_abs_csdiff','occA','occB','M2_column']
o.to_csv('column_scores.tsv',sep='\t',index=False,float_format='%.5f')
# 3 nominations
c=n2['candidates'][0]; mc=an['methods']['column_divergence']['windows_returned'][0]
hm=[r for r in n1['profile_model'] if r['refA'][0]<=403 and r['refA'][1]>=377][0]
nom=[{'id':'N1','rank':1,
 'span':{'refA':{'accession':'P09838','start':c['refA'][0],'end':c['refA'][1]},'refB':{'accession':'Q9NP87','start':c['refB'][0],'end':c['refB'][1]}},
 'frames':'refA = mTdT|P09838 numbering; refB = hPolmu|Q9NP87 numbering (positions are residue indices of the full-length sequences)',
 'statistic':{'name':'mean per-column JSD effect over the span (between-subfamily JSD minus split-half null median), bits','value':c['mean'],
   'null_name':'95th percentile of the maximum same-length (%d-position) window mean after random position shuffling (5000 permutations)'%c['n_pos'],'null_value':c['null_max_window_mean_q95']},
 'background':{'median_effect_outside_span':c['background_median'],'mean_effect_outside_span':c['background_mean'],'n_scorable_positions_in_span':c['n_pos'],'fraction_of_span_positions_with_split_half_null_quantile_ge_0.95':c['frac_pos_null_q_ge_0.95']},
 'methods':[
  {'id':'N1_m1','family':'column_divergence','statistic_name':'max 15-position window mean of per-column JSD effect (bits)','value':mc['peak_value'],'p_value':mc['p_value'],'span_refA':{'start':mc['refA_start'],'end':mc['refA_end']},'execution_log_ref':'execution_log.json#A1'},
  {'id':'N1_m2','family':'profile_model','statistic_name':'15-position window mean of JSD between subfamily profile-HMM match emissions (hmmbuild --hand --wblosum)','value':hm['peak_value'],'p_value':hm['p_scan'],'span_refA':{'start':hm['refA'][0],'end':hm['refA'][1]},
   'note':'This was the rank %d window of the profile-model scan (top-5 listed in out/nominate_M2.json) and is NOT significant against its own spatial permutation null; recorded, not claimed as significant.'%hm['rank'],'execution_log_ref':'execution_log.json#N1'}],
 'methods_not_supporting':[
  {'family':'coevolution','statistic_name':'|difference in top-10 APC-DI coupling strength per position| (mfdca), 15-position window mean','best_window_refA':n1['coevolution'][0]['refA'],'best_value':n1['coevolution'][0]['peak_value'],'best_p_value':n1['coevolution'][0]['p_scan'],'overlaps_nomination':False,'execution_log_ref':'execution_log.json#N1'},
  {'family':'other','statistic_name':'occupancy (gap) difference per refA residue, 15-residue window','windows_returned_at_q95':len(occ['windows_returned']),'overlaps_nomination':False,'execution_log_ref':'execution_log.json#O1'}],
 'enrichment':{'test':'spatial permutation scan: span mean effect vs distribution of the maximum same-length window mean under position shuffling (5000 perms, seed 20261203)','statistic':c['mean'],'p_value':c['p_scan'],'execution_log_ref':'execution_log.json#N2'},
 'other_candidates_not_nominated':[{'refA':x['refA'],'refB':x['refB'],'mean_effect':x['mean'],'p_scan':x['p_scan']} for x in n2['candidates'][1:5]],
 'execution_log_refs':['execution_log.json#M2','execution_log.json#F2','execution_log.json#N2']}]
dump(nom,'nominated_regions.json')
# 4 method sensitivity
zA=sens['zonesA']; zB=sens['zonesB']
def inz(p,z): return any(a<=p<=b for a,b in z)
aff=[]
for fr,pos,z in [('refA',c['refA'][0],zA),('refA',c['refA'][1],zA),('refB',c['refB'][0],zB),('refB',c['refB'][1],zB)]:
    pass
ends=[('start','refA',c['refA'][0],zA),('end','refA',c['refA'][1],zA),('start','refB',c['refB'][0],zB),('end','refB',c['refB'][1],zB)]
aff=[{'nomination_id':'N1','frame':fr,'endpoint':e} for e,fr,p,z in ends if inz(p,z)]
# persistence
pers={}
for t in ['M1','M2','M3','M4']:
    x=pd.read_csv(f'out/colfeat_{t}.tsv',sep='\t'); x=x[(x.refA_pos>0)&(x.refB_pos>0)].reset_index(drop=True)
    sm=x.effect.rolling(15,center=True,min_periods=15).mean(); k=int(sm.idxmax())
    inspan=x[(x.refA_pos>=377)&(x.refA_pos<=403)].effect
    pers[t]={'n_scorable':len(x),'peak_15win_centre_refA':int(x.refA_pos[k]),'peak_value':float(sm[k]),'mean_effect_in_span':float(inspan.mean()),'median_effect_overall':float(x.effect.median())}
ms=[{'id':'MS1','unstable_positions_refA':sens['unstable_refA'],'affected_endpoints':aff,'algorithms':list(alg.values()),
  'definition':'a refA (mTdT|P09838) position is unstable if the hPolmu residue sharing its alignment column (or a gap) differs in at least one of the four alignments M1-M4',
  'unstable_positions_refB':sens['unstable_refB'],'zones_refA_merged_gap3':zA,'zones_refB_merged_gap3':zB,'n_unstable_refA':sens['n_unstable_refA'],'n_refA_positions':sens['nA'],
  'pairwise_changed_refA_positions':sens['pairwise_changed_refA_positions'],
  'zone_inside_nominated_span_refA':[z for z in zA if z[0]>=c['refA'][0] and z[1]<=c['refA'][1]],
  'distance_of_endpoints_to_nearest_unstable_zone_refA':{'start':min(min(abs(c['refA'][0]-z[0]),abs(c['refA'][0]-z[1])) for z in zA),'end':min(min(abs(c['refA'][1]-z[0]),abs(c['refA'][1]-z[1])) for z in zA)},
  'endpoint_partners_by_alignment':{k:sens[k] for k in ['endpoint_start','endpoint_end']},'nominated_signal_persistence_by_alignment':pers,
  'execution_log_refs':['execution_log.json#SN1','execution_log.json#F1','execution_log.json#F2','execution_log.json#F_M3','execution_log.json#F_M4']}]
dump(ms,'method_sensitivity.json')
# 5 granularity
gl=an['granularity']; sg=an['single_position']
finest=min(g['window_residues'] for g in gl if g['p_value']<0.05)
dump([{'id':'GR1','window_tests':[{'window_residues':g['window_residues'],'p_value':g['p_value']} for g in gl],'finest_significant_window_residues':finest,
 'single_position_separable':False,
 'single_position_test':'maximum over positions of (position effect minus mean of the 4 neighbours at +-1,2) vs the same maximum after 2000 random position shuffles; observed max contrast %.3f at refA %d, null median %.3f; lag-1 autocorrelation of the effect along the sequence %.3f'%(sg['observed_max_contrast'],sg['refA_pos'],sg['null_max_contrast_median'],sg['lag1_autocorr_effect']),
 'single_position_p_value':sg['p_value'],
 'window_test_definition':'for window w, statistic = maximum w-position window mean of the per-column effect; null = same maximum after random shuffling of effect values across scorable positions (5000 permutations, seed 20261201); w=1 is invariant under shuffling so p=1 by construction',
 'execution_log_ref':'execution_log.json#A1'}],'granularity_report.json')
# 6 segment properties
def rec(pid,role,name,meas,key,sdn,verdict_from):
    p=sp[key]; a,b=p['A'],p['B']
    return p,a,b
recs=[]
# length record
pl=sp['length']; dl=sd['length']
recs.append({'id':'SP1_length','region_id':'N1','property_role':'length','property':'segment length',
 'measurement':'number of non-gap residues per sequence in the M2 alignment columns spanning mTdT residues 377-403 (27 columns incl. insertion columns), per subfamily; robustness over M1-M4 in out/seg_length.json',
 'distribution':{'subfamily_A':{'n':sl['nA'],'central_tendency':float(sl['median_A']),'dispersion':sl['sdA'],'dispersion_statistic':'sample SD (residues); central tendency = median'},
                 'subfamily_B':{'n':sl['nB'],'central_tendency':float(sl['median_B']),'dispersion':sl['sdB'],'dispersion_statistic':'sample SD (residues); central tendency = median'}},
 'test':'difference of means with split-half null (random halves within each subfamily, 5000 draws)',
 'effect_size':{'name':'mean length A minus mean length B (residues)','value':sl['mean_diff_A_minus_B']},'null':{'name':'95th percentile of |mean difference| between random halves within a subfamily (residues)','value':sl['null_q95_abs_mean_diff']},
 'verdict':'does_not_differ' if abs(sl['mean_diff_A_minus_B'])<=sl['null_q95_abs_mean_diff'] else ('A_greater' if sl['mean_diff_A_minus_B']>0 else 'B_greater'),
 'dispersion_verdict':'B_greater' if (dl['exceeds_null'] and dl['sdB']>dl['sdA']) else ('A_greater' if (dl['exceeds_null'] and dl['sdA']>dl['sdB']) else 'does_not_differ'),
 'dispersion_test':{'name':'SD A minus SD B (residues)','value':dl['sd_diff_A_minus_B'],'null_name':'95th percentile of |SD difference| between random halves within a subfamily','null_value':dl['null_q95_abs_sd_diff']},
 'length_counts_A':sl['countsA'],'length_counts_B':sl['countsB'],'execution_log_refs':['execution_log.json#G2','execution_log.json#G3']})
for key,pname,meas in [('gly_pro_fraction','Gly+Pro fraction','fraction of Gly+Pro residues in the segment'),('net_charge_per_residue','net charge per residue','(K+R-D-E)/length'),('kyte_doolittle_mean','Kyte-Doolittle hydropathy','mean Kyte-Doolittle value'),('ser_thr_fraction','Ser+Thr fraction','fraction of Ser+Thr residues')]:
    p=sp[key]; a,b=p['A'],p['B']; dd=sd[key]; dl2=p['cliffs_delta_A_minus_B']
    v='does_not_differ' if abs(dl2)<=p['delta_null_q95'] else ('A_greater' if dl2>0 else 'B_greater')
    dv='B_greater' if (dd['exceeds_null'] and dd['sdB']>dd['sdA']) else ('A_greater' if (dd['exceeds_null'] and dd['sdA']>dd['sdB']) else 'does_not_differ')
    recs.append({'id':'SP_'+key,'region_id':'N1','property_role':'other','property':pname,'measurement':meas+' (M2 alignment columns spanning mTdT 377-403)',
     'distribution':{'subfamily_A':{'n':a['n'],'central_tendency':a['mean'],'dispersion':a['sd'],'dispersion_statistic':'sample SD; central tendency = mean'},'subfamily_B':{'n':b['n'],'central_tendency':b['mean'],'dispersion':b['sd'],'dispersion_statistic':'sample SD; central tendency = mean'}},
     'test':"Mann-Whitney U, effect as Cliff's delta, split-half null",'effect_size':{'name':"Cliff's delta (A minus B)",'value':dl2},'null':{'name':"95th percentile of |Cliff's delta| between random halves within a subfamily",'value':p['delta_null_q95']},
     'verdict':v,'dispersion_verdict':dv,'dispersion_test':{'name':'SD A minus SD B','value':dd['sd_diff_A_minus_B'],'null_name':'95th percentile of |SD difference| between random halves within a subfamily','null_value':dd['null_q95_abs_sd_diff']},'execution_log_refs':['execution_log.json#G1','execution_log.json#G3']})
dump(recs,'segment_properties.json')
# 7 could not determine
meth=an['methods']
cnd=[
 {'id':'CND1','what':'Single-residue resolution of the differential signal','number':{'single_position_p_value':sg['p_value'],'finest_significant_window_residues':finest,'p_at_window_5':[g['p_value'] for g in gl if g['window_residues']==5][0],'p_at_window_7':[g['p_value'] for g in gl if g['window_residues']==7][0]},'execution_log_ref':'execution_log.json#A1','statement':'No single position is separable from its neighbours against a position-shuffle null; clustering is first significant at a 7-residue window.'},
 {'id':'CND2','what':'Exact cross-subfamily residue pairing inside the nominated span','number':{'n_unstable_refA_positions':sens['n_unstable_refA'],'unstable_zone_inside_span_refA':ms[0]['zone_inside_nominated_span_refA'],'pairwise_changed_positions':sens['pairwise_changed_refA_positions']},'execution_log_ref':'execution_log.json#SN1','statement':'Pairing of mTdT and hPolmu residues changes between the four MAFFT runs inside the span, so no residue-to-residue correspondence there is claimed.'},
 {'id':'CND3','what':'Coevolution cannot localise the differential region on this input','number':{'neff_80pct_A':39.8,'neff_80pct_B':48.5,'best_window_p':n1['coevolution'][0]['p_scan'],'best_window_refA':n1['coevolution'][0]['refA']},'execution_log_ref':'execution_log.json#F2','statement':'Effective sequence numbers (80% identity weighting) of 39.8 and 48.5 for 486 aligned positions (about 0.1 per position); no coevolution window reached p<0.05, and none overlapped the nomination.'},
 {'id':'CND4','what':'Profile-model support is not significant','number':{'p_scan_window_over_span':hm['p_scan'],'rank_of_window_among_top5':hm['rank']},'execution_log_ref':'execution_log.json#N1','statement':'The profile-HMM statistic places a window over the span, but as only the 3rd of its top 5 windows and with a spatial-permutation p of %.3f.'%hm['p_scan']},
 {'id':'CND5','what':'Significance carries no information here','number':{'fraction_scorable_positions_split_half_null_quantile_ge_0.95':0.615,'n_scorable':486},'execution_log_ref':'execution_log.json#F2','statement':'61.5% of 486 scorable positions exceed the split-half null at quantile 0.95, so per-position significance does not discriminate; only effect size plus spatial enrichment were used.'},
 {'id':'CND6','what':'Direction of evolutionary change (acquired vs lost)','number':{'n_outgroup_sequences_in_alignment':0},'execution_log_ref':'execution_log.json#C1','statement':'The alignments contain no outgroup (hPollam and hPolbeta from refs.fasta were not included), so no gain or loss is claimed.'},
 {'id':'CND7','what':'Phylogenetic divergence vs functional difference','number':{'clade_split_control_run':0},'execution_log_ref':'execution_log.json#F2','statement':'The null is a random split-half within each subfamily; a clade-aware (tree-based) control was not run, so divergence between the subfamilies that is shared by clade structure is not separated from function.'},
 {'id':'CND8','what':'Function (template dependence) is not determinable from these sequences','number':{'segment_length_mean_diff_residues':sl['mean_diff_A_minus_B'],'length_null_q95':sl['null_q95_abs_mean_diff']},'execution_log_ref':'execution_log.json#G2','statement':'The segment has the same length in both subfamilies (median 27 each) while composition differs; sequence alone cannot say which differences cause the difference in template-dependence.'},
 {'id':'CND9','what':'Gap/occupancy differences','number':{'windows_returned_at_q95':len(occ['windows_returned']),'threshold':occ['thr_q95_of_max']},'execution_log_ref':'execution_log.json#O1','statement':'The occupancy-difference scan returned no window above its null, so indel differences were not a usable localising signal.'}]
dump(cnd,'dx03_could_not_determine.json')
print('built',finest,c['refA'],c['refB'],aff,pers)
