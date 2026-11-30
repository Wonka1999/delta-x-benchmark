import sys,json,numpy as np
sys.path.insert(0,'scripts'); from common import *
SEED=20261206; NS=3000; rng=np.random.default_rng(SEED)
A0,A1=377,403
KD=dict(zip('ARNDCQEGHILKMFPSTWYV',[1.8,-4.5,-3.5,-3.5,2.5,-3.5,-3.5,-0.4,-3.2,4.5,3.8,-3.9,1.9,2.8,-1.6,-0.8,-0.7,-0.9,-1.3,4.2]))
props={'length':lambda s:float(len(s)),
 'gly_pro_fraction':lambda s:(s.count('G')+s.count('P'))/len(s),
 'net_charge_per_residue':lambda s:(s.count('K')+s.count('R')-s.count('D')-s.count('E'))/len(s),
 'kyte_doolittle_mean':lambda s:float(np.mean([KD[c] for c in s if c in KD])),
 'ser_thr_fraction':lambda s:(s.count('S')+s.count('T'))/len(s)}
names,X,y,d=load_aln('aln/M2.fasta'); rr=refrows(names,d); pa=posmap(d[rr['mTdT|P09838']])
c0=int(np.where(pa==A0)[0][0]); c1=int(np.where(pa==A1)[0][0])
lab=dict(zip(names,y)); segs={n:d[n][c0:c1+1].replace('-','').upper() for n in names}
out={}
for p,f in props.items():
    a=np.array([f(segs[n]) for n in names if lab[n]=='A' and len(segs[n])>0]); b=np.array([f(segs[n]) for n in names if lab[n]=='B' and len(segs[n])>0])
    nd=[]
    for _ in range(NS):
        for arr in (a,b):
            pm=rng.permutation(len(arr)); h=len(arr)//2; nd.append(abs(arr[pm[:h]].std(ddof=1)-arr[pm[h:2*h]].std(ddof=1)))
    q=float(np.quantile(nd,0.95)); obs=float(a.std(ddof=1)-b.std(ddof=1))
    out[p]={'nA':len(a),'nB':len(b),'sdA':float(a.std(ddof=1)),'sdB':float(b.std(ddof=1)),'sd_diff_A_minus_B':obs,'null_q95_abs_sd_diff':q,'exceeds_null':bool(abs(obs)>q)}
    print(p,out[p])
json.dump(out,open('out/seg_dispersion.json','w'),indent=1)
