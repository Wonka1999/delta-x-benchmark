import sys,json,numpy as np
sys.path.insert(0,'run'); from tmpair import heavy,mat
def xf(a,t,u): return [(r,n,t+u.dot(x)) for r,n,x in a]
def sel(a,lo,hi): return [x for x in a if lo<=x[0]<=hi]
def mind(A,B,cut=4.0):
    if not A or not B: return None,None,0,0
    PA=np.array([a[2] for a in A]); PB=np.array([b[2] for b in B])
    D=np.linalg.norm(PA[:,None,:]-PB[None,:,:],axis=2)
    i,j=np.unravel_index(D.argmin(),D.shape)
    return float(D.min()),[A[i][0],A[i][1],B[j][0],B[j][1]],int((D<cut).sum()),int((D.min(axis=1)<cut).sum())
o={}
t,u=mat('dx04/results/T05.mat')     # 4I27 -> 6GO5
tdt=xf(heavy('dx04/pdb/4I27_A.pdb'),t,u)
H=heavy('dx04/pdb/6GO5_H_dna.pdb'); chim=heavy('dx04/pdb/6GO5_A.pdb')
allD=H+heavy('dx04/pdb/6GO5_F_dna.pdb')+heavy('dx04/pdb/6GO5_G_dna.pdb')
for lab,A,lo,hi,note in [
  ('wtTdT_loop1_378_398_into_chimera_frame',tdt,378,398,'wild-type mouse TdT Loop1 placed in the chimera ternary frame'),
  ('wtTdT_loop1_378_392_ordered',tdt,378,392,'ordered part only (393-396 disordered in 4I27)'),
  ('chimera_polmu_loop_378_409_native',chim,378,409,'the Pol mu loop as built in the chimera, native coordinates'),
  ('wtTdT_flank_370_377_into_chimera_frame',tdt,370,377,'TdT scaffold immediately N-terminal to Loop1: negative control'),
  ('wtTdT_catalytic_D343_D345_D434',tdt,343,345,'catalytic aspartates: positive control, must sit near the primer terminus')]:
    d,cl,nc,nres=mind(sel(A,lo,hi),H)
    da,cla,nca,nresa=mind(sel(A,lo,hi),allD)
    o[lab]={'span':[lo,hi],'n_atoms':len(sel(A,lo,hi)),
            'min_dist_template_A':d,'closest_template':cl,'atom_pairs_lt4A_template':nc,'residues_lt4A_template':nres,
            'min_dist_allDNA_A':da,'atom_pairs_lt4A_allDNA':nca,'residues_lt4A_allDNA':nresa,'note':note}
# replicate on chain B / N
t2,u2=mat('dx04/results/T09.mat') if False else (None,None)
json.dump(o,open(sys.argv[1],'w'),indent=1)
for k,v in o.items(): print(k,json.dumps(v))
