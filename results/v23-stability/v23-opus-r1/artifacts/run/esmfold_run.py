import sys,json,os,torch
seed=int(sys.argv[1]); torch.manual_seed(seed)
import esm
md=json.load(open('dx04/results/pdblist.json'))
jobs={'mTdT_P09838_132_510':md['P09838']['seq'][131:510],
      'hPolmu_Q9NP87_132_494':md['Q9NP87']['seq'][131:494]}
model=esm.pretrained.esmfold_v1().eval().cuda()
model.set_chunk_size(128)
os.makedirs('dx04/pred',exist_ok=True)
for name,seq in jobs.items():
    with torch.no_grad(): pdb=model.infer_pdb(seq)
    open('dx04/pred/%s.pdb'%name,'w').write(pdb)
    pl=[float(l[60:66]) for l in pdb.split('\n') if l.startswith('ATOM') and l[12:16].strip()=='CA']
    print(name,'len',len(seq),'mean_pLDDT %.2f'%(sum(pl)/len(pl)))
