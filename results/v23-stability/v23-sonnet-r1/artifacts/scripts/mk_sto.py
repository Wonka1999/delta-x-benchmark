import sys
aln,outA,outB=sys.argv[1:4]
def rd(p):
    n=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n.append(l[1:]);s.append([])
        elif l: s[-1].append(l)
    return n,[''.join(x) for x in s]
n,s=rd(aln); L=len(s[0])
for lab,out in (('A',outA),('B',outB)):
    with open(out,'w') as f:
        f.write('# STOCKHOLM 1.0\n')
        for i,(a,b) in enumerate(zip(n,s)):
            if a.startswith(lab+'__'): f.write(f'S{i:04d} {b.replace(".","-")}\n')
        f.write('#=GC RF '+'x'*L+'\n//\n')
