"""Per-residue structural features. Writes aln/struct_feat.json"""
import sys, json, numpy as np
sys.path.insert(0,'scripts'); from pdbio import *
DNA={'DA','DC','DG','DT','DU','A','C','G','U','T','BRU','5BU','DI'}
def load(pid):
    sr,db,at,het,r=parse(f'data/pdb/{pid}.pdb')
    prot={k:v for k,v in at.items() if v['resn'] in T3}; nuc={k:v for k,v in at.items() if v['resn'] in DNA}
    return sr,db,at,prot,nuc
def xyz(v): return np.array([a[:3] for a in v['atoms'].values()])
def Mread(a,b):
    M=np.array([[float(x) for x in l.split()[1:]] for l in open(f'tm/{a}_{b}.mat') if l.strip()[:1] in '012' and len(l.split())==5 and l.split()[0] in '012'])
    return M[:,0],M[:,1:]
out={}
# --- substrate distance per residue (min heavy atom - nucleic heavy atom), chain A protein
DNAS=['4I27','4I2A','4QZ8','5D46','4M04','5TWP','7KSS','4YCX','2IHM']
dist={}; contact={}
for pid in DNAS:
    sr,db,at,prot,nuc=load(pid); N=np.vstack([xyz(v) for v in nuc.values()])
    d={}
    for k,v in prot.items():
        if k[0]!='A': continue
        P=xyz(v); d[k[1]]=float(np.sqrt(((P[:,None,:]-N[None,:,:])**2).sum(-1)).min())
    dist[pid]=d
out['dist']=dist
# --- B-factor z per structure (CA) and resolved sets
bz={}; resolved={}
for pid in ['4I27','4I2A','4QZ8','5D46','1JMS','4M04','5TWP','7KSS','4YCX','4LZD','2IHM']:
    sr,db,at,prot,nuc=load(pid); b={k[1]:v['atoms']['CA'][3] for k,v in prot.items() if k[0]=='A' and 'CA' in v['atoms']}
    arr=np.array(list(b.values())); bz[pid]={n:float((x-arr.mean())/arr.std()) for n,x in b.items()}; resolved[pid]=sorted(b)
out['bz']=bz; out['resolved']=resolved
# --- occlusion: transplant template(+downstream) strands of a Pol mu complex into a target frame
def transplant(src,dst,chains):
    """DNA of `src` placed in frame of `dst`; TMalign pair file is dst_src (dst moved onto src) or src_dst"""
    import os
    if os.path.exists(f'tm/{dst}_{src}.mat'):
        t,U=Mread(dst,src); f=lambda Y:(Y-t)@U          # X=U^T(Y-t)  (rows: (Y-t) U)
    else:
        t,U=Mread(src,dst); f=lambda X:X@U.T+t           # src moved onto dst
    sr,db,at,prot,nuc=load(src)
    pts=[f(xyz(v)) for k,v in nuc.items() if k[0] in chains]
    return np.vstack(pts)
def clashes(dst,D,thr):
    sr,db,at,prot,nuc=load(dst); res={}
    for k,v in prot.items():
        if k[0]!='A': continue
        P=xyz(v); dm=np.sqrt(((P[:,None,:]-D[None,:,:])**2).sum(-1)); res[k[1]]=[float(dm.min()),int((dm<thr).sum())]
    return res
occ={}
TARGETS=['4QZ8','4I27','4I2A','5D46']
for tgt in TARGETS:
    D=transplant('4M04',tgt,'TD'); occ['PolmuDNA_into_'+tgt]=clashes(tgt,D,3.0)    # template (T)+downstream (D) strand of human Pol mu
for tgt,src in [('4M04','7KSS'),('4M04','5TWP'),('4M04','2IHM'),('5TWP','4M04'),('7KSS','4M04')]:
    D=transplant(src,tgt,'TD'); occ[f'null_{src}_DNA_into_{tgt}']=clashes(tgt,D,3.0)
out['occ']=occ
json.dump(out,open('aln/struct_feat.json','w'))
print({k:len(v) for k,v in occ.items()})
