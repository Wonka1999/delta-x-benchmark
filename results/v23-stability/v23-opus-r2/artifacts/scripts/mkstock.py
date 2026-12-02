import json,numpy as np
def rd(p):
    d={};n=None;o=[]
    for l in open(p):
        l=l.rstrip()
        if l.startswith('>'): n=l[1:]; d[n]=[];o.append(n)
        elif n: d[n].append(l)
    return {k:''.join(v).upper() for k,v in d.items()},o
aln,order=rd('out/aln_fftnsi.fasta'); g=json.load(open('out/groups.json'))
L=len(aln[order[0]])
A=[n for n in order if g[n]=='A']; B=[n for n in order if g[n] in ('B','B_ref')]
occ=np.zeros(L)
for n in A+B:
    s=aln[n]; occ+=np.array([0 if c=='-' else 1 for c in s])
occ/= (len(A)+len(B))
rf=''.join('x' if occ[i]>=0.5 else '.' for i in range(L))
print('match columns',rf.count('x'))
for tag,rows in [('A',A),('B',B)]:
    with open('out/sub_%s.sto'%tag,'w') as f:
        f.write('# STOCKHOLM 1.0\n')
        for n in rows:
            f.write('%-45s %s\n'%(n.replace(' ','_'),aln[n]))
        f.write('%-45s %s\n'%('#=GC RF',rf))
        f.write('//\n')
np.save('out/rfmask.npy',np.array([c=='x' for c in rf]))
