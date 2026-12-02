import sys,json
md=json.load(open('dx04/results/pdblist.json')); sr=json.load(open('dx04/results/seqres.json'))
tdt=md['P09838']['seq']; pmu=md['Q9JIW4']['seq']
out={}
for pid in ['6GO3','6GO5','4I27']:
    S=sr[pid]['A']['seqres_seq']
    r={}
    for lab,sub in [('mTdT_378_408',tdt[377:408]),('mTdT_373_377',tdt[372:377]),('mTdT_409_420',tdt[408:420]),('mPolmu_363_394',pmu[362:394])]:
        r[lab]={'seq':sub,'found_in_seqres':S.find(sub)>=0}
    out[pid]=r
    print(pid,json.dumps({k:v['found_in_seqres'] for k,v in r.items()}))
print('mTdT 378-408 :',tdt[377:408]); print('mPolmu 363-394:',pmu[362:394])
json.dump(out,open(sys.argv[1],'w'),indent=1)
