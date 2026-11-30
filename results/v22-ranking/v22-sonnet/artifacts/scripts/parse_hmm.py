import sys,numpy as np
sys.path.insert(0,'scripts'); from common import *
tag=sys.argv[1]
def readhmm(f):
    em=[];lines=open(f).read().split('\n');i=0
    while not lines[i].startswith('HMM '): i+=1
    i+=3
    while lines[i].strip()!='//':
        t=lines[i].split()
        if t[0]!='COMPO' and len(t)>=22 and t[0].isdigit():
            em.append(np.exp(-np.array([float(x) for x in t[1:21]]))); i+=3
        else: i+=1
    return np.array(em)
# HMMER alphabet order is ACDEFGHIKLMNPQRSTVWY, same as AA
EA=readhmm(f'aln/{tag}_A.hmm'); EB=readhmm(f'aln/{tag}_B.hmm')
assert EA.shape==EB.shape,(EA.shape,EB.shape)
d=np.loadtxt(f'out/colfeat_{tag}.tsv',skiprows=1,usecols=(0,1,2)).astype(int)
sc=d[(d[:,1]>0)&(d[:,2]>0)]
assert len(sc)==len(EA),(len(sc),len(EA))
J=jsd(EA,EB)
with open(f'out/hmm_{tag}.tsv','w') as o:
    o.write('col\trefA_pos\trefB_pos\thmm_jsd\n')
    for (c,a,b),v in zip(sc,J): o.write(f'{c}\t{a}\t{b}\t{v:.5f}\n')
print(tag,'match states',len(EA),'mean hmm jsd',J.mean().round(4))
