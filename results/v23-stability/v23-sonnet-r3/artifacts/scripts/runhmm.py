import json,subprocess,sys
jobs=json.load(open('hmm/jobs.json'))
HB='/home/hew/anaconda3/envs/bioflow_hmmer/bin/hmmbuild'
PY='/home/hew/anaconda3/bin/python'
for j in jobs:
    r=subprocess.run([PY,'scripts/lg_cli.py','--purpose','nominated_regions.json','--version','HMMER 3.4 (Aug 2023)','--seed','20261201','--in','hmm/%s.sto'%j,'--out','hmm/%s.hmm'%j,'--','%s'%HB,'--amino','--cpu','4','--seed','20261201','-n',j,'hmm/%s.hmm'%j,'hmm/%s.sto'%j],capture_output=True,text=True)
    print(j,r.stdout.strip())
