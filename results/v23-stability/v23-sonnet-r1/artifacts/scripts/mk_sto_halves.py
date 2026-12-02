import sys, numpy as np
aln,prefix,seed=sys.argv[1],sys.argv[2],int(sys.argv[3])
def rd(p):
    n=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s.append([])
        elif l: s[-1].append(l)
    return n,[''.join(x) for x in s]
n,s=rd(aln); L=len(s[0]); rng=np.random.default_rng(seed)
for lab in 'AB':
    ids=[i for i,a in enumerate(n) if a.startswith(lab+'__')]
    ids=list(rng.permutation(ids))[:166]
    for k,half in enumerate((ids[:83],ids[83:166])):
        with open(f'{prefix}_{lab}{k+1}.sto','w') as f:
            f.write('# STOCKHOLM 1.0\n')
            for i in half: f.write(f'S{i:04d} {s[i]}\n')
            f.write('#=GC RF '+'x'*L+'\n//\n')
