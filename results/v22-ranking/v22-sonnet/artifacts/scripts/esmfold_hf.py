import sys,os,torch,transformers
from transformers import AutoTokenizer, EsmForProteinFolding
from transformers.models.esm.openfold_utils.protein import to_pdb, Protein as OFProtein
from transformers.models.esm.openfold_utils.feats import atom14_to_atom37
os.environ['HF_HUB_OFFLINE']='1'
seqs={};k=None
for l in open('data/refs.fasta'):
    l=l.strip()
    if l.startswith('>'):k=l[1:];seqs[k]=''
    else:seqs[k]+=l
tok=AutoTokenizer.from_pretrained('facebook/esmfold_v1'); model=EsmForProteinFolding.from_pretrained('facebook/esmfold_v1',low_cpu_mem_usage=True).cuda().eval()
model.esm=model.esm.half(); model.trunk.set_chunk_size(64)
os.makedirs('pred',exist_ok=True)
for i in sys.argv[1:]:
    ids=tok([seqs[i]],return_tensors='pt',add_special_tokens=False)['input_ids'].cuda()
    with torch.no_grad(): out=model(ids)
    final=atom14_to_atom37(out['positions'][-1],out)
    out={k:v.to('cpu').numpy() for k,v in out.items()}; final=final.cpu().numpy()
    import numpy as np
    pred=OFProtein(aatype=out['aatype'][0],atom_positions=final[0],atom_mask=out['atom37_atom_exists'][0],residue_index=out['residue_index'][0]+1,
        b_factors=(out['plddt'][0]*100) if out['plddt'].max()<=1.01 else out['plddt'][0],chain_index=np.zeros(len(seqs[i]),dtype=int))
    fn='pred/'+i.split('|')[0]+'.esmfold.pdb'; open(fn,'w').write(to_pdb(pred))
    print(i,len(seqs[i]),fn,'mean_plddt',float(out['plddt'][0].mean()),flush=True)
print('torch',torch.__version__,'transformers',transformers.__version__)
