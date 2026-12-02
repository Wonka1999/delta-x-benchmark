import sys,json,numpy as np
sys.path.insert(0,'run'); from tmpair import ca,heavy,mat
def xf(atoms,t,u): return [(r,n,t+u.dot(x)) for r,n,x in atoms]
def mind(A,B):
    if not A or not B: return None,None,0
    PA=np.array([a[2] for a in A]); PB=np.array([b[2] for b in B])
    D=np.linalg.norm(PA[:,None,:]-PB[None,:,:],axis=2)
    i,j=np.unravel_index(D.argmin(),D.shape)
    return float(D.min()),(A[i][0],A[i][1],B[j][0],B[j][1]),int((D<4.0).sum())
def sel(atoms,lo,hi): return [a for a in atoms if lo<=a[0]<=hi]
out={}
# ---- native substrate distances ----
NAT={
 'mTdT_4I27_loop_to_ssDNA':('dx04/pdb/4I27_A.pdb',378,398,['dx04/pdb/4I27_C_dna.pdb']),
 'hPolmu_7CO6_loop_to_DNA':('dx04/pdb/7CO6_A.pdb',363,382,['dx04/pdb/7CO6_T_dna.pdb','dx04/pdb/7CO6_P_dna.pdb','dx04/pdb/7CO6_D_dna.pdb']),
 'hPolmu_7CO6_loop_to_template_only':('dx04/pdb/7CO6_A.pdb',363,382,['dx04/pdb/7CO6_T_dna.pdb']),
 'mPolmu_2IHM_loop_to_template':('dx04/pdb/2IHM_A.pdb',363,384,['dx04/pdb/2IHM_T_dna.pdb']),
 'chimera_6GO5_polmuloop_to_DNA':('dx04/pdb/6GO5_A.pdb',363,394,['dx04/pdb/6GO5_H_dna.pdb','dx04/pdb/6GO5_F_dna.pdb','dx04/pdb/6GO5_G_dna.pdb']),
 'mTdT_4QZ9_loop_to_DNA':('dx04/pdb/4QZ9_A.pdb',378,398,['dx04/pdb/4QZ9_T_dna.pdb','dx04/pdb/4QZ9_D_dna.pdb']),
}
for k,(p,lo,hi,dnas) in NAT.items():
    A=sel(heavy(p),lo,hi); B=[]
    for dp in dnas: B+=heavy(dp)
    d,pr,nc=mind(A,B)
    out[k]={'min_dist_A':d,'closest':pr,'n_contacts_lt4A':nc,'n_span_atoms':len(A),'span':[lo,hi],'protein':p,'dna':dnas}
# ---- occlusion: transplant into the Pol-mu templated frame (7CO6) ----
t,u=mat('dx04/results/T01.mat')               # 4I27 -> 7CO6
tdt=xf(heavy('dx04/pdb/4I27_A.pdb'),t,u)
T=heavy('dx04/pdb/7CO6_T_dna.pdb'); P=heavy('dx04/pdb/7CO6_P_dna.pdb'); D=heavy('dx04/pdb/7CO6_D_dna.pdb')
ALL=T+P+D
for lab,lo,hi in [('TdT_loop_378_398',378,398),('TdT_loop_378_392_ordered',378,392)]:
    d,pr,nc=mind(sel(tdt,lo,hi),T)
    da,pra,nca=mind(sel(tdt,lo,hi),ALL)
    out['OCCL_%s_vs_7CO6_template'%lab]={'min_dist_A':d,'closest':pr,'n_clash_lt4A':nc,
       'min_dist_allDNA_A':da,'n_clash_allDNA_lt4A':nca,'n_span_atoms':len(sel(tdt,lo,hi))}
d,pr,nc=mind(sel(heavy('dx04/pdb/7CO6_A.pdb'),363,382),T)
da,pra,nca=mind(sel(heavy('dx04/pdb/7CO6_A.pdb'),363,382),ALL)
out['OCCL_hPolmu_own_loop_vs_7CO6_template']={'min_dist_A':d,'closest':pr,'n_clash_lt4A':nc,'min_dist_allDNA_A':da,'n_clash_allDNA_lt4A':nca,'n_span_atoms':len(sel(heavy('dx04/pdb/7CO6_A.pdb'),363,382))}
t4,u4=mat('dx04/results/T04.mat')             # 2IHM -> 7CO6
mp=xf(heavy('dx04/pdb/2IHM_A.pdb'),t4,u4)
d,pr,nc=mind(sel(mp,363,384),T); da,_,nca=mind(sel(mp,363,384),ALL)
out['OCCL_mPolmu_2IHM_loop_vs_7CO6_template']={'min_dist_A':d,'closest':pr,'n_clash_lt4A':nc,'min_dist_allDNA_A':da,'n_clash_allDNA_lt4A':nca,'n_span_atoms':len(sel(mp,363,384))}
t5,u5=mat('dx04/results/T05.mat')             # 4I27 -> 6GO5 (not needed for template frame) 
# control: whole-protein closest approach to template, to show the frame is sane
d,_,_=mind(xf(heavy('dx04/pdb/4I27_A.pdb'),t,u),T); out['CTRL_TdT_whole_vs_template']={'min_dist_A':d}
d,_,_=mind(heavy('dx04/pdb/7CO6_A.pdb'),T); out['CTRL_hPolmu_whole_vs_template']={'min_dist_A':d}
json.dump(out,open(sys.argv[1],'w'),indent=1)
for k,v in out.items(): print(k,json.dumps(v))
