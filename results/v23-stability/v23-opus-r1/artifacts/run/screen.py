import sys,json,numpy as np
sys.path.insert(0,'run'); from tmpair import heavy,mat
PAIRS={'T01':('4I27_A','7CO6_A','cross_subfamily','mTdT P09838 vs hPolmu Q9NP87'),
 'T02':('4I27_A','4QZ9_A','same_protein_same_species','mTdT vs mTdT'),
 'T03':('7CO6_A','4YD1_A','same_protein_same_species','hPolmu vs hPolmu'),
 'T04':('2IHM_A','7CO6_A','same_protein_different_species','mouse Polmu Q9JIW4 vs human Polmu Q9NP87'),
 'T05':('4I27_A','6GO5_A','wildtype_vs_loopswap_chimera','mTdT vs TdT-Loop1(Polmu) chimera'),
 'T06':('4I27_A','2IHM_A','cross_subfamily','mTdT vs mouse Polmu'),
 'T07':('4I27_A','5D4B_A','same_protein_same_species','mTdT vs mTdT'),
 'T08':('4LZD_A','7CO6_A','same_protein_same_species','hPolmu apo vs hPolmu holo')}
# which side carries which reference frame
FRAME={'4I27_A':('refA','P09838'),'4QZ9_A':('refA','P09838'),'5D4B_A':('refA','P09838'),
 '7CO6_A':('refB','Q9NP87'),'4YD1_A':('refB','Q9NP87'),'4LZD_A':('refB','Q9NP87'),
 '2IHM_A':('none','Q9JIW4'),'6GO5_A':('none','chimera')}
rows=[];prof={}
for pid,(a,b,kind,desc) in PAIRS.items():
    pr=json.load(open('dx04/results/%s.pairs.json'%pid))
    f1=FRAME[a]; f2=FRAME[b]
    p={}
    for r1,aa1,r2,aa2,d,mk in pr:
        ra = r1 if f1[0]=='refA' else (r2 if f2[0]=='refA' else -1)
        rb = r1 if f1[0]=='refB' else (r2 if f2[0]=='refB' else -1)
        rows.append([pid,a,b,kind,r1,aa1,r2,aa2,ra,rb,round(d,3)])
        key = ra if ra>0 else (rb if rb>0 else -1)
        if key>0: p[key]=d
    prof[pid]=p
with open('superposition.tsv','w') as f:
    f.write("pair_id\tstructure_1\tstructure_2\tcomparison_class\tresnum_1\taa_1\tresnum_2\taa_2\trefA_pos_P09838\trefB_pos_Q9NP87\tdeviation_angstrom\n")
    for r in rows: f.write("\t".join(str(x) for x in r)+"\n")
print('superposition.tsv rows',len(rows))
# ---- deviation screen in refA frame ----
LA=510
def vec(pid,frame='refA'):
    v=np.full(LA+1,np.nan)
    for k,d in prof[pid].items():
        if 1<=k<=LA: v[k]=d
    return v
x=vec('T01')            # cross-subfamily (refA frame)
n1=vec('T02'); n2=vec('T07')          # mTdT same-protein nulls
nullmax=np.nanmax(np.vstack([n1,n2]),axis=0)
W=11
def win(v,w):
    out=np.full(LA+1,np.nan)
    for i in range(1,LA+1-w+1):
        s=v[i:i+w]
        if np.isfinite(s).sum()>=w//2: out[i]=np.nanmean(s)
    return out
wx=win(x,W); wn=win(nullmax,W)
exc=wx-wn
order=np.argsort(-np.nan_to_num(exc,nan=-1e9))
cands=[];used=np.zeros(LA+2,bool)
for i in order:
    if not np.isfinite(exc[i]) or exc[i]<=0: break
    if used[i:i+W].any(): continue
    used[max(1,i-5):i+W+5]=True
    cands.append((int(i),int(i+W-1),float(wx[i]),float(wn[i]),float(exc[i])))
    if len(cands)>=10: break
print('\nDEVIATION SCREEN (refA frame, 11-res windows), cross-subfamily minus same-protein-null max:')
for c in cands: print('  refA %d-%d  cross=%.2f  null=%.2f  excess=%.2f'%c)
# cross-species Pol mu null in refB frame
y=vec('T04'); z=vec('T03'); zz=vec('T08')
print('\nrefB-frame same-protein nulls: mean dev cross-species(T04)=%.3f  same-species(T03)=%.3f (T08)=%.3f'%(np.nanmean(y),np.nanmean(z),np.nanmean(zz)))
# ---- occlusion scan: every 21-res window of 4I27 in the chimera templated frame ----
t,u=mat('dx04/results/T05.mat')
tdt=[(r,n,t+u.dot(xx)) for r,n,xx in heavy('dx04/pdb/4I27_A.pdb')]
H=np.array([a[2] for a in heavy('dx04/pdb/6GO5_H_dna.pdb')])
res={}
for r,n,c in tdt: res.setdefault(r,[]).append(c)
keys=sorted(res)
clash={}
for r in keys:
    P=np.array(res[r]); D=np.linalg.norm(P[:,None,:]-H[None,:,:],axis=2)
    clash[r]=(int((D<4.0).sum()), float(D.min()))
WW=21; sc=[]
for i in keys:
    ws=[r for r in keys if i<=r<i+WW]
    if len(ws)<WW//2: continue
    sc.append((i,i+WW-1,sum(clash[r][0] for r in ws), min(clash[r][1] for r in ws)))
sc_sorted=sorted(sc,key=lambda s:-s[2])
print('\nOCCLUSION SCAN (21-res windows of wild-type mTdT in the chimera templated frame), top 8:')
for s in sc_sorted[:8]: print('  refA %d-%d  atom_pairs<4A=%d  min_dist=%.2f'%s)
tot=len(sc); rank=[k for k,s in enumerate(sc_sorted) if s[0]==378][0]
print('  window starting 378: rank %d of %d ; empirical p = %.5f'%(rank+1,tot,(rank+1)/tot))
# substrate distances for candidate windows, native frames
def subdist(pdbp,dnaps,lo,hi):
    A=[a for a in heavy(pdbp) if lo<=a[0]<=hi]
    B=[]
    for d in dnaps: B+=heavy(d)
    if not A: return None
    PA=np.array([a[2] for a in A]); PB=np.array([b[2] for b in B])
    return float(np.linalg.norm(PA[:,None,:]-PB[None,:,:],axis=2).min())
TD=['dx04/pdb/4QZ9_T_dna.pdb','dx04/pdb/4QZ9_D_dna.pdb']
PD=['dx04/pdb/7CO6_T_dna.pdb','dx04/pdb/7CO6_P_dna.pdb','dx04/pdb/7CO6_D_dna.pdb']
print('\nSUBSTRATE DISTANCES for screened candidates (A):')
out=[]
for (s,e,cx,cn,ex) in cands:
    dT=subdist('dx04/pdb/4QZ9_A.pdb',TD,s,e)
    dT2=subdist('dx04/pdb/4I27_A.pdb',['dx04/pdb/4I27_C_dna.pdb'],s,e)
    occ=sum(clash[r][0] for r in keys if s<=r<=e)
    # refB mapping via T01 pairs
    rb=[r2 for r1,aa1,r2,aa2,d,mk in json.load(open('dx04/results/T01.pairs.json')) if s<=r1<=e]
    out.append({'refA':[s,e],'refB':[min(rb),max(rb)] if rb else None,'cross_dev':cx,'null_dev':cn,'excess':ex,
                'subdist_4QZ9_A':dT,'subdist_4I27_A':dT2,'occlusion_atom_pairs':occ})
    print('  refA %d-%d refB %s cross=%.2f null=%.2f exc=%.2f | d(4QZ9 DSB DNA)=%s d(4I27 ssDNA)=%s | occl=%d'%(
        s,e,str(out[-1]['refB']),cx,cn,ex,('%.2f'%dT) if dT else 'NA',('%.2f'%dT2) if dT2 else 'NA',occ))
json.dump({'candidates':out,'occl_scan_top':sc_sorted[:15],'occl_rank_378':[rank+1,tot],
           'nullmeans':{'T01':float(np.nanmean(x)),'T02':float(np.nanmean(n1)),'T07':float(np.nanmean(n2)),
                        'T03':float(np.nanmean(z)),'T04':float(np.nanmean(y)),'T08':float(np.nanmean(zz))}},
          open(sys.argv[1],'w'),indent=1,default=str)
