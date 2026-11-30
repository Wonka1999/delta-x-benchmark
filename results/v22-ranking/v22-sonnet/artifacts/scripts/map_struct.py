import json,glob,os,re
from Bio import Align
from Bio.Data.IUPACData import protein_letters_3to1 as t31
REFS={}
k=None
for l in open('data/refs.fasta'):
    l=l.strip()
    if l.startswith('>'): k=l[1:].split('|')[1]; REFS[k]=''
    else: REFS[k]+=l
ACC2NAME={'P09838':'mTdT','Q9NP87':'hPolmu','Q9JIW4':'mPolmu','P04053':'hTdT'}
al=Align.PairwiseAligner(); al.mode='global'; al.match_score=2; al.mismatch_score=-1; al.open_gap_score=-4; al.extend_gap_score=-0.5
al.target_end_gap_score=0; al.query_end_gap_score=0
def one(r): return t31.get(r.capitalize(),'X')
def amap(q,ref):
    """map query index -> ref index (0-based) via global alignment"""
    a=al.align(ref,q)[0]; m={}
    for (rs,re_),(qs,qe) in zip(*a.aligned):
        for i in range(re_-rs): m[qs+i]=rs+i
    return m
out={}
for f in sorted(glob.glob('pdb/*.pdb')):
    pid=os.path.basename(f)[:4]; lines=open(f).read().split('\n')
    if any(l.startswith('EXPDTA') and 'X-RAY' in l for l in lines)==False: continue
    dbacc={}; 
    for l in lines:
        if l.startswith('DBREF ') and l[26:32].strip()=='UNP': dbacc.setdefault(l[12],set()).add(l[33:41].strip())
    seqres={}
    for l in lines:
        if l.startswith('SEQRES'): seqres.setdefault(l[11],[]).extend(l[19:].split())
    atoms={}
    for l in lines:
        if l.startswith('ATOM  ') and l[12:16]==' CA ' and l[16] in ' A':
            atoms.setdefault(l[21],[]).append((l[22:27].strip(),l[17:20],float(l[30:38]),float(l[38:46]),float(l[46:54])))
    miss={}
    for l in lines:
        m=re.match(r'REMARK 465\s+([A-Z]{3})\s+(\S)\s+(-?\d+)([A-Z]?)\s*$',l)
        if m: miss.setdefault(m.group(2),[]).append((m.group(1),m.group(3)+m.group(4)))
    for ch,accs in dbacc.items():
        names=[ACC2NAME[a] for a in accs if a in ACC2NAME]
        if not names or ch not in seqres: continue
        refname='mTdT' if 'mTdT' in names else names[0]
        ref=REFS[{'mTdT':'P09838','hPolmu':'Q9NP87','mPolmu':'Q9JIW4','hTdT':'P04053'}[refname]]
        sq=''.join(one(r) for r in seqres[ch]); sm=amap(sq,ref)
        at=atoms.get(ch,[]); aq=''.join(one(r[1]) for r in at); am=amap(aq,ref) if aq else {}
        seqres_ref=sorted({v+1 for v in sm.values()}); coord={}
        mism=0
        for i,(rn,rt,x,y,z) in enumerate(at):
            if i in am:
                coord[am[i]+1]={'resseq':rn,'resname':rt,'xyz':[x,y,z]}
                if ref[am[i]]!=aq[i]: mism+=1
        numeq=sum(1 for rp,v in coord.items() if v['resseq']==str(rp)); 
        out[f'{pid}_{ch}']={'pdb':pid,'chain':ch,'ref':refname,'accs':sorted(accs),'n_seqres':len(sq),'seqres_ref_pos':seqres_ref,'n_coord':len(at),'coord_ref_pos':sorted(coord),
            'numbering_equal_to_ref':numeq,'n_mapped_coord':len(coord),'n_mismatch_vs_ref':mism,'n_seqres_mismatch':sum(1 for i,v in sm.items() if ref[v]!=sq[i]),'n_465':len(miss.get(ch,[])),'seqres_len_unaligned':len(sq)-len(sm)}
        # store coordinates separately
        out[f'{pid}_{ch}']['ca']={str(rp):v for rp,v in coord.items()}
json.dump(out,open('out5_map.json','w'))
for k,v in out.items():
    print(k,v['ref'],'seqres',v['n_seqres'],'cov',len(v['seqres_ref_pos']),'coord',v['n_coord'],'mapped',v['n_mapped_coord'],'numEq',v['numbering_equal_to_ref'],'mism',v['n_mismatch_vs_ref'],v['n_seqres_mismatch'],'unal',v['seqres_len_unaligned'])
