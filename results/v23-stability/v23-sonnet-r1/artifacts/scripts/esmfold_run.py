import sys, torch, time
def rd(p):
    n=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s.append('')
        elif l: s[-1]+=l
    return dict(zip(n,s))
refs=rd('data/refs.fasta')
import esm
t=time.time(); model=esm.pretrained.esmfold_v1(); model=model.eval().cuda(); print('loaded',time.time()-t,flush=True)
for name in ['mTdT|P09838','hTdT|P04053','hPolmu|Q9NP87','mPolmu|Q9JIW4']:
    torch.manual_seed(0)
    with torch.no_grad(): pdb=model.infer_pdb(refs[name])
    open('pred/'+name.split('|')[0]+'.pdb','w').write(pdb); print(name,len(refs[name]),'done',flush=True)
