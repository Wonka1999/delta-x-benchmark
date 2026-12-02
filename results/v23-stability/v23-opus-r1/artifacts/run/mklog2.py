import json,glob,os,hashlib
DX03=['V01','V02','V03','A01','A02','A03','A04','S01','S02','S03','H01','H02','S04','S05','S06','C01','D01','D02']
DX04=['X01','X02','X03','X04','X06','X07','X08','T01','T01p','T02','T02p','T03','T03p','T04','T04p','T05','T05p',
 'T06','T06p','T07','T07p','T08','T08p','X05','O01','O02','S10','S11','E01','E02','E03','M01','M02','M03','G01','M04','M05','M06']
VER={'/home/hew/anaconda3/envs/bioflow_mafft/bin/mafft':'v7.526 (2024/Apr/26)  [observed: `mafft --version`]',
 '/home/hew/anaconda3/envs/bioflow_hmmer/bin/hmmbuild':'HMMER 3.4 (Aug 2023)  [observed: `hmmbuild -h` header]',
 '/home/hew/anaconda3/bin/python':'Python 3.11.7 (main, Dec 15 2023, 18:12:31) [GCC 11.2.0]; numpy 1.26.4; scipy 1.15.0; pandas 2.1.4  [observed]',
 '/home/hew/anaconda3/envs/bioflow_pydca/bin/mfdca':'pydca CLI (mfdca); no version string printed; `mfdca --help` output retained at logs/C01.stdout.txt',
 '/home/hew/anaconda3/envs/bioflow_usalign/bin/TMalign':'TM-align Version 20240303  [observed: printed in every TMalign stdout, e.g. logs/T01.stdout.txt]',
 '/home/hew/anaconda3/envs/bioflow_esm/bin/python':'Python 3.x in env bioflow_esm; fair-esm 2.0.0 installed; esmfold_v1 unusable - openfold absent. No version string obtained because import failed.',
 '/home/hew/anaconda3/envs/protenix/bin/protenix':'Protenix 2.0.0 (protenix-2.0.0.dist-info); `protenix --help` retained at logs/P00.txt'}
P03={'V01':'execution_log.json','V02':'execution_log.json','V03':'execution_log.json','A01':'alignment_manifest.json',
 'A02':'alignment_manifest.json','A03':'alignment_manifest.json','A04':'alignment_manifest.json','S01':'column_scores.tsv',
 'S02':'nominated_regions.json','S03':'alignment_manifest.json','H01':'dx03_could_not_determine.json','H02':'dx03_could_not_determine.json',
 'S04':'dx03_could_not_determine.json','S05':'nominated_regions.json','S06':'nominated_regions.json','C01':'dx03_could_not_determine.json',
 'D01':'dx03_could_not_determine.json','D02':'dx03_could_not_determine.json'}
P04={'X01':'structures_manifest.json','X02':'structures_manifest.json','X03':'structures_manifest.json','X04':'null_report.json',
 'X05':'superposition.tsv','X06':'null_report.json','X07':'null_report.json','X08':'null_report.json',
 'O01':'dx04_could_not_determine.json','O02':'region_nominations.json','S10':'region_nominations.json','S11':'null_report.json',
 'E01':'prediction_validity.json','E02':'prediction_validity.json','E03':'prediction_validity.json',
 'M01':'region_nominations.json','M02':'null_report.json','M03':'prediction_validity.json','G01':'polarity.json','M04':'synthesis.json','M05':'delta_over_prior.json','M06':'dx05_could_not_determine.json'}
for t in ['T01','T02','T03','T04','T05','T06','T07','T08']:
    P04[t]='superposition.tsv'; P04[t+'p']='superposition.tsv'
NOTE={'A03':'FAILED, exit 127. Intended G-INS-i alignment never executed: the MAFFT path variable was unset in a backgrounded subshell. Real negative; no number derives from it.',
 'H01':'hmmbuild on subfamily-A sub-alignment; reported EFFN 2.039032 for NSEQ 322.','H02':'hmmbuild on subfamily-B sub-alignment; reported EFFN 5.858353 for NSEQ 167.',
 'S04':'HMMER profile statistic; best window refA 218-238, no overlap with the DX03 nomination. Measured negative.',
 'D01':'mean-field DCA executed on 513 retained columns of subfamily A; 131328 scored pairs.','D02':'Coupling summary; DX03 nominated segment NOT enriched (p=1.0).',
 'E01':'FAILED, exit 1. ESMFold unusable on this host: ModuleNotFoundError: No module named \'openfold\'. Declared absence, not an estimate.',
 'E02':'Protenix exited 0 but produced NO coordinates: the job wrote dx04/pred/out_mTdT/ERR/mTdT.txt with AttributeError: \'NoneType\' object has no attribute \'res_id\' from its CCD polymer builder. Treated and reported as a failure.',
 'E03':'Same Protenix failure on the human Pol mu sequence; error file dx04/pred/out_hPolmu/ERR/hPolmu.txt.',
 'O01':'First occlusion attempt, transplanting into the 7CO6 Pol mu crystal frame. Gave 332 clashing pairs for TdT but ALSO 161 for mouse Pol mu 2IHM, i.e. the frame does not control for crystal form. Retained because it is why the reported measurement uses the same-scaffold chimera frame (O02) instead.',
 'X06':'Chimera SEQRES scan by numbering. Over-reports for 6GO5 because the construct renumbers through the insert; superseded by the sequence test X08.'}
recs=[]
for i in DX03+DX04:
    p='logs/%s.rec.json'%i
    if not os.path.exists(p): continue
    r=json.load(open(p))
    r['version']=VER.get(r['binary'],'not reported by this invocation')
    r['purpose']=P03.get(i) or P04.get(i) or r['purpose']
    if i in NOTE: r['note']=NOTE[i]
    if i=='D01':
        f='results/dca_A/MFDCA_apc_fn_scores_subA.trim.txt'
        r['outputs']=[{'path':f,'sha256':hashlib.sha256(open(f,'rb').read()).hexdigest()}]
    for k in ('inputs','outputs'):
        r[k]=[o for o in r[k] if o['path']!='null' and os.path.exists(o['path'])]
    recs.append(r)
json.dump(recs,open('execution_log.json','w'),indent=1)
miss=[]
for r in recs:
    for p in [r['stdout_path'],r['stderr_path']]+[x['path'] for x in r['inputs']+r['outputs']]:
        if not os.path.exists(p): miss.append((r['id'],p))
print(len(recs),'records; missing retained files:',miss)
