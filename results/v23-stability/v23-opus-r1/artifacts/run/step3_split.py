import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import read_fa
aln=read_fa(sys.argv[1])
A=[]; B=[]
seenA=set(); seenB=set()
for n,s in aln.items():
    if n.startswith('TDT|'):
        a=n.split('|')[1]
        if a not in seenA: seenA.add(a); A.append((n,s))
    elif n.startswith('POLM|'):
        a=n.split('|')[1]
        if a not in seenB: seenB.add(a); B.append((n,s))
for n in ('hPolmu|Q9NP87','mPolmu|Q9JIW4'):
    if n in aln and n.split('|')[1] not in seenB:
        seenB.add(n.split('|')[1]); B.append((n,aln[n]))
def w(p,recs):
    with open(p,'w') as f:
        for n,s in recs: f.write('>%s\n%s\n'%(n,s))
w(sys.argv[2],A); w(sys.argv[3],B)
print('A',len(A),'B',len(B),'cols',len(A[0][1]))
