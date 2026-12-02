import numpy as np,json,sys
from scipy import stats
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
la=np.array([len(aln[n][921:949].replace('-','')) for n in A],float)
lb=np.array([len(aln[n][921:949].replace('-','')) for n in B],float)
obs=la.mean()-lb.mean()
pool=np.concatenate([la,lb]); na=len(la)
nd=np.array([abs(np.mean(p[:na])-np.mean(p[na:])) for p in (rng.permutation(pool) for _ in range(20000))])
p=float(max((nd>=abs(obs)).sum()/20000,1/20000))
lev=stats.levene(la,lb,center='median')
# dispersion effect: ratio of MADs / sds, permutation null on sd ratio
sdr=lb.std(ddof=1)/la.std(ddof=1)
ndr=np.array([ (lambda q: q[na:].std(ddof=1)/max(q[:na].std(ddof=1),1e-9))(rng.permutation(pool)) for _ in range(20000)])
pr=float(max((ndr>=sdr).sum()/20000,1/20000))
out=dict(meanA=float(la.mean()),meanB=float(lb.mean()),sdA=float(la.std(ddof=1)),sdB=float(lb.std(ddof=1)),
 medA=float(np.median(la)),medB=float(np.median(lb)),
 iqrA=float(np.subtract(*np.percentile(la,[75,25]))),iqrB=float(np.subtract(*np.percentile(lb,[75,25]))),
 minA=float(la.min()),maxA=float(la.max()),minB=float(lb.min()),maxB=float(lb.max()),
 obs_mean_diff=float(obs),null_q95_abs_mean_diff=float(np.quantile(nd,0.95)),p_mean_diff=p,
 sd_ratio_B_over_A=float(sdr),null_q95_sd_ratio=float(np.quantile(ndr,0.95)),p_sd_ratio=pr,
 levene_W=float(lev.statistic),levene_p=float(lev.pvalue),nA=int(na),nB=int(len(lb)))
print(json.dumps(out,indent=1))
json.dump(out,open('out/lennull.json','w'),indent=1)
