import sys,torch
sys.path.insert(0,'scripts')
from pdbparse import refs
from transformers import AutoTokenizer, EsmForProteinFolding
torch.manual_seed(20261201)
R=refs()
tok=AutoTokenizer.from_pretrained('facebook/esmfold_v1',local_files_only=True)
m=EsmForProteinFolding.from_pretrained('facebook/esmfold_v1',low_cpu_mem_usage=True,local_files_only=True).cuda().eval()
m.trunk.set_chunk_size(64)
for name in ('mTdT','hTdT','bTdT','hPolmu','mPolmu'):
    if name not in R: continue
    with torch.no_grad(): pdb=m.infer_pdb(R[name])
    open('pred/%s.pdb'%name,'w').write(pdb);print(name,len(R[name]),'done',flush=True)
