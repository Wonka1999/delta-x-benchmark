# writes Stockholm files (full A, full B, split halves) from the linsi alignment, then runs hmmbuild via lg
import sys,os,subprocess,json,numpy as np
sys.path.insert(0,'scripts')
from common import rd
HB='/home/hew/anaconda3/envs/bioflow_hmmer/bin/hmmbuild'
d=rd('aln/linsi.fasta');A=[n for n in d if n[0]=='A'];B=[n for n in d if n[0]=='B']
rng=np.random.default_rng(20261201)
os.makedirs('hmm',exist_ok=True)
def sto(path,names):
    with open(path,'w') as f:
        f.write('# STOCKHOLM 1.0\n')
        for i,n in enumerate(names): f.write('s%d %s\n'%(i,d[n]))
        f.write('//\n')
jobs=[('A_full',A),('B_full',B)]
for p in range(10):
    for g,G in (('A',A),('B',B)):
        perm=rng.permutation(len(G));h=len(G)//2
        jobs.append(('%s_p%d_h1'%(g,p),[G[i] for i in perm[:h]]));jobs.append(('%s_p%d_h2'%(g,p),[G[i] for i in perm[h:2*h]]))
for name,G in jobs: sto('hmm/%s.sto'%name,G)
json.dump([j[0] for j in jobs],open('hmm/jobs.json','w'))
print(len(jobs),'alignments written')
