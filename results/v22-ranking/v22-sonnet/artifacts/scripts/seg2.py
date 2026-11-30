import sys,json,numpy as np,collections
sys.path.insert(0,'scripts'); from common import *
SEED=20261205; NS=5000; rng=np.random.default_rng(SEED)
A0,A1=377,403; out={}
for t in ['M1','M2','M3','M4']:
    names,X,y,d=load_aln(f'aln/{t}.fasta'); rr=refrows(names,d); pa=posmap(d[rr['mTdT|P09838']])
    c0=int(np.where(pa==A0)[0][0]); c1=int(np.where(pa==A1)[0][0])
    L={n:len(d[n][c0:c1+1].replace('-','')) for n in names}; lab=dict(zip(names,y))
    a=np.array([L[n] for n in names if lab[n]=='A'],float); b=np.array([L[n] for n in names if lab[n]=='B'],float)
    nd=[]
    for _ in range(NS):
        for arr in (a,b):
            pm=rng.permutation(len(arr)); h=len(arr)//2; nd.append(abs(arr[pm[:h]].mean()-arr[pm[h:2*h]].mean()))
    q=float(np.quantile(nd,0.95))
    out[t]={'mean_diff_A_minus_B':float(a.mean()-b.mean()),'null_q95_abs_mean_diff':q,'median_A':float(np.median(a)),'median_B':float(np.median(b)),
      'countsA':dict(sorted(collections.Counter(a.astype(int).tolist()).items())),'countsB':dict(sorted(collections.Counter(b.astype(int).tolist()).items())),
      'sdA':float(a.std(ddof=1)),'sdB':float(b.std(ddof=1)),'nA':len(a),'nB':len(b)}
    print(t,{k:v for k,v in out[t].items()})
json.dump(out,open('out/seg_length.json','w'),indent=1)
