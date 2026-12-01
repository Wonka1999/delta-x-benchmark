import sys,json,numpy as np,collections
sys.path.insert(0,'scripts'); from common import *
rng=np.random.default_rng(20261209)
d=rd('aln/pol.fasta'); lab=dict(l.rstrip('\n').split('\t') for l in open('aln/labels.tsv'))
names=list(d); rr=refrows(names,d)
pa=posmap(d[rr['mTdT|P09838']]); c0=int(np.where(pa==377)[0][0]); c1=int(np.where(pa==403)[0][0])
og={'Pol_lambda':'hPollam|Q9UGP5','Pol_beta':'hPolbeta|P06746'}
A=[n for n in names if lab.get(n)=='A']; B=[n for n in names if lab.get(n)=='B']
def cons(rows,j):
    c=collections.Counter(d[n][j].upper() for n in rows if d[n][j]!='-'); 
    return c.most_common(1)[0][0] if c else '-'
def stats(cols):
    nA=nB=ninf=0; idA={k:0 for k in og}; idB={k:0 for k in og}; ncomp=0
    for j in cols:
        ca,cb=cons(A,j),cons(B,j); o={k:d[v][j].upper() for k,v in og.items()}
        if '-' in o.values() or ca=='-' or cb=='-': continue
        ncomp+=1
        for k in og: idA[k]+=ca==o[k]; idB[k]+=cb==o[k]
        if o['Pol_lambda']==o['Pol_beta'] and ca!=cb:
            ninf+=1
            if cb==o['Pol_lambda'] and ca!=o['Pol_lambda']: nA+=1
            if ca==o['Pol_lambda'] and cb!=o['Pol_lambda']: nB+=1
    return dict(n_columns_with_both_outgroups=ncomp,identity_A={k:idA[k]/max(ncomp,1) for k in og},identity_B={k:idB[k]/max(ncomp,1) for k in og},n_informative_columns=ninf,n_A_derived=nA,n_B_derived=nB,
                balance=(nA-nB)/max(nA+nB,1))
span=list(range(c0,c1+1)); res={'span_columns':[c0+1,c1+1],'n_span_columns':len(span),'span':stats(span)}
# bootstrap over span columns
bs=[]
for _ in range(2000):
    s=stats(list(rng.choice(span,len(span))))
    if s['n_A_derived']+s['n_B_derived']>0: bs.append(s['balance'])
res['span_balance_bootstrap_ci95']=[float(np.quantile(bs,0.025)),float(np.quantile(bs,0.975))] if bs else None
# background: all columns where mTdT has a residue outside the span
bg=[j for j in range(len(pa)) if pa[j]>0 and (j<c0 or j>c1) and pa[j]>=150]
res['background']=stats(bg)
# background balance null: random same-size column sets
nul=[]
for _ in range(500):
    s=stats(list(rng.choice(bg,len(span),replace=False)))
    if s['n_A_derived']+s['n_B_derived']>0: nul.append(s['balance'])
res['background_random_span_size_balance_q025_q975']=[float(np.quantile(nul,0.025)),float(np.quantile(nul,0.975))]
# segment length (residues in span columns)
L={n:len(d[n][c0:c1+1].replace('-','')) for n in names}
res['length']={'A_median':float(np.median([L[n] for n in A])),'B_median':float(np.median([L[n] for n in B])),'Pol_lambda':L[og['Pol_lambda']],'Pol_beta':L[og['Pol_beta']],
 'B_sd':float(np.std([L[n] for n in B],ddof=1)),'A_sd':float(np.std([L[n] for n in A],ddof=1))}
json.dump(res,open('out6_polarity.json','w'),indent=1); print(json.dumps(res,indent=1))
