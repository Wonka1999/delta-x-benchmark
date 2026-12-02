import sys,json,numpy as np
sys.path.insert(0,'run'); from core import *
S=read_fa('aln/all.auto.aln')
seenA=set();seenB=set();An=[];Bn=[]
for n in S:
    if n.startswith('TDT|'):
        a=n.split('|')[1]
        if a not in seenA: seenA.add(a);An.append(n)
for n in S:
    if n.startswith('POLM|'):
        a=n.split('|')[1]
        if a not in seenB: seenB.add(a);Bn.append(n)
for n in ('hPolmu|Q9NP87','mPolmu|Q9JIW4'):
    if n in S and n.split('|')[1] not in seenB: seenB.add(n.split('|')[1]);Bn.append(n)
OUT=['hPollam|Q9UGP5','hPolbeta|P06746']
MA=encode([S[n] for n in An]); MB=encode([S[n] for n in Bn])
CA=counts(MA); CB=counts(MB)
pA=CA/CA.sum(0); pB=CB/CB.sum(0)
ra=refmap(S['mTdT|P09838']); col={int(ra[j]):j for j in range(len(ra)) if ra[j]>0}
SPAN=list(range(col[378],col[398]+1))
occA=1-CA[IDX['-']]/MA.shape[0]; occB=1-CB[IDX['-']]/MB.shape[0]
core=[j for j in range(len(ra)) if occA[j]>=0.8 and occB[j]>=0.8]
res={'n_outgroups':len(OUT),'span_cols':[SPAN[0]+1,SPAN[-1]+1],'nA':MA.shape[0],'nB':MB.shape[0]}
for og in OUT:
    s=S[og]; row={}
    for lab,cols in (('nominated_span_378_398',SPAN),('whole_core_alignment',core)):
        nA=nB=nTie=nGapOG=0
        for j in cols:
            c=s[j]
            if c=='-': nGapOG+=1; continue
            a=pA[IDX.get(c,IDX['-']),j]; b=pB[IDX.get(c,IDX['-']),j]
            if a>b: nA+=1
            elif b>a: nB+=1
            else: nTie+=1
        tot=nA+nB+nTie
        row[lab]={'n_cols':len(cols),'outgroup_gap_cols':nGapOG,'n_scored':tot,
                  'closer_to_A':nA,'closer_to_B':nB,'tie':nTie,
                  'frac_A':(nA/tot if tot else None),'frac_B':(nB/tot if tot else None)}
    res[og]=row
# combined over both outgroups, nominated span
for lab in ('nominated_span_378_398','whole_core_alignment'):
    a=sum(res[o][lab]['closer_to_A'] for o in OUT); b=sum(res[o][lab]['closer_to_B'] for o in OUT)
    t=sum(res[o][lab]['n_scored'] for o in OUT)
    res['combined_'+lab]={'closer_to_A':a,'closer_to_B':b,'n_scored':t,
        'frac_A':(a/t if t else None),'frac_B':(b/t if t else None),
        'binomial_two_sided_p':None}
from scipy import stats
for lab in ('nominated_span_378_398','whole_core_alignment'):
    k=res['combined_'+lab]; a,b=k['closer_to_A'],k['closer_to_B']
    if a+b>0: k['binomial_two_sided_p']=float(stats.binomtest(a,a+b,0.5).pvalue)
json.dump(res,open(sys.argv[1],'w'),indent=1)
print(json.dumps(res,indent=1))
