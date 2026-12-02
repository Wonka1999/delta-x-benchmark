import numpy as np,sys,pickle
sys.path.insert(0,'scripts')
from pdbparse import *
NUC={'DA','DC','DG','DT','DU','A','C','G','U','8OG','BRU','DI'}
def smooth_runs(mp,minrun=4):
    """mp: list index->ref idx or -1; drop aligned runs shorter than minrun (linker/tag residues)"""
    out=[-1]*len(mp);i=0;n=len(mp)
    runs=[];cur=[]
    for i,j in enumerate(mp):
        if j>=0 and (not cur or (j==mp[cur[-1]]+1 and i==cur[-1]+1)): cur.append(i)
        elif j>=0:
            runs.append(cur);cur=[i]
        else:
            if cur: runs.append(cur);cur=[]
    if cur: runs.append(cur)
    for r in runs:
        if len(r)>=minrun:
            for i in r: out[i]=mp[i]
    return out
def load_struct(path,chain,refseq):
    seq,obs=parse(path,chain)
    os_=''.join(T3.get(o[0],'X') for o in obs)
    ms=smooth_runs(nw(seq,refseq))
    o2s=nw(os_,seq)   # observed residues are a subsequence of SEQRES: map them there, then SEQRES -> reference
    mo=[(ms[j] if j>=0 else -1) for j in o2s]
    ca={};bf={}
    for i,j in enumerate(mo):
        if j>=0: ca[j+1]=np.array(obs[i][3:6]);bf[j+1]=obs[i][6]
    inseq={j+1 for j in ms if j>=0}
    # all heavy atoms of the protein chain and nucleic acid atoms, with ref numbering by author resnum
    resmap={}
    for i,j in enumerate(mo):
        if j>=0: resmap[(obs[i][1],obs[i][2])]=j+1
    prot=[];nuc=[]
    for l in open(path):
        if l[:6] not in ('ATOM  ','HETATM'): continue
        rn=l[17:20].strip();xyz=np.array([float(l[30:38]),float(l[38:46]),float(l[46:54])]);el=l[76:78].strip() or l[12:14].strip()
        if el=='H': continue
        if rn in NUC: nuc.append(xyz)
        elif l[21]==chain and l[:6]=='ATOM  ':
            k=(int(l[22:26]),l[26].strip())
            if k in resmap: prot.append((resmap[k],xyz))
    return {'ca':ca,'bf':bf,'inseq':inseq,'seqlen':len(seq),'nlen':len(obs),'prot':prot,'nuc':np.array(nuc) if nuc else np.zeros((0,3))}
def kabsch(P,Q):
    pc,qc=P.mean(0),Q.mean(0);H=(P-pc).T@(Q-qc);U,S,Vt=np.linalg.svd(H);d=np.sign(np.linalg.det(Vt.T@U.T))
    D=np.diag([1,1,d]);Rm=Vt.T@D@U.T;return Rm,pc,qc
def superpose(P,Q,keep=0.7,iters=8):
    """fit P onto Q with iterative trimming; returns per-pair distance, in-core mask"""
    idx=np.arange(len(P))
    for _ in range(iters):
        Rm,pc,qc=kabsch(P[idx],Q[idx]);Pt=(P-pc)@Rm.T+qc;d=np.linalg.norm(Pt-Q,axis=1)
        n=max(10,int(keep*len(P)));new=np.argsort(d)[:n]
        if set(new)==set(idx): break
        idx=new
    core=np.zeros(len(P),bool);core[idx]=True
    return d,core,float(np.sqrt((d[core]**2).mean()))
def crossmap():
    from common import load,refrows,refpos
    names,grp,mat,d=load('aln/linsi.fasta');ia,ib=refrows(names);pa,pb=refpos(mat[ia]),refpos(mat[ib])
    return {int(a):int(b) for a,b in zip(pa,pb) if a>0 and b>0}
