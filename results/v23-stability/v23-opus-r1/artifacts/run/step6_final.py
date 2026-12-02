import sys, os, json, numpy as np
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
SEED=20261201; rng=np.random.default_rng(SEED)
SPAN_A=(378,398)
out={}
# ---------- 1. alignment-method sensitivity ----------
alns={'FFT-NS-i_auto':'aln/all.auto.aln','FFT-NS-1_retree1':'aln/all.ns1.aln','FFT-NS-i_op3.0_ep0.5_BL45':'aln/all.op30.aln'}
maps={}
for k,p in alns.items():
    S=read_fa(p); ra=refmap(S['mTdT|P09838']); rb=refmap(S['hPolmu|Q9NP87'])
    LA=int(ra.max()); m=np.zeros(LA+1,dtype=int)
    for j in range(len(ra)):
        if ra[j]>0: m[ra[j]]=rb[j]
    maps[k]=m
ks=list(maps); LA=len(maps[ks[0]])-1
unstable=[i for i in range(1,LA+1) if len({int(maps[k][i]) for k in ks})>1]
out['alignment_LA']=LA
out['unstable_positions_refA']=unstable
out['n_unstable']=len(unstable)
out['pairwise_disagree']={}
for a in range(len(ks)):
    for b in range(a+1,len(ks)):
        d=[i for i in range(1,LA+1) if maps[ks[a]][i]!=maps[ks[b]][i]]
        out['pairwise_disagree'][ks[a]+' vs '+ks[b]]=len(d)
out['span_endpoints_in_unstable']={'start_378':378 in unstable,'end_398':398 in unstable}
out['unstable_in_span']=[i for i in unstable if SPAN_A[0]<=i<=SPAN_A[1]]
out['alignment_cols']={k:len(next(iter(read_fa(p).values()))) for k,p in alns.items()}
# ---------- 2. granularity ----------
sc=np.load('results/scores.npz'); clf=np.load('results/clf.npz')
refA=sc['refA']; ex=sc['excess']; LAx=int(refA.max())
ej=np.zeros(LAx)
for j,p in enumerate(refA):
    if p>0: ej[p-1]=ex[j]
v=clf['vA']
def winmean(x,w):
    c=np.concatenate([[0],np.cumsum(x)]); return (c[w:]-c[:-w])/w
def scan(x,w,nperm=10000,rng=rng):
    o=winmean(x,w); mx=float(o.max()); i=int(o.argmax())
    nm=np.array([winmean(rng.permutation(x),w).max() for _ in range(nperm)])
    return dict(window=w,obs_max=mx,start=i+1,end=i+w,
                p=float((1+(nm>=mx).sum())/(1+nperm)),null_q95=float(np.quantile(nm,0.95)),
                null_mean=float(nm.mean()))
WS=[1,3,5,9,15,21,31,41,51,75,101]
out['window_tests_jsd']=[scan(ej,w) for w in WS]
out['window_tests_clf']=[scan(v,w) for w in WS]
# span-specific enrichment for the nomination
def span_test(x,s,e,nperm=10000):
    w=e-s+1; val=float(x[s-1:e].mean())
    nm=np.array([winmean(rng.permutation(x),w).max() for _ in range(nperm)])
    return dict(span=[s,e],value=val,p=float((1+(nm>=val).sum())/(1+nperm)),
                null_q95=float(np.quantile(nm,0.95)),null_mean=float(nm.mean()),null_max=float(nm.max()))
out['span_enrich_jsd']=span_test(ej,*SPAN_A)
out['span_enrich_clf']=span_test(v,*SPAN_A)
# ---------- 3. single-position separability (direct bootstrap test) ----------
S=read_fa('aln/all.auto.aln')
seenA=set(); seenB=set(); An=[];Bn=[]
for n in S:
    if n.startswith('TDT|'):
        a=n.split('|')[1]
        if a not in seenA: seenA.add(a); An.append(n)
for n in S:
    if n.startswith('POLM|'):
        a=n.split('|')[1]
        if a not in seenB: seenB.add(a); Bn.append(n)
for n in ('hPolmu|Q9NP87','mPolmu|Q9JIW4'):
    if n in S and n.split('|')[1] not in seenB: seenB.add(n.split('|')[1]); Bn.append(n)
MA=encode([S[n] for n in An]); MB=encode([S[n] for n in Bn])
ra=refmap(S['mTdT|P09838'])
col_of={int(ra[j]):j for j in range(len(ra)) if ra[j]>0}
best=int(np.argmax([ej[i-1] for i in range(SPAN_A[0],SPAN_A[1]+1)]))+SPAN_A[0]
out['best_single_position_refA']=best
cols=[col_of[best-1],col_of[best],col_of[best+1]]
NB=1000
bs=np.zeros((NB,3))
for r in range(NB):
    ia=rng.integers(0,MA.shape[0],MA.shape[0]); ib=rng.integers(0,MB.shape[0],MB.shape[0])
    ca=counts(MA[ia][:,cols]); cb=counts(MB[ib][:,cols])
    bs[r]=jsd(ca,cb)
ci=np.quantile(bs,[0.025,0.975],axis=0)
sep_left = ci[0,1] > ci[1,0]; sep_right = ci[0,1] > ci[1,2]
frac = float((bs[:,1] > np.maximum(bs[:,0],bs[:,2])).mean())
out['single_position']={'position_refA':best,'neighbours':[best-1,best+1],
  'jsd_point':[float(jsd(counts(MA[:,cols]),counts(MB[:,cols]))[k]) for k in range(3)],
  'ci_lo':[float(x) for x in ci[0]],'ci_hi':[float(x) for x in ci[1]],
  'separable_from_left':bool(sep_left),'separable_from_right':bool(sep_right),
  'separable':bool(sep_left and sep_right),
  'p_value':float(min(1.0,2*min(frac,1-frac))),'frac_boot_strictly_greater':frac,
  'n_bootstrap':NB}
# ---------- 4. segment properties ----------
c0=col_of[SPAN_A[0]]; c1=col_of[SPAN_A[1]]
reg=slice(c0,c1+1)
out['region_cols_auto']=[c0+1,c1+1]
def props(M):
    letters=np.array(list(AA))
    sub=M[:,reg]
    res={}
    nongap = sub!=IDX['-']
    res['length']=nongap.sum(1).astype(float)
    def frac(sel):
        s=np.zeros(sub.shape[0])
        for ch in sel: s+= (sub==IDX[ch]).sum(1)
        return s
    L=np.maximum(res['length'],1)
    res['net_charge']=(frac('KR')-frac('DE'))
    res['aromatic_fraction']=frac('FWY')/L
    res['glypro_fraction']=frac('GP')/L
    kd={'A':1.8,'R':-4.5,'N':-3.5,'D':-3.5,'C':2.5,'Q':-3.5,'E':-3.5,'G':-0.4,'H':-3.2,'I':4.5,'L':3.8,'K':-3.9,'M':1.9,'F':2.8,'P':-1.6,'S':-0.8,'T':-0.7,'W':-0.9,'Y':-1.3,'V':4.2}
    h=np.zeros(sub.shape[0])
    for ch,val in kd.items(): h+= (sub==IDX[ch]).sum(1)*val
    res['mean_hydropathy']=h/L
    return res
pA=props(MA); pB=props(MB)
def cliffs(a,b):
    a=np.asarray(a); b=np.asarray(b)
    # P(a>b)-P(a<b) via sorting
    gt=0; lt=0
    bs_=np.sort(b)
    gt=np.searchsorted(bs_,a,side='left').sum()
    lt=(len(b)-np.searchsorted(bs_,a,side='right')).sum()
    n=len(a)*len(b)
    return (gt-lt)/n
# null: cliffs delta between two random halves of subfamily A, 200 reps
def null_cliffs(x,nrep=200):
    d=[]
    n=len(x)
    for _ in range(nrep):
        p=rng.permutation(n); d.append(abs(cliffs(x[p[:n//2]],x[p[n//2:]])))
    return float(np.quantile(d,0.95))
PR={}
for k in pA:
    a=pA[k]; b=pB[k]
    u=stats.mannwhitneyu(a,b,alternative='two-sided')
    PR[k]=dict(nA=int(len(a)),nB=int(len(b)),
      meanA=float(np.mean(a)),meanB=float(np.mean(b)),
      medA=float(np.median(a)),medB=float(np.median(b)),
      sdA=float(np.std(a,ddof=1)),sdB=float(np.std(b,ddof=1)),
      iqrA=float(np.subtract(*np.percentile(a,[75,25]))),
      iqrB=float(np.subtract(*np.percentile(b,[75,25]))),
      U=float(u.statistic), p=float(u.pvalue),
      cliffs_delta=float(cliffs(a,b)),
      null_cliffs_q95=null_cliffs(a))
out['segment_properties']=PR
out['region_length_hist_A']=dict(zip(*[list(map(int,x)) for x in np.unique(pA['length'],return_counts=True)]))
out['region_length_hist_B']=dict(zip(*[list(map(int,x)) for x in np.unique(pB['length'],return_counts=True)]))
# refB frame span
rb=refmap(S['hPolmu|Q9NP87'])
out['span_refB']=[int(rb[c0]),int(rb[c1])]
out['refB_at_span_cols']=[int(rb[c]) for c in range(c0,c1+1)]
out['nA']=int(MA.shape[0]); out['nB']=int(MB.shape[0])
json.dump(out,open('results/final.json','w'),indent=1,default=str)
print(json.dumps({k:out[k] for k in ['n_unstable','pairwise_disagree','span_endpoints_in_unstable','unstable_in_span','span_refB','best_single_position_refA','single_position','span_enrich_jsd','span_enrich_clf','nA','nB','region_cols_auto']},indent=1,default=str))
print('--- window tests jsd ---')
for d in out['window_tests_jsd']: print(d)
print('--- segment properties ---')
for k,d in PR.items(): print(k,d)
print('lenhistA',out['region_length_hist_A']); print('lenhistB',out['region_length_hist_B'])
