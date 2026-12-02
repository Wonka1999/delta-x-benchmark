import json, glob, os, re, numpy as np, warnings
warnings.filterwarnings('ignore')
from Bio.PDB import PDBParser
from Bio import Align
RM=json.load(open('chains/resmap.json'))
def rd(p):
    n=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s.append('')
        elif l: s[-1]+=l
    return dict(zip(n,s))
refs=rd('data/refs.fasta'); mP=refs['mPolmu|Q9JIW4']; hP=refs['hPolmu|Q9NP87']
al=Align.PairwiseAligner(); al.mode='global'; al.match_score=2; al.mismatch_score=-1; al.open_gap_score=-6; al.extend_gap_score=-1
a=al.align(mP,hP)[0]; m2h={}
for (s1,e1),(s2,e2) in zip(*a.aligned):
    for k in range(e1-s1): m2h[s1+k+1]=s2+k+1
d=np.load('work_aln/localpair.cs.npz'); pA=d['pA']; pB=d['pB']
A2B={};B2A={}
for c in range(len(pA)):
    if pA[c]>0 and pB[c]>0: A2B[int(pA[c])]=int(pB[c]); B2A[int(pB[c])]=int(pA[c])
def kind(x): return 'TdT' if x in ('1JMS','4I27','4I2A','4QZ8','5D49','6GO5') else 'Polmu'
def ca(pid):
    st=PDBParser(QUIET=True).get_structure(pid,f'chains/{pid}_A.pdb')[0]['A']
    return np.array([r['CA'].coord for r in st])
rows=['\t'.join(['pair_id','pdb1','pdb2','pair_class','refA_position_mTdT_P09838','refB_position_hPolmu_Q9NP87','resname1','resname2','deviation_angstrom','alignment_exec_log_id'])]
meta=[]
for f in sorted(glob.glob('logs/S_*.stdout')):
    pid=os.path.basename(f)[:-7]; _,a_,b_=pid.split('_'); txt=open(f).read().splitlines()
    k=[i for i,l in enumerate(txt) if l.startswith('(":"')][0]; s1,s2=txt[k+1],txt[k+3]
    tm1=float(re.search(r'TM-score= ([\d.]+) \(normalized by length of Structure_1',open(f).read()).group(1)); tm2=float(re.search(r'TM-score= ([\d.]+) \(normalized by length of Structure_2',open(f).read()).group(1))
    rm=float(re.search(r'RMSD=\s*([\d.]+)',open(f).read()).group(1))
    M=[l.split() for l in open(f'sup/{pid}.mat') if re.match(r'\s*[012]\s',l)]; M=np.array([[float(x) for x in r[1:]] for r in M]); t=M[:,0]; U=M[:,1:]
    X1=ca(f'{a_}'.strip()+''); X2=ca(b_); 
    X1=(U@X1.T).T+t
    r1=RM[f'{a_}_A']; r2=RM[f'{b_}_A']; assert len(s1.replace('-',''))==len(r1) and len(s2.replace('-',''))==len(r2),(pid,len(s1.replace('-','')),len(r1),len(s2.replace('-','')),len(r2))
    i1=i2=0; cls=('cross_subfamily' if kind(a_)!=kind(b_) else ('same_protein_TdT' if kind(a_)=='TdT' else ('same_protein_Polmu_cross_species' if '2IHM' in (a_,b_) else 'same_protein_Polmu_same_species')))
    n=0
    for c1,c2 in zip(s1,s2):
        if c1!='-' and c2!='-':
            dev=float(np.linalg.norm(X1[i1]-X2[i2])); p1=r1[i1][3]; p2=r2[i2][3]
            # native positions then map to the other frame
            def frames(pdb,p):
                if p is None: return None,None
                if kind(pdb)=='TdT': return p,A2B.get(p)
                if pdb=='2IHM': p=m2h.get(p)
                return (B2A.get(p) if p else None),p
            fa1,fb1=frames(a_,p1); fa2,fb2=frames(b_,p2)
            fa=fa1 if fa1 else fa2; fb=fb1 if fb1 else fb2
            if kind(a_)!=kind(b_): fa=p1 if kind(a_)=='TdT' else p2; fb=fb1 if kind(a_)=='Polmu' else fb2
            rows.append('\t'.join([pid,a_,b_,cls,str(fa) if fa else 'NA',str(fb) if fb else 'NA',r1[i1][2],r2[i2][2],f'{dev:.3f}',f'execution_log.json#{pid}'])); n+=1
        if c1!='-': i1+=1
        if c2!='-': i2+=1
    meta.append(dict(pair=pid,cls=cls,n_aligned=n,tm1=tm1,tm2=tm2,rmsd=rm))
open('superposition.tsv','w').write('\n'.join(rows)+'\n'); json.dump(meta,open('sup/pairs_meta.json','w'),indent=1)
for m in meta: print(m['pair'],m['cls'],m['n_aligned'],m['tm1'],m['tm2'],m['rmsd'])
