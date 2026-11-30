import sys; sys.path.insert(0,'scripts'); from common import *
tag=sys.argv[1]; names,X,y,d=load_aln(f'aln/{tag}.fasta'); rr=refrows(names,d)
rA=posmap(d[rr['mTdT|P09838']]); rB=posmap(d[rr['hPolmu|Q9NP87']])
rf=''.join('x' if (rA[j]>0 and rB[j]>0) else '.' for j in range(len(rA)))
for sf in 'AB':
    with open(f'aln/{tag}_{sf}.sto','w') as o:
        o.write('# STOCKHOLM 1.0\n')
        for n,l in zip(names,y):
            if l==sf: o.write(f'{n.replace("|","_")} {d[n].upper().replace("X","-")}\n')
        o.write('#=GC RF '+rf+'\n//\n')
print(tag,rf.count('x'))
