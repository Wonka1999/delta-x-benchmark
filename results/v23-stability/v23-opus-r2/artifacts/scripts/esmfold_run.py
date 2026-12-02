import sys,os,torch,time
os.environ.setdefault('HF_HOME','./hf_cache')
from transformers import AutoTokenizer, EsmForProteinFolding
def rd(p):
    d={};n=None
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n=l[1:];d[n]=''
        elif n: d[n]+=l
    return d
R=rd('data/refs.fasta')
torch.manual_seed(0)
tok=AutoTokenizer.from_pretrained("facebook/esmfold_v1")
model=EsmForProteinFolding.from_pretrained("facebook/esmfold_v1",low_cpu_mem_usage=True)
model=model.cuda().eval()
model.esm=model.esm.half()
torch.backends.cuda.matmul.allow_tf32=True
for name,key in [('mTdT_P09838','mTdT|P09838'),('hPolmu_Q9NP87','hPolmu|Q9NP87')]:
    seq=R[key]; t0=time.time()
    with torch.no_grad():
        out=model.infer_pdb(seq)
    open('struct/pred_%s.pdb'%name,'w').write(out)
    print(name,len(seq),'sec',round(time.time()-t0,1),flush=True)
