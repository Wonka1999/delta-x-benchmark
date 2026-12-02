# per-entry, per-protein-chain: coordinate vs SEQRES vs UniProt reference mapping
import sys, json, glob, os, re, warnings
warnings.filterwarnings('ignore')
from Bio.PDB import PDBParser
from Bio.SeqUtils import seq1
from Bio import Align
def rd(p):
    n=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s.append('')
        elif l: s[-1]+=l
    return dict(zip(n,s))
refs=rd('data/refs.fasta'); REF={'P09838':refs['mTdT|P09838'],'Q9NP87':refs['hPolmu|Q9NP87'],'Q9JIW4':refs['mPolmu|Q9JIW4']}
al=Align.PairwiseAligner(); al.mode='local'; al.match_score=2; al.mismatch_score=-1; al.open_gap_score=-5; al.extend_gap_score=-1
def amap(q,ref):
    best=al.align(ref,q)[0]; m={}   # query index (0-based) -> ref pos (1-based)
    for (rs,re_),(qs,qe) in zip(*best.aligned):
        for k in range(re_-rs): m[qs+k]=rs+k+1
    return m,best.score
cm={'MSE':'M','SEP':'S','TPO':'T','PTR':'Y','CSO':'C'}
out={}
for f in sorted(glob.glob('pdb/*.pdb')):
    pid=os.path.basename(f)[:4]; seqres={};dbref=[]
    for l in open(f):
        if l.startswith('SEQRES'):
            c=l[11]; seqres.setdefault(c,[]).extend(l[19:].split())
        if l.startswith('DBREF') and 'UNP' in l: dbref.append(l.rstrip())
    st=PDBParser(QUIET=True).get_structure(pid,f); mod=st[0]
    ent=dict(pdb=pid,dbref=dbref,chains={})
    for ch in mod:
        c=ch.id; sr=seqres.get(c,[])
        prot=[r for r in ch if r.id[0]==' ' or r.id[0].startswith('H_') and r.get_resname() in cm]
        prot=[r for r in prot if 'CA' in r]
        if len(sr)<50 or len(prot)<50: continue
        sq=''.join(cm.get(x,seq1(x)) if x in cm or True else 'X' for x in sr)
        cs=''.join(cm.get(r.get_resname(),seq1(r.get_resname())) for r in prot)
        refid=max(REF,key=lambda k:amap(cs,REF[k])[1]); ref=REF[refid]
        mS,sS=amap(sq,ref); mC,sC=amap(cs,ref)
        ent['chains'][c]=dict(ref=refid,seqres_len=len(sr),coord_n=len(prot),seqres_ref_positions=sorted(mS.values()),coord_ref_positions=sorted(mC.values()),
          coord_resnums={str(mC[i]):[prot[i].id[1],prot[i].id[2].strip()] for i in mC},score_seqres=sS,score_coord=sC,seqres_seq=sq,
          seqres_ref_first=min(mS.values()) if mS else None,seqres_ref_last=max(mS.values()) if mS else None)
    out[pid]=ent
json.dump(out,open('pdb/parsed.json','w'))
def rng(v):
    v=sorted(v); r=[];s=p=None
    for x in v:
        if s is None: s=p=x
        elif x==p+1: p=x
        else: r.append((s,p)); s=p=x
    if s is not None: r.append((s,p))
    return r
for pid,e in out.items():
    for c,d in e['chains'].items():
        print(pid,c,d['ref'],'SEQRES n=%d ref %s'%(d['seqres_len'],rng(d['seqres_ref_positions'])),'| coord ref',rng(d['coord_ref_positions']))
