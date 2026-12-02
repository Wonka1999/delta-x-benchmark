import numpy as np,json,sys
from scipy import stats
seed=int(sys.argv[1]); rng=np.random.default_rng(seed)
def rd(p):
    d={};n=None;o=[]
    for l in open(p):
        l=l.rstrip()
        if l.startswith('>'): n=l[1:]; d[n]=[];o.append(n)
        elif n: d[n].append(l)
    return {k:''.join(v).upper() for k,v in d.items()},o
aln,order=rd('out/aln_fftnsi.fasta'); g=json.load(open('out/groups.json'))
C0,C1=921,948   # 0-based inclusive region columns
A=[n for n in order if g[n]=='A']; B=[n for n in order if g[n] in ('B','B_ref')]
KD={'A':1.8,'R':-4.5,'N':-3.5,'D':-3.5,'C':2.5,'Q':-3.5,'E':-3.5,'G':-0.4,'H':-3.2,'I':4.5,
'L':3.8,'K':-3.9,'M':1.9,'F':2.8,'P':-1.6,'S':-0.8,'T':-0.7,'W':-0.9,'Y':-1.3,'V':4.2}
def seg(n): return aln[n][C0:C1+1].replace('-','')
def props(rows):
    out={'len':[],'charge':[],'kd':[],'arom':[],'pro':[],'gly':[]}
    for n in rows:
        s=seg(n); L=len(s)
        out['len'].append(L)
        if L==0: continue
        out['charge'].append(sum(1 for c in s if c in 'KR')-sum(1 for c in s if c in 'DE'))
        out['kd'].append(np.mean([KD.get(c,0) for c in s]))
        out['arom'].append(sum(1 for c in s if c in 'FWY')/L)
        out['pro'].append(sum(1 for c in s if c=='P')/L)
        out['gly'].append(sum(1 for c in s if c=='G')/L)
    return {k:np.array(v,dtype=float) for k,v in out.items()}
PA=props(A); PB=props(B)
def cliffs(x,y):
    # delta = P(x>y)-P(x<y)
    xs=np.sort(x); gt=0;lt=0
    for v in y:
        gt+=np.searchsorted(xs,v,'left'); lt+=len(xs)-np.searchsorted(xs,v,'right')
    n=len(x)*len(y)
    return (lt-gt)/n   # positive => x (A) greater
res={}
for k in PA:
    a,b=PA[k],PB[k]
    u=stats.mannwhitneyu(a,b,alternative='two-sided')
    d=cliffs(a,b)
    # permutation null for |cliffs delta|
    pool=np.concatenate([a,b]); na=len(a)
    nd=[]
    for _ in range(2000):
        p=rng.permutation(pool); nd.append(abs(cliffs(p[:na],p[na:])))
    nd=np.array(nd)
    # dispersion: sd and IQR; Levene test
    lev=stats.levene(a,b,center='median')
    res[k]=dict(nA=int(len(a)),meanA=float(a.mean()),sdA=float(a.std(ddof=1)),medA=float(np.median(a)),
                iqrA=float(np.subtract(*np.percentile(a,[75,25]))),
                nB=int(len(b)),meanB=float(b.mean()),sdB=float(b.std(ddof=1)),medB=float(np.median(b)),
                iqrB=float(np.subtract(*np.percentile(b,[75,25]))),
                U=float(u.statistic),p=float(u.pvalue),cliffs_delta=float(d),
                null_abs_delta_q95=float(np.quantile(nd,0.95)),null_abs_delta_mean=float(nd.mean()),
                levene_W=float(lev.statistic),levene_p=float(lev.pvalue))
    print(k,'A',round(a.mean(),3),'+/-',round(a.std(ddof=1),3),' B',round(b.mean(),3),'+/-',round(b.std(ddof=1),3),
          'delta',round(d,3),'null95',round(float(np.quantile(nd,0.95)),3),'p',f"{u.pvalue:.3g}",'levene_p',f"{lev.pvalue:.3g}")
json.dump(res,open('out/props.json','w'),indent=1)
