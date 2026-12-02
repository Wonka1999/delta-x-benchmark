import numpy as np,json,sys
def rd(p):
    d={};n=None
    for l in open(p):
        l=l.rstrip()
        if l.startswith('>'): n=l[1:]; d[n]=[]
        elif n: d[n].append(l)
    return {k:''.join(v).upper() for k,v in d.items()}
RA='TDT|P09838|Mus_musculus'; RB='hPolmu|Q9NP87'
def pairmap(p):
    a=rd(p); sa=a[RA]; sb=a[RB]; ia=ib=0; mp={}
    for x,y in zip(sa,sb):
        if x!='-': ia+=1
        if y!='-': ib+=1
        if x!='-': mp[ia]= (ib if y!='-' else 0)
    return mp
files={'mafft_FFT-NS-i_op1.53_thread1':'out/aln_fftnsi.fasta',
       'mafft_FFT-NS-1_op1.53_thread1':'out/aln_ns1_t1.fasta',
       'mafft_FFT-NS-i_op3.0_thread1':'out/aln_op3_t1.fasta'}
mps={k:pairmap(v) for k,v in files.items()}
ks=list(mps)
allpos=sorted(mps[ks[0]])
unstable=[p for p in allpos if len({mps[k].get(p,-1) for k in ks})>1]
print('refA residues',len(allpos),'unstable',len(unstable))
print('unstable in 360-410:',[p for p in unstable if 360<=p<=410])
# runs
runs=[];st=None;pr=None
for p in unstable:
    if st is None: st=p
    elif p!=pr+1: runs.append((st,pr)); st=p
    pr=p
if st is not None: runs.append((st,pr))
print('n_runs',len(runs),'longest',sorted(runs,key=lambda r:r[1]-r[0])[-5:])
json.dump({'files':files,'unstable_positions_refA':[int(x) for x in unstable],
  'n_refA_positions_compared':len(allpos),
  'per_run_detail':{k:{str(p):int(mps[k].get(p,-1)) for p in unstable} for k in ks}},
  open('out/sens.json','w'),indent=1)
