import sys,torch,time
import esm
from esm import pretrained
ids=sys.argv[1:]
seqs={}
k=None
for l in open('data/refs.fasta'):
    l=l.strip()
    if l.startswith('>'):k=l[1:];seqs[k]=''
    else:seqs[k]+=l
model=pretrained.esmfold_v1().eval().cuda()
model.set_chunk_size(128)
import os; os.makedirs('pred',exist_ok=True)
for i in ids:
    with torch.no_grad(): out=model.infer_pdb(seqs[i])
    fn='pred/'+i.split('|')[0]+'.esmfold.pdb'; open(fn,'w').write(out)
    print(i,len(seqs[i]),fn,flush=True)
print('torch',torch.__version__,'esm',getattr(esm,'__version__','?'))
