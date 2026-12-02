import sys, torch, json
sys.path.insert(0,'scripts'); from pdbio import readfa
from transformers import EsmForProteinFolding, AutoTokenizer
torch.manual_seed(0)
refs=readfa('data/refs.fasta')
tok=AutoTokenizer.from_pretrained('facebook/esmfold_v1',local_files_only=True)
m=EsmForProteinFolding.from_pretrained('facebook/esmfold_v1',local_files_only=True).cuda().eval()
m.esm=m.esm.half()
for k,name in [('mTdT|P09838','mTdT'),('hPolmu|Q9NP87','hPolmu'),('mPolmu|Q9JIW4','mPolmu'),('hTdT|P04053','hTdT')]:
    if k not in refs: continue
    inp=tok([refs[k]],return_tensors='pt',add_special_tokens=False)['input_ids'].cuda()
    with torch.no_grad(): out=m(inp)
    pdb=m.output_to_pdb(out)[0]; open(f'pred/{name}_esmfold.pdb','w').write(pdb)
    pl=out['plddt'][0].cpu()  # (L,37)
    print(name,len(refs[k]),'mean pLDDT',float(out['plddt'].mean()),'ptm',float(out['ptm']))
