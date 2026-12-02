import json,sys,numpy as np
rng=np.random.default_rng(int(sys.argv[1]))
def rd(p):
    d={};n=None;o=[]
    for l in open(p):
        l=l.rstrip()
        if l.startswith('>'): n=l[1:];d[n]=[];o.append(n)
        elif n: d[n].append(l)
    return {k:''.join(v).upper() for k,v in d.items()},o
aln,order=rd('out/aln_fftnsi.fasta'); g=json.load(open('out/groups.json'))
A=[n for n in order if g[n]=='A']; B=[n for n in order if g[n] in ('B','B_ref')]
OUT=[n for n in order if g[n]=='OUT']
print('outgroups:',OUT)
C0,C1=921,948
AAs='ACDEFGHIKLMNPQRSTVWY-'
def prof(rows):
    F=np.zeros((C1-C0+1,21))
    for n in rows:
        s=aln[n][C0:C1+1]
        for i,c in enumerate(s):
            j=AAs.find(c)
            if j<0: j=20
            F[i,j]+=1
    return F/F.sum(1,keepdims=True)
def jsd(P,Q):
    M=.5*(P+Q)
    def kl(X,Y):
        with np.errstate(divide='ignore',invalid='ignore'):
            t=X*np.log2(X/Y); t[~np.isfinite(t)]=0
        return t.sum(1)
    return .5*kl(P,M)+.5*kl(Q,M)
FA,FB,FO=prof(A),prof(B),prof(OUT)
dOA=jsd(FO,FA); dOB=jsd(FO,FB)
print('mean JSD outgroup-vs-A %.4f  outgroup-vs-B %.4f  diff(A-B) %.4f'%(dOA.mean(),dOB.mean(),dOA.mean()-dOB.mean()))
# column bootstrap
NB=10000; n=len(dOA)
bs=np.array([ (lambda i: dOA[i].mean()-dOB[i].mean())(rng.integers(0,n,n)) for _ in range(NB)])
frac=float((bs>0).mean())
print('bootstrap over %d segment columns: P(outgroup closer to B) = %.4f, 95%% CI of diff [%.4f, %.4f]'%(n,frac,np.quantile(bs,0.025),np.quantile(bs,0.975)))
# segment lengths and composition
KD={'A':1.8,'R':-4.5,'N':-3.5,'D':-3.5,'C':2.5,'Q':-3.5,'E':-3.5,'G':-0.4,'H':-3.2,'I':4.5,'L':3.8,'K':-3.9,'M':1.9,'F':2.8,'P':-1.6,'S':-0.8,'T':-0.7,'W':-0.9,'Y':-1.3,'V':4.2}
def seginfo(n):
    s=aln[n][C0:C1+1].replace('-','')
    return len(s), (np.mean([KD.get(c,0) for c in s]) if s else None), sum(1 for c in s if c in 'KR')-sum(1 for c in s if c in 'DE'), s
for n in OUT+['TDT|P09838|Mus_musculus','hPolmu|Q9NP87']:
    L,kd,ch,s=seginfo(n); print(' ',n,'len',L,'KD %.3f'%kd,'charge',ch,s)
lenA=np.array([len(aln[n][C0:C1+1].replace('-','')) for n in A],float)
lenB=np.array([len(aln[n][C0:C1+1].replace('-','')) for n in B],float)
lenO=np.array([len(aln[n][C0:C1+1].replace('-','')) for n in OUT],float)
kdA=np.array([np.mean([KD.get(c,0) for c in aln[n][C0:C1+1].replace('-','')]) for n in A])
kdB=np.array([np.mean([KD.get(c,0) for c in aln[n][C0:C1+1].replace('-','')]) for n in B])
kdO=np.array([np.mean([KD.get(c,0) for c in aln[n][C0:C1+1].replace('-','')]) for n in OUT])
print('len  A %.2f B %.2f OUT %s'%(lenA.mean(),lenB.mean(),lenO))
print('KD   A %.3f B %.3f OUT %s'%(kdA.mean(),kdB.mean(),np.round(kdO,3)))
# z of outgroup mean against each subfamily distribution
zA=(kdO.mean()-kdA.mean())/kdA.std(ddof=1); zB=(kdO.mean()-kdB.mean())/kdB.std(ddof=1)
print('outgroup KD z vs A %.2f, vs B %.2f'%(zA,zB))
res=dict(outgroups=OUT,n_outgroups=len(OUT),segment_columns=[C0+1,C1+1],
 mean_jsd_out_vs_A=float(dOA.mean()),mean_jsd_out_vs_B=float(dOB.mean()),
 diff_A_minus_B=float(dOA.mean()-dOB.mean()),bootstrap_frac_closer_to_B=frac,
 ci95=[float(np.quantile(bs,0.025)),float(np.quantile(bs,0.975))],n_boot=NB,
 len_A=float(lenA.mean()),len_B=float(lenB.mean()),len_out=[float(x) for x in lenO],
 kd_A=float(kdA.mean()),kd_B=float(kdB.mean()),kd_out=[float(x) for x in kdO],
 kd_z_vs_A=float(zA),kd_z_vs_B=float(zB),seed=int(sys.argv[1]))
json.dump(res,open('out/polarity.json','w'),indent=1)
