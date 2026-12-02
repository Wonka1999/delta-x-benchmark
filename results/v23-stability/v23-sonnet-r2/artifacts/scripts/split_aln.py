import sys
src,outA,outB=sys.argv[1:4]
names,seqs=[],[]
for l in open(src):
    l=l.rstrip()
    if l.startswith('>'): names.append(l[1:]); seqs.append([])
    elif names: seqs[-1].append(l)
seqs=[''.join(s) for s in seqs]
fa=open(outA,'w'); fb=open(outB,'w')
for n,s in zip(names,seqs):
    (fa if n.startswith('TDT|') else fb).write('>'+n+'\n'+s+'\n')
