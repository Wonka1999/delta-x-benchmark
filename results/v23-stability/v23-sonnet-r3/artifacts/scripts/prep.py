import sys
def rd(p):
    out=[];h=None;s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'):
            if h is not None: out.append((h,''.join(s)))
            h=l[1:];s=[]
        elif l: s.append(l)
    if h is not None: out.append((h,''.join(s)))
    return out
A=rd('data/TDT.curated.fasta');B=rd('data/POLM.curated.fasta');R=dict(rd('data/refs.fasta'))
sa={s for _,s in A};sb={s for _,s in B}
print('A',len(A),'B',len(B),'lenA',min(len(s) for _,s in A),max(len(s) for _,s in A),'lenB',min(len(s) for _,s in B),max(len(s) for _,s in B))
refA=['mTdT|P09838','hTdT|P04053','bTdT|P06526'];refB=['hPolmu|Q9NP87','mPolmu|Q9JIW4']
for r in refA: print(r,len(R[r]),'in A set' if R[r] in sa else 'NOT in A set')
for r in refB: print(r,len(R[r]),'in B set' if R[r] in sb else 'NOT in B set')
with open('aln/combined.fasta','w') as f:
    for h,s in A: f.write('>A|%s\n%s\n'%(h,s))
    for r in refA:
        if R[r] not in sa: f.write('>A|REF_%s\n%s\n'%(r,R[r]))
    for h,s in B: f.write('>B|%s\n%s\n'%(h,s))
    for r in refB:
        if R[r] not in sb: f.write('>B|REF_%s\n%s\n'%(r,R[r]))
