def rd(f):
    d={};k=None
    for l in open(f):
        l=l.strip()
        if l.startswith('>'):k=l[1:];d[k]=''
        elif k:d[k]+=l
    return d
t=rd('data/TDT.curated.fasta');p=rd('data/POLM.curated.fasta');r=rd('data/refs.fasta')
seqsA=set(t.values()); seqsB=set(p.values())
A=dict(t)
for k in ['mTdT|P09838','hTdT|P04053','bTdT|P06526']:
    if r[k] not in seqsA: A[k]=r[k]
B=dict(p)
for k in ['hPolmu|Q9NP87','mPolmu|Q9JIW4']:
    if r[k] not in seqsB: B[k]=r[k]
def w(f,d):
    with open(f,'w') as o:
        for k,v in d.items(): o.write('>'+k+'\n'+v+'\n')
w('aln/inputA.fasta',A); w('aln/inputB.fasta',B)
# combined: refs-A frame first for mTdT; keep order A then B
w('aln/all.fasta',{**A,**B})
with open('aln/labels.tsv','w') as o:
    for k in A:o.write(k+'\tA\n')
    for k in B:o.write(k+'\tB\n')
print(len(A),len(B),len(A)+len(B))
