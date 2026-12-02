import torch, time
from transformers import AutoTokenizer, EsmForProteinFolding
from transformers.models.esm.openfold_utils.protein import to_pdb, Protein as OFProtein
from transformers.models.esm.openfold_utils.feats import atom14_to_atom37
def rd(p):
    n=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s.append('')
        elif l: s[-1]+=l
    return dict(zip(n,s))
refs=rd('data/refs.fasta')
t=time.time(); tok=AutoTokenizer.from_pretrained('facebook/esmfold_v1'); model=EsmForProteinFolding.from_pretrained('facebook/esmfold_v1',low_cpu_mem_usage=True).cuda().eval(); print('loaded',time.time()-t,flush=True)
def to_pdb_str(out):
    final=atom14_to_atom37(out['positions'][-1],out); out={k:v.to('cpu').numpy() for k,v in out.items()}; final=final.cpu().numpy()
    aa=out['aatype'][0]; pos=final[0]; mask=out['atom37_atom_exists'][0]; resid=out['residue_index'][0]+1; pl=out['plddt'][0]
    return to_pdb(OFProtein(aatype=aa,atom_positions=pos,atom_mask=mask,residue_index=resid,b_factors=pl,chain_index=None))
for name in ['mTdT|P09838','hTdT|P04053','hPolmu|Q9NP87','mPolmu|Q9JIW4']:
    torch.manual_seed(0)
    inp=tok([refs[name]],return_tensors='pt',add_special_tokens=False)['input_ids'].cuda()
    with torch.no_grad(): out=model(inp)
    open('pred/'+name.split('|')[0]+'.pdb','w').write(to_pdb_str(out)); print(name,len(refs[name]),'done mean pLDDT',float(out['plddt'].mean()),flush=True)
