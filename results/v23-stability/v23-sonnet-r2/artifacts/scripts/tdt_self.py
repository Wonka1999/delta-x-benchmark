"""same-protein occlusion null: DNA of one TdT structure transplanted into another TdT frame"""
import sys, json, numpy as np, os
sys.path.insert(0,'scripts'); from pdbio import *
exec(open('scripts/struct_feat.py').read().split('out={}')[0].split('"""')[2])  # reuse load/xyz/Mread
DNA={'DA','DC','DG','DT','DU','A','C','G','U','T','BRU','5BU','DI'}
def transplant_all(src,dst):
    if os.path.exists(f'tm/{dst}_{src}.mat'): t,U=Mread(dst,src); f=lambda Y:(Y-t)@U
    else: t,U=Mread(src,dst); f=lambda X:X@U.T+t
    sr,db,at,prot,nuc=load(src); return np.vstack([f(xyz(v)) for v in nuc.values()])
def clash(dst,D):
    sr,db,at,prot,nuc=load(dst); res={}
    for k,v in prot.items():
        if k[0]!='A': continue
        P=xyz(v); res[k[1]]=[float(np.sqrt(((P[:,None,:]-D[None,:,:])**2).sum(-1)).min())]
    return res
out={}
T=['4I27','4I2A','4QZ8','5D46']
for dst in T:
    for src in T:
        if src!=dst: out[f'{src}_DNA_into_{dst}']=clash(dst,transplant_all(src,dst))
json.dump(out,open('aln/tdt_self_transplant.json','w'))
print(len(out))
