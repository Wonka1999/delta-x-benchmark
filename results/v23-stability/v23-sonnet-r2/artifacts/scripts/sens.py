import sys, json, numpy as np
sys.path.insert(0,'scripts'); from common import *
runs={'mafft_auto':('logs/mafft_auto.stdout',False),'mafft_linsi':('logs/mafft_linsi.stdout',False),
      'mafft_fftns2':('logs/mafft_fftns2.stdout',False),'hmmalign_linsi_hmm':('aln/hmmalign.afa',True)}
maps={}
for k,(p,mo) in runs.items():
    n,s,ia,ib=load_aln(p); mA,mB=refmaps(s,ia,ib,mo)
    # cross mapping: refA pos -> refB pos at same column (None if gap/insert)
    m={}
    for c,a in mA.items(): m[a]=mB.get(c)
    maps[k]=m
    print(k,'cols',len(s[0]),'refA residues mapped to refB',sum(v is not None for v in m.values()))
LA=max(maps['mafft_linsi'])
unst=[]; diff_by={}
for a in range(1,LA+1):
    vals=[maps[k].get(a) for k in maps]
    if len(set(vals))>1: unst.append(a)
print('unstable refA positions (any of 4 disagree):',len(unst),'of',LA)
# pairwise vs primary
for k in maps:
    print(k,'differs from linsi at',sum(maps[k].get(a)!=maps['mafft_linsi'].get(a) for a in range(1,LA+1)))
# contiguous zones
zones=[];st=None
for a in range(1,LA+2):
    if a in set(unst):
        if st is None: st=a
    else:
        if st is not None: zones.append((st,a-1)); st=None
print('zones (len>=1):',len(zones)); print([z for z in zones if z[1]-z[0]>=4])
json.dump({'unstable':unst,'zones':zones,'maps':{k:{str(a):v for a,v in m.items()} for k,m in maps.items()}},open('aln/sens.json','w'))
