import json,hashlib,os
def sha(p):
    h=hashlib.sha256(); h.update(open(p,'rb').read()); return h.hexdigest()
log=json.load(open('execution_log.json'))
ids=[r['id'] for r in log]
print('execution_log records:',len(log),ids)
missing=[]
for r in log:
    for f in [r.get('stdout_path'),r.get('stderr_path')]:
        if f and not os.path.exists(f): missing.append(f)
    for io in r.get('inputs',[])+r.get('outputs',[]):
        if not os.path.exists(io['path']): missing.append(io['path'])
print('missing referenced files:',missing)
# re-assert the headline numbers against the logged output files
A=json.load(open('out/analysis.json')); H=json.load(open('out/hmmdiff.json'))
C=json.load(open('out/clf.json')); LN=json.load(open('out/lennull.json')); S=json.load(open('out/sens.json'))
nom=json.load(open('nominated_regions.json'))[0]
chk={
 'enrichment_p_matches_E09': nom['enrichment']['p_value']==A['enrichment']['p_value'],
 'enrichment_stat_beats_null': nom['statistic']['value']>nom['statistic']['null_value'],
 'M1_matches_E09': nom['methods'][0]['value']==A['enrichment']['observed_mean_z'],
 'M2_matches_E13': nom['methods'][1]['value']==H['mean_jsd_window'],
 'M3_matches_E19': nom['methods'][2]['value']==C['mean_balanced_accuracy'],
 'all_p_in_01': all(0<=m['p_value']<=1 for m in nom['methods']) and 0<=nom['enrichment']['p_value']<=1,
 'len_effect_below_null': abs(LN['obs_mean_diff'])<LN['null_q95_abs_mean_diff'],
 'dispersion_B_greater': LN['sdB']>LN['sdA'],
 'n_unstable_84': len(S['unstable_positions_refA'])==84,
}
print(json.dumps(chk,indent=1))
assert all(chk.values()), chk
print('artifact sha256:')
for f in ['alignment_manifest.json','column_scores.tsv','nominated_regions.json','method_sensitivity.json',
          'granularity_report.json','dx03_could_not_determine.json','segment_properties.json']:
    print(' ',f,sha(f))
