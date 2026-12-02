import json,glob,os
ORDER=['V01','V02','V03','A01','A02','A03','A04','S01','S02','S03','H01','H02','S04','S05','S06','C01','D01','D02']
VER={'/home/hew/anaconda3/envs/bioflow_pydca/bin/mfdca':'pydca CLI (mfdca); the binary prints no version string, `mfdca --help` output retained at logs/C01.stdout.txt',
     '/home/hew/anaconda3/envs/bioflow_mafft/bin/mafft':'v7.526 (2024/Apr/26)  [observed: `mafft --version` -> v7.526 (2024/Apr/26)]',
     '/home/hew/anaconda3/envs/bioflow_hmmer/bin/hmmbuild':'HMMER 3.4 (Aug 2023)  [observed: `hmmbuild -h` header line]',
     '/home/hew/anaconda3/bin/python':'Python 3.11.7 (main, Dec 15 2023, 18:12:31) [GCC 11.2.0]; numpy 1.26.4; scipy 1.15.0; pandas 2.1.4  [observed]'}
PURP={'V01':'execution_log.json','V02':'execution_log.json','V03':'execution_log.json',
 'A01':'alignment_manifest.json','A02':'alignment_manifest.json','A03':'alignment_manifest.json','A04':'alignment_manifest.json',
 'S01':'column_scores.tsv','S02':'nominated_regions.json','S03':'alignment_manifest.json',
 'H01':'dx03_could_not_determine.json','H02':'dx03_could_not_determine.json','S04':'dx03_could_not_determine.json',
 'S05':'nominated_regions.json','S06':'nominated_regions.json','C01':'dx03_could_not_determine.json','D01':'dx03_could_not_determine.json','D02':'dx03_could_not_determine.json'}
NOTE={'A03':'FAILED, exit 127. The intended G-INS-i (--globalpair) alignment was never executed: the shell variable holding the MAFFT path was not set inside this backgrounded subshell, so the argument vector was passed to a non-existent command. Retained as a real negative; no number in any artifact derives from it.',
 'H01':'hmmbuild on the subfamily-A sub-alignment. Reported EFFN 2.039032 for NSEQ 322.',
 'H02':'hmmbuild on the subfamily-B sub-alignment. Reported EFFN 5.858353 for NSEQ 167.',
 'D01':'mean-field DCA actually executed on the 513 retained columns of the subfamily-A alignment; produced 131328 scored pairs.','D02':'Per-position coupling summary; the nominated segment is NOT enriched (p=1.0).','S04':'HMMER profile-model differential statistic. Returned best window refA 218-238, which does NOT overlap the nominated span; recorded as a measured negative in dx03_could_not_determine.json.'}
recs=[]
for i in ORDER:
    p='logs/%s.rec.json'%i
    if not os.path.exists(p): continue
    r=json.load(open(p))
    r['version']=VER.get(r['binary'],'not reported by this invocation')
    r['purpose']=PURP.get(i,r['purpose'])
    if i in NOTE: r['note']=NOTE[i]
    if i=='D01':
        r['outputs']=[{'path':'results/dca_A/MFDCA_apc_fn_scores_subA.trim.txt',
                       'sha256':__import__('hashlib').sha256(open('results/dca_A/MFDCA_apc_fn_scores_subA.trim.txt','rb').read()).hexdigest()}]
        r['note']=(r.get('note','')+' NOTE: the output path recorded at launch (results/mfdca_A.txt) was never created; pydca writes to --output_dir. The real retained output is the file listed above.').strip()
    r['outputs']=[o for o in r['outputs'] if o['path']!='null' and os.path.exists(o['path'])]
    r['inputs']=[o for o in r['inputs'] if o['path']!='null' and os.path.exists(o['path'])]
    recs.append(r)
json.dump(recs,open('execution_log.json','w'),indent=1)
print(len(recs),'records',[r['id'] for r in recs])
