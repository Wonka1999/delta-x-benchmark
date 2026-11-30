import sys; sys.path.insert(0,'scripts'); from common import *
tag=sys.argv[1]; names,X,y,d=load_aln(f'aln/{tag}.fasta'); rr=refrows(names,d)
rA=posmap(d[rr['mTdT|P09838']]); rB=posmap(d[rr['hPolmu|Q9NP87']])
keep=[j for j in range(len(rA)) if rA[j]>0 and rB[j]>0]
for sf in 'AB':
    with open(f'aln/{tag}_{sf}.red.fasta','w') as o:
        for n,l in zip(names,y):
            if l==sf:
                s=''.join(d[n][j].upper() for j in keep)
                s=''.join(c if c in 'ACDEFGHIKLMNPQRSTVWY-' else '-' for c in s)
                o.write('>'+n.replace('|','_')+'\n'+s+'\n')
print(len(keep))
