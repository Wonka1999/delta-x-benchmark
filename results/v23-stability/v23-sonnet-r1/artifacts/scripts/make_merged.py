def rd(p):
    n=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s.append('')
        elif l: s[-1]+=l
    return n,s
nA,sA=rd('data/TDT.curated.fasta');nB,sB=rd('data/POLM.curated.fasta');nR,sR=rd('data/refs.fasta')
out=open('work_aln/merged.fasta','w')
for n,s in zip(nA,sA): out.write(f'>A__{n}\n{s}\n')
for n,s in zip(nB,sB): out.write(f'>B__{n}\n{s}\n')
for n,s in zip(nR,sR):
    if n.startswith('hPolmu') or n.startswith('mPolmu'): out.write(f'>B__REF_{n}\n{s}\n')
out.close()
